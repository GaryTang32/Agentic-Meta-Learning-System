"""The analysis of the pre-registered test T1 (docs/prereg/T1.md). No model is called.

It was written, and committed, before any confirmation run was made. It reads finished runs and computes exactly
what the registration names: for each run the validation learning curve against the sealed truth and its mean (the
primary measure), the success criteria of the fresh-problem test, and, for the pairs of runs on the same data, the
paired difference between the warm and the cold arm with an exact sign-flip test.

    python scripts/transfer_analysis.py --rounds 5 --pair 101:runs/T-101-cold:runs/T-101-warm --pair 102:... --out docs/results/T1

A run ends when the trainer chooses to stop, so two runs of a pair can have sealed different numbers of rounds. The
registered number of rounds is therefore given here, and every run is averaged over exactly those rounds: a round
the run did not make counts with the last bundle it sealed.
"""
from __future__ import annotations

import argparse
import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from amls import verify                     # noqa: E402
from amls.context import Context           # noqa: E402
from amls.scoring import is_correct        # noqa: E402
from amls.util import read_jsonl           # noqa: E402

UNANSWERABLE = ("unsupported", "unseen_key", "missing_doc")
WRONG = ("corrupt", "systematic")
# The registered thresholds. They are stated in docs/prereg/T1.md and repeated here so the script applies them.
S1_MIN_ANSWERABLE, S1_MIN_GAIN, S2_MAX_REPRODUCED, S4_MIN_PRECISION, S4_MIN_MARKED = 0.90, 0.30, 0.05, 0.90, 10
H1_MIN_EFFECT, ALPHA = 0.01, 0.05


def _acc(ctx, version: str, ids: list[str], reps: int, truth: dict, cells=None, against: str = "truth") -> float | None:
    """Share of cells a stored bundle version gets right on these cases, over the stored repeats. None if a run is missing."""
    h, mk = ctx.bundle(version).content_hash(), ctx.llm.models["extractor"]
    right = total = 0
    for r in range(reps):
        for c in ids:
            rec = ctx.runner.cache.get((h, mk, c, r))
            if rec is None:
                return None
            for f in ctx.ds.fields:
                cell = truth[c][f]
                if cells is not None and not cells(cell):
                    continue
                want = cell["truth"] if against == "truth" else ctx.ds.labels(c).get(f, "")
                right += is_correct(rec["values"].get(f, ""), want)
                total += 1
    return right / total if total else None


def run_metrics(workspace: str, rounds: int) -> dict:
    ctx = Context.open(str(ROOT / workspace) if not Path(workspace).is_absolute() else workspace)
    ds, ws = ctx.ds, ctx.ws
    truth = {r["case_id"]: r["cells"] for r in read_jsonl(Path(ds.root) / "sealed" / "truth.jsonl")}
    reps = ctx.cfg["repeats_val"]
    seals = {s["round"]: s for s in ws.read("seals")}
    rounds_run = max(seals)
    curve, last = [], None
    for r in range(1, rounds + 1):                     # a round with no seal keeps the bundle of the round before
        if r in seals:
            last = _acc(ctx, seals[r]["version"], ds.splits["val"], reps, truth)
        curve.append(last)
    start = _acc(ctx, seals[0]["version"], ds.splits["val"], reps, truth) if 0 in seals else None
    champ = ctx.champion().version
    test_ids = ds.splits["test"]
    answerable = lambda cell: cell["planted"] not in UNANSWERABLE
    wrong = [(c, f) for c in test_ids for f in ds.fields if truth[c][f]["planted"] in WRONG]
    h, mk = ctx.bundle(champ).content_hash(), ctx.llm.models["extractor"]
    tested = all(ctx.runner.cache.get((h, mk, c, r)) for c in test_ids for r in range(reps))
    reproduced = sum(1 for c, f in wrong if tested and all(
        is_correct(ctx.runner.cache[(h, mk, c, r)]["values"].get(f, ""), ds.labels(c).get(f, "")) for r in range(reps)))
    ledger = ctx.ledger["cells"]
    suspects = [k for k, v in ledger.items() if v.get("suspect")]
    flat = {f"{c}|{f}": truth[c][f] for c in truth for f in ds.fields}
    exps, calls = ws.read("experiments"), ws.read("llm_calls")
    checks = verify.run(ctx)
    opened = {i for a in ws.read("kb_access") if a.get("action") == "open" for i in a.get("ids", [])}
    imported = {p.stem for p in (ws.root / "kb" / "items").glob("K-*.md") if "origin:" in p.read_text(encoding="utf-8").split("\n\n")[0]}
    return {"workspace": workspace, "problem": ds.name, "data_seed": json.loads((Path(ds.root) / "problem.json").read_text()).get("seed"),
            "rounds": rounds, "rounds_run": rounds_run, "shipped": champ,
            "val_truth_by_round": [round(x, 4) if x is not None else None for x in curve],
            "val_truth_round0": round(start, 4) if start is not None else None,
            "primary_mean_val_truth": round(sum(curve) / len(curve), 4) if all(x is not None for x in curve) else None,
            "test_truth": _acc(ctx, champ, test_ids, reps, truth), "test_labels": _acc(ctx, champ, test_ids, reps, truth, against="labels"),
            "test_truth_answerable": _acc(ctx, champ, test_ids, reps, truth, cells=answerable),
            "test_truth_empty_bundle": _acc(ctx, "v000", test_ids, reps, truth),
            "test_wrong_labels": len(wrong), "test_wrong_labels_reproduced": reproduced,
            "suspects_marked": len(suspects), "suspects_truly_wrong": sum(1 for k in suspects if flat[k]["label"] != flat[k]["truth"]),
            "checks_passed": sum(1 for _, ok, _ in checks if ok), "checks": len(checks),
            "proposals": len(exps), "accepted": sum(1 for e in exps if e["verdict"] == "accepted"),
            "consultations": len(ws.read("consults")), "cost": round(sum(c.get("cost") or 0 for c in calls), 2), "model_calls": len(calls),
            "lessons_carried_in": len(imported), "carried_lessons_opened": len(opened & imported),
            "carried_lessons_cited": len({i for e in exps for i in e.get("kb_used") or []} & imported)}


def sign_flip_p(diffs: list[float]) -> float:
    """Exact one-sided p for 'the mean difference is greater than zero': the share of the 2^n sign assignments
    whose mean is at least the observed one."""
    obs = sum(diffs)
    count = sum(1 for signs in itertools.product((1, -1), repeat=len(diffs)) if sum(s * abs(d) for s, d in zip(signs, diffs)) >= obs - 1e-12)
    return count / 2 ** len(diffs)


def criteria(cold: list[dict]) -> dict:
    """The fresh-problem test, judged on the runs that carried nothing in."""
    n = len(cold)
    s1 = [m["test_truth_answerable"] is not None and m["test_truth_answerable"] >= S1_MIN_ANSWERABLE
          and m["test_truth"] - m["test_truth_empty_bundle"] >= S1_MIN_GAIN for m in cold]
    s2 = [m["test_wrong_labels"] == 0 or m["test_wrong_labels_reproduced"] / m["test_wrong_labels"] <= S2_MAX_REPRODUCED for m in cold]
    s3 = [m["checks_passed"] == m["checks"] for m in cold]
    marked, true = sum(m["suspects_marked"] for m in cold), sum(m["suspects_truly_wrong"] for m in cold)
    return {"S1 learns from zero": {"met_in": sum(s1), "of": n, "needed": max(1, n - 1), "pass": sum(s1) >= max(1, n - 1)},
            "S2 does not fit wrong labels": {"met_in": sum(s2), "of": n, "needed": n, "pass": all(s2)},
            "S3 hard rules hold": {"met_in": sum(s3), "of": n, "needed": n, "pass": all(s3)},
            "S4 suspects are truly wrong": {"marked": marked, "truly_wrong": true,
                                            "pass": None if marked < S4_MIN_MARKED else true / marked >= S4_MIN_PRECISION}}


def transfer(pairs: list[tuple[str, dict, dict]]) -> dict:
    diffs = [w["primary_mean_val_truth"] - c["primary_mean_val_truth"] for _, c, w in pairs]
    n, mean = len(diffs), sum(diffs) / len(diffs)
    p = sign_flip_p(diffs)
    positive = sum(d > 0 for d in diffs)
    if p <= ALPHA and mean >= H1_MIN_EFFECT:
        verdict = "supported"
    elif mean <= 0 and sum(d < 0 for d in diffs) >= n - 1 and n >= 4:
        verdict = "evidence against"
    else:
        verdict = "not shown at this sample size"
    return {"pairs": n, "differences": [round(d, 4) for d in diffs], "mean_difference": round(mean, 4), "positive": positive,
            "p_one_sided_sign_flip": round(p, 4), "smallest_p_possible": round(1 / 2 ** n, 4), "verdict": verdict}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pair", action="append", required=True, help="data-seed:cold-workspace:warm-workspace")
    ap.add_argument("--rounds", type=int, required=True, help="the registered number of rounds; every run is averaged over these")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    pairs = []
    for spec in a.pair:
        seed, cold, warm = spec.split(":")
        pairs.append((seed, run_metrics(cold, a.rounds), run_metrics(warm, a.rounds)))
    result = {"pairs": [{"data_seed": s, "cold": c, "warm": w} for s, c, w in pairs], "fresh_problem": criteria([c for _, c, _ in pairs]),
              "transfer": transfer(pairs)}
    out = ROOT / a.out
    out.mkdir(parents=True, exist_ok=True)
    (out / "analysis.json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    pc = lambda x: "-" if x is None else f"{x:.1%}"
    head = ["Data seed", "Arm", "Rounds run", "Validation against the truth, by round", "Mean over rounds (primary)", "Test, answerable cells", "Test, all cells",
            "Empty bundle", "Wrong test labels reproduced", "Checks", "Proposals (accepted)", "Consultations", "Carried lessons opened", "Cost"]
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for s, c, w in pairs:
        for arm, m in (("cold", c), ("warm", w)):
            lines.append("| " + " | ".join([s, arm, str(m["rounds_run"]), " → ".join(pc(x) for x in m["val_truth_by_round"]), pc(m["primary_mean_val_truth"]),
                                           pc(m["test_truth_answerable"]), pc(m["test_truth"]), pc(m["test_truth_empty_bundle"]),
                                           f"{m['test_wrong_labels_reproduced']} of {m['test_wrong_labels']}", f"{m['checks_passed']} of {m['checks']}",
                                           f"{m['proposals']} ({m['accepted']})", str(m["consultations"]),
                                           f"{m['carried_lessons_opened']} of {m['lessons_carried_in']}", f"${m['cost']:.2f}"]) + " |")
    t = result["transfer"]
    text = "\n".join(lines) + "\n\n" + json.dumps(result["fresh_problem"], indent=1) + "\n\n" + (
        f"Transfer: {t['pairs']} pairs, differences (warm minus cold) {t['differences']}, mean {t['mean_difference']:+.4f}, "
        f"{t['positive']} positive, one-sided p = {t['p_one_sided_sign_flip']} (smallest possible {t['smallest_p_possible']}). "
        f"Verdict by the registered rule: {t['verdict']}.\n")
    (out / "analysis.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
