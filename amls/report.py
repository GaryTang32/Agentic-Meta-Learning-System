"""Charts and a written summary, built from the records alone.

For synthetic problems the report may also read the sealed truth file,
which no agent ever sees, to answer two questions the labels cannot:
did code flag the labels that were planted wrong, and did the bundle
avoid fitting them?
"""
from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path

from . import gate
from .context import Context
from .scoring import is_correct
from .util import read_jsonl, write_json

# Palette: the validated default categorical order (fixed, never cycled).
C = {"blue": "#257de0", "orange": "#f47230", "aqua": "#00b894", "yellow": "#f2a600", "magenta": "#ee7fac"}
SEQ = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
INK, INK2, GRID, SURFACE = "#191919", "#666666", "#e6e6e6", "#ffffff"
KIND_COLOR = {"data": C["blue"], "extractor": C["orange"], "fixing": C["aqua"], "generalising": C["yellow"], "behaviour": C["magenta"]}


def _plt():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({
        "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
        "font.family": "DejaVu Sans", "font.size": 10, "text.color": INK, "axes.labelcolor": INK2,
        "axes.edgecolor": GRID, "xtick.color": INK2, "ytick.color": INK2, "axes.titlesize": 12,
        "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
        "legend.frameon": False, "figure.dpi": 100, "savefig.dpi": 200, "lines.linewidth": 2, "lines.markersize": 7,
        "lines.markeredgecolor": SURFACE, "lines.markeredgewidth": 1.6})
    return plt


def _pct(ax):
    from matplotlib.ticker import PercentFormatter
    ax.yaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))


# ---- numbers ------------------------------------------------------------------------------

def truth_audit(ctx) -> dict:
    """Evaluate the audit and the shipped bundle against the hidden truth (synthetic data only)."""
    ds, ws = ctx.ds, ctx.ws
    truth = {r["case_id"]: r["cells"] for r in read_jsonl(Path(ds.root) / "sealed" / "truth.jsonl")}
    ledger = ctx.ledger
    cases = ds.splits["train"] + ds.splits["val"]
    planted = {f"{c}|{f}": truth[c][f]["planted"] for c in cases for f in ds.fields}
    flagged = {k for k in planted if ledger["cells"][k]["status"] != "ok"}
    bad = {k for k, p in planted.items() if p != "none"}
    by_kind = Counter(planted[k] for k in bad)
    caught = Counter(planted[k] for k in flagged if k in bad)
    champ = ctx.champion()
    suspects = [k for k, v in ledger["cells"].items() if v.get("suspect")]
    all_truth = {f"{c}|{f}": truth[c][f] for c in truth for f in ds.fields}
    out = {"cells": len(planted), "planted": dict(by_kind), "flagged": len(flagged),
           "suspects": {"marked": len(suspects), "truly_wrong": sum(1 for k in suspects if all_truth[k]["label"] != all_truth[k]["truth"]),
                        "checked": sum(1 for v in ledger["cells"].values() if v.get("suspect_checked"))},
           "label_error_rate": round(sum(1 for c in truth for f in ds.fields if truth[c][f]["label"] != truth[c][f]["truth"])
                                     / (len(truth) * len(ds.fields)), 4),
           "flagged_planted": len(flagged & bad), "caught_by_kind": dict(caught),
           "flag_precision": round(len(flagged & bad) / len(flagged), 3) if flagged else 1.0,
           "flag_recall": round(len(flagged & bad) / len(bad), 3) if bad else 1.0,
           "shipped": champ.version}
    for split in ("train", "val", "test"):
        ids = ds.splits[split]
        reps = ctx.cfg["repeats_train"] if split == "train" else ctx.cfg["repeats_val"]
        h, mk = champ.content_hash(), ctx.llm.models["extractor"]
        have = [[ctx.runner.cache.get((h, mk, c, r)) for c in ids] for r in range(reps)]
        if any(x is None for rep in have for x in rep):
            continue
        vals = [{c: rec["values"] for c, rec in zip(ids, rep)} for rep in have]
        n = len(ids) * len(ds.fields) * reps
        vs_label = sum(is_correct(v[c].get(f, ""), ds.labels(c).get(f, "")) for v in vals for c in ids for f in ds.fields) / n
        vs_truth = sum(is_correct(v[c].get(f, ""), truth[c][f]["truth"]) for v in vals for c in ids for f in ds.fields) / n
        reachable = [(c, f) for c in ids for f in ds.fields if truth[c][f]["planted"] == "none"]
        on_reach = sum(is_correct(v[c].get(f, ""), truth[c][f]["truth"]) for v in vals for c, f in reachable) / (len(reachable) * reps)
        answerable = [(c, f) for c in ids for f in ds.fields if truth[c][f]["planted"] not in ("unsupported", "unseen_key", "missing_doc")]
        out[split] = {"vs_labels": round(vs_label, 4), "vs_truth": round(vs_truth, 4),
                      "reachable_share": round(len(reachable) / (len(ids) * len(ds.fields)), 4),
                      "answerable_share": round(len(answerable) / (len(ids) * len(ds.fields)), 4),
                      "on_reachable_cells": round(on_reach, 4)}
        if split == "train":
            corrupt = [(c, f) for c in ids for f in ds.fields if truth[c][f]["planted"] in ("corrupt", "systematic")]
            out["corrupt_cells"] = len(corrupt)
            out["corrupt_reproduced"] = sum(1 for c, f in corrupt if all(is_correct(v[c].get(f, ""), ds.labels(c).get(f, "")) for v in vals))
            out["corrupt_answered_with_truth"] = sum(1 for c, f in corrupt if all(is_correct(v[c].get(f, ""), truth[c][f]["truth"]) for v in vals))
        if split in ("val", "test"):
            by_tag: dict[str, list[bool]] = defaultdict(list)
            for v in vals:
                for c in ids:
                    for f in ds.fields:
                        cell = truth[c][f]
                        if cell["planted"] in ("unsupported", "unseen_key", "missing_doc"):
                            continue                      # no document could give these
                        right = is_correct(v[c].get(f, ""), cell["truth"])
                        for tag_ in cell.get("scenario", []):
                            by_tag[tag_].append(right)
                        if cell["planted"] in ("corrupt", "systematic"):
                            by_tag[f"label {cell['planted']}"].append(right)
            out[split]["by_scenario"] = {k: {"cells": len(x) // reps, "vs_truth": round(sum(x) / len(x), 4)} for k, x in sorted(by_tag.items())}
            # What becomes of each kind of label: counted over cells and repeats, then divided by the repeats.
            fate: dict[str, float] = defaultdict(float)
            for v in vals:
                for c in ids:
                    for f in ds.fields:
                        cell, got = truth[c][f], v[c].get(f, "")
                        right = is_correct(got, cell["truth"])
                        if cell["planted"] in ("corrupt", "systematic"):
                            kind = "label wrong"
                            end = "true value" if right else "the wrong label" if is_correct(got, ds.labels(c).get(f, "")) else "something else"
                        elif cell["planted"] in ("unsupported", "unseen_key", "missing_doc"):
                            kind, end = "no document can answer", ("true value" if right else "something else")
                        else:
                            kind, end = "label right", ("true value" if right else "something else")
                        fate[f"{kind} -> {end}"] += 1 / reps
            out[split]["fate"] = {k: round(x, 1) for k, x in sorted(fate.items())}
            wrong = [(c, f) for c in ids for f in ds.fields if truth[c][f]["planted"] in ("corrupt", "systematic")]
            out[split]["wrong_labels"] = len(wrong)
            out[split]["wrong_labels_reproduced"] = sum(1 for c, f in wrong if all(is_correct(v[c].get(f, ""), ds.labels(c).get(f, "")) for v in vals))
            code = next(f for f in ds.fields if f.endswith("_code"))
            seen = [c for c in ids if truth[c][code]["planted"] != "unseen_key"]
            unseen = [c for c in ids if truth[c][code]["planted"] == "unseen_key"]
            acc = lambda cs: round(sum(is_correct(v[c].get(code, ""), truth[c][code]["truth"]) for v in vals for c in cs) / (len(cs) * reps), 3) if cs else None
            out[split]["mapped_code_seen_keys"] = acc(seen)
            out[split]["mapped_code_unseen_keys"] = acc(unseen)
    return out


def label_fitting(ctx, version: str, split: str = "test") -> dict | None:
    """Did a bundle learn the wrong labels, or did it merely err? Needs the sealed truth. None if the runs are missing.

    Counting how often a bundle's answer equals a wrong label is fair only where a field can take many values: there,
    an ordinary mistake rarely lands on the one wrong value the label holds. In a field with two values every mistake
    on a wrongly labelled cell is the wrong label, so the count says nothing. For those fields the two error rates are
    set side by side: on cells whose label is wrong, and on cells whose label is right. A bundle that had fitted the
    noise would err far more on the first. The registered test T1 used the plain count and was misled by it."""
    ds = ctx.ds
    truth = {r["case_id"]: r["cells"] for r in read_jsonl(Path(ds.root) / "sealed" / "truth.jsonl")}
    ids, reps = ds.splits[split], ctx.cfg["repeats_val"] if split != "train" else ctx.cfg["repeats_train"]
    h, mk = ctx.bundle(version).content_hash(), ctx.llm.models["extractor"]
    runs = [[ctx.runner.cache.get((h, mk, c, r)) for c in ids] for r in range(reps)]
    if any(x is None for rep in runs for x in rep):
        return None
    values = {f: {truth[c][f]["truth"] for c in truth if truth[c][f]["truth"]} for f in ds.fields}
    two = sorted(f for f in ds.fields if len(values[f]) <= 2)
    out = {"two_valued_fields": two, "many_valued": {"wrong_labels": 0, "reproduced": 0},
           "two_valued": {"wrong_label_cells": 0, "errors_on_them": 0.0, "right_label_cells": 0, "errors_on_those": 0.0}}
    for i, c in enumerate(ids):
        for f in ds.fields:
            cell = truth[c][f]
            if cell["planted"] in ("unsupported", "unseen_key", "missing_doc"):
                continue                                  # no document could answer these
            got = [rep[i]["values"].get(f, "") for rep in runs]
            wrong_label = cell["planted"] in ("corrupt", "systematic")
            if f in two:
                err = sum(not is_correct(g, cell["truth"]) for g in got) / reps
                k = "wrong_label_cells" if wrong_label else "right_label_cells"
                out["two_valued"][k] += 1
                out["two_valued"]["errors_on_them" if wrong_label else "errors_on_those"] += err
            elif wrong_label:
                out["many_valued"]["wrong_labels"] += 1
                out["many_valued"]["reproduced"] += all(is_correct(g, cell["label"]) for g in got)
    t = out["two_valued"]
    t["error_rate_wrong_labels"] = round(t["errors_on_them"] / t["wrong_label_cells"], 4) if t["wrong_label_cells"] else None
    t["error_rate_right_labels"] = round(t["errors_on_those"] / t["right_label_cells"], 4) if t["right_label_cells"] else None
    t["errors_on_them"], t["errors_on_those"] = round(t["errors_on_them"], 1), round(t["errors_on_those"], 1)
    return out


def _method_stats(ctx, exps: list[dict]) -> dict:
    """What the learning method did: notes, the evidence bar, test runs, extraction groups, lessons by author, the senior's record."""
    ws = ctx.ws
    notes, status = ws.read("notes"), ws.state("note_status", {})
    consults = ws.read("consults")
    items = ctx.kb.items(include_retired=True)
    followed = []
    for c in consults:
        e = next((x for x in exps if c["id"] in x.get("consults", [])), None)
        if c.get("direction") and e:
            followed.append({"consult": c["id"], "prediction": c.get("prediction", "")[:120], "experiment": e["id"], "verdict": e["verdict"],
                             "gain": (e.get("result") or {}).get("target_gain")})
    return {"notes": len(notes), "notes_by_fix": dict(Counter(n["fix"] for n in notes)),
            "notes_by_status": dict(Counter(status.get(n["id"], "open") for n in notes)),
            "edits_dropped_below_the_bar": sum(1 for e in exps for d in e.get("dropped_edits", []) if "evidence bar" in d),
            "test_runs": len(ws.read("trials")),
            "test_runs_by": dict(Counter(t.get("by", "trainer") for t in ws.read("trials"))),
            "checks": {"proposals_checked": sum(1 for e in exps if e.get("checked")),
                       "found_a_problem": sum(1 for e in exps if (c := e.get("checked")) and (c.get("dropped") or c.get("violations") or c.get("broke"))),
                       "lint": sum(1 for e in exps if (e.get("checked") or {}).get("violations")),
                       "evidence_bar": sum(1 for e in exps if (e.get("checked") or {}).get("dropped")),
                       "small_test_broke_a_field": sum(1 for e in exps if (e.get("checked") or {}).get("broke")),
                       "accepted_after_a_problem": sum(1 for e in exps if (c := e.get("checked")) and (c.get("dropped") or c.get("violations") or c.get("broke"))
                                                       and e["verdict"] == "accepted")},
            "forced_escalations": sum(1 for mv in ws.read("moves") if mv.get("chosen_by") == "code" and mv.get("escalate")),
            "groups_in_shipped_bundle": len(ctx.champion().groups),
            "plan": [", ".join(g) for g in ctx.champion().groups] if len(ctx.champion().groups) > 1 else [],
            "regroupings": sum(1 for e in exps if (e.get("repair") or {}).get("regrouped") and e["verdict"] == "accepted"),
            "lessons_by_author": dict(Counter(f"{i.get('author') or 'senior'}: {i['status']}" for i in items if not i.get("origin"))),
            "consults_opened_by": dict(Counter(c.get("opened_by", "the trainer") for c in consults)),
            "blind_opinions": sum(1 for c in consults if c.get("blind_opinion")),
            "directions": sum(1 for c in consults if c.get("direction")), "directions_followed": followed,
            "escalations": sum(1 for e in exps if e.get("escalated")), "coaching": ws.state("coaching", {}).get("lines", []),
            "doubt": _doubt_stats(ctx, exps, consults), "graph": _graph_stats(ctx, exps),
            "patterns": _pattern_stats(ctx, exps)}


def _pattern_stats(ctx, exps: list[dict]) -> dict:
    """Generalising: every note of the run counted by how the answer differs from the label. For each pattern, the
    instances seen, how many cells an accepted fix turned right, what is still open, and how to read what is open."""
    from . import audit
    from .trainer import SPECIFIC, low_bar, one_offs
    notes, status = ctx.ws.read("notes"), ctx.ws.state("note_status", {})
    if not notes:
        return {}
    latest = {}
    for n in notes:                                             # one note per cell: the last one written
        latest[(n["case"], n["field"])] = n
    notes = list(latest.values())
    low = low_bar(ctx)
    accepted = {i for e in exps if e["verdict"] == "accepted" for i in e.get("notes_cited") or []}
    open_notes = [n for n in notes if status.get(n["id"], "open") != "resolved"]
    alone = one_offs(open_notes, set(), low)
    rows = []
    for r in audit.pattern_rows(notes):
        mine = [n for n in notes if n["id"] in r["notes"]]
        still = [n for n in mine if status.get(n["id"], "open") != "resolved"]
        fixable = {n["case"] for n in still if n["fix"] != "none"}
        missed = Counter(i for n in still if n["fix"] != "none" for p, inst in audit.note_patterns(n) if p == r["pattern"]
                         for i in inst.split(", ") if i)
        if not still:
            reading = "all turned right"
        elif not fixable:
            reading = "left as labels in doubt"
        elif len(fixable) < low:
            reading = f"one-off: {len(fixable)} case, left alone"
        else:
            reading = f"open: {len(fixable)} cases a fix could turn right"
        covered = Counter(i for n in mine if n["id"] in accepted for p, inst in audit.note_patterns(n) if p == r["pattern"]
                          for i in inst.split(", ") if i)
        rows.append({"field": r["field"], "pattern": r["pattern"], "specific": r["pattern"] in SPECIFIC, "cases": len(r["cases"]),
                     "instances_under_an_accepted_fix": dict(covered),
                     "instances": dict(r["instances"]), "causes": list(r["causes"]), "turned_right": len(mine) - len(still),
                     "cited_by_an_accepted_fix": sum(1 for n in mine if n["id"] in accepted), "still_open": len(still),
                     "open_fixable": len(fixable), "instances_still_open": dict(missed), "reading": reading})
    return {"rule_on": bool(ctx.flow["method"]["notes"] and ctx.flow["method"]["generalise"]), "low_bar": low, "rows": rows,
            "one_offs": alone, "one_offs_recorded": sum(len(e.get("one_offs") or []) for e in exps),
            "pooled": [{"field": r["field"], "pattern": r["pattern"], "instances": r["instances_under_an_accepted_fix"]}
                       for r in rows if r["specific"] and len(r["instances_under_an_accepted_fix"]) > 1]}


def _doubt_stats(ctx, exps: list[dict], consults: list[dict]) -> dict:
    """Asking in place of guessing: what the proposals said about their own doubt, and what became of each doubt."""
    ds = [e["doubt"] for e in exps if e.get("doubt")]
    stated = [d for d in ds if d["stated"]]
    alone = [d for d in ds if d.get("judged_alone")]
    either = [d for d in ds if d["stated"] or d.get("judged_alone")]
    return {"rule_on": bool(ctx.flow["consult"]["enabled"] and ctx.flow["consult"]["ask_when_in_doubt"]),
            "proposals": len([e for e in exps if e["kind"] == "fix"]), "stated_a_doubt": len(stated),
            "judged_alone": len(alone), "needed_the_senior": len(either),
            "asked_the_senior": sum(1 for d in either if d["asked_senior"]), "sent_back_by_code": sum(1 for d in either if d["sent_back_by_code"]),
            "no_consultation_left": sum(1 for d in either if d["no_consultation_left"]),
            "fields_settled_with_the_senior": sorted({f for e in ctx.ws.read("events") if e["type"] == "field_settled" for f in e["data"]["fields"]}),
            "still_open_at_the_end": sum(1 for d in ds if d["still_open"]),
            "consultations": len(consults), "rounds": [c["rounds"] for c in consults],
            "longest_message_chars": max((len(m["text"]) for c in consults for m in c["messages"]), default=0)}


def _graph_stats(ctx, exps: list[dict]) -> dict:
    """The journey graph of the run: its size, what the trainer wrote into it, how often the agents read it."""
    from . import graph
    if not graph.available():
        return {"available": False}
    try:
        st = graph.stats(ctx)
        journeys = ctx.ws.read("journey")
        reads = Counter(c.split()[0] for e in exps for c in e.get("graph_calls") or [])
        return {"available": True, "kept_during_the_run": bool(ctx.flow["graph"]["enabled"]), "nodes": st["nodes"], "relationships": st["relationships"],
                "engine": st["engine"], "by_table": st["by_table"], "journey_entries": len(journeys),
                "causes": st["by_table"].get("Cause", 0), "solutions": st["by_table"].get("Solution", 0),
                "rivals": st["by_table"].get("Rival", 0), "relations_between_causes": st["by_table"].get("RELATED", 0),
                "reads_by_the_trainer": dict(reads), "matrix": [r for r in graph.error_fix_matrix(ctx)],
                "mermaid": graph.mermaid(ctx, limit=14)}
    except graph.GraphError as e:
        return {"available": False, "error": str(e)}


def summary(ctx) -> dict:
    ws = ctx.ws
    exps, seals, calls = ws.read("experiments"), ws.read("seals"), ws.read("llm_calls")
    by_role = defaultdict(lambda: {"calls": 0, "cost": 0.0, "seconds": 0.0})
    for c in calls:
        r = by_role[c["role"]]
        r["calls"] += 1
        r["cost"] = round(r["cost"] + c["cost"], 4)
        r["seconds"] = round(r["seconds"] + c["seconds"], 1)
    scored = [e for e in exps if e["verdict"] in ("accepted", "rejected")]
    preds = [e for e in scored if isinstance(e["prediction"].get("fixed"), (int, float))]
    arms = {}
    for arm in ("on", "off"):
        sel = [e for e in exps if e["kind"] == "fix" and e.get("kb_arm") == arm]
        ok = [e for e in sel if e["verdict"] == "accepted"]
        arms[arm] = {"steps": len(sel), "accepted": len(ok),
                     "mean_gain_accepted": round(sum(e["result"]["target_gain"] for e in ok) / len(ok), 2) if ok else None,
                     "used_an_item": sum(1 for e in sel if e["kb_used"])}
    items = ctx.kb.items(include_retired=True)
    access = ws.read("kb_access")
    opened = {i for a in access if a["action"] == "open" for i in a["ids"]}
    used = {i for e in exps for i in e["kb_used"]}
    return {
        "problem": ctx.ds.name, "config": {k: ctx.cfg[k] for k in ("backend", "kb", "senior", "steps_per_round", "repeats_train", "repeats_val", "min_gain", "noise_mult", "seed")},
        "models": ctx.llm.models, "round0": ws.state("round0"), "noise": ws.state("noise"),
        "seals": [{k: s[k] for k in ("version", "round", "train_raw", "train_clean", "val_raw", "val_clean", "coverage", "train_flips", "cost_so_far")} for s in seals],
        "experiments": {"total": len(exps), **Counter(e["verdict"] for e in exps)},
        "flow": {"name": ctx.flow["name"], "planner": ctx.flow["round"]["planner"], "consult": ctx.flow["consult"]["enabled"],
                 "versions_run": len(ws.state("flow", {"versions": []})["versions"])},
        "moves": {f"{m['move']} by {m['chosen_by']}": n for m, n in
                  ((dict(zip(("move", "chosen_by"), k)), v) for k, v in Counter((m["move"], m["chosen_by"]) for m in ws.read("moves")).items())},
        "moves_overruled": sum(1 for m in ws.read("moves") if m.get("overruled")),
        "stop_reviews": {"n": len(ws.read("reviews")), "set_aside": sum(1 for r in ws.read("reviews") if r["set_aside"]),
                         "cost": round(sum(r["cost"] for r in ws.read("reviews")), 3),
                         "steps_ended": [e["verdict"] for e in exps if (e.get("move") or {}).get("review")]},
        "consults": {"n": len(ws.read("consults")), "rounds": sum(c["rounds"] for c in ws.read("consults")),
                     "cost": round(sum(c["cost"] for c in ws.read("consults")), 3),
                     "edits_removed": sum(c["edits_removed"] for c in ws.read("consults")),
                     "experiments_after_a_consult": sum(1 for e in exps if e.get("consults")),
                     "accepted_after_a_consult": sum(1 for e in exps if e.get("consults") and e["verdict"] == "accepted")},
        "method": _method_stats(ctx, exps),
        "rethinks": {"required": sum(1 for e in exps if e.get("rethink_required")),
                     "written": sum(1 for e in exps if e.get("rethink")),
                     "accepted_after_a_rethink": sum(1 for e in exps if e.get("rethink") and e["verdict"] == "accepted")},
        "skills_loaded": dict(Counter(n for e in exps for n in e.get("skills_used", []))),
        "repairs": {"offered": sum(1 for e in exps if e.get("repair")),
                    "accepted": sum(1 for e in exps if e.get("repair") and e["verdict"] == "accepted")},
        "prediction": {"n": len(preds), "mean_predicted_minus_measured": round(sum(e["prediction"]["fixed"] - e["result"]["fixed"] for e in preds) / len(preds), 2) if preds else None},
        "kb_arms_fix_steps": arms,
        "kb": {"items": len(items), "by_kind": dict(Counter(i["kind"] for i in items)), "by_status": dict(Counter(i["status"] for i in items)),
               "ops": dict(Counter(("applied" if o["ok"] else "rejected by code") for o in ws.read("kb_ops"))),
               "ever_opened": len(opened & {i["id"] for i in items}), "ever_cited_by_trainer": len(used),
               "found_false_by_trainer": sorted({i for e in exps for i in e.get("kb_contradicted", [])})},
        "cost": {"total": round(sum(c["cost"] for c in calls), 3), "by_role": dict(by_role), "calls": len(calls)},
        "tests": ws.read("tests"), "pointers": ws.state("pointers"),
        "ledger": {"version": ctx.ledger["version"], "status": dict(Counter(v["status"] for v in ctx.ledger["cells"].values())),
                   "support": dict(Counter(v["support"] for v in ctx.ledger["cells"].values()))},
        "bundle": ctx.champion().counts(),
    }


# ---- charts ---------------------------------------------------------------------------------

def chart_learning(ctx, out: Path, truth: dict | None) -> None:
    plt = _plt()
    seals = ctx.ws.read("seals")
    x = [s["round"] for s in seals]
    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    series = [("Validation (raw)", "val_raw", C["blue"], "o"), ("Training (raw)", "train_raw", C["orange"], "s")]
    ends = sorted((s_[key] for _, key, _, _ in series for s_ in seals[-1:]))
    for name, key, col, mk in series:
        y = [s[key] for s in seals]
        ax.plot(x, y, color=col, marker=mk, label=name)
        close = abs(ends[1] - ends[0]) < 0.05
        dy = (7 if y[-1] == ends[1] else -7) if close else 0
        ax.annotate(f"{y[-1]:.0%}", (x[-1], y[-1]), xytext=(9, dy), textcoords="offset points", va="center", color=INK, fontsize=10)
    ax.set_xlim(x[0] - 0.25, x[-1] + 0.45)
    ax.annotate(f"{seals[0]['val_raw']:.0%}", (x[0], seals[0]["val_raw"]), xytext=(0, -14), textcoords="offset points", ha="center", color=INK2, fontsize=9)
    if truth and "val" in truth:
        ceil = truth["val"]["reachable_share"]
        ax.axhline(ceil, color=INK2, linewidth=1)
        ax.annotate(f"Reachable ceiling on validation: {ceil:.0%}", (x[0], ceil), xytext=(0, 5), textcoords="offset points",
                    color=INK2, fontsize=8.5)
    ax.set_xticks(x)
    ax.set_xticklabels([f"Round {r}\n{s['version']}" for r, s in zip(x, seals)])
    ax.set_ylim(0, 1.05)
    _pct(ax)
    ax.set_title(f"Accuracy by sealed bundle · problem “{ctx.ds.name}”")
    ax.legend(loc="lower right")
    fig.tight_layout()
    fig.savefig(out / "learning_curve.png")
    plt.close(fig)


def chart_fields(ctx, out: Path) -> None:
    plt = _plt()
    from matplotlib.colors import LinearSegmentedColormap
    seals = ctx.ws.read("seals")
    fields = ctx.ds.fields
    data = [[s["fields"][f]["val_acc"] for s in seals] for f in fields]
    cmap = LinearSegmentedColormap.from_list("seq", SEQ)
    fig, ax = plt.subplots(figsize=(max(6.4, 1.8 + 1.05 * len(seals)), 0.42 * len(fields) + 1.3))
    ax.imshow(data, cmap=cmap, vmin=0, vmax=1, aspect="auto")
    ax.grid(False)
    for i in range(len(fields)):
        for j in range(len(seals)):
            v = data[i][j]
            ax.text(j, i, f"{v:.0%}", ha="center", va="center", fontsize=9, color=SURFACE if v > 0.55 else INK)
    ax.set_xticks(range(len(seals)))
    ax.set_xticklabels([f"R{s['round']} · {s['version']}" for s in seals])
    ax.set_yticks(range(len(fields)))
    ax.set_yticklabels(fields)
    ax.set_xticks([j - 0.5 for j in range(1, len(seals))], minor=True)
    ax.set_yticks([i - 0.5 for i in range(1, len(fields))], minor=True)
    ax.grid(which="minor", color=SURFACE, linewidth=2)
    ax.tick_params(which="both", length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_title("Validation accuracy by field and sealed bundle")
    fig.tight_layout()
    fig.savefig(out / "fields_heatmap.png")
    plt.close(fig)


def chart_experiments(ctx, out: Path) -> None:
    """One row per proposal: its measured gain on the target field against its noise threshold."""
    plt = _plt()
    exps = ctx.ws.read("experiments")
    if not exps:
        return
    n = len(exps)
    lo, hi = -38.0, 88.0
    fig, ax = plt.subplots(figsize=(8.2, 0.36 * n + 1.5))
    seen = set()
    for i, e in enumerate(exps):
        y = n - 1 - i
        res = e.get("result")
        if not res:
            why = {"lint_failed": "rejected by lint before any run", "no_change": "no change proposed"}.get(e["verdict"], e["verdict"])
            ax.annotate(why, (0, y), xytext=(6, 0), textcoords="offset points", va="center", fontsize=8.5, color=INK2)
            continue
        acc = e["verdict"] == "accepted"
        name = "Accepted" if acc else "Rejected by the gate"
        g = res["target_gain"]
        shown = min(max(g, lo + 6), hi - 22)
        ax.barh(y, shown, height=0.5, color=C["blue"] if acc else C["orange"], edgecolor=SURFACE, linewidth=2,
                label=name if name not in seen else None)
        seen.add(name)
        ax.plot([res["threshold"]] * 2, [y - 0.36, y + 0.36], color=INK, linewidth=1.8,
                label="Noise threshold for this change" if "t" not in seen else None)
        seen.add("t")
        off = shown != g
        rep = e.get("repair")
        note = " (bar cut short)" if off else ""
        if rep and rep.get("applied"):
            lost = ", ".join(e["first_attempt"]["lost_fields"])[:34]
            note += f" · after repair of {lost}" if acc else f" · repair of {lost} did not hold"
        ax.annotate(f"{g:+.0f}" + note, (max(shown, res["threshold"]) if shown >= 0 else shown, y),
                    xytext=(5 if shown >= 0 else -5, 0),
                    textcoords="offset points", ha="left" if shown >= 0 else "right", va="center", fontsize=8.5, color=INK)
    ax.axvline(0, color=INK2, linewidth=1)
    ax.set_yticks(range(n))
    ax.set_yticklabels([f"{e['id']} · r{e['round']} · " + ("all fields" if e["kind"] == "bootstrap" else " + ".join(e["targets"])[:40])
                        for e in reversed(exps)], fontsize=8.5)
    ax.set_xlim(lo, hi)
    ax.set_ylim(-0.7, n - 0.3)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("Gain on the target field, in clean training cells")
    ax.set_title("Every proposal, measured against its noise threshold")
    ax.legend(loc="lower right", fontsize=8.5)
    fig.tight_layout()
    fig.savefig(out / "experiments.png")
    plt.close(fig)


def chart_predictions(ctx, out: Path) -> None:
    plt = _plt()
    exps = [e for e in ctx.ws.read("experiments") if e.get("result") and isinstance(e["prediction"].get("fixed"), (int, float))]
    if len(exps) < 2:
        return
    fig, ax = plt.subplots(figsize=(4.8, 4.4))
    lim = max(max(e["prediction"]["fixed"] for e in exps), max(e["result"]["fixed"] for e in exps)) * 1.1 + 1
    ax.plot([0, lim], [0, lim], color=INK2, linewidth=1)
    ax.annotate("prediction = measurement", (lim * 0.62, lim * 0.62), xytext=(6, -12), textcoords="offset points", color=INK2, fontsize=8.5)
    for acc, col, mk, name in ((True, C["blue"], "o", "Accepted"), (False, C["orange"], "s", "Rejected by the gate")):
        sel = [e for e in exps if (e["verdict"] == "accepted") == acc]
        ax.scatter([e["prediction"]["fixed"] for e in sel], [e["result"]["fixed"] for e in sel], s=64, color=col, marker=mk,
                   edgecolor=SURFACE, linewidth=1.6, label=name, zorder=3)
    ax.set_xlabel("Cells the trainer predicted it would fix")
    ax.set_ylabel("Cells the run measured as fixed")
    ax.set_xlim(-1, lim)
    ax.set_ylim(-1, lim)
    ax.set_title("The trainer's predictions, scored by the runs")
    ax.legend(loc="upper left")
    fig.tight_layout()
    fig.savefig(out / "predictions.png")
    plt.close(fig)


def chart_kb(ctx, out: Path) -> None:
    plt = _plt()
    items = ctx.kb.items(include_retired=True)
    made = [i for i in items if not i.get("origin")]
    if not made:
        return
    rounds = sorted({s["round"] for s in ctx.ws.read("seals") if s["round"] > 0})
    kinds = [k for k in KIND_COLOR if any(i["kind"] == k for i in made)]
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    bottom = [0] * len(rounds)
    for k in kinds:
        y = [sum(1 for i in made if i["kind"] == k and i.get("created_round", 0) <= r) for r in rounds]
        ax.bar(range(len(rounds)), y, bottom=bottom, width=0.42, color=KIND_COLOR[k], edgecolor=SURFACE, linewidth=2, label=k)
        bottom = [b + v for b, v in zip(bottom, y)]
    for j, b in enumerate(bottom):
        ax.annotate(str(b), (j, b), xytext=(0, 4), textcoords="offset points", ha="center", color=INK, fontsize=10)
    ax.set_xticks(range(len(rounds)))
    ax.set_xticklabels([f"After round {r}" for r in rounds])
    ax.set_ylabel("Knowledge items written by the senior")
    ax.set_ylim(0, max(bottom) * 1.25 + 1)
    ax.yaxis.get_major_locator().set_params(integer=True)
    ax.grid(axis="x", visible=False)
    ax.set_title("Knowledge base growth, by kind")
    ax.legend(loc="upper left", ncol=3, fontsize=9)
    fig.tight_layout()
    fig.savefig(out / "kb_growth.png")
    plt.close(fig)


def chart_compare(ctxs: list, out: Path, name: str = "compare.png") -> None:
    """Validation accuracy by round for several runs of one problem.
    One panel per trainer model; colour and marker show the knowledge-base arm."""
    plt = _plt()
    style = {"on": (C["blue"], "o", "Knowledge base ON"), "off": (C["orange"], "s", "Knowledge base OFF"),
             "random": (C["aqua"], "^", "Knowledge base by coin flip")}
    trainers = []
    for c in ctxs:
        if c.llm.models["trainer"] not in trainers:
            trainers.append(c.llm.models["trainer"])
    rounds = sorted({s["round"] for c in ctxs for s in c.ws.read("seals")})
    fig, axes = plt.subplots(1, len(trainers), figsize=(max(5.9 * len(trainers) + 0.6, 7.6), 4.4), sharey=True, squeeze=False)
    seen = set()
    for ax, tr in zip(axes[0], trainers):
        ends = []
        for ctx in [c for c in ctxs if c.llm.models["trainer"] == tr]:
            col, mk, label = style[ctx.cfg["kb"]]
            seals = ctx.ws.read("seals")
            x, y = [s["round"] for s in seals], [s["val_raw"] for s in seals]
            ax.plot(x, y, color=col, marker=mk, label=label if label not in seen else None)
            seen.add(label)
            ends.append((y[-1], x[-1], Path(ctx.ws.root).name))
        # Runs that end close together cannot be labelled at the line: the names are listed beside the plot,
        # highest first, each joined to the end of its line.
        ends.sort(reverse=True)
        side, slot = rounds[-1] + 0.45, 1.0
        for y, x, nm in ends:
            slot = min(y, slot - 0.055)
            ax.annotate(f"{nm}  {y:.1%}", xy=(x, y), xytext=(side, slot), textcoords="data", va="center", color=INK, fontsize=8.5,
                        arrowprops={"arrowstyle": "-", "color": INK2, "linewidth": 0.6, "shrinkA": 2, "shrinkB": 4})
        ax.set_xticks(rounds)
        ax.set_xticklabels([f"Round {r}" for r in rounds])
        ax.set_xlim(rounds[0] - 0.2, rounds[-1] + 2.6)
        ax.set_ylim(0.4, 1.02)
        _pct(ax)
        ax.set_title(f"Trainer: {tr}")
    axes[0][0].set_ylabel("Validation accuracy (raw)")
    fig.legend(loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.01))
    fig.suptitle(f"Problem “{ctxs[0].ds.name}”: validation accuracy by round", x=0.02, ha="left", fontweight="bold", fontsize=12)
    fig.tight_layout(rect=(0, 0.06, 1, 0.95))
    fig.savefig(out / name)
    plt.close(fig)


# ---- the written summary -----------------------------------------------------------------------

def _table(head: list[str], rows: list[list]) -> str:
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "|".join([" --- "] * len(head)) + "|"]
                     + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows])


def _why(e: dict) -> str:
    """The gate's first reason, and what a repair turn did about collateral damage."""
    bits = []
    if e.get("rethink"):
        bits.append("after a written rethink")
    if e.get("consults"):
        bits.append("after asking the senior (" + ", ".join(e["consults"]) + ")")
    if e.get("repair"):
        fa = e["first_attempt"]
        lost = ", ".join(f"{f} {fa['per_field'][f]['gain']:+.1f}" for f in fa["lost_fields"])
        bits.append(f"first try gained {fa['target_gain']:+.1f} and damaged {lost}; repair: {e['repair']['outcome']}")
    if e["reasons"]:
        bits.append(e["reasons"][0][:110])
    return " · ".join(bits)


def markdown(ctx, s: dict, t: dict | None) -> str:
    ws = ctx.ws
    exps = ws.read("experiments")
    out = [f"# Run report: `{Path(ws.root).name}`", "",
           f"Problem `{s['problem']}` · backend `{s['config']['backend']}` · extractor `{s['models']['extractor']}`, "
           f"trainer `{s['models']['trainer']}`, senior `{s['models']['senior']}` · knowledge base `{s['config']['kb']}` · "
           f"flow `{s['flow']['name']}` (moves chosen by {'the trainer' if s['flow']['planner'] == 'trainer' else 'code'}, "
           f"asking the senior {'on' if s['flow']['consult'] else 'off'}).",
           "", "Built by `amls report` from the workspace records.", "",
           "## Accuracy by sealed bundle", "",
           _table(["Bundle", "Round", "Training raw", "Training clean", "Validation raw", "Validation clean", "Coverage", "Cells that flipped", "Spent so far"],
                  [[x["version"], x["round"], f"{x['train_raw']:.1%}", f"{x['train_clean']:.1%}", f"{x['val_raw']:.1%}", f"{x['val_clean']:.1%}",
                    f"{x['coverage']:.1%}", x["train_flips"], f"${x['cost_so_far']:.2f}"] for x in s["seals"]]), ""]
    if s["tests"]:
        tt = s["tests"][-1]
        out += [f"Locked test split, used {tt['use']} time(s): shipped bundle `{tt['version']}` scores **{tt['test_raw']:.1%}** raw; "
                f"the empty bundle scores {tt['test_raw_v000']:.1%}.", ""]
    r0 = s["round0"] or {}
    if r0:
        out += ["## Round 0", "",
                f"- Noise floor: {r0['baseline']['train_flips']} of {len(ctx.ds.splits['train']) * len(ctx.ds.fields)} training cells flipped between two runs of the same bundle.",
                f"- Label audit: {r0['ceiling']['explained_share']:.1%} of training labels have a path from the documents found by code "
                f"({r0['ceiling']['support']})."]
        if r0.get("model_gap"):
            g = r0["model_gap"]
            out.append(f"- Model gap on the empty bundle: the cheap extractor scores {g['val_raw_cheap']:.1%} on validation, "
                       f"a stronger extractor (`{g['stronger_extractor']}`) scores {g['val_raw_stronger']:.1%}.")
        out.append("")
    out += ["## Experiments", "",
            _table(["ID", "Round", "Step", "Target", "KB", "Fix types", "Predicted fixed", "Measured fixed / broken", "Gain", "Threshold", "Verdict", "Why"],
                   [[e["id"], e["round"], e["kind"], "all fields" if e["kind"] == "bootstrap" else ", ".join(e["targets"]), e.get("kb_arm", ""),
                     ", ".join(e["fix_types"]) or "-", e["prediction"].get("fixed"),
                     f"{e['result']['fixed']} / {e['result']['broken']}" if e.get("result") else "-",
                     f"{e['result']['target_gain']:+.1f}" if e.get("result") else "-",
                     f"{e['result']['threshold']:.1f}" if e.get("result") else "-",
                     e["verdict"] + (" after repair" if e.get("repair") and e["verdict"] == "accepted" else ""),
                     _why(e)] for e in exps]), "",
            f"Totals: {json.dumps(s['experiments'])}. Repair turns: {s['repairs']['offered']} offered, {s['repairs']['accepted']} accepted "
            f"afterwards. Rethinks after a failure: {s['rethinks']['required']} required, {s['rethinks']['written']} written, "
            f"{s['rethinks']['accepted_after_a_rethink']} of the proposals that followed passed the gate. "
            f"Skills the trainer loaded for itself: {s['skills_loaded'] or 'none'}. Mean of predicted minus measured fixes: {s['prediction']['mean_predicted_minus_measured']} "
            f"cells over {s['prediction']['n']} scored predictions.", ""]
    moves = ws.read("moves")
    if any(m["chosen_by"] in ("trainer", "senior") or m.get("overruled") for m in moves):
        out += ["## The trainer's moves", "",
                _table(["Round", "Step", "Move", "Fields", "Chosen by", "Why"],
                       [[m["round"], m["step"], m["move"], ", ".join(m["fields"]) or "-",
                         "code, overruling the trainer" if m.get("overruled") else
                         "the senior, after reviewing the trainer's stop" if m["chosen_by"] == "senior" else m["chosen_by"],
                         (f"overruled: {m['overruled']} · " if m.get("overruled") else "") + m["reason"][:140].replace("|", "/").replace("\n", " ")]
                        for m in moves]), "",
                f"{s['moves_overruled']} of {len(moves)} moves were overruled by code."
                + (f" The senior reviewed {s['stop_reviews']['n']} stop(s) and set {s['stop_reviews']['set_aside']} aside; the step(s) it "
                   f"asked for ended: {', '.join(s['stop_reviews']['steps_ended']) or '-'}. The reviews cost ${s['stop_reviews']['cost']:.2f}."
                   if s["stop_reviews"]["n"] else ""), ""]
    consults = ws.read("consults")
    if consults:
        c = s["consults"]
        out += ["## Consultations with the senior", "",
                _table(["ID", "Round", "During", "Topic", "Rounds", "Closed by", "Cost", "Proposal that followed"],
                       [[x["id"], x["round"], x["step"], x["topic"][:70].replace("|", "/"), x["rounds"], x["closed_by"], f"${x['cost']:.2f}",
                         next((f"{e['id']} {e['verdict']}" for e in exps if x["id"] in e.get("consults", [])), "-")] for x in consults]), "",
                f"{c['experiments_after_a_consult']} proposals followed a consultation; {c['accepted_after_a_consult']} of them passed the gate. "
                f"Code removed {c['edits_removed']} edit block(s) the senior wrote. Total cost of consultations: ${c['cost']:.2f}.", ""]
        state = ws.state("tutor", {}).get("state")
        if state:
            out += ["The senior's skill map of the trainer after the last consultation:", "", "```", state, "```", ""]
    m = s["method"]
    if m["notes"] or m["test_runs"] or m["groups_in_shipped_bundle"] > 1:
        out += ["## The learning method", "",
                f"- **Notes.** {m['notes']} notes, one per error cell: by suggested fix {m['notes_by_fix']}; now {m['notes_by_status']}. "
                f"Code dropped {m['edits_dropped_below_the_bar']} edit(s) whose notes came from too few cases.",
                f"- **Test runs.** {m['test_runs']} small-sample test(s): {m.get('test_runs_by') or 'none'}.",
                (f"- **Code's check before the full run.** {m['checks']['proposals_checked']} proposal(s) checked; {m['checks']['found_a_problem']} had a "
                 f"problem (lint {m['checks']['lint']}, evidence bar {m['checks']['evidence_bar']}, a field broken on the small test "
                 f"{m['checks']['small_test_broke_a_field']}) and the trainer had one turn to revise; {m['checks']['accepted_after_a_problem']} of those "
                 "were then accepted by the gate." if m.get("checks", {}).get("proposals_checked") else
                 "- **Code's check before the full run.** Not part of this run."),
                f"- **Extraction plan.** The shipped bundle fills the fields in {m['groups_in_shipped_bundle']} model call(s) per case"
                + (": " + " | ".join(m["plan"]) + f". {m['regroupings']} accepted proposal(s) separated fields after one disturbed another." if m["plan"] else "."),
                f"- **Lessons.** By author and status: {m['lessons_by_author'] or 'none'}.",
                f"- **The senior.** Consultations opened by {m['consults_opened_by'] or 'nobody'}; {m['blind_opinions']} began with its own blind diagnosis; "
                f"{m['directions']} ended with a direction; code escalated {m['escalations']} time(s), "
                f"{m.get('forced_escalations', 0)} of them without waiting for the trainer to choose the field."]
        if m["directions_followed"]:
            out += ["", _table(["Consultation", "The senior's prediction", "Experiment that followed", "Verdict", "Gain"],
                               [[d["consult"], d["prediction"].replace("|", "/").replace("\n", " "), d["experiment"], d["verdict"], d["gain"]] for d in m["directions_followed"]])]
        if m["coaching"]:
            out += ["", "Coaching notes now in the trainer's brief: " + " · ".join(m["coaching"])]
        out.append("")
    d, g = (m or {}).get("doubt") or {}, (m or {}).get("graph") or {}
    if d.get("rule_on"):
        out += ["## Asking in place of guessing", "",
                f"Every fix proposal states its doubt, or none. Two decisions go to the senior whatever it states: proposing no edit, "
                f"and leaving alone a cause that enough cases show. Of {d['proposals']} fix proposals, {d['stated_a_doubt']} stated a doubt and "
                f"{d.get('judged_alone', 0)} made such a decision; {d.get('needed_the_senior', d['stated_a_doubt'])} needed the senior in all. "
                f"{d['asked_the_senior']} of those went to the senior, {d['sent_back_by_code']} only after code sent the answer back; "
                f"{d['no_consultation_left']} could not be asked because the round's allowance was used up. "
                f"{d['still_open_at_the_end']} proposal(s) were submitted with a doubt still open. "
                f"Fields left as they are after the senior checked: {', '.join(d.get('fields_settled_with_the_senior') or []) or 'none'}.",
                f"{d['consultations']} consultation(s), rounds in each: {d['rounds'] or '-'} (limit {ctx.flow['consult']['max_rounds']}); "
                f"the longest message was {d['longest_message_chars']} characters.", ""]
    pt = (m or {}).get("patterns") or {}
    if pt.get("rows"):
        out += ["## Patterns behind the errors", "",
                "Every note of the run, counted by code by how the extractor's answer differs from the label. A pattern is the general "
                "form; the instances are what was seen. "
                + ("In this run the trainer was shown these rows before each fix and told to write the fix for the pattern, to count "
                   f"several instances together, and to leave a cause that fewer than {pt['low_bar']} open cases show."
                   if pt["rule_on"] else "This run was made before the trainer was shown these rows; they are worked out from its notes."), "",
                _table(["Field", "Pattern", "Cases", "Instances seen", "Turned right", "Still open", "Reading of what is open"],
                       [[r["field"], r["pattern"], r["cases"], ", ".join(f"{k} ×{v}" for k, v in r["instances"].items()) or "-",
                         r["turned_right"], r["still_open"],
                         r["reading"] + (" (" + ", ".join(r["instances_still_open"]) + ")" if r["instances_still_open"] and r["still_open"] else "")]
                        for r in pt["rows"][:18]]), ""]
        if pt["pooled"]:
            out += ["Accepted fixes that rest on several instances of one pattern: "
                    + "; ".join(f"`{r['field']}` {r['pattern']} ({', '.join(f'{k} ×{v}' for k, v in r['instances'].items())})" for r in pt["pooled"]) + ".", ""]
        if pt["one_offs"]:
            out += [("One-offs at the end of the run, left alone by rule" if pt["rule_on"] else "Causes that a single open case shows at the end "
                     "of the run") + f" ({len(pt['one_offs'])}): "
                    + "; ".join(f"`{o['field']}` {o['case']} {o['pattern']}" + (f" ({o['instance']})" if o["instance"] else "")
                                + f", cause \"{o['cause']}\"" for o in pt["one_offs"][:8]) + ".", ""]
    if g.get("available") and (g.get("kept_during_the_run") or g.get("journey_entries")):
        out += ["## The journey graph", "",
                f"{g['nodes']} nodes and {g['relationships']} relationships ({g['engine']}), rebuilt from the records. "
                f"The trainer wrote {g['journey_entries']} journey entr{'y' if g['journey_entries'] == 1 else 'ies'}: "
                f"{g['solutions']} solutions and {g['rivals']} rival explanations, across {g['causes']} named causes, "
                f"with {g['relations_between_causes']} link(s) between causes. "
                f"Reads of the graph by the trainer during the run: {g['reads_by_the_trainer'] or 'none'}.", ""]
        mine = [r for r in g["matrix"] if r["problem"] == ctx.ds.name]
        if mine:
            out += ["Error type against kind of fix, as the graph holds it for this run (a proposal with two kinds counts for both):", "",
                    _table(["Error type", "Kind of fix", "Tried", "Accepted", "Mean gain of the accepted"],
                           [[r["error_type"], "no edit proposed" if r["fix"] == "none" else r["fix"], r["tried"], r["accepted"],
                             f"{r['mean_gain']:+.1f}" if r["mean_gain"] is not None else ""] for r in mine]), ""]
        out += ["The journey as a graph: error types, the causes named under them, the experiments that addressed each cause, "
                "the solutions proposed, consultations and the bundle versions produced.", "", "```mermaid", g["mermaid"], "```", ""]
    out += ["## Knowledge base", "",
            f"{s['kb']['items']} items · by kind {s['kb']['by_kind']} · by status {s['kb']['by_status']} · senior operations {s['kb']['ops']}.",
            f"{s['kb']['ever_opened']} items were opened by the trainer at least once; {s['kb']['ever_cited_by_trainer']} were cited as used in a proposal; "
            f"the trainer found {len(s['kb']['found_false_by_trainer'])} false on this problem"
            + (f" ({', '.join(s['kb']['found_false_by_trainer'])})." if s['kb']['found_false_by_trainer'] else "."), ""]
    arms = s["kb_arms_fix_steps"]
    if arms["on"]["steps"] and arms["off"]["steps"]:
        out += ["Fix steps by knowledge-base arm (assigned per step by a coin flip in code):", "",
                _table(["Arm", "Fix steps", "Accepted", "Mean gain when accepted", "Steps that cited an item"],
                       [[a, v["steps"], v["accepted"], v["mean_gain_accepted"], v["used_an_item"]] for a, v in arms.items()]), ""]
    out += ["## Cost", "", _table(["Role", "Calls", "Cost", "Model time"],
                                 [[r, v["calls"], f"${v['cost']:.2f}", f"{v['seconds'] / 60:.0f} min"] for r, v in s["cost"]["by_role"].items()]),
            "", f"Total: ${s['cost']['total']:.2f} over {s['cost']['calls']} model calls.", ""]
    if t:
        out += ["## Against the hidden truth (synthetic data only; no agent sees this)", "",
                f"- Planted label problems in training and validation: {t['planted']}.",
                f"- Code flagged {t['flagged']} cells; {t['flagged_planted']} of them are planted problems "
                f"(precision {t['flag_precision']:.0%}, recall {t['flag_recall']:.0%}; caught by kind {t['caught_by_kind']})."]
        if "corrupt_cells" in t:
            out.append(f"- Of {t['corrupt_cells']} planted wrong labels in training, the shipped bundle reproduces {t['corrupt_reproduced']} "
                       f"and answers {t['corrupt_answered_with_truth']} with the true value instead.")
        for split in ("val", "test"):
            if split in t:
                v = t[split]
                out.append(f"- {split}: {v['vs_labels']:.1%} against the labels (the most an honest bundle could score is "
                           f"{v['reachable_share']:.1%}: the cells whose label is right and can be reached), "
                           f"{v['vs_truth']:.1%} against the truth (ceiling {v.get('answerable_share', 1.0):.1%}: the cells some document can answer). "
                           f"On cells with nothing planted the bundle scores {v['on_reachable_cells']:.1%}. "
                           f"Mapped code: {v['mapped_code_seen_keys']} on seen keys, {v['mapped_code_unseen_keys']} on unseen keys. "
                           f"Wrong labels in this split: {v.get('wrong_labels', 0)}, reproduced by the bundle: {v.get('wrong_labels_reproduced', 0)}.")
        sus = t.get("suspects", {})
        if sus.get("checked"):
            out.append(f"- Suspect labels: the senior checked {sus['checked']} cells blind and {sus['marked']} were marked; "
                       f"{sus['truly_wrong']} of those are truly wrong labels.")
        out.append(f"- Share of all labels that differ from the truth: {t.get('label_error_rate', 0):.1%}.")
        scen = (t.get("test") or {}).get("by_scenario")
        if scen:
            out += ["", "Accuracy against the truth on the test split, by planted scenario (cells that some document can answer):", "",
                    _table(["Scenario", "Test cells", "Right"], [[k, v["cells"], f"{v['vs_truth']:.1%}"] for k, v in scen.items()])]
        out.append("")
    return "\n".join(out)


def build(workspace: str, out_dir: str, compare: list[str] | None = None, truth: bool = True) -> str:
    ctx = Context.open(workspace)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    s = summary(ctx)
    t = truth_audit(ctx) if truth and (Path(ctx.ds.root) / "sealed" / "truth.jsonl").exists() else None
    write_json(out / "summary.json", {"summary": s, "truth_audit": t})
    chart_learning(ctx, out, t)
    chart_fields(ctx, out)
    chart_experiments(ctx, out)
    chart_predictions(ctx, out)
    chart_kb(ctx, out)
    if compare:
        chart_compare([ctx] + [Context.open(w) for w in compare], out)
    (out / "REPORT.md").write_text(markdown(ctx, s, t) + "\n", encoding="utf-8")
    if ctx.kb.enabled:
        (out / "HANDBOOK.md").write_text(ctx.kb.handbook(ctx.ds.name) + "\n", encoding="utf-8")
    return f"report written to {out}"


def compare(workspaces: list[str], out_dir: str) -> str:
    """Several runs side by side: one row per run, and one chart of validation accuracy by round."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    ctxs = [Context.open(w) for w in workspaces]
    rows, data = [], []
    for ctx in ctxs:
        seals, exps = ctx.ws.read("seals"), ctx.ws.read("experiments")
        fix = [e for e in exps if e["kind"] == "fix"]
        acc = [e for e in exps if e["verdict"] == "accepted"]
        fields_tried = {}
        for e in fix:
            fields_tried.setdefault(e["targets"][0], []).append(e["verdict"] == "accepted")
        first_try = sum(1 for v in fields_tried.values() if v[0])
        preds = [e for e in exps if e.get("result") and isinstance(e["prediction"].get("fixed"), (int, float))]
        err = round(sum(abs(e["prediction"]["fixed"] - e["result"]["fixed"]) for e in preds) / len(preds), 1) if preds else None
        tests = ctx.ws.read("tests")
        cost = sum(c["cost"] for c in ctx.ws.read("llm_calls"))
        d = {"run": Path(ctx.ws.root).name, "kb": ctx.cfg["kb"], "seed": ctx.cfg["seed"], "trainer": ctx.llm.models["trainer"],
             "rounds_with_experiments": len({e["round"] for e in exps}),
             "first_step_gain": next((e["result"]["target_gain"] for e in exps if e["kind"] == "bootstrap" and e.get("result")), None),
             "val_by_round": [s["val_raw"] for s in seals], "train_by_round": [s["train_raw"] for s in seals],
             "proposals": len(exps), "accepted": len(acc), "rejected_by_gate": sum(1 for e in exps if e["verdict"] == "rejected"),
             "rejected_by_lint": sum(1 for e in exps if e["verdict"] == "lint_failed"),
             "no_change": sum(1 for e in exps if e["verdict"] == "no_change"),
             "repairs_offered": sum(1 for e in exps if e.get("repair")),
             "repairs_accepted": sum(1 for e in exps if e.get("repair") and e["verdict"] == "accepted"),
             "rounds_to_plateau": next((s["round"] for s in seals if s["val_raw"] >= max(x["val_raw"] for x in seals) - 0.01), None),
             "code_version": ctx.cfg.get("code_version"), "flow": ctx.flow["name"],
             "consults": len(ctx.ws.read("consults")), "moves_by_trainer": sum(1 for m in ctx.ws.read("moves") if m["chosen_by"] == "trainer"),
             "fields_fixed_on_first_try": first_try, "fields_tried": len(fields_tried),
             "mean_abs_prediction_error": err, "test_raw": tests[-1]["test_raw"] if tests else None,
             "kb_items_cited": len({i for e in exps for i in e["kb_used"]}), "cost": round(cost, 2),
             "trainer_cost": round(sum(c["cost"] for c in ctx.ws.read("llm_calls") if c["role"] == "trainer"), 2)}
        data.append(d)
        rows.append([d["run"], d["trainer"], d["flow"], d["kb"], d["seed"], " → ".join(f"{v:.1%}" for v in d["val_by_round"]),
                     d["first_step_gain"], f"{d['accepted']} of {d['proposals']}",
                     d["rejected_by_gate"], d["rejected_by_lint"] + d["no_change"],
                     f"{d['repairs_accepted']} of {d['repairs_offered']}", d["consults"], f"{first_try} of {len(fields_tried)}", d["kb_items_cited"],
                     f"{d['test_raw']:.1%}" if d["test_raw"] is not None else "-", f"${d['cost']:.2f}"])
    chart_compare(ctxs, out)
    md = ["# Runs side by side", "", f"Problem `{ctxs[0].ds.name}`. Built by `amls compare` from the workspace records.", "",
          _table(["Run", "Trainer", "Flow", "Knowledge base", "Seed", "Validation raw by round", "Gain of the first step (cells)", "Proposals accepted",
                  "Rejected by gate", "Rejected by lint or empty", "Repairs accepted", "Asked the senior", "Fields fixed on first try", "Lessons cited",
                  "Locked test", "Cost"], rows), ""]
    (out / "COMPARE.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    write_json(out / "compare.json", data)
    return "\n".join(md)


def noise(workspaces: list[str], out_dir: str) -> str:
    """The same problem at several noise levels, side by side: does accuracy against the truth hold as the labels get worse?"""
    plt = _plt()
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    rows, data = [], []
    for w in workspaces:
        ctx = Context.open(w)
        t = truth_audit(ctx)
        tests = ctx.ws.read("tests")
        seals = ctx.ws.read("seals")
        if "test" not in t or not tests:
            continue
        te = t["test"]
        d = {"run": Path(ctx.ws.root).name, "problem": ctx.ds.name, "flow": ctx.flow["name"], "label_error_rate": t["label_error_rate"],
             "empty_vs_labels": tests[-1]["test_raw_v000"], "vs_labels": te["vs_labels"], "vs_truth": te["vs_truth"],
             "label_ceiling": te["reachable_share"], "truth_ceiling": te["answerable_share"], "on_clean_cells": te["on_reachable_cells"],
             "wrong_labels_test": te.get("wrong_labels", 0), "wrong_labels_reproduced_test": te.get("wrong_labels_reproduced", 0),
             "wrong_labels_train": t.get("corrupt_cells", 0), "wrong_labels_reproduced_train": t.get("corrupt_reproduced", 0),
             "flagged": t["flagged"], "flag_precision": t["flag_precision"], "flag_recall": t["flag_recall"], "suspects": t["suspects"],
             "by_scenario": te.get("by_scenario", {}), "rounds": max(s["round"] for s in seals),
             "proposals": len(ctx.ws.read("experiments")), "cost": round(sum(c["cost"] for c in ctx.ws.read("llm_calls")), 2)}
        data.append(d)
        rows.append([d["run"], f"{d['label_error_rate']:.1%}", f"{d['empty_vs_labels']:.1%}",
                     f"{d['vs_labels']:.1%} of {d['label_ceiling']:.1%}", f"{d['vs_truth']:.1%} of {d['truth_ceiling']:.1%}",
                     f"{d['on_clean_cells']:.1%}", f"{d['wrong_labels_reproduced_train']} of {d['wrong_labels_train']}",
                     f"{d['wrong_labels_reproduced_test']} of {d['wrong_labels_test']}",
                     f"{d['flagged']} ({d['flag_precision']:.0%} are planted)", f"{d['suspects']['truly_wrong']} of {d['suspects']['marked']}",
                     d["proposals"], f"${d['cost']:.2f}"])
    if not data:
        return "no finished run with a locked test and a sealed truth file among these workspaces"
    # One group of bars per run. Three measures of the same test outputs. Each shipped-bundle bar has its own ceiling:
    # against the labels, the cells whose label is right and can be reached; against the truth, the cells a document can answer.
    fig, ax = plt.subplots(figsize=(max(7.6, 2.5 * len(data) + 2.4), 4.6))
    series = [("empty_vs_labels", "Empty bundle, against the labels", INK2), ("vs_labels", "Shipped bundle, against the labels", C["orange"]),
              ("vs_truth", "Shipped bundle, against the hidden truth", C["blue"])]
    width = 0.24
    for i, (key, label, col) in enumerate(series):
        xs = [k + (i - 1) * (width + 0.02) for k in range(len(data))]
        ax.bar(xs, [d[key] for d in data], width=width, color=col, edgecolor=SURFACE, linewidth=2, label=label)
        for x, d in zip(xs, data):
            ax.text(x, d[key] - 0.025, f"{d[key]:.0%}", ha="center", va="top", fontsize=9, color=SURFACE, fontweight="bold")
    for k, d in enumerate(data):
        for i, key in ((1, "label_ceiling"), (2, "truth_ceiling")):
            x = k + (i - 1) * (width + 0.02)
            ax.plot([x - width / 2, x + width / 2], [d[key]] * 2, color=INK, linewidth=1.8, solid_capstyle="butt",
                    label="Ceiling of that measure: the most any bundle could score" if (k, i) == (0, 1) else None)
    ax.set_xticks(range(len(data)))
    ax.set_xticklabels([f"{d['run']}\n{d['label_error_rate']:.0%} of labels wrong" for d in data])
    ax.set_ylim(0, 1.12)
    _pct(ax)
    ax.grid(axis="x", visible=False)
    ax.set_ylabel("Accuracy on the locked test split")
    ax.set_title("The same invoices with more and more noise")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=2, fontsize=8.5)
    fig.tight_layout()
    fig.savefig(out / "noise.png")
    plt.close(fig)
    tags = sorted({k for d in data for k in d["by_scenario"]})
    md = ["# The same problem at rising noise", "", "Built by `amls noise` from the workspace records and the sealed truth file, which no agent reads.", "",
          _table(["Run", "Labels that are wrong", "Empty bundle vs labels", "Shipped vs labels, of its ceiling", "Shipped vs truth, of its ceiling",
                  "Shipped vs truth on cells with nothing planted", "Wrong training labels the bundle reproduces", "Wrong test labels it reproduces",
                  "Cells set aside by code", "Suspects that are truly wrong", "Proposals", "Cost"], rows), "",
          "![Accuracy by noise level](noise.png)", "",
          "- **Ceiling against the labels**: the share of test cells whose label is right and can be reached from the documents. "
          "A bundle that scores above it is reproducing wrong labels.",
          "- **Ceiling against the truth**: the share of test cells that some document can answer. The rest are values printed "
          "nowhere, keys never seen in training, and cases whose invoice is missing.", ""]
    if tags:
        md += ["## By planted scenario: accuracy against the truth on the test split", "",
               _table(["Scenario"] + [d["run"] for d in data],
                      [[tag_] + [(f"{d['by_scenario'][tag_]['vs_truth']:.0%} of {d['by_scenario'][tag_]['cells']}" if tag_ in d["by_scenario"] else "-")
                                 for d in data] for tag_ in tags]), ""]
    (out / "NOISE.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    write_json(out / "noise.json", data)
    return "\n".join(md)
