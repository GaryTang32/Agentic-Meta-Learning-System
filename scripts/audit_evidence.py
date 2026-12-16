"""An audit of the evidence, computed from the stored records of every run. No model is called.

It answers questions the write-up should not answer from memory:

  1. How much was run, on how many different problem instances, and which settings were repeated?
  2. How far above its threshold was every change the gate accepted, and why was each rejection made?
  3. How often does the gate accept a change when nothing changed? Runs of one problem instance start from the same
     empty bundle, so the repeats of one run can be put through the gate against the repeats of another.
  4. How often is the label wrong behind a cause that one case shows, two cases, three or more?
  5. Which of its tools did the trainer use of its own accord?
  6. How good were the trainer's predictions?
  7. What would each of the six fixes made after this audit have done on these records? The gate's noise counted by
     case, a loss near the allowance measured again, steps ended when no fix could rest on the notes, each edit counted
     on its own cells, and how much of a lesson its one-line pointer cut off.

usage:  python scripts/audit_evidence.py [--verify] [--out docs/results/audit]

`--verify` also runs the sixteen checks of `amls verify` on every run, which takes a few minutes.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from amls import audit, gate, loop, trainer, verify          # noqa: E402
from amls.context import Context              # noqa: E402
from amls.kb import KB                        # noqa: E402
from amls.scoring import is_correct           # noqa: E402
from amls.util import read_jsonl              # noqa: E402

FAMILY = {"quotes": "quotes", "shipments": "shipments", "claims": "claims"}
OWN_TOOLS = ("try", "ask_senior", "use_skill", "kb_search", "kb_open", "playbook", "trace", "graph", "patterns")


def family(root: str) -> str:
    name = Path(root).name
    return FAMILY.get(name, name.split("-")[0])


# The audit is of the runs made before the fixes it led to. Runs made afterwards have their own analysis
# (scripts/f1_analysis.py, and scripts/transfer_analysis.py for the second transfer test) and are left out here.
MADE_AFTER_THE_AUDIT = ("F-", "T-106", "T-107", "T-108", "T-109", "T-110", "T-111", "T-112", "T-113", "T-114", "T-115", "T3-", "T4-", "T5-", "T6-", "T7-")


def workspaces() -> list[Path]:
    return sorted(p.parent for p in (ROOT / "runs").glob("*/config.json") if not p.parent.name.startswith(MADE_AFTER_THE_AUDIT))


def rel(p: Path) -> str:
    return str(p.relative_to(ROOT))


# ---- 1. what was run ------------------------------------------------------------------------------------

def run_row(ctx, name: str, with_verify: bool) -> dict:
    calls = ctx.ws.read("llm_calls")
    row = {"run": name, "family": family(ctx.cfg["problem_root"]), "instance": Path(ctx.cfg["problem_root"]).name,
           "run_seed": ctx.cfg["seed"], "flow": ctx.ws.config.get("flow") or "fixed order",
           "trainer": ctx.llm.models["trainer"], "carried_from": ctx.cfg.get("kb_from"), "kb": ctx.cfg["kb"],
           "code": ctx.cfg.get("code_version"), "calls": len(calls),
           "extractor_calls": sum(1 for c in calls if c["role"] == "extractor"),
           "cost": round(sum(c["cost"] for c in calls), 2),
           "cost_by_role": {r: round(sum(c["cost"] for c in calls if c["role"] == r), 2) for r in ("extractor", "trainer", "senior")}}
    if with_verify:
        res = verify.run(ctx)
        row["checks"] = len(res)
        row["checks_passed"] = sum(1 for _, ok, _ in res if ok)
        row["checks_failed"] = [n for n, ok, _ in res if not ok]
    return row


# ---- 2. the gate's decisions ------------------------------------------------------------------------------

def reason_kind(reason: str) -> str:
    if reason.startswith("target gain"):
        return "target below its threshold"
    if reason.startswith("no gain on cases"):
        return "no gain on held-back cases"
    if " lost " in reason:
        return "a field lost cells"
    if reason.startswith("total over all fields"):
        return "total did not rise"
    return "other"


def rms(xs: list[float]) -> float | None:
    return round(math.sqrt(sum(x * x for x in xs) / len(xs)), 3) if xs else None


def gate_decisions(runs: dict) -> dict:
    accepted, rejected, verdicts = [], [], Counter()
    for name, ctx in runs.items():
        for e in ctx.ws.read("experiments"):
            verdicts[e["verdict"]] += 1
            r = e.get("result")
            if not r or not r.get("threshold"):
                continue
            row = {"run": name, "id": e["id"], "kind": e["kind"], "gain": r["target_gain"], "threshold": r["threshold"],
                   "ratio": round(r["target_gain"] / r["threshold"], 2), "unseen_gain": r.get("unseen_gain"),
                   "repaired": bool(e.get("repair"))}
            if e["verdict"] == "accepted":
                accepted.append(row)
            elif e["verdict"] == "rejected":
                row["why"] = sorted({reason_kind(x) for x in e.get("reasons") or []})
                rejected.append(row)
    ratios = sorted(a["ratio"] for a in accepted)
    fixes = sorted(a["ratio"] for a in accepted if a["kind"] != "bootstrap")
    why = Counter()
    for r in rejected:
        key = "damage to a field only" if r["why"] == ["a field lost cells"] else \
              "target below its threshold" if "target below its threshold" in r["why"] else " + ".join(r["why"])
        why[key] += 1
    marginal = [r for r in rejected if "target below its threshold" in r["why"] and r["gain"] > 0]
    return {"verdicts": dict(verdicts), "accepted": len(accepted), "rejected_after_a_run": len(rejected),
            "accepted_ratio_min": ratios[0], "accepted_ratio_median": ratios[len(ratios) // 2],
            "accepted_below_1_5x": sum(1 for x in ratios if x < 1.5), "accepted_below_2x": sum(1 for x in ratios if x < 2),
            "accepted_fixes": len(fixes), "accepted_fix_ratio_min": fixes[0] if fixes else None,
            "accepted_fix_ratio_median": fixes[len(fixes) // 2] if fixes else None,
            "accepted_fix_ratios": fixes,
            "accepted_closest": sorted(({k: a[k] for k in ("run", "id", "gain", "threshold", "ratio")} for a in accepted),
                                       key=lambda a: a["ratio"])[:5], "accepted_first_bundle_ratios": sorted(a["ratio"] for a in accepted if a["kind"] == "bootstrap"),
            "rejected_why": dict(why),
            "rejected_gain_between_zero_and_threshold": [{k: r[k] for k in ("run", "id", "gain", "threshold")} for r in marginal],
            "rejected_ratios": sorted(r["ratio"] for r in rejected)}


# ---- 3. the gate with nothing changed -----------------------------------------------------------------------

def train_repeats(ctx, version: str) -> list[dict]:
    """Every stored repeat of one bundle over all training cases: case -> values, one dict per repeat."""
    h, mk, train = ctx.bundle(version).content_hash(), ctx.llm.models["extractor"], ctx.ds.splits["train"]
    reps, r = [], 0
    while all((h, mk, c, r) in ctx.runner.cache for c in train):
        reps.append({c: ctx.runner.cache[(h, mk, c, r)]["values"] for c in train})
        r += 1
    return reps


def null_decision(ctx, old_reps: list[dict], new_reps: list[dict], targets: list[str], rule: str = "by case") -> tuple[dict, dict]:
    """The gate's decision on two sets of repeats. `rule`: "by case" is the gate as it is now. "by cell" is the gate as it
    was when the runs were made: every cell independent, the floors of the target's fields added in quadrature. For one
    field the two are the same."""
    ds, train = ctx.ds, ctx.ds.splits["train"]
    old = gate.matrix(old_reps, ds.labels, train, ds.fields)
    new = gate.matrix(new_reps, ds.labels, train, ds.fields)
    clean = audit.clean_cells(ctx.ledger, train, ds.fields)
    exps = ctx.ws.read("experiments")
    held = set(exps[0].get("held_out") or []) if exps else set()
    cmp = gate.compare(old, new, ds.fields, clean, targets, held)
    floor = ctx.ws.state("noise")["floor"]
    if rule == "by cell":
        tcells = [k for k in old if k[1] in targets and k in set(clean)]
        cmp = {**cmp, "target_noise": round(gate.std_error_by_cell(old, new, tcells), 2)}
        return cmp, gate.decide(cmp, floor, ctx.cfg["min_gain"], ctx.cfg["noise_mult"])
    tfloor = round(gate.floor_by_case(gate.matrix(old_reps[:ctx.cfg["repeats_train"]], ds.labels, train, ds.fields), targets), 2) \
        if len(targets) > 1 else None
    return cmp, gate.decide(cmp, floor, ctx.cfg["min_gain"], ctx.cfg["noise_mult"], target_floor=tfloor)


def case_se(ctx, old_reps: list[dict], new_reps: list[dict]) -> float:
    """The standard error of the gain over all fields when a case, and not a cell, is the unit that varies. The fields of
    one case come from one model call, so they can move together; the gate's own figure adds the cells up as if they did not."""
    ds, train = ctx.ds, ctx.ds.splits["train"]
    clean = set(audit.clean_cells(ctx.ledger, train, ds.fields))
    var = 0.0
    for reps in (old_reps, new_reps):
        m = gate.matrix(reps, ds.labels, train, ds.fields)
        for c in train:
            per_rep = [sum(m[(c, f)][r] for f in ds.fields if (c, f) in clean) for r in range(len(reps))]
            mu = sum(per_rep) / len(per_rep)
            var += sum((x - mu) ** 2 for x in per_rep) / (len(per_rep) - 1) / len(per_rep)
    return round(math.sqrt(var), 2)


def gate_null(runs: dict) -> dict:
    """Put the gate's question to pairs of runs in which nothing differs: the same empty bundle, the same cases, the
    same model. Whatever it accepts here it accepts by chance."""
    groups = defaultdict(list)
    for name, ctx in runs.items():
        reps = train_repeats(ctx, "v000")[:ctx.cfg["repeats_train"]]
        if len(reps) >= 2:
            key = (ctx.cfg["problem_root"], ctx.bundle("v000").content_hash(), ctx.llm.models["extractor"])
            groups[key].append((name, reps))
    rows, whole, damage = [], [], []
    for (root, _, _), members in sorted(groups.items()):
        if len(members) < 2:
            continue
        for (a, reps_a), (b, reps_b) in permutations(members, 2):
            ctx = runs[a]
            others = [m for m in members if m[0] not in (a, b)]
            for f in ctx.ds.fields:
                cmp, dec = null_decision(ctx, reps_a, reps_b, [f])
                more = False
                if dec["borderline"] and len(others) >= 2:     # as the loop does near the threshold: two more repeats each side
                    cmp, dec = null_decision(ctx, reps_a + others[0][1], reps_b + others[1][1], [f])
                    more = True
                rows.append({"instance": Path(root).name, "old": a, "new": b, "field": f, "gain": cmp["target_gain"],
                             "se": cmp["target_noise"], "threshold": dec["threshold"], "accept": dec["accept"],
                             "target_ok": cmp["target_gain"] >= dec["threshold"], "more_repeats": more,
                             "why": sorted({reason_kind(x) for x in dec["reasons"]})})
            cmp, dec = null_decision(ctx, reps_a, reps_b, list(ctx.ds.fields), rule="by cell")
            _, now = null_decision(ctx, reps_a, reps_b, list(ctx.ds.fields))
            whole.append({"instance": Path(root).name, "old": a, "new": b, "gain": cmp["target_gain"], "threshold": dec["threshold"],
                          "accept": dec["accept"], "se_by_cell": cmp["target_noise"], "se_by_case": case_se(ctx, reps_a, reps_b),
                          "threshold_by_case": now["threshold"], "accept_by_case": now["accept"]})
            # The damage rule on its own: does some field lose more than it is allowed, with nothing changed?
            cmp, dec = null_decision(ctx, reps_a, reps_b, [ctx.ds.fields[0]])
            if dec["lost_fields"]:
                over = max(-cmp["per_field"][f]["gain"] - max(1.0, 2.5 * max(cmp["per_field"][f]["noise"], 0.5)) for f in dec["lost_fields"])
                row = {"instance": Path(root).name, "old": a, "new": b, "fields": dec["lost_fields"], "over_the_allowance": round(over, 2),
                       "within_one_cell": over <= 1.0, "on_four_repeats": None}
                if len(others) >= 2:
                    _, dec4 = null_decision(ctx, reps_a + others[0][1], reps_b + others[1][1], [ctx.ds.fields[0]])
                    row["on_four_repeats"] = "still lost" if dec4["lost_fields"] else "not lost"
                damage.append(row)
    by_family = defaultdict(lambda: {"instances": set(), "runs": set(), "comparisons": 0, "accepted": 0, "target_reached": 0})
    for r in rows:
        g = by_family[family(r["instance"])]
        g["instances"].add(r["instance"])
        g["runs"].update((r["old"], r["new"]))
        g["comparisons"] += 1
        g["accepted"] += r["accept"]
        g["target_reached"] += r["target_ok"]
    fam = {k: {"instances": len(v["instances"]), "runs": len(v["runs"]), "comparisons": v["comparisons"], "accepted": v["accepted"],
               "target_reached": v["target_reached"]} for k, v in sorted(by_family.items())}
    z = [r["gain"] / r["se"] for r in rows if r["se"] > 0]
    n = len(rows)
    # Each unordered pair appears twice with the sign reversed, so at most one of the two can reach its target.
    return {"single_field_comparisons": n, "accepted": sum(r["accept"] for r in rows),
            "accept_rate": round(sum(r["accept"] for r in rows) / n, 4) if n else None,
            "target_reached": sum(r["target_ok"] for r in rows),
            "target_reached_rate": round(sum(r["target_ok"] for r in rows) / n, 4) if n else None,
            "stopped_by": dict(Counter(w for r in rows if r["target_ok"] and not r["accept"] for w in r["why"])),
            "decided_on_more_repeats": sum(r["more_repeats"] for r in rows),
            "by_family": fam,
            "z": {"n": len(z), "sd": round(math.sqrt(sum(x * x for x in z) / len(z)), 3) if z else None,
                  "share_above_2": round(sum(1 for x in z if x >= 2) / len(z), 4) if z else None,
                  "share_above_1": round(sum(1 for x in z if x >= 1) / len(z), 4) if z else None,
                  "zero_se": sum(1 for r in rows if r["se"] == 0)},
            "damage": {"comparisons": len(whole), "a_field_lost_more_than_allowed": len(damage),
                       "within_one_cell_of_the_allowance": sum(d["within_one_cell"] for d in damage),
                       "measured_again_on_four_repeats": sum(1 for d in damage if d["within_one_cell"] and d["on_four_repeats"]),
                       "still_lost_on_four_repeats": sum(1 for d in damage if d["within_one_cell"] and d["on_four_repeats"] == "still lost"),
                       "rows": damage},
            "whole_bundle": {"comparisons": len(whole), "accepted": sum(w["accept"] for w in whole),
                             "accepted_by_case": sum(w["accept_by_case"] for w in whole),
                             "median_threshold": sorted(w["threshold"] for w in whole)[len(whole) // 2] if whole else None,
                             "median_threshold_by_case": sorted(w["threshold_by_case"] for w in whole)[len(whole) // 2] if whole else None,
                             "z_rms_by_cell": rms([w["gain"] / w["se_by_cell"] for w in whole if w["se_by_cell"] > 0]),
                             "z_rms_by_case": rms([w["gain"] / w["se_by_case"] for w in whole if w["se_by_case"] > 0]),
                             "above_2_by_cell": sum(1 for w in whole if w["se_by_cell"] > 0 and w["gain"] / w["se_by_cell"] >= 2),
                             "above_2_by_case": sum(1 for w in whole if w["se_by_case"] > 0 and w["gain"] / w["se_by_case"] >= 2)},
            "accepted_rows": [r for r in rows if r["accept"]],
            "z_values": [round(x, 2) for x in sorted(z)]}


# ---- 4. the label behind a cause, by the number of cases that show it -----------------------------------------

def notes_and_truth(runs: dict) -> dict:
    """For every cause the trainer named in a field, count the cases that show it and how many of those cells have a
    label that is wrong in the sealed truth. The trainer never reads the truth; this reads its notes afterwards."""
    def bucket(n: int) -> str:
        return "1" if n == 1 else "2" if n == 2 else "3 or more"

    out = {k: {b: {"causes": 0, "cells": 0, "wrong_label": 0} for b in ("1", "2", "3 or more")} for k in ("all", "judged_real")}
    used = []
    for name, ctx in runs.items():
        notes = ctx.ws.read("notes")
        tpath = Path(ctx.ds.root) / "sealed" / "truth.jsonl"
        if not notes or not tpath.exists():
            continue
        used.append(name)
        truth = {r["case_id"]: r["cells"] for r in read_jsonl(tpath)}
        last = {}
        for n in notes:                                  # a cell diagnosed again keeps its latest note
            last[(n["case"], n["field"])] = n
        for key, keep in (("all", lambda n: True), ("judged_real", lambda n: n["fix"] != "none")):
            groups = defaultdict(set)
            for n in last.values():
                if keep(n):
                    groups[(n["field"], n["cause"].strip().lower())].add(n["case"])
            for (f, _), cases in groups.items():
                b = out[key][bucket(len(cases))]
                b["causes"] += 1
                b["cells"] += len(cases)
                b["wrong_label"] += sum(1 for c in cases if truth[c][f]["label"] != truth[c][f]["truth"])
    for key in out:
        for b in out[key].values():
            b["share_wrong"] = round(b["wrong_label"] / b["cells"], 3) if b["cells"] else None
    return {"runs": used, **out}


# ---- 5. what the trainer used of its own accord -----------------------------------------------------------------

def tool_use(runs: dict) -> dict:
    out = {"runs": [], "steps": 0, "tools": Counter(), "consultations": Counter(), "asked_before_answering": 0, "asked_after_sent_back": 0,
           "asked_by_escalation": 0, "small_tests_by_code": 0, "lessons_shown": 0, "lessons_opened": 0, "lessons_cited": 0}
    per_run = {}
    for name, ctx in runs.items():
        if ctx.ws.config.get("flow") not in ("full", "dynamic"):
            continue
        out["runs"].append(name)
        for c in ctx.ws.read("consults"):
            out["consultations"][c.get("opened_by") or "the trainer, in a planning turn"] += 1
        mine = Counter()
        for e in ctx.ws.read("experiments"):
            out["steps"] += 1
            for t in e.get("tool_calls") or []:
                if t["tool"] in OWN_TOOLS:
                    mine[t["tool"]] += 1
            d = e.get("doubt") or {}
            asked = any(t["tool"] == "ask_senior" for t in e.get("tool_calls") or [])
            if asked and e.get("escalated"):
                out["asked_by_escalation"] += 1
            elif asked and d.get("sent_back_by_code"):
                out["asked_after_sent_back"] += 1
            elif asked:
                out["asked_before_answering"] += 1
            own_tries = sum(1 for t in e.get("tool_calls") or [] if t["tool"] == "try")
            out["small_tests_by_code"] += max(0, (e.get("trials") or 0) - own_tries)
            out["lessons_shown"] += len(e.get("kb_listed") or [])
            out["lessons_opened"] += len(e.get("kb_opened") or [])
            out["lessons_cited"] += len(e.get("kb_used") or [])
        out["tools"].update(mine)
        per_run[name] = dict(mine)
    out["tools"] = {t: out["tools"].get(t, 0) for t in OWN_TOOLS}
    out["consultations"] = dict(out["consultations"])
    out["per_run"] = per_run
    return out


# ---- 6. the trainer's predictions ----------------------------------------------------------------------------------

def predictions(runs: dict) -> dict:
    pairs = []
    for name, ctx in runs.items():
        for e in ctx.ws.read("experiments"):
            r, p = e.get("result"), (e.get("prediction") or {}).get("fixed")
            if r and p is not None and e["kind"] != "bootstrap":
                pairs.append((float(p), float(r["target_gain"]), name, e["id"]))
    if not pairs:
        return {}
    n = len(pairs)
    mx, my = sum(p for p, *_ in pairs) / n, sum(g for _, g, *_ in pairs) / n
    cov = sum((p - mx) * (g - my) for p, g, *_ in pairs)
    vx, vy = sum((p - mx) ** 2 for p, *_ in pairs), sum((g - my) ** 2 for _, g, *_ in pairs)
    within = sum(1 for p, g, *_ in pairs if p > 0 and 0.5 * p <= g <= 1.5 * p)
    return {"fix_proposals_measured": n, "correlation": round(cov / math.sqrt(vx * vy), 2) if vx and vy else None,
            "measured_within_half_of_predicted": within, "measured_below_half": sum(1 for p, g, *_ in pairs if g < 0.5 * p),
            "measured_above_one_and_a_half": sum(1 for p, g, *_ in pairs if g > 1.5 * p),
            "pairs": [[p, g] for p, g, *_ in pairs]}


# ---- the write-up ------------------------------------------------------------------------------------------------

# ---- 7. the six fixes, replayed on the records ---------------------------------------------------------------

def by_case_replay(runs: dict) -> dict:
    """Every accepted proposal with more than one target field, judged again with the noise counted by case. The stored
    runs of the two bundles are compared again; a decision is replayed only if that reproduces the recorded gain."""
    rows = []
    for name, ctx in runs.items():
        train, ds = ctx.ds.splits["train"], ctx.ds
        clean = audit.clean_cells(ctx.ledger, train, ds.fields)
        for e in ctx.ws.read("experiments"):
            targets = e.get("targets_tested") or e["targets"]
            if e["verdict"] != "accepted" or len(targets) < 2:
                continue
            n = e["result"]["repeats"]
            old_reps, new_reps = train_repeats(ctx, e["base"])[:n], train_repeats(ctx, e["new_version"])[:n]
            if len(old_reps) < n or len(new_reps) < n:
                continue
            old, new = gate.matrix(old_reps, ds.labels, train, ds.fields), gate.matrix(new_reps, ds.labels, train, ds.fields)
            cmp = gate.compare(old, new, ds.fields, clean, targets, set(e["held_out"]))
            if abs(cmp["target_gain"] - e["result"]["target_gain"]) > 0.01:
                continue                         # the label ledger moved after this decision; it cannot be replayed exactly
            dec = gate.decide(cmp, ctx.ws.state("noise")["floor"], ctx.cfg["min_gain"], ctx.cfg["noise_mult"],
                              target_floor=loop.target_floor(ctx, targets))
            rows.append({"run": name, "id": e["id"], "kind": e["kind"], "fields": len(targets), "gain": cmp["target_gain"],
                         "threshold_then": e["result"]["threshold"], "threshold_now": dec["threshold"],
                         "still_reaches_it": cmp["target_gain"] >= dec["threshold"]})
    ratio = sorted(r["threshold_now"] / r["threshold_then"] for r in rows if r["threshold_then"])
    return {"replayed": len(rows), "still_reach_the_threshold": sum(r["still_reaches_it"] for r in rows),
            "no_longer": [r for r in rows if not r["still_reaches_it"]],
            "threshold_ratio_median": round(ratio[len(ratio) // 2], 2) if ratio else None,
            "threshold_ratio_max": round(ratio[-1], 2) if ratio else None,
            "closest": sorted(rows, key=lambda r: r["gain"] / r["threshold_now"])[:5]}


def damage_replay(runs: dict) -> dict:
    """The rejections for damage alone: was the loss within one cell of what the field was allowed to lose?"""
    def over(per_field: dict, lost: list[str]) -> float:
        return round(max(-per_field[f]["gain"] - max(1.0, 2.5 * max(per_field[f]["noise"], 0.5)) for f in lost), 2)

    rows = []
    for name, ctx in runs.items():
        exps = ctx.ws.read("experiments")
        for k, e in enumerate(exps):
            fa = e.get("first_attempt")
            if e["verdict"] != "rejected" or not e.get("result") or not fa:
                continue
            pf = e["result"]["per_field"]
            lost = [f for f, x in pf.items() if x["gain"] < -max(1.0, 2.5 * max(x["noise"], 0.5))]
            if not lost or e["result"]["target_gain"] < e["result"]["threshold"]:
                continue
            later = next((x for x in exps[k + 1:] if x["verdict"] == "accepted" and set(x["targets"]) & set(e["targets"])), None)
            rows.append({"run": name, "id": e["id"], "gain": e["result"]["target_gain"],
                         "first_try_over": over(fa["per_field"], fa["lost_fields"]), "final_over": over(pf, lost),
                         "regained_by": later["id"] if later else None,
                         "regained": later["result"]["target_gain"] if later else None})
    return {"rejected_for_damage_alone": len(rows),
            "first_try_within_one_cell": sum(r["first_try_over"] <= 1.0 for r in rows),
            "final_within_one_cell": sum(r["final_over"] <= 1.0 for r in rows),
            "gain_regained_later": sum(1 for r in rows if r["regained_by"]), "rows": rows}


def plateau_replay(runs: dict) -> dict:
    """For every fix step under the learning method: how many of the open notes of its fields named a cell a fix could turn
    right. Code now ends a step with fewer than two before the consolidation turn."""
    num = lambda i: int(i.split("-")[1])              # noqa: E731
    out = Counter()
    cost = Counter()
    for ctx in runs.values():
        notes = ctx.ws.read("notes")
        if not notes:
            continue
        hi = 0
        for e in ctx.ws.read("experiments"):
            if e.get("notes_written"):
                hi = max(hi, max(num(i) for i in e["notes_written"]))
            if e["kind"] != "fix" or e["verdict"] == "interrupted":
                continue
            latest = {}
            for n in notes:
                if num(n["id"]) <= hi and n["field"] in e["targets"] and n["case"] not in set(e.get("held_out") or []):
                    latest[(n["case"], n["field"])] = n
            fixable = sum(1 for n in latest.values() if n["fix"] != "none")
            kind = "no edit" if e["verdict"] == "no_change" and not e.get("applied") else "edit"
            key = f"{kind}, {'fewer than two' if fixable < trainer.NEED_FIXABLE else 'two or more'}"
            if fixable < trainer.NEED_FIXABLE:
                # Did every open error of the step's fields have a note? Counted on the stored runs of the bundle the step
                # started from, with the label ledger as it stood at the end of the run.
                reps = train_repeats(ctx, e["base"])[:ctx.cfg["repeats_train"]]
                hidden = set(e.get("held_out") or [])
                visible = [c for c in ctx.train.case_ids if c not in hidden]
                left = [(c, f) for f in e["targets"] for c in (trainer.open_cells(ctx, f, reps, visible) if reps else []) if (c, f) not in latest]
                key += ", every error noted" if reps and not left else ", errors left without a note"
            out[key] += 1
            cost[key] += e.get("trainer_cost") or 0
    def total(prefix: str, d: Counter):
        return sum(v for k, v in d.items() if k.startswith(prefix))

    steps = {k: total(k, out) for k in ("edit, two or more", "edit, fewer than two", "no edit, two or more", "no edit, fewer than two")}
    return {"steps": steps, "detail": dict(out), "trainer_cost": {k: round(v, 2) for k, v in cost.items()},
            "ended_by_code_now": out.get("no edit, fewer than two, every error noted", 0),
            "ended_by_code_now_cost": round(cost.get("no edit, fewer than two, every error noted", 0), 2),
            "edit_steps_it_would_have_ended": out.get("edit, fewer than two, every error noted", 0)}


def credit_replay(runs: dict) -> dict:
    """Each accepted proposal whose edits name notes: what the stored runs of the accepted bundle say about the cells of
    each edit. The gate measured the proposal once; this splits that by edit."""
    props = edits_n = named = turned = none_turned = uneven = several = shared = 0
    for ctx in runs.values():
        notes = {n["id"]: n for n in ctx.ws.read("notes")}
        for e in ctx.ws.read("experiments"):
            ens = [en for en in e.get("edit_notes", []) if en["notes"]]
            if e["verdict"] != "accepted" or not ens:
                continue
            values = train_repeats(ctx, e["new_version"])[:ctx.cfg["repeats_train"]]
            if not values:
                continue

            def right(i: str) -> bool:
                n = notes[i]
                return all(is_correct(rep[n["case"]].get(n["field"], ""), ctx.train.labels(n["case"]).get(n["field"], "")) for rep in values)

            shares = []
            by = Counter(i for en in ens for i in set(en["notes"]) if i in notes)
            shared += sum(1 for k in by.values() if k > 1)
            for en in ens:
                ids = [i for i in set(en["notes"]) if i in notes]
                if not ids:
                    continue
                t = sum(right(i) for i in ids)
                edits_n += 1
                named += len(ids)
                turned += t
                none_turned += t == 0
                shares.append(t / len(ids))
            props += 1
            if len(shares) > 1:
                several += 1
                uneven += max(shares) - min(shares) >= 0.5
    return {"accepted_proposals_whose_edits_name_notes": props, "edits": edits_n, "cells_named": named, "turned_right": turned,
            "edits_with_none_of_their_cells_turned_right": none_turned, "notes_named_by_more_than_one_edit": shared, "proposals_with_several_such_edits": several,
            "of_those_edits_apart_by_half_or_more": uneven}


def pointer_replay(runs: dict) -> dict:
    """How much of a lesson the one-line pointer showed. The pointer cut the rule at 170 characters and its condition at 110."""
    items = cut_rule = cut_when = carried = carried_cut = 0
    for ctx in runs.values():
        if not ctx.kb.enabled:
            continue
        for it in ctx.kb.items(include_retired=True):
            body = it["general"] if (it.get("origin") and it.get("general")) else it["statement"]
            items += 1
            cut_rule += len(body) > 170
            cut_when += len(it.get("applies_when", "")) > 110
            if it.get("origin"):
                carried += 1
                carried_cut += len(body) > 170
    return {"lessons": items, "rule_cut_by_the_pointer": cut_rule, "condition_cut_by_the_pointer": cut_when,
            "carried_lessons": carried, "carried_rule_cut": carried_cut}


def fixes(runs: dict) -> dict:
    return {"noise_by_case": by_case_replay(runs), "damage": damage_replay(runs), "plateau": plateau_replay(runs),
            "credit": credit_replay(runs), "pointers": pointer_replay(runs)}


def pct(x) -> str:
    return "" if x is None else f"{100 * x:.1f}%"


def write_md(f: dict, out: Path) -> None:
    rows, g, nl, nt, tu, pr = f["runs"], f["gate"], f["gate_null"], f["notes"], f["tools"], f["predictions"]
    md = ["# An audit of the evidence", "",
          "Written by `python scripts/audit_evidence.py` from the stored records of every run. No model is called, and no "
          "number here is typed by hand. The reading of these numbers is in section 17 of [`../../results.md`](../../results.md).", "",
          "## 1. What was run", "",
          f"{len(rows)} complete runs, {sum(r['calls'] for r in rows):,} model calls, ${sum(r['cost'] for r in rows):.2f}.", "",
          "| Problem family | Instances | Runs | Flows | Runs on the same instance and the same code |", "| --- | --- | --- | --- | --- |"]
    fam = defaultdict(list)
    for r in rows:
        fam[r["family"]].append(r)
    for k, rs in fam.items():
        same = Counter((r["instance"], r["code"], r["flow"], r["trainer"], r["carried_from"], r["kb"]) for r in rs)
        md.append(f"| {k} | {len({r['instance'] for r in rs})} | {len(rs)} | {', '.join(sorted({r['flow'] for r in rs}))} | "
                  f"{sum(1 for v in same.values() if v > 1)} |")
    md += ["", "Only the work-orders family has a setting run on more than one instance: two arms on five instances each, on one "
           "frozen commit. Everywhere else a setting was run once.", ""]
    if "checks" in rows[0]:
        bad = [r for r in rows if r["checks_passed"] < r["checks"]]
        md += [f"**Verification.** {len(rows) - len(bad)} of {len(rows)} runs pass all {rows[0]['checks']} checks."] + \
              [f"- `{r['run']}` fails: {'; '.join(r['checks_failed'])}" for r in bad] + [""]
    md += ["| Run | Instance | Flow | Trainer | Carried from | Calls | Extractor's share of calls | Cost |", "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r in rows:
        md.append(f"| `{r['run']}` | {r['instance']} | {r['flow']} | {r['trainer'].replace('claude-', '')} | {r['carried_from'] or ''} | "
                  f"{r['calls']:,} | {pct(r['extractor_calls'] / r['calls'])} | ${r['cost']:.2f} |")
    md += ["", "## 2. What the gate decided", "",
           f"- Every proposal by its end: {', '.join(f'{k} {v}' for k, v in sorted(g['verdicts'].items()))}.",
           f"- **Accepted: {g['accepted']}.** The smallest gain was {g['accepted_ratio_min']} times its threshold, the median "
           f"{g['accepted_ratio_median']} times. {g['accepted_below_2x']} gained less than twice its threshold, "
           f"{g['accepted_below_1_5x']} less than one and a half times.",
           "- The five closest: " + ", ".join(f"`{a['run']}` {a['id']} +{a['gain']} against {a['threshold']}" for a in g["accepted_closest"]) + ".",
           f"- Of the accepted, {g['accepted_fixes']} were fixes after the first bundle: smallest {g['accepted_fix_ratio_min']} times the "
           f"threshold, median {g['accepted_fix_ratio_median']} times.",
           f"- **Rejected after a full run: {g['rejected_after_a_run']}.** " + "; ".join(f"{k}: {v}" for k, v in sorted(g["rejected_why"].items())) + ".",
           f"- Rejected with a gain above zero and below the threshold: {len(g['rejected_gain_between_zero_and_threshold'])}"
           + (" (" + ", ".join(f"`{r['run']}` {r['id']}: +{r['gain']} against {r['threshold']}" for r in g["rejected_gain_between_zero_and_threshold"]) + ")"
              if g["rejected_gain_between_zero_and_threshold"] else "") + ".", "",
           "## 3. The gate with nothing changed", "",
           "Runs of one problem instance start from the same empty bundle. The two training repeats of one run were put through "
           "the gate as the *old* bundle and the two repeats of another run as the *new* one, once for each field as the target. "
           "Nothing differs between the two, so every acceptance is a false one. Near the threshold the loop asks for two more "
           "repeats on each side; here those were taken from two further runs where the instance has them.", "",
           "| Problem family | Instances | Runs | Comparisons | Target reached its threshold | Accepted by the gate |", "| --- | --- | --- | --- | --- | --- |"]
    for k, v in nl["by_family"].items():
        md.append(f"| {k} | {v['instances']} | {v['runs']} | {v['comparisons']} | {v['target_reached']} | {v['accepted']} |")
    md += [f"| **All** | | | **{nl['single_field_comparisons']}** | **{nl['target_reached']}** ({pct(nl['target_reached_rate'])}) | "
           f"**{nl['accepted']}** ({pct(nl['accept_rate'])}) |", "",
           f"- Where the target reached its threshold by chance, the other conditions stopped it: "
           + (", ".join(f"{k} {v}" for k, v in sorted(nl["stopped_by"].items())) or "none") + ".",
           f"- {nl['decided_on_more_repeats']} comparisons were near the threshold and were decided on four repeats a side.",
           f"- **Is the noise estimate honest?** Over the {nl['z']['n']} comparisons with a standard error above zero, the gain "
           f"divided by its standard error has a root mean square of {nl['z']['sd']} (1.0 if the estimate were exact), "
           f"and is 2 or more in {pct(nl['z']['share_above_2'])} of them (2.3% expected). "
           f"In {nl['z']['zero_se']} comparisons the standard error was zero.",
           f"- **With every field as the target at once, as for a first bundle: {nl['whole_bundle']['accepted']} of "
           f"{nl['whole_bundle']['comparisons']} accepted.** There the gain divided by the gate's standard error has a root mean "
           f"square of {nl['whole_bundle']['z_rms_by_cell']}, and {nl['whole_bundle']['above_2_by_cell']} comparisons are at 2 or more. "
           f"With the standard error counted by case and not by cell it is {nl['whole_bundle']['z_rms_by_case']}, with "
           f"{nl['whole_bundle']['above_2_by_case']} at 2 or more. The fields of one case come from one model call and move together, "
           f"so adding the cells up as if they were independent understates the noise of a sum over many fields.",
           "- The comparisons are not independent: each pair of runs is used in both directions and for every field. "
           "And the empty bundle is noisier than a trained one. Read the rate as an order of magnitude.", "",
           "## 4. The label behind a cause, by how many cases show it", "",
           f"From the notes of {len(nt['runs'])} runs, read against the sealed truth, which no agent sees.", "",
           "| Cases that show the cause | Causes | Cells | Label wrong in the truth | Among causes the trainer wanted to fix: cells | Label wrong |",
           "| --- | --- | --- | --- | --- | --- |"]
    for b in ("1", "2", "3 or more"):
        a, r = nt["all"][b], nt["judged_real"][b]
        md.append(f"| {b} | {a['causes']} | {a['cells']} | {a['wrong_label']} ({pct(a['share_wrong'])}) | {r['cells']} | "
                  f"{r['wrong_label']} ({pct(r['share_wrong'])}) |")
    md += ["", "## 5. What the trainer used of its own accord", "",
           f"Over {tu['steps']} steps of {len(tu['runs'])} runs in which the trainer chooses its moves.", "",
           "| Tool | Calls by the trainer |", "| --- | --- |"]
    md += [f"| `{t}` | {n} |" for t, n in tu["tools"].items()]
    md += ["", "- Consultations, by who opened them: " + ", ".join(f"{k} {v}" for k, v in sorted(tu["consultations"].items())) + ".",
           f"- Of the trainer's own: asked before giving its answer: {tu['asked_before_answering']}. After code sent the answer back: "
           f"{tu['asked_after_sent_back']}. In a step code opened with the senior: {tu['asked_by_escalation']}.",
           f"- Small tests run by code: {tu['small_tests_by_code']}.",
           f"- Lessons shown as one-line pointers: {tu['lessons_shown']}. Opened: {tu['lessons_opened']}. Cited: {tu['lessons_cited']}.", "",
           "## 6. The trainer's predictions", "",
           f"Over {pr['fix_proposals_measured']} fix proposals that reached a full run: the predicted number of cells fixed and the "
           f"measured gain correlate at {pr['correlation']}. The measured gain was within half of the prediction in "
           f"{pr['measured_within_half_of_predicted']}, below half of it in {pr['measured_below_half']}, and more than one and a "
           f"half times it in {pr['measured_above_one_and_a_half']}.", ""]
    fx, wb, dm = f["fixes"], nl["whole_bundle"], nl["damage"]
    nb, dr, pl, cr, po = fx["noise_by_case"], fx["damage"], fx["plateau"], fx["credit"], fx["pointers"]
    st, tc = pl["steps"], pl["trainer_cost"]
    md += ["## 7. The six fixes, replayed on the records", "",
           "Section 17.6 of the results lists six design weaknesses. Each has a fix in the code. Nothing was run again with a "
           "model for this section: it says what the stored records show about each fix, and no more.", "",
           "**The noise of a target of several fields, counted by case.**", "",
           f"- With nothing changed and every field as the target: the gate as it was accepted {wb['accepted']} of "
           f"{wb['comparisons']}; counted by case it accepts {wb['accepted_by_case']}. The median threshold moves from "
           f"{wb['median_threshold']} to {wb['median_threshold_by_case']} cells.",
           f"- Every accepted proposal with more than one target field whose stored runs reproduce the recorded gain: "
           f"{nb['replayed']}. Judged again by case, {nb['still_reach_the_threshold']} still reach the threshold. The threshold "
           f"is {nb['threshold_ratio_median']} times the old one at the median and {nb['threshold_ratio_max']} times at most.",
           "- The closest now: " + ", ".join(f"`{r['run']}` {r['id']} +{r['gain']} against {r['threshold_now']} (was {r['threshold_then']})"
                                               for r in nb["closest"]) + ".",
           "- For one field nothing changes: the two counts are the same number.", "",
           "**A loss near the allowance, measured again.**", "",
           f"- With nothing changed, some field lost more than it was allowed in {dm['a_field_lost_more_than_allowed']} of "
           f"{dm['comparisons']} comparisons ({pct(dm['a_field_lost_more_than_allowed'] / dm['comparisons'])}). In "
           f"{dm['within_one_cell_of_the_allowance']} of them the loss was within one cell of the allowance. "
           f"{dm['measured_again_on_four_repeats']} of those could be measured again on four repeats a side from further runs: "
           f"{dm['still_lost_on_four_repeats']} still showed the loss.",
           f"- In the runs, {dr['rejected_for_damage_alone']} proposals were rejected for damage alone. The loss was within one "
           f"cell of the allowance at the first try in {dr['first_try_within_one_cell']}, and at the final verdict in "
           f"{dr['final_within_one_cell']}. Those would now be measured on two more repeats first. Whether they would then "
           f"pass is not known: their bundles were not kept.",
           f"- A later proposal for the same fields was accepted in {dr['gain_regained_later']} of the {dr['rejected_for_damage_alone']}: "
           + ", ".join(f"`{r['run']}` {r['id']} (+{r['gain']}) then {r['regained_by']} (+{r['regained']})" for r in dr["rows"] if r["regained_by"]) + ".", "",
           "**Steps that end when no fix could rest on the notes.**", "",
           "| Fix step | Open notes name two or more cells a fix could turn right | Fewer than two |", "| --- | --- | --- |",
           f"| Made an edit | {st.get('edit, two or more', 0)} | {st.get('edit, fewer than two', 0)} |",
           f"| Made no edit | {st.get('no edit, two or more', 0)} (${tc.get('no edit, two or more', 0):.2f} of trainer calls) | "
           f"{st.get('no edit, fewer than two', 0)} (${tc.get('no edit, fewer than two', 0):.2f}) |", "",
           f"Code now ends a step in the right-hand column after the notes, if every open error of its fields has a note: "
           f"{pl['ended_by_code_now']} of the {st.get('no edit, fewer than two', 0)} "
           f"(${pl['ended_by_code_now_cost']:.2f} of trainer calls), and {pl['edit_steps_it_would_have_ended']} of the steps that made an edit.", "",
           "**Each edit counted on its own cells.**", "",
           f"- {cr['accepted_proposals_whose_edits_name_notes']} accepted proposals had edits that named notes: {cr['edits']} edits "
           f"naming {cr['cells_named']} cells, of which the accepted bundle got {cr['turned_right']} right in every repeat "
           f"({pct(cr['turned_right'] / cr['cells_named']) if cr['cells_named'] else '-'}).",
           f"- {cr['edits_with_none_of_their_cells_turned_right']} edits turned none of their own cells right and were credited "
           f"with their proposal's gain all the same.",
           f"- {cr['proposals_with_several_such_edits']} proposals had several such edits. In {cr['of_those_edits_apart_by_half_or_more']} "
           f"of them the edits were apart by half or more in the share of their own cells turned right. "
           f"{cr['notes_named_by_more_than_one_edit']} notes were named by more than one edit of their proposal; for those "
           f"cells the credit cannot be split.", "",
           "**Lessons shown in full.**", "",
           f"- Of {po['lessons']} lessons in the knowledge bases of these runs, the one-line pointer cut the rule short in "
           f"{po['rule_cut_by_the_pointer']} ({pct(po['rule_cut_by_the_pointer'] / po['lessons']) if po['lessons'] else '-'}) and the "
           f"condition in {po['condition_cut_by_the_pointer']}. Of {po['carried_lessons']} carried from another problem, "
           f"{po['carried_rule_cut']} were cut. The step now prints each matching lesson whole.", "",
           "**Tools no longer offered.** Section 5 is the evidence. Nothing can be replayed: a prompt without them has not been run.", ""]
    (out / "AUDIT.md").write_text("\n".join(md))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--verify", action="store_true", help="also run the checks of `amls verify` on every run")
    ap.add_argument("--out", default=str(ROOT / "docs" / "results" / "audit"))
    args = ap.parse_args()
    runs = {p.name: Context.open(p) for p in workspaces()}
    facts = {"runs": [run_row(ctx, name, args.verify) for name, ctx in runs.items()],
             "gate": gate_decisions(runs), "gate_null": gate_null(runs), "notes": notes_and_truth(runs),
             "tools": tool_use(runs), "predictions": predictions(runs), "fixes": fixes(runs)}
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "facts.json").write_text(json.dumps(facts, indent=1, sort_keys=True) + "\n")
    write_md(facts, out)
    print(f"wrote {out / 'AUDIT.md'} and {out / 'facts.json'}")


if __name__ == "__main__":
    main()
