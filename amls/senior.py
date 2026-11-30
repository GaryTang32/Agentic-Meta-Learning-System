"""The senior: master of the knowledge base.

After each round it reads the record of what was tried and what the runs
measured, and writes lessons. It never touches the bundle and never
helps the trainer solve a case. Its only way to change anything is a
knowledge-base operation, and code validates each one:

  * the evidence it cites must exist in the experiment log,
  * its check is run immediately and must pass,
  * a general form must not contain this problem's own words.
"""
from __future__ import annotations

import json
from collections import Counter

from . import audit, brief, kb as kbmod
from .protocol import parse_ops, run_agent
from . import flow as flowmod
from .consult import experiment_tool
from .trainer import TrainerTools, error_rows
from .util import clip

MAX_OPS = 6


def system_prompt(ctx) -> str:
    """The skills the flow lists for distilling, with the list of checks code can run placed after the first."""
    names = ctx.flow["prompts"]["senior_distil"]
    texts = [flowmod.skill_text(n, ctx.ws.root) for n in names]
    return texts[0] + "\n" + kbmod.CHECK_HELP + "\n\n" + "\n\n".join(texts[1:])


def _exp_line(e: dict) -> str:
    head = f"{e['id']} [{e['verdict']}] {e['kind']} {','.join(e['targets']) if e['kind'] == 'fix' else 'all fields'}"
    bits = [f"hints {e.get('hints') or '-'}", f"fix types {e.get('fix_types') or '-'}", f"KB used {e.get('kb_used') or '-'}"]
    if e.get("kb_contradicted"):
        bits.append(f"KB items the trainer found FALSE here {e['kb_contradicted']}")
    if e.get("result"):
        r = e["result"]
        bits.append(f"predicted {e['prediction'].get('fixed', '?')} fixed/{e['prediction'].get('broken', '?')} broken → measured "
                    f"{r['fixed']} fixed/{r['broken']} broken, target gain {r['target_gain']:+.1f}, on unseen cases {r['unseen_gain']:+.1f}")
    out = head + " · " + " · ".join(bits) + f"\n   claim: {clip(e.get('claim', ''), 200)}\n   edits: {clip('; '.join(e.get('applied', [])), 240) or '-'}"
    if e.get("rethink"):
        out += f"\n   rethink written before this proposal: {clip(e['rethink'], 420)}"
    if e.get("skills_used") or e.get("consults"):
        out += f"\n   skills the trainer loaded: {e.get('skills_used') or '-'} · consultations: {e.get('consults') or '-'}"
    if e.get("repair"):
        fa, rp = e["first_attempt"], e["repair"]
        out += (f"\n   first try: target gain {fa['target_gain']:+.1f}, but {clip('; '.join(fa['reasons']), 220)}"
                f"\n   repair turn ({rp['outcome']}): {clip('; '.join(rp['applied']), 200) or 'no edits'} · the trainer's note: {clip(rp['note'], 220)}")
    if e.get("reasons"):
        out += f"\n   gate: {clip('; '.join(e['reasons']), 260)}"
    return out


def digest(ctx, round_no: int) -> str:
    ws = ctx.ws
    exps = ws.read("experiments")
    this = [e for e in exps if e["round"] == round_no]
    seals = ws.read("seals")
    out = [brief.build(ctx), "", f"# Record of round {round_no}", "", "## Experiments this round"]
    out += [_exp_line(e) for e in this] or ["(none)"]
    earlier = [e for e in exps if e["round"] < round_no]
    if earlier:
        out += ["", "## Earlier experiments (one line each; open any with the experiment tool)"]
        out += [f"{e['id']} r{e['round']} [{e['verdict']}] {','.join(e['targets'])[:50]} · {e.get('fix_types') or '-'} · "
                f"gain {e['result']['target_gain']:+.1f}" if e.get("result") else f"{e['id']} r{e['round']} [{e['verdict']}] {','.join(e['targets'])[:50]}"
                for e in earlier[-14:]]
    out += ["", "## Accuracy by sealed bundle"]
    out += [f"{s['version']} (round {s['round']}): training raw {s['train_raw']:.1%}, training clean {s['train_clean']:.1%}, "
            f"validation raw {s['val_raw']:.1%}, coverage {s['coverage']:.1%}, noise {s['train_flips']} cells" for s in seals]
    if seals:
        out += ["", "## Each field now (stable errors / clean cells · error-hint mix · label support)"]
        for f, v in seals[-1]["fields"].items():
            out.append(f"- {f}: {v['stable_errors']}/{v['clean_cells']} · hints {v.get('hints', {})} · support {v.get('support', {})}")
    moved = []
    for e in this:
        for f, p in (e.get("result") or {}).get("per_field", {}).items():
            if f not in e["targets"] and abs(p["gain"]) >= 1.5:
                moved.append(f"{e['id']} aimed at {','.join(e['targets'])[:30]} moved {f} by {p['gain']:+.1f} cells")
    out += ["", "## Interference (a change aimed at one field that moved another)"] + (moved or ["none above 1.5 cells"])
    changes = [c for c in ws.read("ledger_changes") if c.get("round") == round_no]
    if changes:
        cnt = Counter((c["to"], c["cell"].split("|")[1]) for c in changes)
        out += ["", "## Label status changes made by code this round"] + [f"- {n} cells of {f} → {to}" for (to, f), n in cnt.most_common()]
    moves = [m for m in ws.read("moves") if m["round"] == round_no and (m["chosen_by"] == "trainer" or m.get("overruled"))]
    if moves:
        out += ["", "## Moves the trainer chose this round"] + [
            f"- step {m['step']}: {m['move']} {','.join(m['fields'])} · {clip(m['reason'], 160)}"
            + (f" · OVERRULED by code: {m['overruled']}" if m.get("overruled") else "") for m in moves]
    consults = [c for c in ws.read("consults") if c["round"] == round_no]
    if consults:
        out += ["", "## Consultations this round (the trainer asked you; you answered with questions)"] + [
            f"- {c['id']} during {c['step']} · topic: {c['topic']} · {c['rounds']} round(s) · settled: {clip(c['settled'], 240) or '-'}"
            for c in consults]
    notes = [e for e in this if e.get("note")]
    if notes:
        out += ["", "## The trainer's notes this round"] + [f"- ({e['id']}) {clip(e['note'], 300)}" for e in notes]
    items = ctx.kb.items()
    out += ["", f"## Knowledge base now ({len(items)} items)"] + ([ctx.kb.index_line(i) for i in items] or ["(empty)"])
    used = Counter(i for e in exps for i in e.get("kb_used", []))
    opened = Counter(i for a in ws.read("kb_access") if a["action"] == "open" for i in a["ids"])
    disputed = [i for i in items if i.get("contradicted")]
    if disputed:
        out += ["", "Items the trainer found false on this problem (read the experiments named, then revise the item's "
                    "'applies when' so that it no longer claims the case, or retire it):"]
        out += [f"- {i['id']} [{i['status']}]: contradicted in {', '.join(i.get('contradicted_in', []))}" for i in disputed]
    never = [i["id"] for i in items if not opened[i["id"]] and not used[i["id"]] and i.get("created_round", 0) < round_no]
    if never:
        out += ["", "Items the trainer has never opened or used: " + ", ".join(never)]
    out += ["", f"# Your task\nDistil round {round_no} into knowledge base operations. Use the tools to look at anything you need first."]
    return "\n".join(out)


def _validate(ctx, op: dict, experiments: list[dict], existing: dict | None) -> tuple[dict | None, str]:
    """Returns (item fields to write, '') or (None, reason for rejection)."""
    it = dict(existing or {})
    for k in ("applies_when", "statement", "general"):
        if k in op:
            it[k] = op[k].strip()
    if "kind" in op:
        it["kind"] = op["kind"]
    if "scope" in op:
        it["scope"] = op["scope"]
    if it.get("kind") not in kbmod.KINDS:
        return None, f"unknown kind {it.get('kind')!r}"
    if it.get("scope") not in kbmod.SCOPES:
        return None, f"unknown scope {it.get('scope')!r}"
    if not it.get("statement") or not it.get("applies_when"):
        return None, "an item needs a statement and an applies_when line"
    if len(it["statement"]) > 900:
        return None, "the statement is over 900 characters; an item is two to four sentences"
    exp_ids = {e["id"] for e in experiments}
    if "evidence" in op:
        cited = [x.strip() for x in op["evidence"].replace(";", ",").split(",") if x.strip()]
        bad = [x for x in cited if x.startswith("E-") and x not in exp_ids]
        if bad:
            return None, f"evidence cites experiments that do not exist: {', '.join(bad)}"
        it["evidence"] = [x for x in cited if x in exp_ids]
    if not it.get("evidence"):
        return None, "no valid evidence: cite at least one experiment identifier from the log"
    if it["scope"] != "problem":
        if not it.get("general"):
            return None, "a domain or universal item needs a general form"
        bad = kbmod.general_form_problems(it["general"], ctx.train, ctx.approved_keys)
        if bad:
            return None, "the general form still contains this problem's own words: " + ", ".join(bad)
    if "check" in op:
        it["check"] = op["check"]
    if it.get("check"):
        res = kbmod.run_check(it["check"], ctx.train, ctx.ledger, experiments)
        if not res["passed"]:
            return None, f"its check failed: {res['detail']}"
        it["check_result"] = res
        if it.get("status") in (None, "note"):
            it["status"] = "candidate"
    else:
        it["status"] = it.get("status") or "note"
    return it, ""


def apply_ops(ctx, ops: list[dict], round_no: int) -> list[dict]:
    experiments = ctx.ws.read("experiments")
    results = []
    for op in ops[:MAX_OPS]:
        t = op.get("type", "")
        res = {"round": round_no, "type": t, "ok": False, "reason": "", "id": op.get("id", "")}
        if t == "add":
            it, why = _validate(ctx, op, experiments, None)
            if it:
                it.update(id=ctx.ws.next_id("K"), tried=0, worked=0, worked_fields=[], created_round=round_no,
                          supersedes=[], verified_on=f"{ctx.ds.name} / {ctx.llm.models['extractor']}")
                ctx.kb.save(it)
                res.update(ok=True, id=it["id"], kind=it["kind"], status=it["status"])
            else:
                res["reason"] = why
        elif t == "revise":
            old = ctx.kb.get(op.get("id", ""))
            if not old:
                res["reason"] = "no such item"
            else:
                it, why = _validate(ctx, op, experiments, old)
                if it:
                    ctx.kb.save(it)
                    res.update(ok=True, kind=it["kind"], status=it["status"])
                else:
                    res["reason"] = why
        elif t == "retire":
            old = ctx.kb.get(op.get("id", ""))
            if not old:
                res["reason"] = "no such item"
            else:
                old["status"], old["retired_reason"] = "retired", clip(op.get("reason", "no reason given"), 300)
                ctx.kb.save(old)
                res.update(ok=True, kind=old["kind"], status="retired")
        else:
            res["reason"] = f"unknown operation type {t!r}"
        results.append(ctx.ws.append("kb_ops", {**res, "statement": clip(op.get("statement", ""), 240)}))
    for op in ops[MAX_OPS:]:
        results.append(ctx.ws.append("kb_ops", {"round": round_no, "type": op.get("type", ""), "ok": False,
                                                "reason": f"over the limit of {MAX_OPS} operations per round", "id": ""}))
    ctx.kb.refresh_counts()
    return results


def distil(ctx, round_no: int, runs: list[dict]) -> dict:
    """One senior step: read the round, write knowledge."""
    base = TrainerTools(ctx, runs, set(), f"senior-r{round_no}")
    experiments = ctx.ws.read("experiments")

    experiment = experiment_tool(ctx)

    def errors(a, body):
        f = base._field(a)
        rows, hints = error_rows(ctx, f, base.values, ctx.train.case_ids)
        return f"{len(rows)} stable errors for {f} (hints {dict(hints)}):\n" + "\n".join(rows)

    def check(a, body):
        return json.dumps(kbmod.run_check(a, ctx.train, ctx.ledger, experiments))

    def kb_open(a, body):
        it = ctx.kb.get(a.get("id", "").strip())
        if not it:
            raise KeyError(f"no item {a.get('id')!r}")
        return kbmod.item_to_md(it)

    tools = {"experiment": experiment, "errors": errors, "card": base.card, "transcript": base.transcript,
             "label_profile": base.label_profile, "crosstab": base.crosstab, "check": check, "kb_open": kb_open}
    agent = run_agent(ctx.llm, "senior", system_prompt(ctx), digest(ctx, round_no), tools, "kb_ops",
                      purpose=f"senior distil r{round_no}", max_turns=ctx.cfg["senior_turns"],
                      sim_meta={"step": "distil", "round": round_no, "experiments": [e for e in experiments if e["round"] == round_no],
                                "kb": ctx.kb.items()})
    ops = parse_ops(agent["text"])
    results = apply_ops(ctx, ops, round_no)
    ok = [r for r in results if r["ok"]]
    ctx.ws.event("senior_distilled", round=round_no, proposed=len(ops), applied=len(ok),
                 rejected=[{"type": r["type"], "reason": r["reason"]} for r in results if not r["ok"]],
                 items=[r["id"] for r in ok], turns=agent["turns"], cost=agent["cost"], call_ids=agent["call_ids"])
    return {"ops": results, "turns": agent["turns"], "cost": agent["cost"]}
