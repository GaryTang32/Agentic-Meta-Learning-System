"""The flow file: the trainer's loop as data.

`<workspace>/flow.toml` says which moves the trainer may make, how often,
when it may ask the senior, and which skill files make up each prompt.
A person edits it with a text editor. Code reads it again at the start
of every round, refuses a file it cannot validate, and keeps a copy of
every version that ran.

What is deliberately not in the file: the gate, the lint, the split
guard and the label audit. Those are code, so that no edit to the flow
can make a change easier to accept.
"""
from __future__ import annotations

import difflib
import re
import tomllib
from functools import lru_cache
from importlib import resources
from pathlib import Path

from .util import sha

PRESETS = ("full", "dynamic", "classic")
MOVES = ("bootstrap", "fix", "survey", "stop")
PROMPTS = ("trainer", "trainer_planner", "trainer_consult", "trainer_graph", "senior_distil", "senior_consult",
           "senior_stop_review")
# Tools the trainer is offered only when the flow names them. Everything code needs from them it does itself.
OFFERS = ("try", "use_skill", "kb_search", "patterns", "playbook", "trace", "graph")

_NAME = r"[a-z0-9_\-]+(/[a-z0-9_\-]+)?"

# key -> (type, check, what it must be)
_SCHEMA = {
    "name": (str, None, "a short name"),
    "round.planner": (str, lambda v: v in ("trainer", "code"), '"trainer" or "code"'),
    "round.max_steps": (int, lambda v: 1 <= v <= 12, "between 1 and 12"),
    "round.stall_after": (int, lambda v: 1 <= v <= 6, "between 1 and 6"),
    "round.reopen_after_consult": (bool, None, "true or false"),
    "round.holdout": (str, lambda v: v in ("fixed", "per_step"), '"fixed" or "per_step"'),
    "round.holdout_share": (float, lambda v: 0.2 <= v <= 0.5, "between 0.2 and 0.5"),
    "trainer.turns": (int, lambda v: 2 <= v <= 10, "between 2 and 10"),
    "trainer.shown_cases": (int, lambda v: 1 <= v <= 8, "between 1 and 8"),
    "trainer.offers": (list, lambda v: all(x in OFFERS for x in v), "a list with any of: " + ", ".join(OFFERS) + " (it may be empty)"),
    "moves.bootstrap.enabled": (bool, None, "true or false"),
    "moves.bootstrap.when": (str, None, "text"),
    "moves.fix.enabled": (bool, None, "true or false"),
    "moves.fix.max_fields": (int, lambda v: 1 <= v <= 5, "between 1 and 5"),
    "moves.fix.when": (str, None, "text"),
    "moves.survey.enabled": (bool, None, "true or false"),
    "moves.survey.max_per_round": (int, lambda v: 0 <= v <= 3, "between 0 and 3"),
    "moves.survey.when": (str, None, "text"),
    "moves.stop.enabled": (bool, None, "true or false"),
    "moves.stop.when": (str, None, "text"),
    "moves.stop.review": (bool, None, "true or false"),
    "moves.stop.review_max": (int, lambda v: 1 <= v <= 6, "between 1 and 6"),
    "consult.enabled": (bool, None, "true or false"),
    "consult.max_per_round": (int, lambda v: 0 <= v <= 6, "between 0 and 6"),
    "consult.max_rounds": (int, lambda v: 1 <= v <= 6, "between 1 and 6"),
    "consult.senior_turns": (int, lambda v: 1 <= v <= 6, "between 1 and 6"),
    "consult.suggest_after_rejections": (int, lambda v: 0 <= v <= 6, "between 0 and 6"),
    "consult.when": (str, None, "text"),
    "consult.ask_when_in_doubt": (bool, None, "true or false"),
    "consult.max_question_chars": (int, lambda v: v == 0 or 300 <= v <= 8000, "0 for no limit, or between 300 and 8000"),
    "consult.max_answer_chars": (int, lambda v: v == 0 or 300 <= v <= 8000, "0 for no limit, or between 300 and 8000"),
    "method.notes": (bool, None, "true or false"),
    "method.notes_batch": (int, lambda v: 2 <= v <= 12, "between 2 and 12"),
    "method.notes_max_per_field": (int, lambda v: 4 <= v <= 40, "between 4 and 40"),
    "method.evidence_min_cases": (int, lambda v: 1 <= v <= 6, "between 1 and 6"),
    "method.evidence_min_cases_after_direction": (int, lambda v: 1 <= v <= 6, "between 1 and 6"),
    "method.generalise": (bool, None, "true or false"),
    "method.heuristics": (bool, None, "true or false"),
    "trial.enabled": (bool, None, "true or false"),
    "trial.sample": (int, lambda v: 4 <= v <= 20, "between 4 and 20"),
    "trial.max_per_step": (int, lambda v: 0 <= v <= 4, "between 0 and 4"),
    "trial.preflight": (bool, None, "true or false"),
    "plan.max_groups": (int, lambda v: 1 <= v <= 5, "between 1 and 5"),
    "consult.blind_opinion": (bool, None, "true or false"),
    "consult.direction": (bool, None, "true or false"),
    "consult.escalate_after_rejections": (int, lambda v: 0 <= v <= 6, "between 0 and 6"),
    "graph.enabled": (bool, None, "true or false"),
    "graph.journey": (bool, None, "true or false"),
    "graph.tools": (bool, None, "true or false"),
    "graph.push": (bool, None, "true or false"),
    "audit.suspects": (bool, None, "true or false"),
    "audit.max_suspects_per_round": (int, lambda v: 0 <= v <= 20, "between 0 and 20"),
    "skills.trainer": (list, lambda v: all(isinstance(x, str) and re.fullmatch(_NAME, x) for x in v),
                       "a list of skill names (it may be empty)"),
    "rethink.required_after_rejections": (int, lambda v: 0 <= v <= 6, "between 0 and 6"),
    "rethink.skill": (str, lambda v: bool(re.fullmatch(_NAME, v)), "a skill name"),
    **{f"prompts.{p}": (list, lambda v: bool(v) and all(isinstance(x, str) and re.fullmatch(_NAME, x) for x in v),
                        "a list of skill names such as \"trainer_role\" or \"vendor/grilling\"") for p in PROMPTS},
}


class FlowError(ValueError):
    pass


def preset_text(name: str) -> str:
    if name not in PRESETS:
        raise FlowError(f"unknown flow preset {name!r}; choose from {', '.join(PRESETS)} or give a path to a .toml file")
    return resources.files("amls").joinpath("flows", f"{name}.toml").read_text(encoding="utf-8")


def _flat(d: dict, prefix: str = "") -> dict:
    out = {}
    for k, v in d.items():
        key = f"{prefix}{k}"
        if isinstance(v, dict):
            out.update(_flat(v, key + "."))
        else:
            out[key] = v
    return out


@lru_cache(maxsize=1)
def _classic() -> dict:
    return tomllib.loads(preset_text("classic"))


def _merge(base: dict, over: dict) -> dict:
    out = dict(base)
    for k, v in over.items():
        out[k] = _merge(base[k], v) if isinstance(v, dict) and isinstance(base.get(k), dict) else v
    return out


def parse(text: str) -> tuple[dict, list[str]]:
    """Parse and validate. Returns (flow, problems). A flow with problems must not be run.

    A setting the file does not mention takes its value from the classic preset, so a flow file written for an
    older version keeps working. A setting the file does mention must be known and in range."""
    try:
        given = tomllib.loads(text)
    except tomllib.TOMLDecodeError as e:
        return {}, [f"not valid TOML: {e}"]
    problems = []
    for key in _flat(given):
        if key not in _SCHEMA:
            near = difflib.get_close_matches(key, list(_SCHEMA), n=1)
            problems.append(f"unknown setting `{key}`" + (f" (did you mean `{near[0]}`?)" if near else ""))
    raw = _merge(_classic(), given)
    flat = _flat(raw)
    for key, (typ, check, must) in _SCHEMA.items():
        if key not in flat:
            problems.append(f"`{key}` is missing: it must be {must}")
            continue
        v = flat[key]
        if typ is float and isinstance(v, int) and not isinstance(v, bool):
            v = float(v)
        if not isinstance(v, typ) or (typ is int and isinstance(v, bool)):
            problems.append(f"`{key}` is {v!r}: it must be {must}")
        elif check and not check(v):
            problems.append(f"`{key}` is {v!r}: it must be {must}")
    if not problems:
        if raw["round"]["planner"] == "code" and raw["moves"]["fix"]["max_fields"] != 1:
            problems.append("`moves.fix.max_fields` must be 1 when `round.planner` is \"code\": the fixed order works one field at a time")
        if not raw["moves"]["fix"]["enabled"]:
            problems.append("`moves.fix.enabled` is false: without the fix move the trainer has no way to improve a field")
        if raw["consult"]["enabled"] and raw["consult"]["max_per_round"] == 0:
            problems.append("`consult.enabled` is true but `consult.max_per_round` is 0")
        if raw["consult"]["ask_when_in_doubt"] and not raw["consult"]["enabled"]:
            problems.append("`consult.ask_when_in_doubt` is set but `consult.enabled` is false: there is nobody to ask")
        if raw["consult"]["escalate_after_rejections"] and not raw["consult"]["enabled"]:
            problems.append("`consult.escalate_after_rejections` is set but `consult.enabled` is false: there is nobody to escalate to")
        if raw["moves"]["stop"]["review"] and not raw["moves"]["stop"]["enabled"]:
            problems.append("`moves.stop.review` is set but `moves.stop.enabled` is false: there is no stop to review")
        if raw["moves"]["stop"]["review"] and raw["round"]["planner"] == "code":
            problems.append("`moves.stop.review` needs `round.planner` to be \"trainer\": under the fixed order the trainer does not choose to stop")
        if raw["audit"]["suspects"] and not raw["method"]["notes"]:
            problems.append("`audit.suspects` needs `method.notes`: a suspect label is named in a note")
        g = raw["graph"]
        if not g["enabled"] and (g["journey"] or g["tools"] or g["push"]):
            problems.append("`graph.journey`, `graph.tools` and `graph.push` need `graph.enabled`")
        if g["enabled"]:
            from . import graph as graphmod
            if not graphmod.available():
                problems.append("`graph.enabled` needs the graph database package: pip install real-ladybug")
    return raw, problems


def with_overrides(text: str, max_steps: int | None = None, turns: int | None = None, shown_cases: int | None = None) -> str:
    """Set the three values `amls init` has options for, keeping the file's comments."""
    for key, val in (("max_steps", max_steps), ("turns", turns), ("shown_cases", shown_cases)):
        if val is not None:
            text, n = re.subn(rf"(?m)^{key}\s*=\s*\d+", f"{key} = {int(val)}", text, count=1)
            if not n:
                raise FlowError(f"the flow file has no `{key} = <number>` line to set")
    return text


def write_initial(root: Path, source: str, **overrides) -> str:
    """Create <workspace>/flow.toml from a preset name or a path. Returns the flow's name."""
    text = Path(source).read_text(encoding="utf-8") if source.endswith(".toml") else preset_text(source)
    text = with_overrides(text, **overrides)
    flow, problems = parse(text)
    if problems:
        raise FlowError("the flow file is not valid:\n  - " + "\n  - ".join(problems))
    (Path(root) / "flow.toml").write_text(text, encoding="utf-8")
    return flow["name"]


def from_config(cfg: dict) -> dict:
    """The flow of a workspace made before flow files existed: the fixed order, with that run's settings."""
    flow, _ = parse(with_overrides(preset_text("classic"), cfg.get("steps_per_round"), cfg.get("trainer_turns"), cfg.get("shown_cases")))
    flow["name"] = "classic (from config.json)"
    return flow


def load(ws) -> tuple[dict, str, str]:
    """Returns (flow, hash, text). Raises FlowError if the file is not valid."""
    path = Path(ws.root) / "flow.toml"
    if not path.exists():
        flow = from_config(ws.config)
        return flow, "none", ""
    text = path.read_text(encoding="utf-8")
    flow, problems = parse(text)
    if problems:
        raise FlowError(f"{path} is not valid, so nothing was run:\n  - " + "\n  - ".join(problems))
    return flow, sha(text)[:12], text


def active(ws) -> dict:
    """Load the flow for use, and record it if it is a version that has not run before."""
    flow, h, text = load(ws)
    seen = ws.state("flow", {"hash": None, "versions": []})
    if h != seen["hash"]:
        if text:
            hist = Path(ws.root) / "flow_history"
            hist.mkdir(exist_ok=True)
            (hist / f"{h}.toml").write_text(text, encoding="utf-8")
        ws.event("flow_loaded", hash=h, name=flow["name"], previous=seen["hash"], planner=flow["round"]["planner"],
                 consult=flow["consult"]["enabled"], moves=[m for m in MOVES if flow["moves"][m]["enabled"]],
                 note="first use" if seen["hash"] is None else "the flow file was edited since the last round")
        ws.save_state("flow", {"hash": h, "versions": seen["versions"] + [h]})
    flow["_hash"] = h
    return flow


def skill_path(name: str, ws_root: Path | None) -> tuple[Path | None, str]:
    """Where a skill is read from: (<workspace file> or None, "workspace" | "built-in")."""
    if ws_root is not None:
        p = Path(ws_root) / "skills" / f"{name}.md"
        if p.exists():
            return p, "workspace"
    return None, "built-in"


def skill_body(name: str, ws_root: Path | None = None) -> str:
    """A skill's text without its front matter."""
    return re.sub(r"\A---\n.*?\n---\n", "", skill_text(name, ws_root), flags=re.S).strip()


def skill_summary(name: str, ws_root: Path | None = None) -> str:
    """One line for the catalogue: the `description` of the skill's front matter, or its first sentence."""
    text = skill_text(name, ws_root)
    m = re.search(r"\A---\n(.*?)\n---\n", text, re.S)
    d = re.search(r"(?m)^description:\s*(.+)$", m.group(1)) if m else None
    if d:
        return d.group(1).strip().strip('"').strip("'")
    body = [ln.strip() for ln in skill_body(name, ws_root).splitlines() if ln.strip() and not ln.startswith("#")]
    return (body[0] if body else name)[:240]


def skill_text(name: str, ws_root: Path | None = None) -> str:
    p, _ = skill_path(name, ws_root)
    if p is not None:
        return p.read_text(encoding="utf-8")
    try:
        return resources.files("amls").joinpath("skills", *f"{name}.md".split("/")).read_text(encoding="utf-8")
    except FileNotFoundError:
        raise FlowError(f"no skill named {name!r}: not in the workspace's skills/ folder and not built in") from None


def prompt(flow: dict, which: str, ws_root: Path | None = None) -> str:
    """One system prompt: its skill files joined in the order the flow lists them."""
    return "\n\n".join(skill_text(n, ws_root).strip() for n in flow["prompts"][which])
