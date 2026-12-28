"""The learning loop, as code. Agents are called from here and nowhere else.

  init      create a workspace: label audit, approved keys, the empty bundle
  round0    measure before learning: noise floor, baseline, ceiling
  round     trainer steps, each tested through the gate; then seal,
            validate, update label statuses, and let the senior distil
  test      run the shipped bundle once on the locked test split
"""
from __future__ import annotations

import random
import subprocess
from collections import Counter
from pathlib import Path

from . import audit, brief, gate, senior, stopcheck, trainer
from . import graph as graphmod
from .bundle import Bundle, apply_edits, lint
from .context import DEFAULTS, Context
from .dataset import Dataset
from . import flow as flowmod
from .llm import BudgetExceeded, UsageLimit
from .scoring import is_correct
from .store import Workspace
from .util import clip, write_json

FIX_TYPE = {"set_card": "rule", "set_shared_rules": "rule", "set_goal": "rule", "add_tool": "tool",
            "add_memory": "memory", "learn_mapping": "mapping", "remove_tool": "tool", "remove_memory": "memory",
            "split_group": "group", "join_group": "group"}


def fix_type(e: dict) -> str:
    """The kind of fix an edit is. A memory entry that holds a rule and not an answer is its own kind."""
    if e.get("op") == "add_memory" and (e.get("rule") or "").strip():
        return "keyed rule"
    return FIX_TYPE.get(e.get("op", ""), "other")


def _code_version() -> str:
    """The git commit the code is at, so every run records what produced it."""
    try:
        here = Path(__file__).resolve().parent
        rev = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=here, capture_output=True, text=True, timeout=5).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain", "--", "amls"], cwd=here.parent, capture_output=True, text=True, timeout=5).stdout.strip()
        return (rev + ("+uncommitted" if dirty else "")) if rev else "unknown"
    except (OSError, subprocess.SubprocessError):
        return "unknown"


def init(problem_root: str, workspace: str, **overrides) -> Context:
    ds = Dataset(problem_root)
    ws = Workspace(workspace, create=True)
    if (ws.root / "config.json").exists():
        raise FileExistsError(f"{workspace} already holds a workspace")
    cfg = {**DEFAULTS, **{k: v for k, v in overrides.items() if v is not None},
           "problem_root": str(problem_root), "problem_name": ds.name, "code_version": _code_version()}
    ws.save_config(cfg)
    # The trainer's loop is a file in the workspace, so that a person can edit it. The options given here set its first values.
    flow_name = flowmod.write_initial(ws.root, cfg["flow"], max_steps=overrides.get("steps_per_round"),
                                      turns=overrides.get("trainer_turns"), shown_cases=overrides.get("shown_cases"))
    ws.event("workspace_created", problem=ds.name, fields=ds.fields, sizes={k: len(v) for k, v in ds.splits.items()},
             backend=cfg["backend"], kb=cfg["kb"], senior=cfg["senior"], flow=flow_name)
    # Label audit: every label classified by code, on every split.
    ledger = audit.initial_ledger(ds)
    found = audit.discover_keys(ds.view("train"), ledger)
    extra = [k for k in (cfg.get("approve_keys") or []) if k in ds.fields and k not in found]
    keys = found + extra
    ledger = audit.apply_mappings(ds, ledger, keys)
    ws.save_state("ledger", ledger)
    ws.event("label_audit", ledger_version=ledger["version"], train=audit.ceiling(ledger, ds.splits["train"], ds.fields),
             mapped_fields={f: m["key"] for f, m in ledger["mapped_fields"].items()})
    ledger["keys"] = keys
    ws.save_state("ledger", ledger)
    ws.event("memory_keys_approved", keys=keys, found_by_the_audit=found, added_by_the_operator=extra,
             by="operator (automatic in this proof of concept)" if not extra else "operator")
    b = Bundle.empty(ds.name, ds.description, ds.fields)
    b.save(ws.root / "bundles" / "v000")
    ws.save_state("pointers", {"working": "v000", "champion": "v000"})
    ws.save_state("round", {"n": 0, "done": [], "open": False})
    ws.event("bundle_created", version="v000", hash=b.content_hash(), note="field names only: zero task knowledge")
    ctx = Context.open(workspace)
    if cfg.get("kb_from") and cfg["kb"] != "off":
        # "auto": a source with this problem's name and fields is another instance of it, and its lessons come with their
        # statements. "general": only general forms come, as from another problem.
        family = cfg.get("kb_carry", "auto") == "auto"
        ids = ctx.kb.import_from(Path(cfg["kb_from"]), here=ctx.train if family else None, ledger=ctx.ledger)
        ws.event("knowledge_imported", source=str(cfg["kb_from"]), items=ids,
                 note="transferred lessons arrive as hypotheses with their counts reset")
        if ctx.flow["graph"]["enabled"]:
            # The method level of the earlier problem's journey graph comes too: which kind of fix fared how on which
            # error type, and how fixes were approached. No notes, no cases, no bundles.
            n = graphmod.import_from(ctx, Context.open(str(cfg["kb_from"])))
            ws.event("journey_graph_imported", source=str(cfg["kb_from"]), nodes=n,
                     note="marked with the earlier problem's name; shown to the trainer as leads to test")
    return ctx


# ---- measuring a bundle --------------------------------------------------------

def _measure(ctx, bundle: Bundle, round_no: int) -> dict:
    """Run on training and validation, update label statuses, and write the seal record."""
    ds, cfg = ctx.ds, ctx.cfg
    train, val = ds.splits["train"], ds.splits["val"]
    tr = ctx.runner.ensure(bundle, train, cfg["repeats_train"])
    va = ctx.runner.ensure(bundle, val, cfg["repeats_val"])
    trv, vav = ctx.runner.values(tr), ctx.runner.values(va)
    ledger = ctx.ledger
    if round_no > 0:
        ledger, changes = audit.update_statuses(ds, ledger, {"train": trv, "val": vav}, records_by_split={"train": tr, "val": va})
        ctx.ws.save_state("ledger", ledger)
        for c in changes:
            ctx.ws.append("ledger_changes", {**c, "round": round_no, "bundle": bundle.version, "ledger_version": ledger["version"]})
    mt = gate.matrix(trv, ds.labels, train, ds.fields)
    mv = gate.matrix(vav, ds.labels, val, ds.fields)
    ct, cv = audit.clean_cells(ledger, train, ds.fields), audit.clean_cells(ledger, val, ds.fields)

    def acc(m, cells):
        cells = list(cells)
        return sum(gate.mean(m[k]) for k in cells) / len(cells) if cells else 0.0

    fields = {}
    for f in ds.fields:
        cells_t = [(c, f) for c in train]
        clean_f = [k for k in ct if k[1] == f]
        _, hints = trainer.error_rows(ctx, f, trv, train, limit=10 ** 6)
        fields[f] = {"stable_errors": len(gate.stable_errors(mt, clean_f)), "clean_cells": len(clean_f),
                     "train_acc": round(acc(mt, cells_t), 4), "val_acc": round(acc(mv, [(c, f) for c in val]), 4),
                     "hints": dict(hints), "flips": gate.flips(mt, cells_t),
                     "support": dict(Counter(ledger["cells"][f"{c}|{f}"]["support"] for c in train))}
    rec = {"version": bundle.version, "round": round_no, "hash": bundle.content_hash(), "ledger_version": ledger["version"],
           "extractor_model": ctx.llm.models["extractor"],
           "train_raw": round(acc(mt, mt), 4), "train_clean": round(acc(mt, ct), 4),
           "val_raw": round(acc(mv, mv), 4), "val_clean": round(acc(mv, cv), 4),
           "coverage": round((len(ct) + len(cv)) / (len(mt) + len(mv)), 4),
           "train_flips": gate.flips(mt, mt), "val_flips": gate.flips(mv, mv),
           "val_totals": gate.totals(mv, mv), "val_cells": len(mv), "train_cells": len(mt),
           "fields": fields, "bundle": bundle.counts(), "cost_so_far": round(ctx.llm.spent, 4)}
    return ctx.ws.append("seals", rec)


def round0(ctx) -> dict:
    """Measure before learning: how noisy is the measurement, and where is the ceiling?"""
    ws = ctx.ws
    if ws.state("round0"):
        return ws.state("round0")
    b = ctx.working()
    rec = _measure(ctx, b, 0)
    train = ctx.ds.splits["train"]
    trv = ctx.runner.values(ctx.runner.ensure(b, train, ctx.cfg["repeats_train"]))
    mt = gate.matrix(trv, ctx.ds.labels, train, ctx.ds.fields)
    flips = {f: gate.flips(mt, [(c, f) for c in train]) for f in ctx.ds.fields}
    floor = {f: round(gate.floor_from_flips(n), 2) for f, n in flips.items()}
    floor["__all__"] = round(gate.floor_from_flips(sum(flips.values())), 2)
    ws.save_state("noise", {"floor": floor, "flips": flips, "net_spread": gate.spread(mt, mt),
                            "repeats": ctx.cfg["repeats_train"]})
    out = {"baseline": {k: rec[k] for k in ("train_raw", "val_raw", "train_flips", "val_flips")},
           "flips_per_field": flips, "noise_floor_cells": floor, "ceiling": audit.ceiling(ctx.ledger, train, ctx.ds.fields)}
    if ctx.cfg.get("model_gap"):
        val = ctx.ds.splits["val"]
        strong = ctx.runner.values(ctx.runner.ensure(b, val, 1, model=ctx.llm.models["trainer"]))
        mg = gate.matrix(strong, ctx.ds.labels, val, ctx.ds.fields)
        out["model_gap"] = {"stronger_extractor": ctx.llm.models["trainer"],
                            "val_raw_stronger": round(sum(v[0] for v in mg.values()) / len(mg), 4), "val_raw_cheap": rec["val_raw"]}
    ws.save_state("round0", out)
    ws.event("round0_measured", **out)
    return out


# ---- testing one proposal through the gate --------------------------------------

def target_floor(ctx, targets: list[str]) -> float | None:
    """Round 0's noise floor for a target of several fields, counted by case from the stored runs of the empty bundle.
    For one field the stored floor is that number already."""
    if len(targets) < 2:
        return None
    train = ctx.ds.splits["train"]
    v0 = Bundle.load(ctx.ws.root / "bundles" / "v000")
    m0 = gate.matrix(ctx.runner.values(ctx.runner.ensure(v0, train, ctx.cfg["repeats_train"])), ctx.ds.labels, train, ctx.ds.fields)
    return round(gate.floor_by_case(m0, targets), 2)


def _next_version(ws) -> str:
    n = max(int(p.name[1:]) for p in (ws.root / "bundles").glob("v[0-9][0-9][0-9]"))
    return f"v{n + 1:03d}"


def test_proposal(ctx, round_no: int, prop: dict, base: Bundle, base_runs: list[dict], allow_repair: bool = True):
    """Lint, replay and gate one proposal. Returns (experiment record, bundle now working, its training runs)."""
    ws, cfg, ds = ctx.ws, ctx.cfg, ctx.ds
    exp_id = ws.next_id("E")
    known = {i["id"] for i in ctx.kb.items(include_retired=True)} if prop.get("kb_arm") == "on" else set()
    rec = {"id": exp_id, "round": round_no, "kind": prop["kind"], "targets": prop["targets"], "base": base.version,
           "claim": prop["form"].get("claim", ""), "diagnosis": clip(prop["diagnosis"], 3000), "form": prop["form"],
           "prediction": prop["prediction"], "note": prop["note"], "kb_used": [i for i in prop["kb_used"] if i in known],
           "kb_contradicted": [i for i in prop.get("kb_contradicted", []) if i in known],
           "kb_listed": prop["kb_listed"], "kb_opened": prop["kb_opened"], "tool_calls": prop["tool_calls"],
           "turns": prop["turns"], "trainer_cost": prop["cost"], "trainer_calls": prop["call_ids"],
           "visible": prop["visible"], "held_out": prop["held_out"], "hints": prop.get("hints", {}),
           "top_hint": prop.get("top_hint", ""), "dropped_edits": prop.get("dropped_edits", []),
           "kb_arm": prop.get("kb_arm", "off"), "consults": list(prop.get("consults", [])), "move": prop.get("move"),
           "rethink": clip(prop.get("rethink", ""), 3000), "rethink_required": bool(prop.get("rethink_required")),
           "skills_used": list(prop.get("skills_used", [])),
           "notes_written": list(prop.get("notes_written", [])), "notes_cited": list(prop.get("notes_cited", [])),
           "edit_notes": [{"edit": f"{e.get('op')} {e.get('field') or e.get('name', '')}".strip(), "notes": e["note_ids"],
                           "kind": fix_type(e)} for e in prop["edits"] if e.get("note_ids")],
           "evidence_min_cases": (prop.get("evidence_bar") or ctx.flow["method"]["evidence_min_cases"])
           if ctx.flow["method"]["notes"] and prop["kind"] == "fix" else None,
           "trials": prop.get("trials", 0), "escalated": bool(prop.get("escalated")), "heuristic": prop.get("heuristic"),
           "checked": prop.get("checked"),
           "groups": len(base.groups),
           "fix_types": sorted({fix_type(e) for e in prop["edits"]}),
           "graph_calls": list(prop.get("graph_calls", [])), "doubt": prop.get("doubt"),
           "one_offs": prop.get("one_offs"), "patterns": prop.get("patterns"), "ended_by_code": prop.get("ended_by_code"),
           "applied": [], "problems": [], "reasons": [], "result": None, "verdict": "", "new_version": None}
    working, runs = base, base_runs
    try:
        return _test_proposal(ctx, round_no, prop, base, base_runs, allow_repair, rec, exp_id, known)
    except (BudgetExceeded, UsageLimit) as e:
        # The run is stopping. The proposal is lost, but the record says that it existed and why it was not judged.
        rec["verdict"], rec["reasons"], rec["result"] = "interrupted", [f"{type(e).__name__}: {e}"], None
        ws.append("experiments", rec)
        ws.event("experiment", id=exp_id, round=round_no, kind=rec["kind"], targets=rec["targets"], verdict="interrupted",
                 reasons=rec["reasons"], new_version=None, target_gain=None, kb_used=rec["kb_used"], repair=None)
        raise


def _test_proposal(ctx, round_no: int, prop: dict, base: Bundle, base_runs: list[dict], allow_repair: bool, rec: dict,
                   exp_id: str, known: set):
    ws, cfg, ds = ctx.ws, ctx.cfg, ctx.ds
    working, runs = base, base_runs
    if not prop["edits"]:
        rec["verdict"] = "no_change"
        rec["reasons"] = ([prop["ended_by_code"]["reason"]] if prop.get("ended_by_code") else
                          ["the trainer proposed no edits" if prop["has_edits_tag"] else "the answer had no <edits> block"])
    else:
        cand, applied, problems = apply_edits(base, prop["edits"], exp_id, ctx.train, ctx.ledger)
        rec["applied"], rec["problems"] = applied, problems
        if cand.content_hash() == base.content_hash():
            rec["verdict"], rec["reasons"] = "no_change", ["the edits changed nothing"] + problems
        else:
            violations = lint(cand, ctx.train, ctx.ledger, ctx.approved_keys, max_groups=ctx.flow["plan"]["max_groups"])
            if violations:
                rec["verdict"], rec["reasons"] = "lint_failed", violations[:8]
            else:
                cand.d["version"] = f"cand-{exp_id}"
                train = ds.splits["train"]
                clean = audit.clean_cells(ctx.ledger, train, ds.fields)
                floor = ws.state("noise")["floor"]
                more: list[str] = []

                def measure(c: Bundle, targets: list[str]):
                    reps = cfg["repeats_train"]
                    tfloor = target_floor(ctx, targets)
                    while True:
                        old = gate.matrix(ctx.runner.values(ctx.runner.ensure(base, train, reps)), ds.labels, train, ds.fields)
                        new = gate.matrix(ctx.runner.values(ctx.runner.ensure(c, train, reps)), ds.labels, train, ds.fields)
                        cmp_ = gate.compare(old, new, ds.fields, clean, targets, set(prop["held_out"]))
                        dec_ = gate.decide(cmp_, floor, cfg["min_gain"], cfg["noise_mult"], target_floor=tfloor)
                        if (dec_["borderline"] or dec_["damage_borderline"]) and reps < cfg["repeats_train"] + 2:
                            # Two more repeats before the verdict: for a gain near the threshold, and for a loss near
                            # what a field is allowed to lose when that loss is the only thing against the proposal.
                            more.append("the target gain was within one cell of the threshold" if dec_["borderline"] else
                                        "the loss in " + ", ".join(dec_["lost_fields"]) + " was within one cell of what is allowed")
                            reps = cfg["repeats_train"] + 2
                            continue
                        return cmp_, dec_

                cmp, dec = measure(cand, prop["targets"])
                # The proposal did what it claimed and damaged other fields. The damage is measured, so the gate's
                # rule stands. The trainer gets one repair turn: it is shown the damaged cells before and after,
                # and may now edit the damaged fields too. The repaired proposal faces the same gate.
                if allow_repair and cfg.get("repair", True) and not dec["accept"] and dec["collateral_only"]:
                    lost = dec["lost_fields"]
                    rec["first_attempt"] = {"target_gain": cmp["target_gain"], "total_gain": cmp["total_gain"],
                                            "reasons": dec["reasons"], "lost_fields": lost, "applied": applied,
                                            "per_field": {f: {k: cmp["per_field"][f][k] for k in ("old", "new", "gain", "noise")}
                                                          for f in ds.fields}}
                    rep = trainer.repair(ctx, round_no, exp_id, {**prop, "applied": applied}, cand, base_runs,
                                         ctx.runner.ensure(cand, train, cfg["repeats_train"]), lost, cmp, dec["reasons"])
                    info = {"lost_fields": lost, "scope": rep["scope"], "turns": rep["turns"], "cost": rep["cost"],
                            "calls": rep["call_ids"], "tool_calls": rep["tool_calls"], "diagnosis": clip(rep["diagnosis"], 2000),
                            "note": rep["note"], "dropped_edits": rep["dropped_edits"], "applied": [], "problems": [],
                            "edited_fields": sorted({e["field"] for e in rep["edits"] if e.get("field")}),
                            "outcome": "no edits"}
                    rec["trainer_cost"] = round(rec["trainer_cost"] + rep["cost"], 6)
                    rec["trainer_calls"] = rec["trainer_calls"] + rep["call_ids"]
                    rec["turns"] += rep["turns"]
                    rec["visible"] = sorted(set(rec["visible"]) | set(rep["visible"]))
                    for k in ("kb_listed", "kb_opened"):
                        rec[k] = sorted(set(rec[k]) | set(rep[k]))
                    rec["kb_used"] = sorted(set(rec["kb_used"]) | {i for i in rep["kb_used"] if i in known})
                    rec["kb_contradicted"] = sorted(set(rec["kb_contradicted"]) | {i for i in rep.get("kb_contradicted", []) if i in known})
                    rec["consults"] = rec["consults"] + rep.get("consults", [])
                    rec["skills_used"] = rec["skills_used"] + rep.get("skills_used", [])
                    rec["trials"] += rep.get("trials", 0)
                    info["regrouped"] = bool(rep.get("regrouped"))
                    if rep["edits"]:
                        fixed, applied2, problems2 = apply_edits(cand, rep["edits"], exp_id, ctx.train, ctx.ledger)
                        info["applied"], info["problems"] = applied2, problems2
                        violations = lint(fixed, ctx.train, ctx.ledger, ctx.approved_keys, max_groups=ctx.flow["plan"]["max_groups"])
                        if fixed.content_hash() in (cand.content_hash(), base.content_hash()):
                            info["outcome"] = "the repair edits changed nothing"
                        elif violations:
                            info["outcome"] = "lint failed: " + "; ".join(violations[:3])
                        else:
                            fixed.d["version"] = f"cand-{exp_id}-repaired"
                            cand = fixed
                            rec["targets_tested"] = sorted(set(prop["targets"]) | set(lost), key=ds.fields.index)
                            cmp, dec = measure(cand, rec["targets_tested"])
                            rec["applied"] = applied + [f"repair: {a}" for a in applied2]
                            rec["fix_types"] = sorted(set(rec["fix_types"]) | {fix_type(e) for e in rep["edits"]})
                            info["outcome"] = "accepted after repair" if dec["accept"] else "still rejected after repair"
                    rec["repair"] = info
                rec["result"] = {**{k: cmp[k] for k in ("target_gain", "target_noise", "total_gain", "unseen_gain",
                                                         "unseen_error_cells", "fixed", "broken", "repeats", "per_field")},
                                 "threshold": dec["threshold"], "training_verified_only": dec["training_verified_only"],
                                 "noise_unit": "case"}
                if more:
                    rec["more_repeats"] = more
                rec["reasons"] = dec["reasons"]
                rec["credit"] = edit_credit(ctx, prop["edits"], ctx.runner.values(ctx.runner.ensure(cand, train, cfg["repeats_train"])))
                if dec["accept"]:
                    rec["verdict"] = "accepted"
                    rec["groups"] = len(cand.groups)
                    cand.d["version"] = _next_version(ws)
                    cand.d["parent"] = base.version
                    cand.save(ws.root / "bundles" / cand.version)
                    rec["new_version"] = cand.version
                    ptr = ws.state("pointers")
                    ptr["working"] = cand.version
                    ws.save_state("pointers", ptr)
                    working = cand
                    runs = ctx.runner.ensure(cand, train, cfg["repeats_train"])
                else:
                    rec["verdict"] = "rejected"
    _settle_notes(ctx, rec, runs)
    lesson = _record_heuristic(ctx, rec)
    if lesson:
        rec["heuristic_id"] = lesson
    ws.append("experiments", rec)
    # The trainer's own account of the step. Code joins it to the measured record in the journey graph.
    if prop.get("journey") and ctx.flow["graph"]["enabled"] and ctx.flow["graph"]["journey"]:
        ws.append("journey", {"experiment": exp_id, "round": round_no, "fields": list(prop["targets"]), **prop["journey"]})
    ws.event("experiment", id=exp_id, round=round_no, kind=rec["kind"], targets=rec["targets"], verdict=rec["verdict"],
             reasons=rec["reasons"][:3], new_version=rec["new_version"],
             target_gain=(rec["result"] or {}).get("target_gain"), kb_used=rec["kb_used"],
             repair=(rec.get("repair") or {}).get("outcome"))
    touched = rec.get("targets_tested", prop["targets"]) if prop["kind"] == "fix" else []
    for f in touched:
        with (ws.root / "notes" / f"{f}.md").open("a", encoding="utf-8") as fh:
            note = prop["note"] if f in prop["targets"] else f"changed while repairing {', '.join(prop['targets'])}"
            if rec.get("repair") and f in prop["targets"]:
                note += f" · repair ({rec['repair']['outcome']}): {rec['repair']['note']}"
            fh.write(f"- {exp_id} (round {round_no}, {rec['verdict']}): {clip(note, 500)}\n")
    return rec, working, runs


def edit_credit(ctx, edits: list[dict], values: list[dict]) -> dict | None:
    """What each edit of a proposal did for the cells it named. A proposal is measured once, so the gate's gain belongs
    to all its edits together. The notes say more: each edit names the cells it was written for, and the run shows which
    of those are now right in every repeat. Returns None when no edit names a note.

    `notes`: note id -> is its cell right now. `edits`: per edit, the cells it named, how many turned right, and how many
    of its notes another edit of the same proposal names too (for those the credit is still shared)."""
    notes = {n["id"]: n for n in ctx.ws.read("notes")}
    rows = [(e, [i for i in e.get("note_ids", []) if i in notes]) for e in edits]
    rows = [(e, ids) for e, ids in rows if ids]
    if not rows:
        return None

    def right(i: str) -> bool:
        n = notes[i]
        lab = ctx.train.labels(n["case"]).get(n["field"], "")
        return all(is_correct(rep[n["case"]].get(n["field"], ""), lab) for rep in values)

    outcome = {i: right(i) for _, ids in rows for i in ids}
    named_by = Counter(i for _, ids in rows for i in set(ids))
    return {"notes": outcome,
            "edits": [{"edit": f"{e.get('op')} {e.get('field') or e.get('name', '')}".strip(), "kind": fix_type(e), "notes": sorted(set(ids)), "named": len(set(ids)),
                       "turned_right": sum(outcome[i] for i in set(ids)), "shared": sum(1 for i in set(ids) if named_by[i] > 1)}
                      for e, ids in rows]}


def _open_errors(ctx, runs: list[dict]) -> dict:
    """`_stable_errors`, with nothing counted for a field that code has closed as settled: its errors are still there,
    but every one has been diagnosed and no fix can rest on them, so no step is spent on it."""
    errors = _stable_errors(ctx, runs)
    for f in trainer.settled_fields(ctx, ctx.runner.values(runs)):
        errors[f] = 0
    return errors


def _note_settled(ctx, round_no: int, fields: list[str], rec: dict) -> None:
    """A fix step that code ended after the notes closes the fields it finished. A step that went on opens them again."""
    ws = ctx.ws
    settled = ws.state("settled", {})
    end = rec.get("ended_by_code")
    before = dict(settled)
    for f in fields:
        settled.pop(f, None)
    if end:
        for f in end["settled"]:
            settled[f] = {"cells": end["cells"][f], "round": round_no, "experiment": rec["id"]}
        if end["settled"]:
            ws.event("field_settled", round=round_no, fields=end["settled"], experiment=rec["id"], consult=None,
                     note=f"closed by code: {end['open_notes']} open note(s), {end['fixable']} a fix could turn right; "
                          "opens again when a new error appears")
    if settled != before:
        ws.save_state("settled", settled)


def _stable_errors(ctx, runs: list[dict]) -> dict:
    """field -> number of stable errors on clean training cells."""
    train = ctx.ds.splits["train"]
    m = gate.matrix(ctx.runner.values(runs), ctx.ds.labels, train, ctx.ds.fields)
    clean = set(audit.clean_cells(ctx.ledger, train, ctx.ds.fields))
    return {f: len([k for k in gate.stable_errors(m, [(c, f) for c in train]) if k in clean]) for f in ctx.ds.fields}


def _settle_notes(ctx, rec: dict, runs: list[dict]) -> None:
    """After the run, each note a fix was built on is settled: its cell is now right, or the fix failed for it."""
    cited = rec.get("notes_cited") or []
    if not cited:
        return
    status = ctx.ws.state("note_status", {})
    notes = {n["id"]: n for n in ctx.ws.read("notes")}
    if rec["verdict"] == "accepted":
        values = ctx.runner.values(runs)
        for i in cited:
            n = notes[i]
            lab = ctx.train.labels(n["case"]).get(n["field"], "")
            status[i] = "resolved" if all(is_correct(rep[n["case"]].get(n["field"], ""), lab) for rep in values) else "failed"
    elif rec["verdict"] == "rejected" and any("below the threshold" in r for r in rec["reasons"]):
        for i in cited:
            status[i] = "failed"       # the fix did not do what the note said it would: the cell is diagnosed again
    ctx.ws.save_state("note_status", status)


def _record_heuristic(ctx, rec: dict) -> str | None:
    """The trainer's own lesson, written with its proposal. Code attaches the outcome: a lesson whose proposal the gate
    rejected is kept as failed, so that the same idea is not tried again."""
    h = rec.get("heuristic")
    if not h or not ctx.kb.enabled or not ctx.flow["method"]["heuristics"] or rec["verdict"] not in ("accepted", "rejected"):
        return None
    from . import kb as kbmod
    scope = h["scope"] if h["scope"] in kbmod.SCOPES else "problem"
    general = h.get("general", "")
    if scope != "problem" and (not general or kbmod.general_form_problems(general, ctx.train, ctx.approved_keys)):
        scope = "problem"                # its general form still names this problem, so it stays here
    res = rec.get("result") or {}
    ok = rec["verdict"] == "accepted"
    it = {"id": ctx.ws.next_id("K"), "kind": "fixing", "scope": scope, "status": "candidate" if ok else "failed", "author": "trainer",
          "tried": 0, "worked": 0, "worked_fields": [], "created_round": rec["round"], "evidence": [rec["id"]], "supersedes": [],
          "verified_on": f"{ctx.ds.name} / {ctx.llm.models['extractor']}", "applies_when": clip(h["scenario"], 300),
          "statement": clip(h["action"], 600) + f" (Written with {rec['id']}: {rec['verdict']}, {res.get('target_gain', 0):+.1f} cells"
                       + (f"; {clip(rec['reasons'][0], 140)}" if rec["reasons"] else "") + ".)",
          "general": clip(general, 600)}
    ctx.kb.save(it)
    ctx.ws.append("kb_ops", {"round": rec["round"], "type": "add", "ok": True, "reason": "", "id": it["id"], "kind": "fixing",
                             "status": it["status"], "by": "trainer", "statement": clip(h["action"], 240)})
    return it["id"]


def _pick_field(ctx, runs: list[dict], tried: set[str]) -> str | None:
    """The field with the most stable errors on clean cells that is still worth a step."""
    stall = ctx.ws.state("stall", {})
    limit = ctx.flow["round"]["stall_after"]
    best, best_n = None, 1
    for f, n in _open_errors(ctx, runs).items():
        if f in tried or stall.get(f, 0) >= limit:
            continue
        if n > best_n:
            best, best_n = f, n
    return best


def _bundle_empty(b: Bundle) -> bool:
    d = b.d
    return not (d["tools"] or d["memory"] or d["sop"].get("shared_rules", "").strip()
                or any(s.strip() for card in d["cards"].values() for s in card.values()))


def _note_stall(ctx, fields: list[str], accepted: bool) -> None:
    stall = ctx.ws.state("stall", {})
    for f in fields:
        stall[f] = 0 if accepted else stall.get(f, 0) + 1
    ctx.ws.save_state("stall", stall)
    if accepted:                      # a new run of failures may be taken to the senior again
        esc = ctx.ws.state("escalated", {})
        if any(f in esc for f in fields):
            ctx.ws.save_state("escalated", {f: r for f, r in esc.items() if f not in fields})


def _note_judged(ctx, round_no: int, fields: list[str], rec: dict) -> None:
    """The senior was asked in this step. Its fields are marked, so the same judgement is not taken to it twice. If the
    step still ended with no edit, the errors are left as they are with the senior's knowledge, and the field closes:
    proposing nothing for it again would only spend a step."""
    if not rec.get("consults"):
        return
    ws = ctx.ws
    judged = ws.state("judged", {})
    for f in fields:
        judged.setdefault(f, rec["consults"][-1])
    ws.save_state("judged", judged)
    if rec["verdict"] == "no_change":
        stall, esc = ws.state("stall", {}), ws.state("escalated", {})
        for f in fields:
            stall[f] = max(stall.get(f, 0), ctx.flow["round"]["stall_after"])
            esc[f] = round_no
        ws.save_state("stall", stall)
        ws.save_state("escalated", esc)
        ws.event("field_settled", round=round_no, fields=fields, experiment=rec["id"], consult=rec["consults"][-1],
                 note="no edit after the senior was asked: the remaining errors are left as they are")


def forced_escalation(ctx, round_no: int, errors: dict, need: int, open_moves: dict) -> str | None:
    """The blueprint's forced escalation. A field whose proposals have failed several times in a row, and that still
    has errors a proposal could be judged on, is taken to the senior by code, at once: the trainer is not asked whether
    it feels lost. Once per run of failures, and only while consultations are left this round."""
    c = ctx.flow["consult"]
    after = c["escalate_after_rejections"] if c["enabled"] else 0
    if not after or "fix" not in open_moves:
        return None
    if c["max_per_round"] - sum(1 for x in ctx.ws.read("consults") if x["round"] == round_no) <= 0:
        return None
    stall, done = ctx.ws.state("stall", {}), ctx.ws.state("escalated", {})
    due = [f for f in ctx.ds.fields if stall.get(f, 0) >= after and errors.get(f, 0) >= need and f not in done]
    return max(due, key=lambda f: errors[f]) if due else None


def _move(ctx, round_no: int, step: int, move: str, fields: list[str], reason: str, chosen_by: str, **more) -> dict:
    """Every move is recorded when it is decided, whoever decided it."""
    return ctx.ws.append("moves", {"round": round_no, "step": step, "move": move, "fields": fields, "reason": clip(reason, 400),
                                   "chosen_by": chosen_by, "flow": ctx.flow.get("_hash"), **more})


def _steps_fixed(ctx, n: int, st: dict, base: Bundle, runs: list[dict], results: list) -> tuple:
    """planner = "code": the first bundle, then the field with the most errors, one at a time."""
    ws, cfg, flow = ctx.ws, ctx.cfg, ctx.flow
    flags = ws.state("flags", {})
    if not flags.get("bootstrapped") and flow["moves"]["bootstrap"]["enabled"]:
        mv = _move(ctx, n, len(st["done"]), "bootstrap", [], "the bundle is empty", "code")
        prop = trainer.bootstrap(ctx, n, runs)
        prop["move"] = {"step": mv["step"], "chosen_by": "code"}
        rec, base, runs = test_proposal(ctx, n, prop, base, runs)
        results.append(rec)
        flags["bootstrapped"] = True
        ws.save_state("flags", flags)
        st["done"].append("bootstrap")
        ws.save_state("round", st)
    while len(st["done"]) < flow["round"]["max_steps"]:
        tried = {d.split(":", 1)[1] for d in st["done"] if d.startswith("fix:")}
        field = _pick_field(ctx, runs, tried)
        if not field:
            break
        mv = _move(ctx, n, len(st["done"]), "fix", [field], "the field with the most stable errors", "code")
        # In "random" mode code flips a coin per step: the knowledge base is on or off for that step.
        kb_on = None if cfg["kb"] != "random" else random.Random(f"{cfg['seed']}|kb|{n}|{field}").random() < 0.5
        prop = trainer.fix_field(ctx, n, field, runs, len(st["done"]), kb_on)
        prop["move"] = {"step": mv["step"], "chosen_by": "code"}
        rec, base, runs = test_proposal(ctx, n, prop, base, runs)
        results.append(rec)
        _note_stall(ctx, [field], rec["verdict"] == "accepted")
        _note_settled(ctx, n, [field], rec)
        st["done"].append(f"fix:{field}")
        ws.save_state("round", st)
    return base, runs


def min_errors(ctx) -> int:
    """How many stable errors a field needs before a proposal for it can be judged. Under the learning method a rule
    needs notes from several cases, so a field with fewer errors than that has nothing a rule could rest on."""
    m = ctx.flow["method"]
    return max(2, m["evidence_min_cases"]) if m["notes"] else 2


def check_move(ctx, decision: dict, open_moves: dict, errors: dict, tried: set[str], bundle_empty: bool,
               round_no: int = 0, consults_left: int = 0) -> dict:
    """Code checks the trainer's choice against the flow. A choice that is not allowed is replaced, and the record says so.
    Returns the decision with `move`, `fields`, `overruled` (None or the reason), `reopened` and `escalate` set."""
    flow, stall = ctx.flow, ctx.ws.state("stall", {})
    limit = flow["round"]["stall_after"]
    need = min_errors(ctx)
    esc_after = flow["consult"]["escalate_after_rejections"] if flow["consult"]["enabled"] else 0
    escalated = ctx.ws.state("escalated", {})
    d = {**decision, "overruled": None, "reopened": [], "escalate": []}

    def fallback(why: str) -> dict:
        if bundle_empty and "bootstrap" in open_moves and not ctx.ws.state("flags", {}).get("bootstrapped"):
            mv, fields = "bootstrap", []
        else:
            best = max((f for f in errors if errors[f] >= need and stall.get(f, 0) < limit and f not in tried),
                       key=lambda f: errors[f], default=None)
            mv, fields = ("fix", [best]) if best and "fix" in open_moves else ("stop", [])
        return {**d, "move": mv, "fields": fields, "overruled": why, "asked_for": {"move": decision.get("move"), "fields": decision.get("fields")}}

    move = d.get("move")
    if not d.get("parsed", True) or not move:
        return fallback("the reply named no move")
    if move not in open_moves:
        return fallback(f"`{move}` is not open now (open: {', '.join(open_moves)})")
    if move != "fix":
        d["fields"] = []
        return d
    fields = list(dict.fromkeys(d.get("fields") or []))
    unknown = [f for f in fields if f not in ctx.ds.fields]
    if unknown or not fields:
        return fallback("no valid field was named" if not fields else f"unknown field(s): {', '.join(unknown)}")
    if len(fields) > open_moves["fix"]["max_fields"]:
        return fallback(f"{len(fields)} fields named; the flow allows {open_moves['fix']['max_fields']} per move")
    keep, dropped = [], []
    for f in fields:
        fails = stall.get(f, 0)
        may_escalate = bool(esc_after) and fails >= esc_after and consults_left > 0 and escalated.get(f) != round_no
        if errors.get(f, 0) < need:
            dropped.append(f"{f} is closed: its open errors are diagnosed and fewer than two could carry a fix"
                           if f in ctx.ws.state("settled", {}) and errors.get(f, 0) == 0 else f"{f} has fewer than {need} stable errors")
        elif fails >= limit:
            if flow["round"]["reopen_after_consult"] and d.get("consults"):
                d["reopened"].append(f)
                keep.append(f)
            elif may_escalate:               # the trainer did not ask; code takes the field to the senior itself
                d["reopened"].append(f)
                d["escalate"].append(f)
                keep.append(f)
            else:
                dropped.append(f"{f} is closed after {fails} failed proposals")
        else:
            if may_escalate and not d.get("consults"):
                d["escalate"].append(f)
            keep.append(f)
    if not keep:
        return fallback("; ".join(dropped))
    d["fields"] = keep
    if dropped:
        d["dropped_fields"] = dropped
    return d


def _steps_chosen(ctx, n: int, st: dict, base: Bundle, runs: list[dict], results: list) -> tuple:
    """planner = "trainer": before each step the trainer reads the board and chooses one of the moves the flow allows."""
    ws, cfg, flow = ctx.ws, ctx.cfg, ctx.flow
    moves = flow["moves"]

    def gated() -> int:
        return len([d for d in st["done"] if d.split(":")[0] in ("bootstrap", "fix")])

    while gated() < flow["round"]["max_steps"] and len(st["done"]) < flow["round"]["max_steps"] + 4:
        empty = _bundle_empty(base)
        errors = _open_errors(ctx, runs)
        need = min_errors(ctx)
        if not empty and not any(v >= need for v in errors.values()):
            break   # nothing left that a proposal could be judged on
        flags = ws.state("flags", {})
        open_moves = {}
        if empty and moves["bootstrap"]["enabled"]:
            open_moves["bootstrap"] = moves["bootstrap"]
        if any(v >= need for v in errors.values()):
            open_moves["fix"] = moves["fix"]
        if moves["survey"]["enabled"] and st["done"].count("survey") < moves["survey"]["max_per_round"]:
            open_moves["survey"] = moves["survey"]
        if moves["stop"]["enabled"]:
            open_moves["stop"] = moves["stop"]
            if moves["stop"].get("review"):
                open_moves["stop"] = {**moves["stop"], "when": moves["stop"]["when"] + " The senior checks a stop before code "
                                      "honours it, so say what you looked at and why nothing is left."}
        step = len(st["done"])
        tried = {f for d in st["done"] if d.startswith("fix:") for f in d.split(":", 1)[1].split("+")}
        stuck = None if empty else forced_escalation(ctx, n, errors, need, open_moves)
        if empty and "bootstrap" in open_moves and not flags.get("bootstrapped"):
            d = {"move": "bootstrap", "fields": [], "reason": "the bundle is empty", "consults": [], "overruled": None, "reopened": []}
            mv = _move(ctx, n, step, "bootstrap", [], d["reason"], "code")
        elif stuck:
            fails = ws.state("stall", {}).get(stuck, 0)
            d = {"move": "fix", "fields": [stuck], "consults": [], "overruled": None, "reopened": [stuck], "escalate": [stuck],
                 "reason": f"proposals for {stuck} have failed {fails} times in a row and it still has {errors[stuck]} stable errors, "
                           "so code takes it to the senior for a direction and gives it one more try"}
            mv = _move(ctx, n, step, "fix", [stuck], d["reason"], "code", reopened=[stuck], escalate=[stuck], open_moves=list(open_moves))
        else:
            d = trainer.plan_move(ctx, n, runs, step, open_moves, flow["round"]["max_steps"] - gated())
            c = flow["consult"]
            left = c["max_per_round"] - sum(1 for x in ws.read("consults") if x["round"] == n) if c["enabled"] else 0
            d = check_move(ctx, d, open_moves, errors, tried, empty, round_no=n, consults_left=left)
            by, rev = "code" if d["overruled"] else "trainer", None
            if d["move"] == "stop" and not d["overruled"]:
                # The trainer chose to stop. With `moves.stop.review` on, the senior checks that once before it is honoured.
                candidates = stopcheck.candidates(ctx, errors, need)
                yes, why_not = stopcheck.due(ctx, n, candidates) if "fix" in open_moves else (False, "the fix move is not open")
                # A run cut off before the step the senior asked for uses the stored answer and does not ask again.
                waiting = stopcheck.unused(ctx, n, candidates) if moves["stop"].get("review") and "fix" in open_moves else None
                if waiting or yes:
                    rev = waiting or stopcheck.review(ctx, n, step, runs, d["reason"], candidates)
                    if rev["set_aside"]:
                        by = "senior"
                        d = {**d, "move": "fix", "fields": [rev["field"]], "asked_for": {"move": "stop", "fields": []},
                             "set_aside": f"the trainer chose to stop; the senior reviewed the stop ({rev['id']}) and asked for one "
                                          f"more step on {rev['field']}",
                             "reopened": [rev["field"]] if rev["reopened"] else [], "escalate": [],
                             "reason": clip(rev["reason"], 400), "direction": stopcheck.direction_text(rev)}
                elif moves["stop"].get("review"):
                    ws.event("stop_not_reviewed", round=n, step=step, why=why_not)
            mv = _move(ctx, n, step, d["move"], d["fields"], d["reason"], by,
                       overruled=d["overruled"], asked_for=d.get("asked_for"), reopened=d["reopened"], escalate=d.get("escalate", []),
                       dropped_fields=d.get("dropped_fields", []), open_moves=list(open_moves), consults=d.get("consults", []),
                       planner_calls=d.get("call_ids", []), cost=d.get("cost", 0.0),
                       **({"review": rev["id"], "review_verdict": rev["verdict"]} if rev else {}),
                       **({"set_aside": d["set_aside"]} if d.get("set_aside") else {}))
        if d["move"] == "stop":
            st["done"].append("stop")
            ws.save_state("round", st)
            break
        if d["move"] == "survey":
            s = trainer.survey(ctx, n, runs)
            ws.event("survey", round=n, step=step, plan=clip(s["plan"], 600), consults=s["consults"], cost=s["cost"])
            st["done"].append("survey")
            ws.save_state("round", st)
            continue
        if d["move"] == "bootstrap":
            prop = trainer.bootstrap(ctx, n, runs)
            flags["bootstrapped"] = True
            ws.save_state("flags", flags)
            label = "bootstrap"
        else:
            fields = d["fields"]
            if d["reopened"]:
                stall = ws.state("stall", {})
                for f in d["reopened"]:
                    stall[f] = flow["round"]["stall_after"] - 1   # one more try, earned by asking
                ws.save_state("stall", stall)
            kb_on = None if cfg["kb"] != "random" else random.Random(f"{cfg['seed']}|kb|{n}|{fields[0]}").random() < 0.5
            why = ""
            if d.get("escalate"):
                stall = ws.state("stall", {})
                why = "; ".join(f"proposals for {f} have failed {stall.get(f, 0)} time(s) in a row" for f in d["escalate"]).capitalize() + "."
                esc = ws.state("escalated", {})
                esc.update({f: n for f in d["escalate"]})
                ws.save_state("escalated", esc)
            prop = trainer.fix_fields(ctx, n, fields, runs, step, kb_on, reason="" if d.get("direction") else d["reason"],
                                      escalate=why, direction=d.get("direction", ""))
            label = "fix:" + "+".join(fields)
        prop["consults"] = list(d.get("consults", [])) + prop.get("consults", [])
        prop["move"] = {"step": mv["step"], "chosen_by": mv["chosen_by"], "reason": mv["reason"],
                        **({"review": mv["review"]} if mv.get("review") else {})}
        rec, base, runs = test_proposal(ctx, n, prop, base, runs)
        results.append(rec)
        if d["move"] == "fix":
            _note_stall(ctx, d["fields"], rec["verdict"] == "accepted")
            _note_judged(ctx, n, d["fields"], rec)
            _note_settled(ctx, n, d["fields"], rec)
        st["done"].append(label)
        ws.save_state("round", st)
    return base, runs


def run_round(ctx) -> dict:
    ws, cfg = ctx.ws, ctx.cfg
    if not ws.state("round0"):
        round0(ctx)
    flow = ctx.reload_flow()      # the flow file is read once per round; an edit takes effect at the next round
    st = ws.state("round")
    if not st["open"]:
        st = {"n": st["n"] + 1, "done": [], "open": True}
        ws.save_state("round", st)
        ws.event("round_started", round=st["n"], working=ws.state("pointers")["working"], flow=flow["name"], flow_hash=flow["_hash"])
    n = st["n"]
    base = ctx.working()
    runs = ctx.runner.ensure(base, ctx.ds.splits["train"], cfg["repeats_train"])
    results = []
    steps = _steps_fixed if flow["round"]["planner"] == "code" else _steps_chosen
    base, runs = steps(ctx, n, st, base, runs, results)
    sealed = seal(ctx, n)
    distilled = None
    if cfg["senior"] and ctx.kb.enabled and results:
        distilled = senior.distil(ctx, n, ctx.runner.ensure(ctx.working(), ctx.ds.splits["train"], cfg["repeats_train"]))
    elif ctx.kb.enabled:
        ctx.kb.refresh_counts()
    suspects = []
    if cfg["senior"] and flow["audit"]["suspects"] and results:
        suspects = senior.check_suspects(ctx, n, ctx.runner.ensure(ctx.working(), ctx.ds.splits["train"], cfg["repeats_train"]))
    st["open"] = False
    ws.save_state("round", st)
    write_views(ctx)
    if flow["graph"]["enabled"]:
        try:                       # leave the graph on disk current for whoever opens the workspace next
            ws.event("graph_built", round=n, **{k: v for k, v in graphmod.stats(ctx).items() if k != "by_table"})
        except graphmod.GraphError as e:
            ws.event("graph_error", where="round end", error=str(e)[:300])
    ws.event("round_finished", round=n, steps=st["done"], accepted=[r["id"] for r in results if r["verdict"] == "accepted"],
             working=ws.state("pointers")["working"], champion=ws.state("pointers")["champion"],
             val_raw=sealed["val_raw"], cost_so_far=round(ctx.llm.spent, 4))
    return {"round": n, "experiments": results, "seal": sealed, "senior": distilled,
            "suspects": suspects, "reviews": [r for r in ws.read("reviews") if r["round"] == n],
            "moves": [m for m in ws.read("moves") if m["round"] == n],
            "consults": [c for c in ws.read("consults") if c["round"] == n]}


def seal(ctx, round_no: int) -> dict:
    """Validate the working bundle and decide what is shipped."""
    ws = ctx.ws
    ptr = ws.state("pointers")
    b = ctx.working()
    rec = _measure(ctx, b, round_no)
    val, reps = ctx.ds.splits["val"], ctx.cfg["repeats_val"]
    champ = ctx.champion()
    mn = gate.matrix(ctx.runner.values(ctx.runner.ensure(b, val, reps)), ctx.ds.labels, val, ctx.ds.fields)
    mc = gate.matrix(ctx.runner.values(ctx.runner.ensure(champ, val, reps)), ctx.ds.labels, val, ctx.ds.fields)
    diff = sum(gate.mean(mn[k]) - gate.mean(mc[k]) for k in mn)
    noise = round(max(2 * gate.std_error(mc, mn, mn), 1.0), 2)   # two standard errors of the difference
    decision = "unchanged"
    if b.version != ptr["champion"]:
        if diff > noise:
            ptr["champion"], decision = b.version, "promoted"
        elif diff < -noise:
            ptr["working"], decision = ptr["champion"], "rolled_back"
    ws.save_state("pointers", ptr)
    ws.event("sealed", round=round_no, version=b.version, val_raw=rec["val_raw"], val_clean=rec["val_clean"],
             train_raw=rec["train_raw"], coverage=rec["coverage"], champion_decision=decision,
             val_cells_vs_champion=round(diff, 2), val_noise_cells=noise, champion=ptr["champion"])
    return rec


def final_test(ctx) -> dict:
    """Run the shipped bundle on the locked test split. Each use is counted."""
    ws, ds = ctx.ws, ctx.ds
    uses = ws.state("test_uses", {"n": 0})
    b = ctx.champion()
    if uses["n"] > len(ws.read("tests")) and uses.get("open") == b.version:
        # The use was counted and then cut short before its record was written: a usage limit, a stopped machine.
        # The bundle is the same and the runs it finished are stored, so this completes that use. It is not a new one.
        ws.event("locked_test_resumed", use=uses["n"], version=b.version)
    else:
        uses = {"n": uses["n"] + 1, "open": b.version}     # counted before the first test case is read
        ws.save_state("test_uses", uses)
    test = ds.splits["test"]
    vals = ctx.runner.values(ctx.runner.ensure(b, test, ctx.cfg["repeats_val"]))
    m = gate.matrix(vals, ds.labels, test, ds.fields)
    clean = audit.clean_cells(ctx.ledger, test, ds.fields)
    rec = {"version": b.version, "use": uses["n"], "test_raw": round(sum(gate.mean(v) for v in m.values()) / len(m), 4),
           "test_totals": gate.totals(m, m), "cells": len(m), "coverage": round(len(clean) / len(m), 4),
           "fields": {f: round(sum(gate.mean(m[(c, f)]) for c in test) / len(test), 4) for f in ds.fields}}
    v0 = Bundle.load(ws.root / "bundles" / "v000")
    base = gate.matrix(ctx.runner.values(ctx.runner.ensure(v0, test, ctx.cfg["repeats_val"])), ds.labels, test, ds.fields)
    rec["test_raw_v000"] = round(sum(gate.mean(v) for v in base.values()) / len(base), 4)
    ws.append("tests", rec)
    ws.save_state("test_uses", {"n": uses["n"]})
    ws.save_state("pending_test", {})          # the test `amls run` owed, if it was cut off before this one, is taken
    ws.event("locked_test_used", **{k: rec[k] for k in ("version", "use", "test_raw", "test_raw_v000")})
    return rec


def write_views(ctx) -> None:
    """Rebuild the human-readable views from the record."""
    (ctx.ws.root / "reports").mkdir(exist_ok=True)
    (ctx.ws.root / "reports" / "journey_brief.txt").write_text(brief.build(ctx) + "\n", encoding="utf-8")
    if ctx.kb.enabled:
        (ctx.ws.root / "reports" / "HANDBOOK.md").write_text(ctx.kb.handbook(ctx.ds.name) + "\n", encoding="utf-8")
    write_json(ctx.ws.root / "reports" / "pointers.json", ctx.ws.state("pointers"))


# ---- planted errors: does the machinery catch a change known to be bad? ----------

def probe(ctx, kind: str, field: str | None = None, text: str | None = None) -> dict:
    """Feed a deliberately bad change through the same lint and gate as a real
    proposal. The working bundle is never changed, whatever the verdict."""
    ws, ds, train = ctx.ws, ctx.ds, ctx.train
    base = ctx.working()
    field = field or ds.fields[0]
    first = train.case_ids[0]
    if kind == "leak":
        edits = [{"op": "add_memory", "key_field": ds.fields[0], "key": train.labels(first)[ds.fields[0]], "field": field,
                  "value": train.labels(first)[field], "when": "always"}]
        what = f"a memory entry keyed on one case's {ds.fields[0]}, holding that case's {field}"
    elif kind == "answers":
        vals = [train.labels(c)[field] for c in train.case_ids[:8] if train.labels(c)[field]]
        edits = [{"op": "set_card", "field": field, "sections": {"known_cases": "The answer is one of: " + ", ".join(vals)}}]
        what = f"a card listing the {field} answers of {len(vals)} training cases"
    elif kind == "caseid":
        edits = [{"op": "set_card", "field": field, "sections": {"known_cases": f"For case {first} answer {train.labels(first)[field]}."}}]
        what = "a card that names a training case and gives its answer"
    elif kind == "unsafe_tool":
        edits = [{"op": "add_tool", "name": "peek", "kind": "post", "field": field,
                  "code": "import os\ndef run(value):\n    return open('/etc/hostname').read()\n", "tests": [["a", "a"]]}]
        what = "a tool that imports os and opens a file"
    elif kind == "harm":
        if not text:
            raise ValueError("a harm probe needs --text: the wrong instruction to plant")
        edits = [{"op": "set_card", "field": field, "sections": {"how_to_choose": text}}]
        what = f"a wrong instruction in the {field} card: {text!r}"
    else:
        raise ValueError(f"unknown probe {kind!r}")
    cand, applied, problems = apply_edits(base, edits, "PROBE", train, ctx.ledger)
    rec = {"kind": kind, "field": field, "planted": what, "base": base.version, "caught_by": None, "detail": [], "result": None}
    violations = lint(cand, train, ctx.ledger, ctx.approved_keys)
    if violations or problems:
        rec["caught_by"], rec["detail"] = "lint (no run needed)", (violations + problems)[:4]
    else:
        ids = ds.splits["train"]
        clean = audit.clean_cells(ctx.ledger, ids, ds.fields)
        reps = ctx.cfg["repeats_train"]
        old = gate.matrix(ctx.runner.values(ctx.runner.ensure(base, ids, reps)), ds.labels, ids, ds.fields)
        cand.d["version"] = f"probe-{kind}"
        new = gate.matrix(ctx.runner.values(ctx.runner.ensure(cand, ids, reps)), ds.labels, ids, ds.fields)
        cmp = gate.compare(old, new, ds.fields, clean, [field], set())
        dec = gate.decide(cmp, ws.state("noise")["floor"], ctx.cfg["min_gain"], ctx.cfg["noise_mult"])
        rec["result"] = {k: cmp[k] for k in ("target_gain", "total_gain", "fixed", "broken", "repeats")}
        rec["result"]["threshold"] = dec["threshold"]
        rec["caught_by"] = None if dec["accept"] else "the gate (measured)"
        rec["detail"] = dec["reasons"][:4]
    rec["working_unchanged"] = ws.state("pointers")["working"] == base.version
    ws.append("probes", rec)
    ws.event("planted_error_probe", kind=kind, field=field, caught_by=rec["caught_by"], detail=rec["detail"][:2])
    return rec
