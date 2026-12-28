"""The analysis of the registered test T8 (docs/prereg/T8.md): a run that stopped is continued with the stop check on.
No model is called.

It was written, and committed, before any run of the test was made. For each instance it reads the run that stopped
and the copy that was continued, and computes what the registration names: the gain of the copy over the run it
continues, the exact sign-flip test on the gains with the verdict rule of T7, and, reported beside the verdict and
not tested, what the senior did with each stop it reviewed and what the registration's four readings come to.

    python scripts/t8_analysis.py --rounds 10 --t7 docs/results/T7/analysis.json \
        --run 111:runs/T4-111-haiku:runs/T8-111-check --run 112:... --out docs/results/T8
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from transfer_analysis import run_metrics      # noqa: E402
from t7_analysis import pct, verdict           # noqa: E402  (the same thresholds and the same rule as T7)
from amls.util import read_jsonl               # noqa: E402

# Section 5 of the registration: a continued run "gained" when it ends at least this far above the run that stopped.
GAINED = 0.01


def _log(workspace: str, name: str) -> list[dict]:
    path = ROOT / workspace / "log" / f"{name}.jsonl"
    return list(read_jsonl(path)) if path.exists() else []


def after_the_stop(workspace: str, rounds_before: int, rounds: int) -> dict:
    """What the copy did in the rounds it added, and what the senior did with each stop."""
    exps = [e for e in _log(workspace, "experiments") if e["round"] > rounds_before]
    moves = [m for m in _log(workspace, "moves") if m["round"] > rounds_before]
    events = _log(workspace, "events")
    reviews = [r for r in _log(workspace, "reviews") if r["round"] > rounds_before]
    consults = [c for c in _log(workspace, "consults") if c["round"] > rounds_before]
    made = sum(1 for e in events if e["type"] == "round_started")
    last = [m for m in moves if m["round"] == made]
    if last and last[-1]["move"] == "stop" and last[-1]["chosen_by"] == "trainer":
        ended = ("the trainer stopped and the senior agreed" if last[-1].get("review_verdict") == "stop"
                 else "the trainer stopped and the senior's answer could not be acted on" if last[-1].get("review")
                 else "the trainer stopped and no review was due")
    elif made >= rounds:
        ended = "the rounds ran out"
    else:
        ended = "code found nothing a proposal could be judged on"
    by_review = {(e.get("move") or {}).get("review"): e for e in exps}
    rows = []
    for r in reviews:
        e = by_review.get(r["id"])
        later = [x for x in exps if (x["round"], (x.get("move") or {}).get("step", 0)) >= (r["round"], r["step"]) and x["verdict"] == "accepted"]
        rows.append({"id": r["id"], "round": r["round"], "verdict": r["verdict"], "field": r["field"], "set_aside": r["set_aside"],
                     "why_not": r["why_not"], "candidates": r["candidates"], "prediction": r["prediction"], "cost": r["cost"],
                     "edits_removed": r["edits_removed"],
                     "step_asked_for": ({"experiment": e["id"], "verdict": e["verdict"],
                                         "target_gain": (e.get("result") or {}).get("target_gain")} if e else None),
                     "accepted_at_or_after": len(later)})
    not_reviewed = Counter(e["data"]["why"] for e in events if e["type"] == "stop_not_reviewed" and e["data"]["round"] > rounds_before)
    return {"rounds_added": made - rounds_before, "rounds_made": made, "ended": ended,
            "proposals": len(exps), "verdicts": dict(Counter(e["verdict"] for e in exps)),
            "fields_of_accepted": sorted({f for e in exps if e["verdict"] == "accepted" for f in e.get("targets") or []}),
            # a stop the senior set aside is recorded as the fix it asked for, with `set_aside`
            "stops_chosen_by_the_trainer": sum(1 for m in moves if m.get("set_aside") or (m["move"] == "stop" and m["chosen_by"] == "trainer")),
            "reviews": rows, "stops_not_reviewed": dict(not_reviewed),
            "consultations": len(consults), "opened_by_code": sum(1 for c in consults if c.get("opened_by") == "code"),
            "cost_of_reviews": round(sum(r["cost"] for r in reviews), 2),
            "cost_all": round(sum(c.get("cost") or 0 for c in _log(workspace, "llm_calls")), 2)}


def readings(gain: float, added: dict, t7_gain: float | None) -> dict:
    """The four readings of section 5, per instance. They are counted, not tested, and none is a verdict."""
    set_aside = [r for r in added["reviews"] if r["set_aside"]]
    return {
        # the senior set a stop aside, and a proposal was accepted at that step or later
        "caught_an_early_stop": any(r["accepted_at_or_after"] > 0 for r in set_aside),
        # the senior set a stop aside, and the step it asked for was not accepted
        "false_alarms": sum(1 for r in set_aside if not (r["step_asked_for"] and r["step_asked_for"]["verdict"] == "accepted")),
        # the senior agreed with a stop
        "agreed": sum(1 for r in added["reviews"] if r["verdict"] == "stop"),
        # going on with the stop off gained here in T7, and this run did not
        "missed_what_t7_found": bool(t7_gain is not None and t7_gain >= GAINED and gain < GAINED)}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", action="append", required=True, help="data-seed:run-that-stopped:copy-continued-with-the-check")
    ap.add_argument("--rounds", type=int, required=True, help="the registered number of rounds")
    ap.add_argument("--t7", help="analysis.json of T7, shown beside each instance")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    t7 = {r["data_seed"]: r for r in json.loads((ROOT / args.t7).read_text(encoding="utf-8"))["runs"]} if args.t7 else {}
    rows = []
    for spec in args.run:
        seed, before_ws, after_ws = spec.split(":")
        before, after = run_metrics(before_ws, args.rounds), run_metrics(after_ws, args.rounds)
        added = after_the_stop(after_ws, before["rounds_run"], args.rounds)
        added["cost_added"] = round(added["cost_all"] - before["cost"], 2)
        gain = round(after["val_truth_by_round"][-1] - before["val_truth_by_round"][-1], 4)
        ref = t7.get(seed)
        rows.append({"data_seed": seed, "stopped": before, "continued": after, "after_the_stop": added, "gain": gain,
                     "gain_test": round(after["test_truth"] - before["test_truth"], 4),
                     "t7": {"gain": ref["gain"], "cost_added": ref["after_the_stop"]["cost_added"]} if ref else None,
                     "readings": readings(gain, added, ref["gain"] if ref else None)})
    result = verdict([r["gain"] for r in rows])
    out = ROOT / args.out
    out.mkdir(parents=True, exist_ok=True)
    (out / "analysis.json").write_text(json.dumps({"rounds": args.rounds, "runs": rows, "gain": result}, indent=1) + "\n", encoding="utf-8")

    lines = ["| Data seed | Rounds made before the stop | Rounds added | Validation against the truth: at the stop → at the end | Gain, points | "
             "How the continuation ended | Proposals added: accepted, no change, rejected | Fields of the accepted | "
             "Locked test: first use → second use | Checks | Cost added (of which reviews) | T7, stop off: gain, cost added |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        b, a, x = r["stopped"], r["continued"], r["after_the_stop"]
        v = x["verdicts"]
        lines.append(f"| {r['data_seed']} | {b['rounds_run']} | {x['rounds_added']} | {pct(b['val_truth_by_round'][-1])} → {pct(a['val_truth_by_round'][-1])} | "
                     f"{100 * r['gain']:+.1f} | {x['ended']} | {v.get('accepted', 0)}, {v.get('no_change', 0)}, {v.get('rejected', 0)} | "
                     f"{', '.join(x['fields_of_accepted']) or 'none'} | {pct(b['test_truth'])} → {pct(a['test_truth'])} | "
                     f"{a['checks_passed']} of {a['checks']} | ${x['cost_added']:.2f} (${x['cost_of_reviews']:.2f}) | "
                     + (f"{100 * r['t7']['gain']:+.1f}, ${r['t7']['cost_added']:.2f} |" if r["t7"] else "- |"))
    lines += ["",
              f"Gain of the continued run over the run that stopped, by instance: {result['gains']}, mean {result['mean_gain']:+.4f}, "
              f"{result['positive']} of {result['runs']} positive, one-sided p = {result['p_one_sided_sign_flip']} "
              f"(smallest possible {result['smallest_p_possible']}). Verdict by the registered rule: {result['verdict']}.",
              "", "Reported beside the verdict, not tested.", "",
              "| Data seed | Stops the trainer chose | Review | Round | The senior's verdict | Field named | The step it asked for | "
              "Accepted at that step or later | Cost of the review |", "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        x = r["after_the_stop"]
        if not x["reviews"]:
            why = "; ".join(f"{k} ({n})" for k, n in x["stops_not_reviewed"].items()) or "the trainer chose no stop"
            lines.append(f"| {r['data_seed']} | {x['stops_chosen_by_the_trainer']} | none: {why} | | | | | | |")
        for v in x["reviews"]:
            s = v["step_asked_for"]
            lines.append(f"| {r['data_seed']} | {x['stops_chosen_by_the_trainer']} | {v['id']} | {v['round']} | {v['verdict']}"
                         + (f" (the stop stands: {v['why_not']})" if v["verdict"] == "go_on" and not v["set_aside"] else "")
                         + f" | {v['field'] or '-'} | " + (f"{s['experiment']} {s['verdict']}" if s else "-")
                         + f" | {v['accepted_at_or_after'] if v['set_aside'] else '-'} | ${v['cost']:.2f} |")
    n = len(rows)
    lines += ["",
              f"The four readings of section 5, counted over the {n} instances: the check caught an early stop on "
              f"{sum(r['readings']['caught_an_early_stop'] for r in rows)}; stops set aside for a step that was not accepted: "
              f"{sum(r['readings']['false_alarms'] for r in rows)}; stops the senior agreed with: {sum(r['readings']['agreed'] for r in rows)}; "
              f"instances where going on with the stop off gained in T7 and this run did not: "
              f"{sum(r['readings']['missed_what_t7_found'] for r in rows)}.",
              "",
              f"Locked test, second use minus first, mean {100 * sum(r['gain_test'] for r in rows) / n:+.1f} points. "
              f"Cost added by the {n} continuations: ${sum(r['after_the_stop']['cost_added'] for r in rows):.2f}, of which the reviews "
              f"${sum(r['after_the_stop']['cost_of_reviews'] for r in rows):.2f}."
              + (f" T7, with the stop off: mean gain {100 * sum(r['t7']['gain'] for r in rows) / n:+.1f} points, "
                 f"cost added ${sum(r['t7']['cost_added'] for r in rows):.2f}." if all(r["t7"] for r in rows) else "")]
    (out / "analysis.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
