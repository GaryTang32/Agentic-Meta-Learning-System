"""The numbers of T4 that are reported beside the verdict (docs/prereg/T4.md, section 3). No model is called.

    python scripts/t4_facts.py [--out docs/results/T4]

It reads the registered analysis (analysis.json) and the records of the five Haiku-trainer runs, and counts: how each
run ended and who ended it, the last round with an accepted proposal, what became of each proposal, the moves code
overruled, cost and calls by agent, and whether a run was resumed. It computes no verdict.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from amls.util import read_jsonl                 # noqa: E402


def pct(x: float) -> str:
    return f"{100 * x:.1f}%"


def points(x: float) -> str:
    return f"{100 * x:+.1f}"


def test_fields(workspace: str) -> dict:
    """Accuracy on the locked test against the labels, field by field, for the shipped bundle."""
    return list(read_jsonl(ROOT / workspace / "log" / "tests.jsonl"))[-1]["fields"]


def run_facts(workspace: str) -> dict:
    log = ROOT / workspace / "log"
    events = list(read_jsonl(log / "events.jsonl"))
    moves = list(read_jsonl(log / "moves.jsonl"))
    exps = list(read_jsonl(log / "experiments.jsonl"))
    calls = list(read_jsonl(log / "llm_calls.jsonl"))
    config = json.loads((ROOT / workspace / "config.json").read_text(encoding="utf-8"))

    rounds_run = sum(1 for e in events if e["type"] == "round_started")
    in_last = [m for m in moves if m["round"] == rounds_run]
    if rounds_run >= config.get("rounds_asked", 10 ** 6):
        ended = "the rounds asked for ran out"
    elif not in_last:
        ended = "code: no field had enough stable errors left"
    elif in_last[-1]["move"] == "stop" and in_last[-1]["chosen_by"] == "trainer":
        ended = "the trainer chose to stop"
    elif in_last[-1]["move"] == "stop":
        asked = (in_last[-1].get("asked_for") or {}).get("move") or "no move"
        ended = f"code: the trainer asked for {asked}, and code stopped ({in_last[-1].get('overruled')})"
    else:
        ended = "the rounds asked for ran out"

    accepted_rounds = [e["round"] for e in exps if e["verdict"] == "accepted"]
    by_role = Counter()
    calls_by_role = Counter()
    for c in calls:
        by_role[c["role"]] += c.get("cost") or 0.0
        calls_by_role[c["role"]] += 1
    seals = [e["data"] for e in events if e["type"] == "sealed"]
    return {
        "workspace": workspace,
        "code_version": config.get("code_version"),
        "trainer_model": (config.get("models") or {}).get("trainer"),
        "rounds_run": rounds_run,
        "ended": ended,
        "last_round_with_an_accepted_proposal": max(accepted_rounds) if accepted_rounds else 0,
        "proposals": len(exps),
        "verdicts": dict(Counter(e["verdict"] for e in exps)),
        "proposals_after_the_last_accepted": sum(1 for e in exps if e["round"] > (max(accepted_rounds) if accepted_rounds else 0)),
        "moves": len(moves),
        "moves_overruled_by_code": sum(1 for m in moves if m.get("overruled")),
        "stop_moves_by_the_trainer": sum(1 for m in moves if m["move"] == "stop" and m["chosen_by"] == "trainer"),
        "consultations": sum(1 for e in events if e["type"] == "consult"),
        "resumed": sum(1 for e in events if e["type"] == "run_resumed"),
        "calls": len(calls),
        "calls_by_agent": dict(calls_by_role),
        "cost": round(sum(by_role.values()), 2),
        "cost_by_agent": {k: round(v, 2) for k, v in by_role.items()},
        "last_seal": {k: seals[-1].get(k) for k in ("train_raw", "val_raw", "val_clean", "coverage")} if seals else {},
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default="docs/results/T4")
    args = ap.parse_args()
    out = ROOT / args.out
    analysis = json.loads((out / "analysis.json").read_text(encoding="utf-8"))

    runs = []
    for r in analysis["runs"]:
        f = run_facts(r["weak"]["workspace"])
        f["data_seed"] = r["data_seed"]
        f["val_truth_after_round_1"] = r["weak"]["val_truth_by_round"][0]
        f["val_truth_final"] = r["weak"]["val_truth_by_round"][-1]
        f["test_truth"] = r["weak"]["test_truth"]
        f["strong_val_truth_final"] = r["strong"]["val_truth_by_round"][-1]
        f["strong_test_truth"] = r["strong"]["test_truth"]
        f["strong_rounds_run"] = r["strong"]["rounds_run"]
        f["strong_cost"] = r["strong"]["cost"]
        f["test_wrong_labels"] = r["weak"]["test_wrong_labels"]
        f["test_wrong_labels_reproduced"] = r["weak"]["test_wrong_labels_reproduced"]
        f["suspects_marked"] = r["weak"]["suspects_marked"]
        f["suspects_truly_wrong"] = r["weak"]["suspects_truly_wrong"]
        f["test_truth_empty_bundle"] = r["weak"]["test_truth_empty_bundle"]
        weak_fields, strong_fields = test_fields(r["weak"]["workspace"]), test_fields(r["strong"]["workspace"])
        f["test_fields_10_points_apart"] = {k: [round(weak_fields[k], 3), round(strong_fields[k], 3)] for k in weak_fields
                                            if abs(weak_fields[k] - strong_fields[k]) >= 0.10}
        runs.append(f)

    n = len(runs)
    verdicts = Counter()
    for f in runs:
        verdicts.update(f["verdicts"])
    cost_by_agent = Counter()
    calls_by_agent = Counter()
    for f in runs:
        cost_by_agent.update(f["cost_by_agent"])
        calls_by_agent.update(f["calls_by_agent"])
    totals = {
        "runs": n,
        "cost": round(sum(f["cost"] for f in runs), 2),
        "strong_cost": round(sum(f["strong_cost"] for f in runs), 2),
        "calls": sum(f["calls"] for f in runs),
        "cost_by_agent": {k: round(v, 2) for k, v in cost_by_agent.items()},
        "calls_by_agent": dict(calls_by_agent),
        "proposals": sum(f["proposals"] for f in runs),
        "verdicts": dict(verdicts),
        "proposals_after_the_last_accepted": sum(f["proposals_after_the_last_accepted"] for f in runs),
        "consultations": sum(f["consultations"] for f in runs),
        "moves": sum(f["moves"] for f in runs),
        "moves_overruled_by_code": sum(f["moves_overruled_by_code"] for f in runs),
        "runs_that_ended_before_round_6": sum(1 for f in runs if f["rounds_run"] < 6),
        "runs_whose_last_accepted_proposal_was_by_round_5": sum(1 for f in runs if f["last_round_with_an_accepted_proposal"] <= 5),
        "most_rounds_run": max(f["rounds_run"] for f in runs),
        "weak_below_strong_at_the_last_round": sum(1 for f in runs if f["val_truth_final"] < f["strong_val_truth_final"]),
        "weak_below_strong_on_the_test": sum(1 for f in runs if f["test_truth"] < f["strong_test_truth"]),
        "mean_val_truth_final": round(sum(f["val_truth_final"] for f in runs) / n, 4),
        "mean_strong_val_truth_final": round(sum(f["strong_val_truth_final"] for f in runs) / n, 4),
        "mean_test_truth": round(sum(f["test_truth"] for f in runs) / n, 4),
        "mean_strong_test_truth": round(sum(f["strong_test_truth"] for f in runs) / n, 4),
        "suspects_marked": sum(f["suspects_marked"] for f in runs),
        "suspects_truly_wrong": sum(f["suspects_truly_wrong"] for f in runs),
        "test_wrong_labels_reproduced": [f["test_wrong_labels_reproduced"] for f in runs],
        "runs_resumed": sum(1 for f in runs if f["resumed"]),
    }
    (out / "facts.json").write_text(json.dumps({"runs": runs, "totals": totals}, indent=1) + "\n", encoding="utf-8")

    lines = [
        "| Data seed | Rounds run of 10 | How the run ended | Last round with an accepted proposal | Proposals: accepted, no change, rejected, other | Proposals after the last accepted one | Moves (overruled by code) | Consultations | Final validation, Haiku / Sonnet | Locked test, Haiku / Sonnet | Calls | Cost: extractor, trainer, senior | Resumed |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for f in runs:
        v = f["verdicts"]
        other = f["proposals"] - v.get("accepted", 0) - v.get("no_change", 0) - v.get("rejected", 0)
        c = f["cost_by_agent"]
        lines.append(
            f"| {f['data_seed']} | {f['rounds_run']} | {f['ended']} | {f['last_round_with_an_accepted_proposal']} | "
            f"{v.get('accepted', 0)}, {v.get('no_change', 0)}, {v.get('rejected', 0)}, {other} | "
            f"{f['proposals_after_the_last_accepted']} | {f['moves']} ({f['moves_overruled_by_code']}) | {f['consultations']} | "
            f"{pct(f['val_truth_final'])} / {pct(f['strong_val_truth_final'])} | {pct(f['test_truth'])} / {pct(f['strong_test_truth'])} | "
            f"{f['calls']:,} | ${c.get('extractor', 0):.2f}, ${c.get('trainer', 0):.2f}, ${c.get('senior', 0):.2f} | "
            f"{'yes' if f['resumed'] else 'no'} |")
    t = totals
    tv = t["verdicts"]
    lines += [
        "",
        f"Five runs: {t['calls']:,} model calls, ${t['cost']:.2f} "
        f"(extractor ${t['cost_by_agent'].get('extractor', 0):.2f}, trainer ${t['cost_by_agent'].get('trainer', 0):.2f}, "
        f"senior ${t['cost_by_agent'].get('senior', 0):.2f}). The five stored Sonnet runs cost ${t['strong_cost']:.2f}.",
        "",
        f"Proposals: {t['proposals']}, of which {tv.get('accepted', 0)} accepted, {tv.get('no_change', 0)} with no edit that changed "
        f"anything, {tv.get('rejected', 0)} rejected. {t['proposals_after_the_last_accepted']} were made after the run's last accepted one. "
        f"Consultations: {t['consultations']}. Moves: {t['moves']}, of which code overruled {t['moves_overruled_by_code']}.",
        "",
        f"Runs that ended before round 6: {t['runs_that_ended_before_round_6']} of {n}. Most rounds any run made: {t['most_rounds_run']}. "
        f"Runs whose last accepted proposal came by round 5: {t['runs_whose_last_accepted_proposal_was_by_round_5']} of {n}.",
        "",
        f"Final validation against the truth, mean: Haiku {pct(t['mean_val_truth_final'])}, Sonnet {pct(t['mean_strong_val_truth_final'])}; "
        f"Haiku lower in {t['weak_below_strong_at_the_last_round']} of {n}. Locked test, mean: Haiku {pct(t['mean_test_truth'])}, "
        f"Sonnet {pct(t['mean_strong_test_truth'])}; Haiku lower in {t['weak_below_strong_on_the_test']} of {n}.",
        "",
        f"Labels both agents marked as wrong: {t['suspects_marked']}, of which {t['suspects_truly_wrong']} are wrong in the sealed truth. "
        f"Wrong test labels reproduced by the shipped bundle, by run: {t['test_wrong_labels_reproduced']}.",
    ]
    lines += ["", "Fields on which the two shipped bundles are 10 points or more apart on the locked test, against the labels "
              "(Haiku trainer / Sonnet trainer):", ""]
    for f in runs:
        apart = ", ".join(f"`{k}` {pct(a)} / {pct(b)}" for k, (a, b) in sorted(f["test_fields_10_points_apart"].items()))
        lines.append(f"- {f['data_seed']}: {apart or 'none'}")
    lower = sum(1 for f in runs for a, b in f["test_fields_10_points_apart"].values() if a < b)
    higher = sum(1 for f in runs for a, b in f["test_fields_10_points_apart"].values() if a > b)
    totals["fields_10_points_apart"] = {"haiku_lower": lower, "haiku_higher": higher}
    lines += ["", f"In all: {lower} fields where the Haiku trainer's bundle is lower, {higher} where it is higher."]
    (out / "facts.json").write_text(json.dumps({"runs": runs, "totals": totals}, indent=1) + "\n", encoding="utf-8")
    (out / "facts.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
