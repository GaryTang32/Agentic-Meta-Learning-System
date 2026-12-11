"""An audit of the evidence, computed from the stored records of every run. No model is called.

It answers questions the write-up should not answer from memory:

  1. How much was run, on how many different problem instances, and which settings were repeated?
  2. How far above its threshold was every change the gate accepted, and why was each rejection made?
  3. How often does the gate accept a change when nothing changed? Runs of one problem instance start from the same
     empty bundle, so the repeats of one run can be put through the gate against the repeats of another.
  4. How often is the label wrong behind a cause that one case shows, two cases, three or more?
  5. Which of its tools did the trainer use of its own accord?
  6. How good were the trainer's predictions?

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

from amls import audit, gate, verify          # noqa: E402
from amls.context import Context              # noqa: E402
from amls.util import read_jsonl              # noqa: E402

FAMILY = {"quotes": "quotes", "shipments": "shipments", "claims": "claims"}
OWN_TOOLS = ("try", "ask_senior", "use_skill", "kb_search", "kb_open", "playbook", "trace", "graph", "patterns")


def family(root: str) -> str:
    name = Path(root).name
    return FAMILY.get(name, name.split("-")[0])


def workspaces() -> list[Path]:
    return sorted(p.parent for p in (ROOT / "runs").glob("*/config.json"))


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


def null_decision(ctx, old_reps: list[dict], new_reps: list[dict], targets: list[str]) -> tuple[dict, dict]:
    ds, train = ctx.ds, ctx.ds.splits["train"]
    old = gate.matrix(old_reps, ds.labels, train, ds.fields)
    new = gate.matrix(new_reps, ds.labels, train, ds.fields)
    clean = audit.clean_cells(ctx.ledger, train, ds.fields)
    exps = ctx.ws.read("experiments")
    held = set(exps[0].get("held_out") or []) if exps else set()
    cmp = gate.compare(old, new, ds.fields, clean, targets, held)
    return cmp, gate.decide(cmp, ctx.ws.state("noise")["floor"], ctx.cfg["min_gain"], ctx.cfg["noise_mult"])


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
    rows, whole = [], []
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
            cmp, dec = null_decision(ctx, reps_a, reps_b, list(ctx.ds.fields))
            whole.append({"instance": Path(root).name, "old": a, "new": b, "gain": cmp["target_gain"], "threshold": dec["threshold"],
                          "accept": dec["accept"], "se_by_cell": cmp["target_noise"], "se_by_case": case_se(ctx, reps_a, reps_b)})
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
            "whole_bundle": {"comparisons": len(whole), "accepted": sum(w["accept"] for w in whole),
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
    (out / "AUDIT.md").write_text("\n".join(md))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--verify", action="store_true", help="also run the checks of `amls verify` on every run")
    ap.add_argument("--out", default=str(ROOT / "docs" / "results" / "audit"))
    args = ap.parse_args()
    runs = {p.name: Context.open(p) for p in workspaces()}
    facts = {"runs": [run_row(ctx, name, args.verify) for name, ctx in runs.items()],
             "gate": gate_decisions(runs), "gate_null": gate_null(runs), "notes": notes_and_truth(runs),
             "tools": tool_use(runs), "predictions": predictions(runs)}
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "facts.json").write_text(json.dumps(facts, indent=1, sort_keys=True) + "\n")
    write_md(facts, out)
    print(f"wrote {out / 'AUDIT.md'} and {out / 'facts.json'}")


if __name__ == "__main__":
    main()
