"""The inner loop. This is the only place a field value is ever produced.

One call per case: the sealed bundle plus the case's documents go in, a
value per field comes out. Around the model call, code runs the bundle's
own mechanisms: memory entries are loaded when their key is visible in
the documents, `pre` tools add notes before the call, and `post` tools
normalise the model's value for their field afterwards.

The extractor never sees a label, the experiment log or the knowledge base.
"""
from __future__ import annotations

import json
import re

from . import sandbox
from .audit import docs_text
from .bundle import LIMITS, Bundle
from .util import clip


def build_prompts(bundle: Bundle, docs: list[dict]) -> tuple[str, str, list[dict], str]:
    """Returns (system, user, memory entries loaded, tool notes)."""
    text = docs_text(docs)
    memory = bundle.match_memory(text)
    notes = []
    pre = {n: t["code"] for n, t in bundle.d["tools"].items() if t["kind"] == "pre"}
    if pre:
        results = sandbox.run_tools(pre, [{"tool": n, "args": [docs]} for n in pre])
        for n, r in zip(pre, results):
            if r["ok"] and str(r["value"]).strip():
                notes.append(f"- {n}: {clip(str(r['value']).strip(), 300)}")
    tool_notes = clip("\n".join(notes), LIMITS["tool_notes_chars"])
    parts = []
    if memory:
        parts.append("# Known facts for this case (from memory, matched on a name visible in the documents)")
        for m in memory:
            cond = "always use this" if m["when"] == "always" else "use this ONLY if the documents do not state it"
            note = f" ({m['note']})" if m.get("note") else ""
            parts.append(f"- {m['field']} = {m['value']}   [{m['key_field']} is \"{m['key']}\"; {cond}]{note}")
        parts.append("")
    if tool_notes:
        parts += ["# Tool notes (computed from the documents by the bundle's tools)", tool_notes, ""]
    parts.append("# Documents")
    for d in docs:
        parts += [f"=== {d['name']} ===", d["text"].rstrip(), ""]
    parts.append("Return the JSON object now.")
    return bundle.render_system(), "\n".join(parts), memory, tool_notes


def parse_reply(text: str, fields: list[str]) -> tuple[dict, bool]:
    """Pull the JSON object out of the reply. Returns (field -> raw record, parsed ok)."""
    m = re.search(r"\{.*\}", text, re.S)
    data = None
    if m:
        try:
            data = json.loads(m.group(0))
        except json.JSONDecodeError:
            data = None
    ok = isinstance(data, dict)
    raw = {}
    for f in fields:
        item = data.get(f) if ok else None
        if isinstance(item, dict):
            raw[f] = {"value": "" if item.get("value") is None else str(item.get("value")),
                      "source": str(item.get("source") or ""), "snippet": clip(str(item.get("snippet") or ""), 200),
                      "how": str(item.get("how") or "")}
        elif item is None:
            raw[f] = {"value": "", "source": "", "snippet": "", "how": "missing" if ok else "parse_error"}
        else:
            raw[f] = {"value": str(item), "source": "", "snippet": "", "how": ""}
    return raw, ok


def extract_case(llm, bundle: Bundle, case_id: str, docs: list[dict], repeat: int, role: str = "extractor",
                 model: str | None = None, problem_root: str = "") -> dict:
    system, user, memory, tool_notes = build_prompts(bundle, docs)
    sim_meta = {"case_id": case_id, "repeat": repeat, "bundle": bundle.d, "problem_root": problem_root,
                "memory": memory, "fields": bundle.fields}
    res = llm.complete(role, system, user, purpose=f"extract {case_id} r{repeat} {bundle.version}",
                       sim_meta=sim_meta, model=model)
    raw, ok = parse_reply(res.text, bundle.fields)
    values = {f: raw[f]["value"].strip() for f in bundle.fields}
    trace = {}
    post = [(n, t) for n, t in bundle.d["tools"].items() if t["kind"] == "post"]
    if post:
        codes = {n: t["code"] for n, t in post}
        for f in bundle.fields:
            for n, t in post:
                if t["field"] != f or not values[f]:
                    continue
                r = sandbox.run_tools({n: codes[n]}, [{"tool": n, "args": [values[f]]}])[0]
                step = {"tool": n, "before": values[f]}
                if r["ok"] and r["value"] is not None:
                    values[f] = str(r["value"]).strip()
                    step["after"] = values[f]
                else:
                    step["error"] = r.get("error", "returned nothing")
                trace.setdefault(f, []).append(step)
    return {"case_id": case_id, "repeat": repeat, "bundle": bundle.version, "bundle_hash": bundle.content_hash(),
            "model": res.model, "values": values, "raw": raw, "memory": [f"{m['field']}={m['value']}" for m in memory],
            "tool_notes": tool_notes, "tool_trace": trace, "parse_ok": ok, "call_id": res.call_id}
