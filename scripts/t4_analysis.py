"""The analysis of the registered test T4 (docs/prereg/T4.md): a weaker trainer, run for more rounds. No model is called.

It was written, and committed, before any run of the test was made. It reads finished runs and computes what the
registration names: for each run the validation curve against the sealed truth over the registered rounds, the late
gain (the last round minus round 5), a sign-flip test on the late gains, and whether any run shows a late jump.
Beside that, and not tested: the same curve for the stored run of the stronger trainer on the same instance.

    python scripts/t4_analysis.py --rounds 10 --run 111:runs/T4-111-haiku:runs/T-111-cold --run 112:... --out docs/results/T4

The curve of one run comes from scripts/transfer_analysis.py, the script of T1 to T3, unchanged: a round the run did
not make counts with the last bundle it sealed.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from transfer_analysis import run_metrics, sign_flip_p      # noqa: E402
from amls.util import read_jsonl                             # noqa: E402

# The registered thresholds. They are stated in docs/prereg/T4.md and repeated here so the script applies them.
EARLY_ROUND = 5                 # the late gain is measured from the end of this round
MIN_EFFECT, ALPHA = 0.01, 0.05
JUMP, FLAT, FIRST_JUMP_ROUND = 0.03, 0.01, 4


def late_gain(curve: list[float]) -> float:
    """The score after the last registered round minus the score after round 5."""
    return curve[-1] - curve[EARLY_ROUND - 1]


def late_jumps(curve: list[float]) -> list[int]:
    """Rounds, from round 4 on, in which the score rises by 3 points or more after two rounds in which it moved by
    less than one point each. `curve[0]` is the score after round 1."""
    out = []
    for r in range(FIRST_JUMP_ROUND, len(curve) + 1):
        now, a, b, c = curve[r - 1], curve[r - 2], curve[r - 3], curve[r - 4]
        if now - a >= JUMP - 1e-12 and abs(a - b) < FLAT and abs(b - c) < FLAT:
            out.append(r)
    return out


def last_rise(curve: list[float]) -> int:
    """The last round after which the score is higher than after the round before. 1 if it never rose after round 1."""
    rises = [r for r in range(2, len(curve) + 1) if curve[r - 1] > curve[r - 2]]
    return rises[-1] if rises else 1


def verdict(gains: list[float]) -> dict:
    n, mean, p = len(gains), sum(gains) / len(gains), sign_flip_p(gains)
    if p <= ALPHA and mean >= MIN_EFFECT:
        v = "supported"
    elif mean <= 0 and sum(g <= 0 for g in gains) >= n - 1 and n >= 4:
        v = "evidence against"
    else:
        v = "not shown at this sample size"
    return {"runs": n, "late_gains": [round(g, 4) for g in gains], "mean_late_gain": round(mean, 4), "positive": sum(g > 0 for g in gains),
            "p_one_sided_sign_flip": round(p, 4), "smallest_p_possible": round(1 / 2 ** n, 4), "verdict": v}


def seals_by_round(workspace: str, rounds: int) -> dict:
    """What code recorded at each seal, against the labels: training and validation accuracy. A round not made repeats the last."""
    seals = {s["round"]: s for s in read_jsonl(ROOT / workspace / "log" / "seals.jsonl")}
    out, last = {"train_raw": [], "train_clean": [], "val_raw": []}, None
    for r in range(1, rounds + 1):
        last = seals.get(r, last)
        for k in out:
            out[k].append(None if last is None else last.get(k))
    return out


def ended(workspace: str) -> dict:
    """How the run's rounds went: the rounds made, the rounds whose only move was to stop, and the steps code ended."""
    moves = list(read_jsonl(ROOT / workspace / "log" / "moves.jsonl"))
    exps = list(read_jsonl(ROOT / workspace / "log" / "experiments.jsonl"))
    by_round = {}
    for m in moves:
        by_round.setdefault(m["round"], []).append(m["move"])
    return {"rounds_with_a_move": len(by_round),
            "rounds_that_only_stopped": sorted(r for r, ms in by_round.items() if all(m == "stop" for m in ms)),
            "steps_ended_by_code": sum(1 for e in exps if e.get("ended_by_code")),
            "consultations": sum(len(e.get("consults") or []) for e in exps)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", action="append", required=True, help="data-seed:workspace-of-the-weaker-trainer:workspace-of-the-stronger-trainer")
    ap.add_argument("--rounds", type=int, required=True, help="the registered number of rounds")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    rows = []
    for spec in a.run:
        seed, weak, strong = spec.split(":")
        w, s = run_metrics(weak, a.rounds), run_metrics(strong, a.rounds)
        cw, cs = w["val_truth_by_round"], s["val_truth_by_round"]
        rows.append({"data_seed": seed, "weak": w, "strong": s,
                     "late_gain": round(late_gain(cw), 4), "late_jumps": late_jumps(cw), "last_rise": last_rise(cw),
                     "strong_late_gain": round(late_gain(cs), 4), "strong_late_jumps": late_jumps(cs), "strong_last_rise": last_rise(cs),
                     "weak_seals": seals_by_round(weak, a.rounds), "weak_rounds": ended(weak),
                     "weak_minus_strong": {"after_round_1": round(cw[0] - cs[0], 4),
                                           "mean_rounds_1_to_5": round(sum(cw[:EARLY_ROUND]) / EARLY_ROUND - sum(cs[:EARLY_ROUND]) / EARLY_ROUND, 4),
                                           "after_the_last_round": round(cw[-1] - cs[-1], 4),
                                           "test_truth": round(w["test_truth"] - s["test_truth"], 4)}})
    result = {"rounds": a.rounds, "runs": rows, "late_gain": verdict([r["late_gain"] for r in rows]),
              "runs_with_a_late_jump": sum(1 for r in rows if r["late_jumps"]),
              "weak_minus_strong_mean": {k: round(sum(r["weak_minus_strong"][k] for r in rows) / len(rows), 4) for k in rows[0]["weak_minus_strong"]}}
    out = ROOT / a.out
    out.mkdir(parents=True, exist_ok=True)
    (out / "analysis.json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    pc = lambda x: "-" if x is None else f"{x:.1%}"
    pt = lambda x: f"{100 * x:+.1f}"
    head = ["Data seed", "Trainer", "Rounds run", "Validation against the truth, by round", "Late gain, points", "Last round it rose", "Late jump in round",
            "Test, all cells", "Checks", "Proposals (accepted)", "Consultations", "Cost"]
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for r in rows:
        for name, m, g, lr, j in (("Haiku", r["weak"], r["late_gain"], r["last_rise"], r["late_jumps"]),
                                  ("Sonnet, stored", r["strong"], r["strong_late_gain"], r["strong_last_rise"], r["strong_late_jumps"])):
            lines.append("| " + " | ".join([r["data_seed"], name, str(m["rounds_run"]), " → ".join(pc(x) for x in m["val_truth_by_round"]), pt(g), str(lr),
                                           ", ".join(map(str, j)) or "none", pc(m["test_truth"]), f"{m['checks_passed']} of {m['checks']}",
                                           f"{m['proposals']} ({m['accepted']})", str(m["consultations"]), f"${m['cost']:.2f}"]) + " |")
    t, d = result["late_gain"], result["weak_minus_strong_mean"]
    text = "\n".join(lines) + "\n\n" + (
        f"Late gain of the weaker trainer (round {a.rounds} minus round {EARLY_ROUND}): {t['late_gains']}, mean {t['mean_late_gain']:+.4f}, "
        f"{t['positive']} of {t['runs']} positive, one-sided p = {t['p_one_sided_sign_flip']} (smallest possible {t['smallest_p_possible']}). "
        f"Verdict by the registered rule: {t['verdict']}.\n\n"
        f"Runs with a late jump: {result['runs_with_a_late_jump']} of {len(rows)}.\n\n"
        f"Weaker trainer minus stronger trainer, mean over the instances, in points (reported, not tested): after round 1 {pt(d['after_round_1'])}, "
        f"mean of rounds 1 to 5 {pt(d['mean_rounds_1_to_5'])}, after the last round {pt(d['after_the_last_round'])}, locked test {pt(d['test_truth'])}.\n")
    (out / "analysis.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
