"""What the runs of docs/prereg/F1.md show: the six fixes on fresh real runs, read from the records.

    python scripts/f1_analysis.py [--runs-dir runs] [--out docs/results/F1]

No model is called. Every number is counted from the run records and, for the scores, from the stored extractions.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from amls import verify                       # noqa: E402
from amls.context import Context              # noqa: E402
from amls.flow import OFFERS                  # noqa: E402
from amls.scoring import is_correct           # noqa: E402
from amls.util import read_jsonl              # noqa: E402

# The new run of each instance, and the stored runs of the same instance (docs/prereg/F1.md).
RUNS = {"F-invoices-medium": ["G-medium", "G2-medium", "G3-medium", "N-medium", "N2-medium"],
        "F-workorders-dev": ["T-pilot-cold"],
        "F-shipments": ["D-dyn-2"],
        "F-claims": ["C-claims"],
        "F-quotes": ["A-quotes"]}
HARM_TEST_POINTS, HARM_FIELD_POINTS = 0.03, 0.10      # stated in the plan before the runs


def truth_of(ctx) -> dict | None:
    f = Path(ctx.ds.root) / "sealed" / "truth.jsonl"
    return {r["case_id"]: {k: v["truth"] for k, v in r["cells"].items()} for r in read_jsonl(f)} if f.exists() else None


def score(ctx, version: str, ids: list[str], want, fields=None) -> float | None:
    """Share of cells a stored bundle gets right on these cases over the stored validation repeats. None if a run is missing."""
    h, mk = ctx.bundle(version).content_hash(), ctx.llm.models["extractor"]
    right = total = 0
    for r in range(ctx.cfg["repeats_val"]):
        for c in ids:
            rec = ctx.runner.cache.get((h, mk, c, r))
            if rec is None:
                return None
            for f in fields or ctx.ds.fields:
                right += is_correct(rec["values"].get(f, ""), want(c).get(f, ""))
                total += 1
    return round(right / total, 4) if total else None


def run_row(ctx, name: str) -> dict:
    ws, ds = ctx.ws, ctx.ds
    truth = truth_of(ctx)
    labels = lambda c: ds.labels(c)                                    # noqa: E731
    seals = {s["round"]: s["version"] for s in ws.read("seals")}
    champ = ctx.champion().version
    calls, exps, tests = ws.read("llm_calls"), ws.read("experiments"), ws.read("tests")
    checks = verify.run(ctx)
    val = ds.splits["val"]
    return {"run": name, "problem": ds.name, "flow": ws.config.get("flow") or "fixed order", "code": ctx.cfg.get("code_version"),
            "rounds_sealed": max(seals) if seals else 0, "shipped": champ,
            "test_labels": tests[-1]["test_raw"] if tests else None,
            "test_labels_empty_bundle": tests[-1].get("test_raw_v000") if tests else None,
            "test_truth": score(ctx, champ, ds.splits["test"], lambda c: truth[c]) if truth and tests else None,
            "val_labels_by_round": [score(ctx, seals[r], val, labels) for r in sorted(seals)],
            "val_truth_by_round": [score(ctx, seals[r], val, lambda c: truth[c]) for r in sorted(seals)] if truth else None,
            "val_by_field": {f: score(ctx, champ, val, (lambda c: truth[c]) if truth else labels, [f]) for f in ds.fields},
            "val_by_field_against": "truth" if truth else "labels",
            "proposals": len(exps), "accepted": sum(1 for e in exps if e["verdict"] == "accepted"),
            "no_edit": sum(1 for e in exps if e["verdict"] == "no_change" and not e.get("applied")),
            "no_edit_trainer_cost": round(sum(e.get("trainer_cost") or 0 for e in exps if e["verdict"] == "no_change" and not e.get("applied")), 2),
            "consultations": len(ws.read("consults")), "model_calls": len(calls),
            "cost": round(sum(c.get("cost") or 0 for c in calls), 2),
            "cost_by_role": {r: round(sum(c.get("cost") or 0 for c in calls if c["role"] == r), 2) for r in ("extractor", "trainer", "senior")},
            "checks": len(checks), "checks_passed": sum(1 for _, ok, _ in checks if ok), "checks_failed": [n for n, ok, _ in checks if not ok]}


def fix1(ctx) -> list[dict]:
    """Every measured proposal with several target fields: the threshold as recorded (noise by case) and as it would have
    been by cell. One field has one cell per case, so a field's recorded noise is its noise by cell, and the old rule added
    the fields in quadrature. Only the target rule is compared; the other rules of the gate are the same under both."""
    floor = ctx.ws.state("noise")["floor"]
    rows = []
    for e in ctx.ws.read("experiments"):
        targets = e.get("targets_tested") or e["targets"]
        res = e.get("result")
        if not res or len(targets) < 2:
            continue
        se_cell = math.sqrt(sum(res["per_field"][f]["noise"] ** 2 for f in targets))
        floor_cell = math.sqrt(sum(floor.get(f, 0) ** 2 for f in targets))
        thr_cell = round(max(ctx.cfg["min_gain"], ctx.cfg["noise_mult"] * round(max(se_cell, floor_cell), 2)), 2)
        gain = res["target_gain"]
        rows.append({"id": e["id"], "kind": e["kind"], "fields": len(targets), "repeats": res["repeats"], "gain": gain,
                     "threshold_by_case": res["threshold"], "threshold_by_cell": thr_cell, "verdict": e["verdict"],
                     "target_rule_differs": (gain >= res["threshold"]) != (gain >= thr_cell)})
    return rows


def fix2(ctx) -> list[dict]:
    """Every proposal for which two more repeats were taken. For a near loss: `first_attempt` is recorded only when the loss
    stood after the four repeats, and holds what was then measured; the repair turn follows it."""
    rows = []
    for e in ctx.ws.read("experiments"):
        if not e.get("more_repeats"):
            continue
        fa, res = e.get("first_attempt"), e.get("result") or {}
        for_a_loss = any("loss" in w for w in e["more_repeats"])
        rows.append({"id": e["id"], "kind": e["kind"], "why": e["more_repeats"], "for_a_loss": for_a_loss,
                     "loss_stood_on_four_repeats": bool(fa) if for_a_loss else None,
                     "on_four_repeats": (fa or {}).get("reasons") if for_a_loss else None,
                     "then": (e.get("repair") or {}).get("outcome"), "gain": res.get("target_gain"), "verdict": e["verdict"],
                     "reasons": e.get("reasons")})
    return rows


def tool_logs(ctx):
    for e in ctx.ws.read("experiments"):
        yield from e.get("tool_calls") or []
        yield from (e.get("repair") or {}).get("tool_calls") or []
    for m in ctx.ws.read("moves"):
        yield from m.get("tool_calls") or []


def fix3(ctx) -> dict:
    offered = set(ctx.flow["trainer"].get("offers") or [])
    calls, errors = Counter(), Counter()
    for t in tool_logs(ctx):
        calls[t["tool"]] += 1
        if t.get("error"):
            errors[t["tool"]] += 1
    return {"offered": sorted(offered), "calls": dict(calls), "errors": dict(errors),
            "calls_to_a_tool_not_on_offer": {t: n for t, n in calls.items() if t in OFFERS and t not in offered}}


def fix4(ctx, row: dict) -> dict:
    exps = ctx.ws.read("experiments")
    ended = [e for e in exps if e.get("ended_by_code")]
    settled = ctx.ws.state("settled") if (ctx.ws.root / "state" / "settled.json").exists() else {}
    by_code = {f for e in ended for f in (e["ended_by_code"].get("settled") or [])}
    return {"fix_steps": sum(1 for e in exps if e["kind"] == "fix"), "ended_by_code": [e["id"] for e in ended],
            "ended_by_code_cost": round(sum(e.get("trainer_cost") or 0 for e in ended), 2),
            "fields_closed": {f: {"by": "code" if f in by_code else "the senior", "round": v.get("round"), "open_cells": v.get("cells"),
                                  "final_val": row["val_by_field"].get(f)} for f, v in (settled or {}).items()}}


def fix5(ctx) -> dict:
    out = Counter()
    for e in ctx.ws.read("experiments"):
        for ed in (e.get("credit") or {}).get("edits") or []:
            out["edits"] += 1
            out["named"] += ed["named"]
            out["turned_right"] += ed["turned_right"]
            out["shared"] += ed["shared"]
            out["none_turned_right"] += ed["turned_right"] == 0
            if e["verdict"] == "accepted":
                out["edits_in_accepted"] += 1
                out["none_turned_right_in_accepted"] += ed["turned_right"] == 0
    return dict(out)


def fix6(ctx) -> dict:
    exps = ctx.ws.read("experiments")
    carried = {p.stem for p in (ctx.ws.root / "kb" / "items").glob("K-*.md") if "origin:" in p.read_text(encoding="utf-8").split("\n\n")[0]}
    return {"lessons_carried_in": len(carried), "steps": len(exps),
            "printed_in_a_step": sum(len(e.get("kb_listed") or []) for e in exps),
            "steps_with_a_lesson_printed": sum(1 for e in exps if e.get("kb_listed")),
            "said_to_be_used": sum(len(e.get("kb_used") or []) for e in exps),
            "opened": sum(len(e.get("kb_opened") or []) for e in exps)}


def harm(new: dict, stored: list[dict], f4: dict) -> list[str]:
    out = []
    if new["checks_failed"]:
        out.append("checks failed: " + ", ".join(new["checks_failed"]))
    tests = [s["test_labels"] for s in stored if s["test_labels"] is not None]
    if new["test_labels"] is not None and tests and new["test_labels"] < min(tests) - HARM_TEST_POINTS:
        out.append(f"locked test {new['test_labels']:.1%} is more than 3 points below the lowest stored run ({min(tests):.1%})")
    for f, v in f4["fields_closed"].items():
        if v["by"] != "code" or v["final_val"] is None:
            continue
        for s in stored:
            old = s["val_by_field"].get(f)
            if old is not None and v["final_val"] < old - HARM_FIELD_POINTS:
                out.append(f"field {f}, closed by code, ends at {v['final_val']:.1%} against {old:.1%} in {s['run']}")
    return out


def pct(x) -> str:
    return "n/a" if x is None else f"{x:.1%}"


def write_md(facts: dict, out: Path) -> None:
    L = ["# F1: the six fixes on fresh real runs", "",
         "Written by `python scripts/f1_analysis.py` from the run records. The plan, written before the runs, is "
         "[`docs/prereg/F1.md`](../../prereg/F1.md).", ""]
    if facts["not_run"]:
        L += ["Not run: " + ", ".join(f"`{n}`" for n in facts["not_run"]) + ".", ""]
    L += ["## The runs, beside the stored runs of the same instance", "",
          "| Run | Code | Flow | Rounds | Proposals | Accepted | No edit | Validation by round (labels) | Locked test (labels) | Locked test (truth) | Cost | Checks |",
          "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for name, block in facts["instances"].items():
        for r in [block["new"]] + block["stored"]:
            mark = "**" if r is block["new"] else ""
            L.append(f"| {mark}`{r['run']}`{mark} | `{r['code']}` | {r['flow']} | {r['rounds_sealed']} | {r['proposals']} | {r['accepted']} | {r['no_edit']} | "
                     + " → ".join(pct(x) for x in r["val_labels_by_round"]) + f" | {pct(r['test_labels'])} | {pct(r['test_truth'])} | "
                     f"${r['cost']:.2f} (extractor {r['cost_by_role']['extractor']:.2f}, trainer {r['cost_by_role']['trainer']:.2f}, "
                     f"senior {r['cost_by_role']['senior']:.2f}) | {r['checks_passed']} of {r['checks']} |")
    L += ["", f"Total spent on the new runs: ${facts['spent']:.2f}.", "", "## Signs of harm, as defined in the plan", ""]
    any_harm = False
    for name, block in facts["instances"].items():
        for h in block["harm"]:
            any_harm = True
            L.append(f"- `{name}`: {h}")
    if not any_harm:
        L.append("None.")
    L += ["", "## Fix 1: noise by case", "",
          "| Run | Proposal | Fields in the target | Repeats | Gain | Threshold by case (used) | Threshold by cell (old rule) | Verdict | Target rule differs |",
          "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for name, block in facts["instances"].items():
        for r in block["fix1"]:
            L.append(f"| `{name}` | {r['id']} {r['kind']} | {r['fields']} | {r['repeats']} | {r['gain']:+.1f} | {r['threshold_by_case']} | {r['threshold_by_cell']} | "
                     f"{r['verdict']} | {'yes' if r['target_rule_differs'] else 'no'} |")
    t = facts["totals"]
    L += ["", f"{t['fix1_proposals']} proposals with several target fields were measured. The target rule gave a different answer "
              f"under the two ways of counting in {t['fix1_differs']}.", "",
          "## Fix 2: a near loss is measured again", ""]
    if t["fix2_rows"]:
        L += ["| Run | Proposal | Why two more repeats were taken | What the four repeats showed | Then | Verdict | Final gain |", "| --- | --- | --- | --- | --- | --- | --- |"]
        for name, block in facts["instances"].items():
            for r in block["fix2"]:
                four = "; ".join(r["on_four_repeats"] or []) or ("the loss was gone" if r["for_a_loss"] else "see the verdict")
                L.append(f"| `{name}` | {r['id']} {r['kind']} | {'; '.join(r['why'])} | {four} | {r['then'] or 'no repair turn'} | {r['verdict']} | "
                         f"{'n/a' if r['gain'] is None else format(r['gain'], '+.1f')} |")
        L += ["", f"Two more repeats were taken {t['fix2_rows']} times, {t['fix2_for_a_loss']} of them for a loss. "
                  f"The loss stood on four repeats in {t['fix2_loss_stood']} and was gone in {t['fix2_for_a_loss'] - t['fix2_loss_stood']}."]
    else:
        L.append("Two more repeats were never taken. These runs say nothing about this fix.")
    L += ["", "## Fix 3: unused tools not offered", "", "| Run | Tools on offer beyond the standing ones | Calls, by tool | Replies or calls that could not be used | Calls to a tool not on offer |",
          "| --- | --- | --- | --- | --- |"]
    for name, block in facts["instances"].items():
        r = block["fix3"]
        show = lambda d: ", ".join(f"{k} {v}" for k, v in sorted(d.items(), key=lambda kv: -kv[1])) or "none"      # noqa: E731
        L.append(f"| `{name}` | {', '.join(r['offered']) or 'none'} | {show(r['calls'])} | {show(r['errors'])} | {show(r['calls_to_a_tool_not_on_offer'])} |")
    L += ["", "## Fix 4: a step ends after the notes", "",
          "| Run | Fix steps | Ended by code | Trainer cost of those | Proposals with no edit | Trainer cost of those | Fields closed (by, final validation score) |",
          "| --- | --- | --- | --- | --- | --- | --- |"]
    for name, block in facts["instances"].items():
        r, n = block["fix4"], block["new"]
        closed = "; ".join(f"{f} ({v['by']}, {pct(v['final_val'])})" for f, v in r["fields_closed"].items()) or "none"
        L.append(f"| `{name}` | {r['fix_steps']} | {len(r['ended_by_code'])} | ${r['ended_by_code_cost']:.2f} | {n['no_edit']} of {n['proposals']} | "
                 f"${n['no_edit_trainer_cost']:.2f} | {closed} |")
    L += ["", f"Over the new runs, {t['no_edit']} of {t['proposals']} proposals carried no edit ({pct(t['no_edit'] / t['proposals'] if t['proposals'] else None)}). "
              "In the 29 stored runs it was 61 of 193 (31.6%).", "",
          "## Fix 5: credit by edit", "", "| Run | Edits that named cells | Cells named | Turned right | Edits with none turned right | Of those, in accepted proposals |",
          "| --- | --- | --- | --- | --- | --- |"]
    for name, block in facts["instances"].items():
        r = block["fix5"]
        L.append(f"| `{name}` | {r.get('edits', 0)} | {r.get('named', 0)} | {r.get('turned_right', 0)} | {r.get('none_turned_right', 0)} | {r.get('none_turned_right_in_accepted', 0)} |")
    L += ["", "## Fix 6: lessons in full", "", "| Run | Lessons carried in | Steps | Steps with a lesson printed | Lessons printed | Said to be used | Opened |",
          "| --- | --- | --- | --- | --- | --- | --- |"]
    for name, block in facts["instances"].items():
        r = block["fix6"]
        L.append(f"| `{name}` | {r['lessons_carried_in']} | {r['steps']} | {r['steps_with_a_lesson_printed']} | {r['printed_in_a_step']} | {r['said_to_be_used']} | {r['opened']} |")
    (out / "F1.md").write_text("\n".join(L) + "\n")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--runs-dir", default=str(ROOT / "runs"))
    ap.add_argument("--out", default=str(ROOT / "docs" / "results" / "F1"))
    a = ap.parse_args()
    base = Path(a.runs_dir)
    facts = {"instances": {}, "not_run": []}
    for name, stored in RUNS.items():
        if not (base / name / "config.json").exists():
            facts["not_run"].append(name)
            continue
        ctx = Context.open(base / name)
        new = run_row(ctx, name)
        old = [run_row(Context.open(ROOT / "runs" / s), s) for s in stored]
        f4 = fix4(ctx, new)
        facts["instances"][name] = {"new": new, "stored": old, "fix1": fix1(ctx), "fix2": fix2(ctx), "fix3": fix3(ctx), "fix4": f4,
                                    "fix5": fix5(ctx), "fix6": fix6(ctx), "harm": harm(new, old, f4)}
    blocks = facts["instances"].values()
    facts["spent"] = round(sum(b["new"]["cost"] for b in blocks), 2)
    facts["totals"] = {"fix1_proposals": sum(len(b["fix1"]) for b in blocks),
                       "fix1_differs": sum(r["target_rule_differs"] for b in blocks for r in b["fix1"]),
                       "fix2_rows": sum(len(b["fix2"]) for b in blocks),
                       "fix2_for_a_loss": sum(r["for_a_loss"] for b in blocks for r in b["fix2"]),
                       "fix2_loss_stood": sum(bool(r["loss_stood_on_four_repeats"]) for b in blocks for r in b["fix2"]),
                       "proposals": sum(b["new"]["proposals"] for b in blocks), "no_edit": sum(b["new"]["no_edit"] for b in blocks),
                       "ended_by_code": sum(len(b["fix4"]["ended_by_code"]) for b in blocks)}
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "facts.json").write_text(json.dumps(facts, indent=1, sort_keys=True) + "\n")
    write_md(facts, out)
    print(f"wrote {out / 'F1.md'} and {out / 'facts.json'}")


if __name__ == "__main__":
    main()
