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
  * Under the full flow the trainer writes one note per error cell (the cause is
    the capability the cell lacks; a cell with a planted wrong label gets
    fix="none"), cites those notes in its edits, runs one small test after a
    failure, writes a lesson with each proposal, and repairs collateral damage
    half the time by moving its field to another extraction group.
  * The senior writes a templated lesson for each accepted fix.
  * Asked to review a stop, the senior asks for one more step when a field that can still be judged lacks a
    capability, and agrees otherwise. The simulated trainer itself never stops early, so a test of the review
    makes it stop.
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


def _harmed(bundle: dict, fields: list[str] | None = None) -> set[str]:
    """Fields disturbed by wording in a card. Wording only reaches fields filled in the same model call."""
    cards = [c for f, c in bundle["cards"].items() if fields is None or f in fields]
    text = "\n".join(s for card in cards for s in card.values())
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
        if meta.get("step") == "notes":
            return _notes(meta)
        if meta.get("step") == "survey":
            return "<plan>\n" + "\n".join(f"- {f}: {v['errors']} errors, hints {v['hints']}" for f, v in meta["facts"].items()
                                           if v["errors"]) + "\n</plan>"
        out = _self_help(meta) or _talk(meta) or _trial(meta)
        if out:
            return out
        rethink = ("<rethink>\nbelieved: the first idea would fix the field\nobserved: the run did not gain\n"
                   "wrong_assumption: the edit matched what the errors need\nrivals: 1) wrong rule 2) rule not followed 3) side effect\n"
                   "checked: the unmet capability of the failing cells\ndecision: add that capability and nothing else\n</rethink>\n"
                   if meta.get("rethink_required") else "")
        return rethink + _train(meta)
    if role == "senior":
        step = meta.get("step")
        if step == "opinion":
            return f"<opinion>\nThe failing cells of {', '.join(meta['targets'])} lack one capability. I would check one transcript first.\n</opinion>"
        if step == "suspects":
            truth = _truth(meta["problem_root"])
            return "<verdicts>\n" + "\n".join(
                f'<v case="{c}" field="{f}" verdict="{"label_wrong" if truth[c]["cells"][f]["planted"] == "corrupt" else "label_plausible"}">'
                f"the documents give another value</v>" for c, f in meta["cells"]) + "\n</verdicts>"
        if step == "stop_review":
            return _stop_review(meta)
        return _consult(meta) if step == "consult" else _distil(meta)
    raise ValueError(role)


def _extract(meta: dict) -> str:
    bundle, cid = meta["bundle"], meta["case_id"]
    cells = _truth(meta["problem_root"])[cid]["cells"]
    harmed = _harmed(bundle, meta["fields"])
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


def _edit_for(bundle: dict, field: str, cap: str, notes: str = "") -> str:
    if cap in MEMORY_CAPS:
        return f'<edit op="learn_mapping" key_field="{_key_field(bundle)}" field="{field}" when="{MEMORY_CAPS[cap]}"></edit>'
    old = bundle["cards"][field].get("how_to_get", "")
    cite = f' notes="{notes}"' if notes else ""
    return f'<edit op="set_card" field="{field}"{cite}><how_to_get>{old} Apply {{cap:{cap}}}.</how_to_get></edit>'


def _answer(claim: str, evidence: str, fixed: int, edits: list[str], kb_used: list[str], note: str) -> str:
    return (f"<diagnosis>{claim}</diagnosis>\n<form>\nclaim: {claim}\nevidence: {evidence}\nprediction_fixed: {fixed}\n"
            f"prediction_broken: 0\nwould_disprove: the target cells do not flip\nalternative: label noise; ruled out by counts\n"
            f"kb_used: {', '.join(kb_used) or 'none'}\n</form>\n<edits>\n" + "\n".join(edits) + f"\n</edits>\n<note>{note}</note>")


def _train(meta: dict) -> str:
    bundle = meta["bundle"]
    if meta["step"] == "repair":
        edits = []
        if meta.get("can_group") and len(meta.get("targets", [])) == 1 and random.Random(f"{meta['seed']}|group").random() < 0.5:
            return _answer("cap:repair the target is moved to its own extraction group", "the damaged cells", 0,
                           [f'<edit op="split_group" fields="{meta["targets"][0]}"/>'], [], "repair: separated the fields")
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
    cite = ",".join(x["id"] for x in meta.get("notes", []) if x["field"] == field and x["fix"] != "none") if meta.get("use_notes") else ""
    lesson = (f'\n<heuristic scope="universal"><scenario>the errors of a field need {cap}</scenario><action>add {cap} to the card and '
              f"test it alone</action><general>add the one missing capability and test it alone</general></heuristic>"
              if meta.get("heuristics") else "")
    if meta.get("journey"):
        mine = [x for x in meta.get("notes", []) if x["field"] == field and x["fix"] != "none"]
        cause = Counter(x["cause"] for x in mine).most_common(1)[0][0] if mine else f"missing {cap}"
        lesson += (f'\n<journey>\n<cause name="{cause}" error="{meta.get("top_hint") or "wrong_candidate"}">The card lacks {cap}.</cause>\n'
                   f"<approach>Read the error list, grouped the notes by cause, and checked the card for {cap}.</approach>\n"
                   f'<solution for="{cause}" kind="rule" expect="{n}">Add {cap} to the card of {field}.</solution>\n'
                   f'<rival for="{cause}" ruled_out="the counts">Label noise.</rival>\n</journey>')
    known = [i["id"] for i in meta.get("kb", []) if cap in i.get("statement", "") + i.get("general", "") and i.get("author") != "trainer"]
    rng = random.Random(f"{meta['seed']}|{field}|{cap}")
    draw = rng.random()
    other = next(f for f in bundle["fields"] if f != field)
    if not known and meta.get("attempts", 0) == 0 and draw < 0.45:
        tagn = f' notes="{cite}"' if cite else ""
        bad = f'<edit op="set_card" field="{field}"{tagn}><limits>Guess when unsure. {{harm:{other}}} {{harm:{field}}}</limits></edit>'
        return _answer(f"cap:guess a speculative rewrite for {field}", "one case", n, [bad], [], "first idea, untested") + lesson
    if cap not in MEMORY_CAPS and draw > 0.8:
        # The right fix, worded so loosely that it disturbs another field: the gate measures the damage and a repair follows.
        tagn = f' notes="{cite}"' if cite else ""
        leaky = f'<edit op="set_card" field="{field}"{tagn}><limits>Copy as printed. {{harm:{other}}}</limits></edit>'
        return _answer(f"cap:{cap} is what the errors of this field need", f"{n} training cells", n,
                       [_edit_for(bundle, field, cap, cite), leaky], known[:1], f"{cap} proposed for {field}") + lesson
    return _answer(f"cap:{cap} is what the errors of this field need", f"{n} training cells", n, [_edit_for(bundle, field, cap, cite)],
                   known[:1], f"{cap} proposed for {field}") + lesson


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
    return "<kb_ops>\n" + "\n".join(ops[:6]) + "\n</kb_ops>\n<coaching>\n- Predict the whole error class, not the cases you opened.\n</coaching>"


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


def _notes(meta: dict) -> str:
    """One note per cell: the cause is the first capability the cell lacks. A planted wrong label gets fix="none"."""
    truth, bundle, field = _truth(meta["problem_root"]), meta["bundle"], meta["field"]
    caps = _caps(bundle, field)
    mem = [m for m in bundle["memory"] if m["field"] == field]
    out = []
    for c in meta["cells"]:
        cell = truth[c]["cells"][field]
        if cell["planted"] == "corrupt":
            out.append(f'<note case="{c}" cause="the label is not what the documents say" fix="none">The documents give another value.</note>')
            continue
        lack = [n for n in cell["needs"] if n != "impossible" and not _satisfied(n, caps, mem, field)]
        cause = lack[0] if lack else "nothing in the documents leads to the label"
        out.append(f'<note case="{c}" cause="{cause}" fix="{"rule" if lack else "none"}">The cell needs {cause}.</note>')
    return "<notes>\n" + "\n".join(out) + "\n</notes>"


def _trial(meta: dict) -> str | None:
    """After a failure the simulated trainer tests its next edit on a small sample once before proposing it."""
    if meta.get("step") != "fix" or not meta.get("trials") or meta.get("attempts", 0) < 1 or '<result tool="try"' in meta.get("_prompt", ""):
        return None
    unmet = _unmet(meta, meta["field"])
    if not unmet:
        return None
    cap = unmet.most_common(1)[0][0]
    return f'<call tool="try">{_edit_for(meta["bundle"], meta["field"], cap)}</call>'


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


def _stop_review(meta: dict) -> str:
    """The simulated senior reviewing a stop: it asks for one more step when a field that can still be judged lacks a
    capability the bundle could give it, and agrees otherwise. It also tries to write an edit, which code must remove."""
    open_fields = {f: n for f, n in meta["candidates"].items() if _unmet(meta, f)}
    if not open_fields:
        return ("<review>\n<verdict>stop</verdict>\n<field></field>\n<direction></direction>\n<prediction>0</prediction>\n"
                "<reason>The errors that are left lack nothing a card, a tool or memory could give.</reason>\n</review>")
    f = max(open_fields, key=open_fields.get)
    cap = _unmet(meta, f).most_common(1)[0][0]
    return (f"<review>\n<verdict>go_on</verdict>\n<field>{f}</field>\n<direction>Several open errors of {f} share one cause that "
            f"no proposal has tested. Read one transcript of a failing cell and test the single missing capability on its own."
            f'<edits><edit op="set_card" field="{f}"><how_to_get>Apply {{cap:{cap}}}.</how_to_get></edit></edits></direction>\n'
            f"<prediction>{open_fields[f]}</prediction>\n<reason>The open errors of {f} are one pattern, and the history shows no "
            "proposal aimed at it.</reason>\n</review>")


def _consult(meta: dict) -> str:
    """The simulated senior in a consultation: one round of questions, then it closes."""
    if meta.get("opened_by") == "code" and meta["consult_round"] == 1:
        return ("<ask>\nCode brought this field to me. What did the last two proposals have in common?\n</ask>\n"
                "<direction>\nRead one transcript of a failing cell, then test the single missing capability on its own.\n</direction>\n"
                "<prediction>\nAt least 5 cells fixed, none broken.\n</prediction>")
    if meta["consult_round"] == 1 and meta["max_rounds"] > 1:
        return ("<ask>\n❓ **Q1** - **Cause**: What do the failing cells have in common?\n\n➡️ One missing capability.\n\n---\n\n"
                "❓ **Q2** - **Test**: Will the fix be tested on its own?\n\n➡️ Yes.\n"
                '<edits><edit op="set_card" field="x"><format>the senior must not write this</format></edit></edits>\n</ask>')
    direction = ("<direction>\nRead one transcript of a failing cell, then test the single missing capability on its own.\n</direction>\n"
                 "<prediction>\nAt least 5 cells fixed, none broken.\n</prediction>\n" if meta.get("direction") else "")
    return (direction + "<close>\n<settled>\n- Add the one missing capability and test it on its own.\n</settled>\n<state>\n"
            f"Topic: {meta['topic']}\nreading the gate's reasons   [████░░░░░░]  2/5\nchoosing the kind of fix     [██████░░░░]  3/5\n"
            "Misconceptions: repeated an idea that had already failed.\nCovered: why the last proposal was rejected.\n</state>\n</close>")
