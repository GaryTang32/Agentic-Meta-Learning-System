"""The inner loop. This is the only place a field value is ever produced.

One call per extraction group of the bundle's plan (by default one call
per case): the group's cards plus the case's documents go in, a value per
field comes out. Around the model call, code runs the bundle's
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
from .util import clip, norm


def tool_notes(bundle: Bundle, docs: list[dict]) -> str:
    """Run the bundle's `pre` tools on the documents. Deterministic code, so its output counts as read from the documents."""
    notes = []
    pre = {n: t["code"] for n, t in bundle.d["tools"].items() if t["kind"] == "pre"}
    if pre:
        results = sandbox.run_tools(pre, [{"tool": n, "args": [docs]} for n in pre])
        for n, r in zip(pre, results):
            if r["ok"] and str(r["value"]).strip():
                notes.append(f"- {n}: {clip(str(r['value']).strip(), 300)}")
    return clip("\n".join(notes), LIMITS["tool_notes_chars"])


def build_prompts(bundle: Bundle, docs: list[dict], fields: list[str] | None = None, notes: str | None = None) -> tuple[str, str, list[dict], str]:
    """One model call: (system, user, memory entries loaded, tool notes). `fields` is the extraction group it fills."""
    fields = list(fields) if fields is not None else list(bundle.fields)
    notes = tool_notes(bundle, docs) if notes is None else notes
    # A memory key is visible if it is printed in the documents or written out by a tool that read them.
    memory = [m for m in bundle.match_memory(docs_text(docs) + "\n" + norm(notes)) if m["field"] in fields]
    parts = []
    if memory:
        parts.append("# Known facts for this case (from memory, matched on a name visible in the documents)")
        for m in memory:
            cond = "always use this" if m["when"] == "always" else "use this ONLY if the documents do not state it"
            note = f" ({m['note']})" if m.get("note") else ""
            if m.get("rule"):      # how the field is recorded for this key, not the answer itself
                parts.append(f"- {m['field']}: {m['rule']}   [applies because {m['key_field']} is \"{m['key']}\"; "
                             f"it overrides the general rule for this field]{note}")
                continue
            parts.append(f"- {m['field']} = {m['value']}   [{m['key_field']} is \"{m['key']}\"; {cond}]{note}")
        parts.append("")
    if notes:
        parts += ["# Tool notes (computed from the documents by the bundle's tools)", notes, ""]
    parts.append("# Documents")
    for d in docs:
        parts += [f"=== {d['name']} ===", d["text"].rstrip(), ""]
    parts.append("Return the JSON object now.")
    return bundle.render_system(fields), "\n".join(parts), memory, notes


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
    """Fill every field of one case: one model call per extraction group of the bundle's plan."""
    notes = tool_notes(bundle, docs)
    raw, memory, call_ids, ok, served = {}, [], [], True, ""
    groups = bundle.groups
    for gi, fields in enumerate(groups):
        system, user, mem, _ = build_prompts(bundle, docs, fields, notes)
        sim_meta = {"case_id": case_id, "repeat": repeat, "bundle": bundle.d, "problem_root": problem_root,
                    "memory": mem, "fields": fields}
        part = f" g{gi + 1}of{len(groups)}" if len(groups) > 1 else ""
        res = llm.complete(role, system, user, purpose=f"extract {case_id} r{repeat} {bundle.version}{part}",
                           sim_meta=sim_meta, model=model)
        r, good = parse_reply(res.text, fields)
        raw.update(r)
        memory += mem
        call_ids.append(res.call_id)
        ok, served = ok and good, res.model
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
            "model": served, "values": values, "raw": raw, "memory": [f"{m['field']}~{m['rule']}" if m.get("rule") else f"{m['field']}={m['value']}" for m in memory],
            "tool_notes": notes, "tool_trace": trace, "parse_ok": ok, "call_id": call_ids[0], "call_ids": call_ids}
