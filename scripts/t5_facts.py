"""The numbers of T5 that are reported beside the verdicts (docs/prereg/T5.md, section 4). No model is called.

    python scripts/t5_facts.py [--out docs/results/T5]

Written after the two registered analyses had been run. It reads their output (warm/analysis.json and
store/analysis.json), the records of the ten warm runs and the records of the chain that built the store, and counts:
the score after the first round and where each run ended, the locked test, cost, and, for the carried lessons, how
many came with a data check, how many of those checks held on the new instance, how many the trainer named under a
proposal, and how each one ended. It computes no verdict.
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

from t3_facts import carried_of, pct, points          # noqa: E402
from transfer_analysis import run_metrics             # noqa: E402
from amls.util import read_jsonl                      # noqa: E402

ARMS = (("warm", "nine lessons"), ("store", "built-up store"))
LINKS = ("runs/T-106-cold", "runs/T5-link-107", "runs/T5-link-108", "runs/T5-link-109", "runs/T5-link-110")
FINAL_ROUNDS = 10                  # the runs were asked for ten rounds; the final score is that of the last bundle sealed


def how_it_ended(workspace: str) -> str:
    root = ROOT / workspace
    events = list(read_jsonl(root / "log" / "events.jsonl"))
    if events and events[-1]["type"] == "run_stopped" and events[-1]["data"].get("reason") == "BudgetExceeded":
        return "reached its spending cap"
    last_round = max(s["round"] for s in read_jsonl(root / "log" / "seals.jsonl"))
    if last_round >= FINAL_ROUNDS:
        return "made every round asked for"
    moves = [m for m in read_jsonl(root / "log" / "moves.jsonl") if m["round"] == last_round]
    if moves and moves[-1]["move"] == "stop" and moves[-1].get("chosen_by") == "trainer":
        return "the trainer chose to stop"
    return "code found nothing left to fix"


def cost_by_agent(workspace: str) -> dict:
    by = Counter()
    for c in read_jsonl(ROOT / workspace / "log" / "llm_calls.jsonl"):
        by[c["role"]] += c.get("cost") or 0
    return {k: round(v, 2) for k, v in sorted(by.items())}


def arm_facts(out: Path, arm: str) -> dict:
    analysis = json.loads((out / arm / "analysis.json").read_text())
    pairs = []
    for p in analysis["pairs"]:
        c, w = p["cold"], p["warm"]
        final = {"cold": run_metrics(c["workspace"], FINAL_ROUNDS)["val_truth_by_round"][-1],
                 "warm": run_metrics(w["workspace"], FINAL_ROUNDS)["val_truth_by_round"][-1]}
        diff = lambda a, b: round(b - a, 4) if a is not None and b is not None else None
        pairs.append({
            "data_seed": p["data_seed"],
            "primary": {"cold": c["primary_mean_val_truth"], "warm": w["primary_mean_val_truth"],
                        "difference": diff(c["primary_mean_val_truth"], w["primary_mean_val_truth"])},
            "first_round": {"cold": c["val_truth_by_round"][0], "warm": w["val_truth_by_round"][0],
                            "difference": diff(c["val_truth_by_round"][0], w["val_truth_by_round"][0])},
            "final": {**final, "difference": diff(final["cold"], final["warm"])},
            "test_truth": {"cold": c["test_truth"] and round(c["test_truth"], 4), "warm": w["test_truth"] and round(w["test_truth"], 4),
                           "difference": diff(c["test_truth"], w["test_truth"])},
            "rounds_run": {"cold": c["rounds_run"], "warm": w["rounds_run"]},
            "ended": {"cold": how_it_ended(c["workspace"]), "warm": how_it_ended(w["workspace"])},
            "proposals": {"cold": [c["proposals"], c["accepted"]], "warm": [w["proposals"], w["accepted"]]},
            "consultations": {"cold": c["consultations"], "warm": w["consultations"]},
            "suspects": {"cold": [c["suspects_marked"], c["suspects_truly_wrong"]], "warm": [w["suspects_marked"], w["suspects_truly_wrong"]]},
            "wrong_labels_reproduced": {"cold": c["test_wrong_labels_reproduced"], "warm": w["test_wrong_labels_reproduced"]},
            "cost": {"cold": c["cost"], "warm": w["cost"]}, "cost_by_agent_warm": cost_by_agent(w["workspace"]),
            "model_calls": {"cold": c["model_calls"], "warm": w["model_calls"]},
            "checks": {"cold": [c["checks_passed"], c["checks"]], "warm": [w["checks_passed"], w["checks"]]},
            "carried": carried_of(w["workspace"])})
    n = len(pairs)

    def mean(key):
        d = [f[key]["difference"] for f in pairs if f[key]["difference"] is not None]
        return {"mean": round(sum(d) / len(d), 4), "positive": sum(x > 0 for x in d), "pairs": len(d)}

    facts = {"arm": arm, "transfer": analysis["transfer"], "pairs": pairs,
             "means": {key: mean(key) for key in ("primary", "first_round", "final", "test_truth")},
             "cost": {"cold": round(sum(f["cost"]["cold"] for f in pairs), 2), "warm": round(sum(f["cost"]["warm"] for f in pairs), 2)},
             "cost_by_agent_warm": {k: round(sum(f["cost_by_agent_warm"].get(k, 0) for f in pairs), 2) for k in ("extractor", "trainer", "senior")},
             "model_calls_warm": sum(f["model_calls"]["warm"] for f in pairs),
             "rounds_run": {a: [f["rounds_run"][a] for f in pairs] for a in ("cold", "warm")},
             "proposals": {a: [sum(f["proposals"][a][i] for f in pairs) for i in (0, 1)] for a in ("cold", "warm")},
             "consultations": {a: sum(f["consultations"][a] for f in pairs) for a in ("cold", "warm")},
             "suspects": {a: [sum(f["suspects"][a][i] for f in pairs) for i in (0, 1)] for a in ("cold", "warm")},
             "checks_failed": [f"{f['data_seed']} {a}" for f in pairs for a in ("cold", "warm") if f["checks"][a][0] != f["checks"][a][1]],
             "carried_totals": {key: sum(f["carried"][key] for f in pairs) for key in
                                ("carried", "with_check", "check_held", "cited", "cited_under_accepted", "cited_check_failed", "contradicted_at_end")},
             "carried_status_at_end": dict(sum((Counter(f["carried"]["status_at_end"]) for f in pairs), Counter()))}
    assert n == 5
    return facts


def chain_facts() -> list[dict]:
    rows = []
    for w in LINKS:
        root = ROOT / w
        k = carried_of(w)
        items = sorted((root / "kb" / "items").glob("K-*.md"))
        calls = list(read_jsonl(root / "log" / "llm_calls.jsonl"))
        exps = list(read_jsonl(root / "log" / "experiments.jsonl"))
        tests = list(read_jsonl(root / "log" / "tests.jsonl"))
        rows.append({"workspace": w, "carried_in": k["carried"], "carried_named": k["cited"], "holds_at_end": len(items),
                     "rounds": max(s["round"] for s in read_jsonl(root / "log" / "seals.jsonl")),
                     "proposals": [len(exps), sum(e["verdict"] == "accepted" for e in exps)],
                     "test_labels": tests[-1]["test_raw"] if tests else None,
                     "cost": round(sum(c.get("cost") or 0 for c in calls), 2), "model_calls": len(calls)})
    return rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="docs/results/T5")
    a = ap.parse_args()
    out = ROOT / a.out
    facts = {"arms": {arm: arm_facts(out, arm) for arm, _ in ARMS}, "chain": chain_facts()}
    (out / "facts.json").write_text(json.dumps(facts, indent=1) + "\n")
    show = lambda x: pct(x) if x is not None else "none"
    md = []
    for arm, name in ARMS:
        f = facts["arms"][arm]
        md += [f"### Carried in: the {name}", "",
               "| Data seed | Mean over rounds 1 to 5, nothing | carried | points | After round 1, nothing | carried | points | "
               "Final, nothing | carried | points | Locked test, nothing | carried | Rounds made, nothing / carried | How the carried run ended | "
               "Carried checks that held here | Carried lessons the trainer named | Cost, nothing | carried |",
               "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for p in f["pairs"]:
            k = p["carried"]
            md.append(f"| {p['data_seed']} | {pct(p['primary']['cold'])} | {pct(p['primary']['warm'])} | {points(p['primary']['difference'])} | "
                      f"{pct(p['first_round']['cold'])} | {pct(p['first_round']['warm'])} | {points(p['first_round']['difference'])} | "
                      f"{pct(p['final']['cold'])} | {pct(p['final']['warm'])} | {points(p['final']['difference'])} | "
                      f"{show(p['test_truth']['cold'])} | {show(p['test_truth']['warm'])} | {p['rounds_run']['cold']} / {p['rounds_run']['warm']} | "
                      f"{p['ended']['warm']} | {k['check_held']} of {k['with_check']} | {k['cited']} of {k['carried']} | "
                      f"${p['cost']['cold']:.2f} | ${p['cost']['warm']:.2f} |")
        m, t = f["means"], f["carried_totals"]
        md += [f"| **Mean or total** | | | **{points(m['primary']['mean'])}** | | | {points(m['first_round']['mean'])} | | | {points(m['final']['mean'])} | "
               f"| | | | {t['check_held']} of {t['with_check']} | {t['cited']} of {t['carried']} | ${f['cost']['cold']:.2f} | ${f['cost']['warm']:.2f} |", "",
               f"Locked test, carried minus nothing: {points(m['test_truth']['mean'])} points over {m['test_truth']['pairs']} pairs "
               f"({m['test_truth']['positive']} positive). Carried lessons at the end of the five runs: {f['carried_status_at_end']}.", ""]
    md += ["### The chain that built the store", "",
           "| Run | Lessons carried in | Carried lessons the trainer named | Lessons it held at the end | Rounds | Proposals (accepted) | Locked test against the labels | Model calls | Cost |",
           "|---|---|---|---|---|---|---|---|---|"]
    for r in facts["chain"]:
        md.append(f"| `{r['workspace']}` | {r['carried_in']} | {r['carried_named']} | {r['holds_at_end']} | {r['rounds']} | "
                  f"{r['proposals'][0]} ({r['proposals'][1]}) | {show(r['test_labels'])} | {r['model_calls']:,} | ${r['cost']:.2f} |")
    md += ["", "The mean over rounds 1 to 5 is the registered measure. Everything else is reported beside it and not tested. "
               "Scores are against the sealed truth unless the column says otherwise. \"Nothing\" is the stored run of T4 on the same instance.", ""]
    (out / "facts.md").write_text("\n".join(md))
    print("\n".join(md))
    for arm, _ in ARMS:
        f = facts["arms"][arm]
        print(arm, json.dumps({k: f[k] for k in f if k not in ("pairs", "transfer", "arm")}))


if __name__ == "__main__":
    main()
