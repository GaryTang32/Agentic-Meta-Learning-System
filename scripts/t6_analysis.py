"""The analysis of the registered test T6 (docs/prereg/T6.md): a weaker trainer with and without the senior.
No model is called.

It was written, and committed, before any run of the test was made. It reads finished runs and computes what the
registration names: for each pair of runs on one instance, the validation score against the sealed truth of the last
bundle each run sealed, the difference between the run with the senior and the run without, and an exact sign-flip
test on the differences.

    python scripts/t6_analysis.py --rounds 10 --pair 111:runs/T4-111-haiku:runs/T6-111-nosenior --pair 112:... --out docs/results/T6

The curve of one run comes from scripts/transfer_analysis.py, the script of T1 to T3, unchanged: a round the run did
not make counts with the last bundle it sealed.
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

# The registered thresholds. They are stated in docs/prereg/T6.md and repeated here so the script applies them.
MIN_EFFECT, ALPHA = 0.01, 0.05
EARLY_ROUNDS = 5


def verdict(diffs: list[float]) -> dict:
    """`diffs` are with the senior minus without, one per instance."""
    n, mean, p = len(diffs), sum(diffs) / len(diffs), sign_flip_p(diffs)
    if p <= ALPHA and mean >= MIN_EFFECT:
        v = "supported"
    elif mean <= 0 and sum(d <= 0 for d in diffs) >= n - 1 and n >= 4:
        v = "evidence against"
    else:
        v = "not shown at this sample size"
    return {"pairs": n, "differences": [round(d, 4) for d in diffs], "mean_difference": round(mean, 4),
            "positive": sum(d > 0 for d in diffs), "p_one_sided_sign_flip": round(p, 4),
            "smallest_p_possible": round(1 / 2 ** n, 4), "verdict": v}


def cost_by_agent(workspace: str) -> dict:
    cost = Counter()
    for c in read_jsonl(ROOT / workspace / "log" / "llm_calls.jsonl"):
        cost[c["role"]] += c.get("cost") or 0.0
    return {k: round(v, 2) for k, v in cost.items()}


def how_it_ended(workspace: str, rounds: int) -> str:
    log = ROOT / workspace / "log"
    made = sum(1 for e in read_jsonl(log / "events.jsonl") if e["type"] == "round_started")
    if made >= rounds:
        return "the rounds ran out"
    last = [m for m in read_jsonl(log / "moves.jsonl") if m["round"] == made]
    if last and last[-1]["move"] == "stop" and last[-1]["chosen_by"] == "trainer":
        return "the trainer chose to stop"
    return "code stopped it"


def pct(x: float) -> str:
    return f"{100 * x:.1f}%"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pair", action="append", required=True, help="data-seed:run-with-the-senior:run-without")
    ap.add_argument("--rounds", type=int, required=True, help="the registered number of rounds")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    pairs = []
    for spec in args.pair:
        seed, on, off = spec.split(":")
        row = {"data_seed": seed}
        for key, ws in (("with", on), ("without", off)):
            m = run_metrics(ws, args.rounds)
            m["final_val_truth"] = m["val_truth_by_round"][-1]
            m["mean_val_truth_early"] = round(sum(m["val_truth_by_round"][:EARLY_ROUNDS]) / EARLY_ROUNDS, 4)
            m["cost_by_agent"] = cost_by_agent(ws)
            m["ended"] = how_it_ended(ws, args.rounds)
            row[key] = m
        row["difference_final"] = round(row["with"]["final_val_truth"] - row["without"]["final_val_truth"], 4)
        row["difference_early_mean"] = round(row["with"]["mean_val_truth_early"] - row["without"]["mean_val_truth_early"], 4)
        row["difference_test"] = round(row["with"]["test_truth"] - row["without"]["test_truth"], 4)
        pairs.append(row)

    result = verdict([p["difference_final"] for p in pairs])
    n = len(pairs)
    mean = lambda key: round(sum(p[key] for p in pairs) / n, 4)
    reported = {"mean_difference_early_rounds": mean("difference_early_mean"), "mean_difference_test": mean("difference_test"),
                "cost_with": round(sum(p["with"]["cost"] for p in pairs), 2),
                "cost_without": round(sum(p["without"]["cost"] for p in pairs), 2)}
    out = ROOT / args.out
    out.mkdir(parents=True, exist_ok=True)
    (out / "analysis.json").write_text(json.dumps({"rounds": args.rounds, "pairs": pairs, "senior": result, "reported": reported},
                                                  indent=1) + "\n", encoding="utf-8")

    lines = ["| Data seed | Senior | Rounds made | Validation against the truth, by round | Final (the measure) | How it ended | Test, all cells | "
             "Checks | Proposals (accepted) | Consultations | Wrong labels reproduced | Cost |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for p in pairs:
        for key, name in (("with", "on"), ("without", "off")):
            m = p[key]
            lines.append(f"| {p['data_seed']} | {name} | {m['rounds_run']} | {' → '.join(pct(x) for x in m['val_truth_by_round'])} | "
                         f"{pct(m['final_val_truth'])} | {m['ended']} | {pct(m['test_truth'])} | {m['checks_passed']} of {m['checks']} | "
                         f"{m['proposals']} ({m['accepted']}) | {m['consultations']} | "
                         f"{m['test_wrong_labels_reproduced']} of {m['test_wrong_labels']} | ${m['cost']:.2f} |")
    lines += ["",
              f"Final validation score, with the senior minus without, by instance: {result['differences']}, mean {result['mean_difference']:+.4f}, "
              f"{result['positive']} of {n} positive, one-sided p = {result['p_one_sided_sign_flip']} "
              f"(smallest possible {result['smallest_p_possible']}). Verdict by the registered rule: {result['verdict']}.",
              "",
              f"Reported, not tested, with the senior minus without, in points: mean of rounds 1 to {EARLY_ROUNDS} "
              f"{100 * reported['mean_difference_early_rounds']:+.1f}, locked test {100 * reported['mean_difference_test']:+.1f}. "
              f"Cost of the five runs: ${reported['cost_with']:.2f} with the senior, ${reported['cost_without']:.2f} without."]
    (out / "analysis.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
