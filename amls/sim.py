"""A deterministic stand-in for the three models. For tests and offline demos only.

It lets the whole machine run in seconds with no model calls: scoring,
repeats, the noise floor, lint, the gate, sealing, label statuses, the
knowledge base, logging and resume. It says NOTHING about whether real
models learn. The simulated world is closed:

  * The extractor answers a cell correctly only if the bundle provides
    every capability that cell needs (the generator recorded the needs).
    Capabilities are tags such as {cap:format:date} in a card, or a
    matching memory entry. Otherwise it gives a naive reading. A small
    random share of cells is corrupted on each repeat, so there is noise.
  * The trainer proposes the capability the field's errors most need.
    Sometimes its first try is a harmful edit, which the gate must reject.
    Asked to repair collateral damage, it removes the wording that caused it.
    After a failed proposal it loads the critical-thinking skill and writes the
    rethink that the flow then requires.
    Asked to choose a move, it takes the open field with the most errors, and
    surveys once. When a field has failed before and the flow lets it ask the
    senior, it asks, answers the senior's questions, and then proposes.
  * In a consultation the senior asks one round of questions and then closes.
    It also tries once to write an edit, which code must remove.
  * The senior writes a templated lesson for each accepted fix.
"""
from __future__ import annotations

import json
import random
import re
from collections import Counter
from functools import lru_cache
from pathlib import Path

from .util import read_json, read_jsonl

NOISE = 0.02
MEMORY_CAPS = {"memory:code": "always", "default:terms": "if_silent", "default:currency": "if_silent"}


@lru_cache(maxsize=8)
def _truth(problem_root: str) -> dict:
    return {r["case_id"]: r for r in read_jsonl(Path(problem_root) / "sealed" / "truth.jsonl")}


@lru_cache(maxsize=8)
def _splits(problem_root: str) -> dict:
    return read_json(Path(problem_root) / "splits.json")


def _caps(bundle: dict, field: str) -> set[str]:
    text = "\n".join(bundle["cards"][field].values()) + "\n" + bundle["sop"].get("shared_rules", "")
    return set(re.findall(r"\{cap:([a-z:_]+)\}", text))


def _harmed(bundle: dict) -> set[str]:
    text = "\n".join(s for card in bundle["cards"].values() for s in card.values())
    return set(re.findall(r"\{harm:([a-z_]+)\}", text))


def _satisfied(need: str, caps: set[str], memory: list[dict], field: str) -> bool:
    if need in MEMORY_CAPS:
        return any(m["field"] == field and m["when"] == MEMORY_CAPS[need] for m in memory)
    return need in caps


def respond(role: str, purpose: str, meta: dict) -> str:
    if role == "extractor":
        return _extract(meta)
    if role == "trainer":
        if meta.get("step") == "plan":
            return _plan(meta)
        if meta.get("step") == "survey":
            return "<plan>\n" + "\n".join(f"- {f}: {v['errors']} errors, hints {v['hints']}" for f, v in meta["facts"].items()
                                           if v["errors"]) + "\n</plan>"
        out = _self_help(meta) or _talk(meta)
        if out:
            return out
        rethink = ("<rethink>\nbelieved: the first idea would fix the field\nobserved: the run did not gain\n"
                   "wrong_assumption: the edit matched what the errors need\nrivals: 1) wrong rule 2) rule not followed 3) side effect\n"
                   "checked: the unmet capability of the failing cells\ndecision: add that capability and nothing else\n</rethink>\n"
                   if meta.get("rethink_required") else "")
        return rethink + _train(meta)
    if role == "senior":
        return _consult(meta) if meta.get("step") == "consult" else _distil(meta)
    raise ValueError(role)


def _extract(meta: dict) -> str:
    bundle, cid = meta["bundle"], meta["case_id"]
    cells = _truth(meta["problem_root"])[cid]["cells"]
    harmed = _harmed(bundle)
    out = {}
    for f in meta["fields"]:
        cell = cells[f]
        caps = _caps(bundle, f)
        ok = all(_satisfied(n, caps, meta["memory"], f) for n in cell["needs"])
        value = cell["truth"] if ok else cell["naive"]
        rng = random.Random(f"{cid}|{f}|{meta['repeat']}|{len(json.dumps(bundle['cards'][f]))}")
        if f in harmed and random.Random(f"{cid}|{f}|harm").random() < 0.5:
            value = "harmed"
        elif rng.random() < NOISE:
            value = "" if value else "noise"
        out[f] = {"value": value, "source": "doc1.txt", "snippet": value[:40], "how": "found" if value else "not_found"}
    return json.dumps(out)


def _unmet(meta: dict, field: str) -> Counter:
    """Which capabilities the training cells of a field still lack."""
    truth, bundle = _truth(meta["problem_root"]), meta["bundle"]
    caps = _caps(bundle, field)
    mem = [m for m in bundle["memory"] if m["field"] == field]
    need = Counter()
    for cid in _splits(meta["problem_root"])["train"]:
        for n in truth[cid]["cells"][field]["needs"]:
            if n != "impossible" and not _satisfied(n, caps, mem, field):
                need[n] += 1
    return need


def _key_field(bundle: dict) -> str:
    return next(f for f in bundle["fields"] if f.endswith("_name"))


def _edit_for(bundle: dict, field: str, cap: str) -> str:
    if cap in MEMORY_CAPS:
        return f'<edit op="learn_mapping" key_field="{_key_field(bundle)}" field="{field}" when="{MEMORY_CAPS[cap]}"></edit>'
    old = bundle["cards"][field].get("how_to_get", "")
    return f'<edit op="set_card" field="{field}"><how_to_get>{old} Apply {{cap:{cap}}}.</how_to_get></edit>'


def _answer(claim: str, evidence: str, fixed: int, edits: list[str], kb_used: list[str], note: str) -> str:
    return (f"<diagnosis>{claim}</diagnosis>\n<form>\nclaim: {claim}\nevidence: {evidence}\nprediction_fixed: {fixed}\n"
            f"prediction_broken: 0\nwould_disprove: the target cells do not flip\nalternative: label noise; ruled out by counts\n"
            f"kb_used: {', '.join(kb_used) or 'none'}\n</form>\n<edits>\n" + "\n".join(edits) + f"\n</edits>\n<note>{note}</note>")


def _train(meta: dict) -> str:
    bundle = meta["bundle"]
    if meta["step"] == "repair":
        edits = []
        for f, card in bundle["cards"].items():
            for sec, text in card.items():
                if any(f"{{harm:{x}}}" in text for x in meta["lost"]):
                    kept = re.sub(r"\{harm:[a-z_]+\}", "", text).strip() or "Leave other fields alone."
                    edits.append(f'<edit op="set_card" field="{f}"><{sec}>{kept}</{sec}></edit>')
        return _answer("cap:repair the wording that disturbed another field is removed", "the damaged cells", 0, edits, [],
                       "repair: one card's wording changed another field")
    if meta["step"] == "bootstrap":
        edits, total = [], 0
        for f in bundle["fields"]:
            for cap, n in _unmet(meta, f).items():
                if cap.split(":")[0] in ("format", "norm", "map") or cap == "memory:code":
                    edits.append(_edit_for(bundle, f, cap))
                    total += n
                    bundle["cards"][f]["how_to_get"] = bundle["cards"][f].get("how_to_get", "") + f" Apply {{cap:{cap}}}."
        return _answer("cap:bootstrap first cards with formats and mapped codes", "all training cells", total, edits, [], "bootstrap done")
    field = meta["field"]
    unmet = _unmet(meta, field)
    if not unmet:
        return _answer("nothing in the bundle can fix the remaining errors", "no unmet capability", 0, [], [], "stop")
    cap, n = unmet.most_common(1)[0]
    known = [i["id"] for i in meta.get("kb", []) if cap in i.get("statement", "") + i.get("general", "")]
    rng = random.Random(f"{meta['seed']}|{field}|{cap}")
    draw = rng.random()
    other = next(f for f in bundle["fields"] if f != field)
    if not known and meta.get("attempts", 0) == 0 and draw < 0.45:
        bad = f'<edit op="set_card" field="{field}"><limits>Guess when unsure. {{harm:{other}}} {{harm:{field}}}</limits></edit>'
        return _answer(f"cap:guess a speculative rewrite for {field}", "one case", n, [bad], [], "first idea, untested")
    if cap not in MEMORY_CAPS and draw > 0.8:
        # The right fix, worded so loosely that it disturbs another field: the gate measures the damage and a repair follows.
        leaky = f'<edit op="set_card" field="{field}"><limits>Copy as printed. {{harm:{other}}}</limits></edit>'
        return _answer(f"cap:{cap} is what the errors of this field need", f"{n} training cells", n,
                       [_edit_for(bundle, field, cap), leaky], known[:1], f"{cap} proposed for {field}")
    return _answer(f"cap:{cap} is what the errors of this field need", f"{n} training cells", n, [_edit_for(bundle, field, cap)],
                   known[:1], f"{cap} proposed for {field}")


def _distil(meta: dict) -> str:
    ops = []
    have = " ".join(i.get("statement", "") for i in meta.get("kb", []))
    for e in meta.get("experiments", []):
        m = re.search(r"cap:([a-z:_]+)", e.get("claim", ""))
        if not m or m.group(1) in ("bootstrap", "repair") or m.group(1) in have:
            continue
        cap = m.group(1)
        good = e["verdict"] == "accepted"
        kind = "fixing"
        stmt = (f"A fix that adds {cap} passed the gate." if good else f"A speculative rewrite ({cap}) was rejected by the gate.")
        ops.append(f'<op type="add" kind="{kind}" scope="universal"><applies_when>errors that need {cap}</applies_when>'
                   f"<statement>{stmt}</statement><general>{stmt}</general><evidence>{e['id']}</evidence>"
                   f'<check type="experiments" min_n="1" min_accept_rate="0.0"/></op>')
        have += " " + cap
    return "<kb_ops>\n" + "\n".join(ops[:6]) + "\n</kb_ops>"


def _plan(meta: dict) -> str:
    """The simulated trainer's choice of move."""
    facts, open_moves = meta["facts"], meta["open_moves"]
    if "bootstrap" in open_moves and all(v["card"] == "empty" for v in facts.values()):
        return '<move name="bootstrap">the bundle is empty</move>'
    rng = random.Random(f"{meta['seed']}|plan")
    if "survey" in open_moves and rng.random() < 0.3:
        return '<move name="survey">look across the fields before choosing</move>'
    cand = {f: v["errors"] for f, v in facts.items() if v["errors"] >= 2 and not v["closed"]}
    if "fix" in open_moves and cand:
        f = max(cand, key=cand.get)
        return f'<move name="fix" fields="{f}">it has the most stable errors ({cand[f]})</move>'
    return '<move name="stop">no open field has errors a proposal could be judged on</move>'


def _self_help(meta: dict) -> str | None:
    """After a failure the simulated trainer loads the critical-thinking skill once before anything else."""
    if meta.get("step") != "fix" or meta.get("attempts", 0) < 1 or "critical_thinking" not in meta.get("skills", []):
        return None
    if '<result tool="use_skill"' in meta.get("_prompt", ""):
        return None
    return '<call tool="use_skill" name="critical_thinking"/>'


def _talk(meta: dict) -> str | None:
    """The simulated trainer's side of a consultation: it asks when a field has failed before."""
    if meta.get("step") != "fix" or not meta.get("can_consult") or meta.get("attempts", 0) < 1:
        return None
    prompt = meta.get("_prompt", "")
    if "The senior closed consultation" in prompt or "is closed: the rounds are used up" in prompt:
        return None                      # the conversation is over: propose
    if "The senior · consultation" in prompt:
        return ('<call tool="ask_senior">Q1: The failing cells share one missing capability. '
                "Q2: I don't know yet; I will test the fix on its own.</call>")
    return (f'<call tool="ask_senior" topic="why {meta["field"]} keeps failing">My last proposal for {meta["field"]} was rejected. '
            "I think the errors need one capability the card does not have. My plan is to add it and nothing else.</call>")


def _consult(meta: dict) -> str:
    """The simulated senior in a consultation: one round of questions, then it closes."""
    if meta["consult_round"] == 1 and meta["max_rounds"] > 1:
        return ("<ask>\n❓ **Q1** - **Cause**: What do the failing cells have in common?\n\n➡️ One missing capability.\n\n---\n\n"
                "❓ **Q2** - **Test**: Will the fix be tested on its own?\n\n➡️ Yes.\n"
                '<edits><edit op="set_card" field="x"><format>the senior must not write this</format></edit></edits>\n</ask>')
    return ("<close>\n<settled>\n- Add the one missing capability and test it on its own.\n</settled>\n<state>\n"
            f"Topic: {meta['topic']}\nreading the gate's reasons   [████░░░░░░]  2/5\nchoosing the kind of fix     [██████░░░░]  3/5\n"
            "Misconceptions: repeated an idea that had already failed.\nCovered: why the last proposal was rejected.\n</state>\n</close>")
