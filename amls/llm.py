"""One door for every model call, so every call is recorded and costed.

Backends:
  claude-cli   the headless `claude -p` command (what the proof of concept ran on)
  bedrock      Amazon Bedrock through the Anthropic SDK (the target runtime; not exercised here)
  sim          a deterministic simulator, for tests and offline demos

Roles map to model tiers: extractor (cheap), trainer (middle), senior (top).
"""
from __future__ import annotations

import json
import os
import subprocess
import tempfile
import threading
import time
from dataclasses import dataclass

DEFAULT_MODELS = {
    "claude-cli": {"extractor": "haiku", "trainer": "sonnet", "senior": "opus"},
    "bedrock": {"extractor": "anthropic.claude-haiku-5-5", "trainer": "anthropic.claude-sonnet-5-5",
                "senior": "anthropic.claude-opus-5-5"},
    "sim": {"extractor": "sim-small", "trainer": "sim-mid", "senior": "sim-top"},
}


class BudgetExceeded(RuntimeError):
    pass


class LLMError(RuntimeError):
    pass


class UsageLimit(LLMError):
    """The account behind the backend has no usage left for now. Retrying does not help; the run stops and can be resumed."""


def _is_usage_limit(message: str) -> bool:
    m = message.lower()
    return ("limit" in m and ("resets" in m or "usage" in m or "rate" in m)) or "quota" in m


@dataclass
class LLMResult:
    text: str
    cost: float
    input_tokens: int
    output_tokens: int
    call_id: str
    model: str
    seconds: float


class LLM:
    def __init__(self, ws, backend: str, models: dict | None = None, budget_usd: float = 25.0,
                 effort: dict | None = None, timeout: int = 900):
        self.ws = ws
        self.backend = backend
        self.models = {**DEFAULT_MODELS[backend], **(models or {})}
        self.budget = budget_usd
        self.effort = effort or {}
        self.timeout = timeout
        self._lock = threading.Lock()
        self.spent = sum(c.get("cost", 0.0) for c in ws.read("llm_calls"))
        self._cwd = tempfile.mkdtemp(prefix="amls-llm-")
        self._bedrock = None

    def complete(self, role: str, system: str, prompt: str, purpose: str, sim_meta: dict | None = None,
                 model: str | None = None) -> LLMResult:
        """Call the model for `role`. Every call is logged with its full text."""
        if self.spent >= self.budget:
            raise BudgetExceeded(f"spent ${self.spent:.2f} of the ${self.budget:.2f} budget")
        model = model or self.models[role]
        t0 = time.time()
        if self.backend == "sim":
            from . import sim
            text, cost, tin, tout, served = sim.respond(role, purpose, {**(sim_meta or {}), "_prompt": prompt}), 0.0, 0, 0, model
        elif self.backend == "claude-cli":
            text, cost, tin, tout, served = self._claude_cli(model, system, prompt, self.effort.get(role))
        elif self.backend == "bedrock":
            text, cost, tin, tout, served = self._bedrock_call(model, system, prompt)
        else:
            raise ValueError(f"unknown backend {self.backend!r}")
        secs = round(time.time() - t0, 2)
        call_id = self.ws.next_id("L")
        self.ws.append("llm_calls", {
            "id": call_id, "role": role, "model": served, "purpose": purpose, "backend": self.backend,
            "system": self.ws.put_blob(system), "prompt": self.ws.put_blob(prompt), "reply": self.ws.put_blob(text),
            "cost": cost, "input_tokens": tin, "output_tokens": tout, "seconds": secs})
        with self._lock:
            self.spent += cost
        return LLMResult(text, cost, tin, tout, call_id, served, secs)

    # ---- claude -p ------------------------------------------------------
    def _claude_cli(self, model: str, system: str, prompt: str, effort: str | None):
        cmd = ["claude", "-p", "--model", model, "--system-prompt", system, "--tools", "",
               "--strict-mcp-config", "--safe-mode", "--disable-slash-commands", "--no-session-persistence",
               "--output-format", "json"]
        if effort:
            cmd += ["--effort", effort]
        last = ""
        for attempt in range(4):
            try:
                proc = subprocess.run(cmd, input=prompt, capture_output=True, text=True, timeout=self.timeout, cwd=self._cwd)
                data = json.loads(proc.stdout)
                if data.get("is_error") or "result" not in data:
                    raise LLMError(str(data.get("result") or data.get("error") or proc.stderr)[:300])
                u = data.get("usage", {})
                tin = u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0) + u.get("cache_read_input_tokens", 0)
                served = next(iter(data.get("modelUsage", {})), model)
                return data["result"], float(data.get("total_cost_usd", 0.0)), tin, u.get("output_tokens", 0), served
            except (subprocess.TimeoutExpired, json.JSONDecodeError, LLMError) as e:
                last = f"{type(e).__name__}: {str(e)[:200]}"
                if isinstance(e, LLMError) and _is_usage_limit(str(e)):
                    raise UsageLimit(str(e)[:200]) from None
                time.sleep(4 * (attempt + 1))
        raise LLMError(f"claude -p failed after 4 attempts ({last})")

    # ---- Amazon Bedrock (target runtime; untested in this proof of concept) ----
    def _bedrock_call(self, model: str, system: str, prompt: str):
        if self._bedrock is None:
            from anthropic import AnthropicBedrockMantle  # pip install "anthropic[bedrock]"
            self._bedrock = AnthropicBedrockMantle(aws_region=os.environ.get("AWS_REGION", "us-east-1"))
        resp = self._bedrock.messages.create(model=model, max_tokens=16000, system=system,
                                             messages=[{"role": "user", "content": prompt}])
        if resp.stop_reason == "refusal":
            raise LLMError("the model declined the request")
        text = "".join(b.text for b in resp.content if b.type == "text")
        return text, 0.0, resp.usage.input_tokens, resp.usage.output_tokens, model
