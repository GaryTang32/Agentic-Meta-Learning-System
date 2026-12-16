"""How often does the gate accept a change when nothing changed, on a trained bundle?

The audit answered this for the empty bundle from stored records (docs/results.md, section 17.3): runs that start from
the same empty bundle were put through the gate against each other. A trained bundle is the case that matters in
use, and no two stored runs share one. This script makes the repeats that are missing and asks the same question.

    python scripts/gate_null_trained.py --repeats 8 --copy-to DIR --out docs/results/gate-null-trained RUN [RUN ...]

For each finished run it copies the workspace to DIR (the stored records are not touched), runs the shipped bundle on
the training cases until there are `--repeats` repeats, and splits them into pairs of two, the number the gate works
with. Every ordered pair of pairs is one comparison in which nothing differs: the same bundle, the same cases, the
same model. Each is put to the gate once per field as the target, with the gate's own rule for a result near its
limit (two more repeats on each side), and once with every field as the target.

It calls the extractor only. With 8 repeats and a run that stores 2, that is 6 repeats of the training cases a run.
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
from collections import Counter
from itertools import permutations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from audit_evidence import case_se, null_decision, reason_kind, rms      # noqa: E402
from amls.context import Context                                         # noqa: E402


def repeats_of(ctx, repeats: int) -> tuple[str, list[dict], int]:
    """`repeats` repeats of the shipped bundle over the training cases, made where they are not stored yet."""
    champ = ctx.champion()
    train = ctx.ds.splits["train"]
    before = len(ctx.ws.read("llm_calls"))
    runs = ctx.runner.ensure(champ, train, repeats)
    return champ.version, ctx.runner.values(runs), len(ctx.ws.read("llm_calls")) - before


def null_rows(ctx, name: str, reps: list[dict]) -> tuple[list[dict], list[dict]]:
    pairs = [reps[i:i + 2] for i in range(0, len(reps) - 1, 2)]
    rows, whole = [], []
    for a, b in permutations(range(len(pairs)), 2):
        others = [pairs[i] for i in range(len(pairs)) if i not in (a, b)]
        for f in ctx.ds.fields:
            cmp, dec = null_decision(ctx, pairs[a], pairs[b], [f])
            more = False
            if dec["borderline"] and len(others) >= 2:
                cmp, dec = null_decision(ctx, pairs[a] + others[0], pairs[b] + others[1], [f])
                more = True
            rows.append({"run": name, "old": a, "new": b, "field": f, "gain": cmp["target_gain"], "se": cmp["target_noise"],
                         "threshold": dec["threshold"], "accept": dec["accept"], "target_ok": cmp["target_gain"] >= dec["threshold"],
                         "more_repeats": more, "why": sorted({reason_kind(x) for x in dec["reasons"]})})
        cmp, dec = null_decision(ctx, pairs[a], pairs[b], list(ctx.ds.fields))
        whole.append({"run": name, "old": a, "new": b, "gain": cmp["target_gain"], "threshold": dec["threshold"], "accept": dec["accept"],
                      "se_by_case": case_se(ctx, pairs[a], pairs[b])})
    return rows, whole


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("runs", nargs="+", help="finished workspaces")
    ap.add_argument("--repeats", type=int, default=8)
    ap.add_argument("--copy-to", required=True, help="directory for the working copies")
    ap.add_argument("--budget", type=float, default=3.0, help="dollars each copy may add")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    rows, whole, per_run = [], [], []
    for run in args.runs:
        src = Path(run)
        dst = Path(args.copy_to) / src.name
        if not dst.exists():
            shutil.copytree(src, dst)
            cfg = json.loads((dst / "config.json").read_text(encoding="utf-8"))
            spent = sum(json.loads(line).get("cost") or 0 for line in (dst / "log" / "llm_calls.jsonl").open(encoding="utf-8") if line.strip())
            cfg["budget_usd"] = round(spent + args.budget, 2)
            (dst / "config.json").write_text(json.dumps(cfg, indent=1) + "\n", encoding="utf-8")
        ctx = Context.open(str(dst))
        cost_before = sum(c.get("cost") or 0 for c in ctx.ws.read("llm_calls"))
        version, reps, calls = repeats_of(ctx, args.repeats)
        ctx = Context.open(str(dst))
        cost = sum(c.get("cost") or 0 for c in ctx.ws.read("llm_calls")) - cost_before
        r, w = null_rows(ctx, src.name, reps)
        rows += r
        whole += w
        train = ctx.ds.splits["train"]
        right = sum(1 for rep in reps for c in train for f in ctx.ds.fields
                    if (rep[c].get(f, "") or "") == (ctx.ds.labels(c).get(f, "") or "")) / (len(reps) * len(train) * len(ctx.ds.fields))
        per_run.append({"run": src.name, "bundle": version, "repeats": len(reps), "training_cases": len(train), "fields": len(ctx.ds.fields),
                        "exact_match_with_labels": round(right, 4), "extractor_calls_added": calls, "cost_added": round(cost, 2),
                        "comparisons": len(r), "accepted": sum(x["accept"] for x in r), "target_reached": sum(x["target_ok"] for x in r),
                        "whole_bundle_comparisons": len(w), "whole_bundle_accepted": sum(x["accept"] for x in w)})
        print(f"{src.name}: {len(r)} comparisons, {sum(x['accept'] for x in r)} accepted, {calls} calls added, ${cost:.2f}", flush=True)

    z = [x["gain"] / x["se"] for x in rows if x["se"] > 0]
    n = len(rows)
    facts = {"repeats": args.repeats, "runs": per_run,
             "single_field": {"comparisons": n, "accepted": sum(x["accept"] for x in rows),
                              "accept_rate": round(sum(x["accept"] for x in rows) / n, 4),
                              "target_reached": sum(x["target_ok"] for x in rows),
                              "stopped_by": dict(Counter(w for x in rows if x["target_ok"] and not x["accept"] for w in x["why"])),
                              "decided_on_more_repeats": sum(x["more_repeats"] for x in rows),
                              "zero_se": sum(1 for x in rows if x["se"] == 0),
                              "z_rms": round(math.sqrt(sum(v * v for v in z) / len(z)), 3) if z else None,
                              "share_of_z_at_or_above_2": round(sum(1 for v in z if v >= 2) / len(z), 4) if z else None},
             "whole_bundle": {"comparisons": len(whole), "accepted": sum(x["accept"] for x in whole),
                              "z_rms_by_case": rms([x["gain"] / x["se_by_case"] for x in whole if x["se_by_case"] > 0])},
             "accepted_rows": [x for x in rows if x["accept"]],
             "cost_added": round(sum(p["cost_added"] for p in per_run), 2),
             "extractor_calls_added": sum(p["extractor_calls_added"] for p in per_run)}
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "facts.json").write_text(json.dumps(facts, indent=1) + "\n", encoding="utf-8")
    s, wb = facts["single_field"], facts["whole_bundle"]
    lines = ["| Run | Shipped bundle | Repeats | Comparisons, one field as the target | Accepted | Target reached | Whole bundle as the target: comparisons | Accepted | Calls added | Cost added |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    lines += [f"| {p['run']} | {p['bundle']} | {p['repeats']} | {p['comparisons']} | {p['accepted']} | {p['target_reached']} | "
              f"{p['whole_bundle_comparisons']} | {p['whole_bundle_accepted']} | {p['extractor_calls_added']} | ${p['cost_added']:.2f} |" for p in per_run]
    lines += ["",
              f"One field as the target: {s['accepted']} of {s['comparisons']} comparisons accepted with nothing changed "
              f"({100 * s['accept_rate']:.2f}%). The target reached its threshold in {s['target_reached']}; "
              f"what stopped the others: {s['stopped_by'] or 'nothing'}. {s['decided_on_more_repeats']} were decided on two more repeats a side. "
              f"In {s['zero_se']} the two sides did not differ at all on the target. Where they differed, the gain over its standard error has "
              f"a root mean square of {s['z_rms']}, and {100 * (s['share_of_z_at_or_above_2'] or 0):.1f}% are at or above 2.",
              "",
              f"Every field as the target: {wb['accepted']} of {wb['comparisons']} accepted. Gain over the standard error by case, root mean square: {wb['z_rms_by_case']}.",
              "",
              f"Added: {facts['extractor_calls_added']:,} extractor calls, ${facts['cost_added']:.2f}."]
    (out / "facts.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
