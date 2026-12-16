"""The analysis of the registered test T7 (docs/prereg/T7.md): a run that stopped is made to go on.
No model is called.

It was written, and committed, before any run of the test was made. For each instance it reads the run that stopped
and the copy that was made to go on, and computes what the registration names: the validation score against the
sealed truth of the last bundle each sealed, the gain of the copy over the run it continues, and an exact sign-flip
test on the gains.

    python scripts/t7_analysis.py --rounds 10 --run 111:runs/T4-111-haiku:runs/T7-111-on --run 112:... --out docs/results/T7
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

from transfer_analysis import run_metrics, sign_flip_p      # noqa: E402
from amls.util import read_jsonl                             # noqa: E402

# The registered thresholds. They are stated in docs/prereg/T7.md and repeated here so the script applies them.
MIN_EFFECT, ALPHA = 0.01, 0.05


def verdict(gains: list[float]) -> dict:
    n, mean, p = len(gains), sum(gains) / len(gains), sign_flip_p(gains)
    if p <= ALPHA and mean >= MIN_EFFECT:
        v = "supported"
    elif mean <= 0 and sum(g <= 0 for g in gains) >= n - 1 and n >= 4:
        v = "evidence against"
    else:
        v = "not shown at this sample size"
    return {"runs": n, "gains": [round(g, 4) for g in gains], "mean_gain": round(mean, 4), "positive": sum(g > 0 for g in gains),
            "p_one_sided_sign_flip": round(p, 4), "smallest_p_possible": round(1 / 2 ** n, 4), "verdict": v}


def after_the_stop(workspace: str, rounds_before: int, rounds: int) -> dict:
    """What the copy did in the rounds it added."""
    log = ROOT / workspace / "log"
    exps = [e for e in read_jsonl(log / "experiments.jsonl") if e["round"] > rounds_before]
    moves = [m for m in read_jsonl(log / "moves.jsonl") if m["round"] > rounds_before]
    events = list(read_jsonl(log / "events.jsonl"))
    consults = [c for c in read_jsonl(log / "consults.jsonl") if c["round"] > rounds_before] if (log / "consults.jsonl").exists() else []
    calls = list(read_jsonl(log / "llm_calls.jsonl"))
    made = sum(1 for e in events if e["type"] == "round_started")
    ended = "the rounds ran out" if made >= rounds else "code found nothing a proposal could be judged on"
    return {"rounds_added": made - rounds_before, "rounds_made": made, "ended": ended,
            "proposals": len(exps), "verdicts": dict(Counter(e["verdict"] for e in exps)),
            "fields_worked_on": sorted({f for e in exps for f in e.get("targets") or []}),
            "fields_of_accepted": sorted({f for e in exps if e["verdict"] == "accepted" for f in e.get("targets") or []}),
            "moves": len(moves), "moves_overruled_by_code": sum(1 for m in moves if m.get("overruled")),
            "consultations": len(consults), "opened_by_code": sum(1 for c in consults if c.get("opened_by") == "code"),
            "cost_all": round(sum(c.get("cost") or 0 for c in calls), 2)}


def pct(x: float) -> str:
    return f"{100 * x:.1f}%"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", action="append", required=True, help="data-seed:run-that-stopped:copy-made-to-go-on")
    ap.add_argument("--rounds", type=int, required=True, help="the registered number of rounds")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    rows = []
    for spec in args.run:
        seed, before_ws, after_ws = spec.split(":")
        before, after = run_metrics(before_ws, args.rounds), run_metrics(after_ws, args.rounds)
        added = after_the_stop(after_ws, before["rounds_run"], args.rounds)
        added["cost_added"] = round(added["cost_all"] - before["cost"], 2)
        rows.append({"data_seed": seed, "stopped": before, "continued": after, "after_the_stop": added,
                     "gain": round(after["val_truth_by_round"][-1] - before["val_truth_by_round"][-1], 4),
                     "gain_test": round(after["test_truth"] - before["test_truth"], 4)})
    result = verdict([r["gain"] for r in rows])
    out = ROOT / args.out
    out.mkdir(parents=True, exist_ok=True)
    (out / "analysis.json").write_text(json.dumps({"rounds": args.rounds, "runs": rows, "gain": result}, indent=1) + "\n", encoding="utf-8")

    lines = ["| Data seed | Rounds made before the stop | Rounds added | Validation against the truth: at the stop → at the end | Gain, points | "
             "How the continuation ended | Proposals added: accepted, no change, rejected | Fields of the accepted | Consultations added (opened by code) | "
             "Locked test: first use → second use | Checks | Cost added |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        b, a, x = r["stopped"], r["continued"], r["after_the_stop"]
        v = x["verdicts"]
        lines.append(f"| {r['data_seed']} | {b['rounds_run']} | {x['rounds_added']} | {pct(b['val_truth_by_round'][-1])} → {pct(a['val_truth_by_round'][-1])} | "
                     f"{100 * r['gain']:+.1f} | {x['ended']} | {v.get('accepted', 0)}, {v.get('no_change', 0)}, {v.get('rejected', 0)} | "
                     f"{', '.join(x['fields_of_accepted']) or 'none'} | {x['consultations']} ({x['opened_by_code']}) | "
                     f"{pct(b['test_truth'])} → {pct(a['test_truth'])} | {a['checks_passed']} of {a['checks']} | ${x['cost_added']:.2f} |")
    lines += ["",
              f"Gain of the continued run over the run that stopped, by instance: {result['gains']}, mean {result['mean_gain']:+.4f}, "
              f"{result['positive']} of {result['runs']} positive, one-sided p = {result['p_one_sided_sign_flip']} "
              f"(smallest possible {result['smallest_p_possible']}). Verdict by the registered rule: {result['verdict']}.",
              "",
              f"Reported, not tested: locked test, second use minus first, mean {100 * sum(r['gain_test'] for r in rows) / len(rows):+.1f} points. "
              f"Cost added by the five continuations: ${sum(r['after_the_stop']['cost_added'] for r in rows):.2f}."]
    (out / "analysis.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
