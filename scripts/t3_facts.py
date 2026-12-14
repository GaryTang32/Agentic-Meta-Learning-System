"""The numbers of T3 that are reported beside the verdict (docs/prereg/T3.md, section 5). No model is called.

    python scripts/t3_facts.py [--out docs/results/T3]

It reads the registered analysis (analysis.json) and the records of the five warm runs, and counts: the score after
the first round, the locked test, cost, and, for the carried lessons, how many came with a data check, how many of
those checks held on the new instance, how many lessons the trainer named under a proposal, and how each one ended.
It computes no verdict.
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

from amls.kb import md_to_item, same_family      # noqa: E402
from amls.util import read_jsonl                 # noqa: E402


def pct(x: float) -> str:
    return f"{100 * x:.1f}%"


def points(x: float) -> str:
    return f"{100 * x:+.1f}"


def carried_of(workspace: str) -> dict:
    root = ROOT / workspace
    items = [md_to_item(p.read_text(encoding="utf-8")) for p in sorted((root / "kb" / "items").glob("K-*.md"))]
    carried = [it for it in items if same_family(it)]
    exps = list(read_jsonl(root / "log" / "experiments.jsonl"))
    cited = Counter(i for e in exps for i in set(e.get("kb_used") or []))
    cited_accepted = {i for e in exps if e["verdict"] == "accepted" for i in e.get("kb_used") or []}
    ids = {it["id"] for it in carried}
    checked = [it for it in carried if it.get("check_result")]
    held = [it for it in checked if it["check_result"].get("passed")]
    return {"carried": len(carried), "with_check": len(checked), "check_held": len(held),
            "cited": len(ids & set(cited)), "cited_under_accepted": len(ids & cited_accepted),
            "cited_check_failed": len({it["id"] for it in checked if not it["check_result"].get("passed")} & set(cited)),
            "status_at_end": dict(Counter(it.get("status", "") for it in carried)),
            "contradicted_at_end": sum(1 for it in carried if int(it.get("contradicted") or 0) > 0),
            "lessons": [{"id": it["id"], "from": (it.get("origin") or {}).get("id"), "status": it.get("status"),
                         "check": (it.get("check_result") or {}).get("passed"), "cited_by": cited.get(it["id"], 0)} for it in carried]}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="docs/results/T3")
    a = ap.parse_args()
    out = ROOT / a.out
    analysis = json.loads((out / "analysis.json").read_text())
    rows, facts = [], {"pairs": [], "transfer": analysis["transfer"]}
    for p in analysis["pairs"]:
        c, w = p["cold"], p["warm"]
        k = carried_of(w["workspace"])
        f = {"data_seed": p["data_seed"],
             "primary": {"cold": c["primary_mean_val_truth"], "warm": w["primary_mean_val_truth"],
                         "difference": round(w["primary_mean_val_truth"] - c["primary_mean_val_truth"], 4)},
             "first_round": {"cold": c["val_truth_by_round"][0], "warm": w["val_truth_by_round"][0],
                             "difference": round(w["val_truth_by_round"][0] - c["val_truth_by_round"][0], 4)},
             "last_round": {"cold": c["val_truth_by_round"][-1], "warm": w["val_truth_by_round"][-1],
                            "difference": round(w["val_truth_by_round"][-1] - c["val_truth_by_round"][-1], 4)},
             "test_truth": {"cold": round(c["test_truth"], 4), "warm": round(w["test_truth"], 4),
                            "difference": round(w["test_truth"] - c["test_truth"], 4)},
             "rounds_run": {"cold": c["rounds_run"], "warm": w["rounds_run"]},
             "proposals": {"cold": [c["proposals"], c["accepted"]], "warm": [w["proposals"], w["accepted"]]},
             "cost": {"cold": c["cost"], "warm": w["cost"]}, "model_calls": {"cold": c["model_calls"], "warm": w["model_calls"]},
             "checks": {"cold": [c["checks_passed"], c["checks"]], "warm": [w["checks_passed"], w["checks"]]},
             "carried": k}
        facts["pairs"].append(f)
        rows.append(f"| {p['data_seed']} | {pct(f['primary']['cold'])} | {pct(f['primary']['warm'])} | {points(f['primary']['difference'])} | "
                    f"{pct(f['first_round']['cold'])} | {pct(f['first_round']['warm'])} | {points(f['first_round']['difference'])} | "
                    f"{pct(f['test_truth']['cold'])} | {pct(f['test_truth']['warm'])} | {points(f['test_truth']['difference'])} | "
                    f"{k['check_held']} of {k['with_check']} | {k['cited']} of {k['carried']} | ${c['cost']:.2f} | ${w['cost']:.2f} |")
    n = len(facts["pairs"])
    mean = lambda key: round(sum(f[key]["difference"] for f in facts["pairs"]) / n, 4)
    facts["means"] = {"primary": mean("primary"), "first_round": mean("first_round"), "last_round": mean("last_round"), "test_truth": mean("test_truth")}
    facts["positive"] = {key: sum(f[key]["difference"] > 0 for f in facts["pairs"]) for key in ("primary", "first_round", "last_round", "test_truth")}
    facts["cost"] = {"cold": round(sum(f["cost"]["cold"] for f in facts["pairs"]), 2), "warm": round(sum(f["cost"]["warm"] for f in facts["pairs"]), 2)}
    facts["cost"]["total"] = round(facts["cost"]["cold"] + facts["cost"]["warm"], 2)
    facts["model_calls"] = sum(f["model_calls"]["cold"] + f["model_calls"]["warm"] for f in facts["pairs"])
    facts["checks_all_passed"] = all(f["checks"][arm][0] == f["checks"][arm][1] for f in facts["pairs"] for arm in ("cold", "warm"))
    facts["carried_totals"] = {key: sum(f["carried"][key] for f in facts["pairs"])
                               for key in ("carried", "with_check", "check_held", "cited", "cited_under_accepted", "cited_check_failed", "contradicted_at_end")}
    facts["rounds_run"] = {arm: sum(f["rounds_run"][arm] for f in facts["pairs"]) for arm in ("cold", "warm")}
    facts["proposals"] = {arm: [sum(f["proposals"][arm][i] for f in facts["pairs"]) for i in (0, 1)] for arm in ("cold", "warm")}
    # A planning figure, not a result: the pairs a one-sided test at 0.05 would need to show a mean of this size four
    # times in five, if the mean and the spread of these five pairs were the true ones (normal approximation).
    diffs = [f["primary"]["difference"] for f in facts["pairs"]]
    sd = (sum((d - facts["means"]["primary"]) ** 2 for d in diffs) / (n - 1)) ** 0.5
    facts["spread"] = {"sd_of_differences": round(sd, 4),
                       "pairs_needed_for_this_mean": (math.ceil(((1.645 + 0.842) * sd / facts["means"]["primary"]) ** 2)
                                                      if facts["means"]["primary"] > 0 else None)}
    facts["carried_status_at_end"] = dict(sum((Counter(f["carried"]["status_at_end"]) for f in facts["pairs"]), Counter()))
    by_source = {}
    for f in facts["pairs"]:
        for l in f["carried"]["lessons"]:
            by_source.setdefault(l["from"], []).append(1 if l["cited_by"] else 0)
    facts["runs_naming_each_source_lesson"] = {k: sum(v) for k, v in sorted(by_source.items())}
    (out / "facts.json").write_text(json.dumps(facts, indent=1) + "\n")
    m, t = facts["means"], facts["carried_totals"]
    md = ["| Data seed | Mean over rounds, cold | warm | points | After round 1, cold | warm | points | Locked test, cold | warm | points | "
          "Carried checks that held here | Carried lessons the trainer named | Cost, cold | warm |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|", *rows,
          f"| **Mean or total** | | | **{points(m['primary'])}** | | | {points(m['first_round'])} | | | {points(m['test_truth'])} | "
          f"{t['check_held']} of {t['with_check']} | {t['cited']} of {t['carried']} | ${facts['cost']['cold']:.2f} | ${facts['cost']['warm']:.2f} |", "",
          "The mean over rounds is the registered measure. The other columns are reported beside it and not tested. "
          "All scores are against the sealed truth.", ""]
    (out / "facts.md").write_text("\n".join(md))
    print("\n".join(md))
    print(json.dumps({k: facts[k] for k in ("means", "positive", "cost", "model_calls", "checks_all_passed", "carried_totals", "rounds_run", "proposals",
                                              "spread", "carried_status_at_end", "runs_naming_each_source_lesson")}, indent=1))
    for f in facts["pairs"]:
        print(f["data_seed"], f["carried"]["status_at_end"], [(l["from"], l["check"], l["cited_by"]) for l in f["carried"]["lessons"]])


if __name__ == "__main__":
    main()
