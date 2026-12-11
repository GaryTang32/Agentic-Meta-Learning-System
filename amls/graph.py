"""The journey graph: one live graph database per workspace.

What it holds
  the trainer's journey   the causes it named, how it approached them, the solutions it proposed, the rivals it
                          ruled out, and how causes relate to each other. Written by the trainer, as words.
  the measured record     experiments with their verdict and gain, the notes each edit rests on, bundle versions,
                          consultations and lessons. Written by code, as facts.
  the method level        error types and kinds of fix, and how each kind fared on each error type, in this run and
                          on earlier problems.

How it is kept
  The files and logs are the record. The graph is rebuilt from them whenever they have changed, so it is current
  whenever it is read: by the trainer in the middle of a run, by the senior, or from the command line. It can never
  disagree with the record. Delete graph.lbug and it comes back.

The engine is LadybugDB, an embedded property-graph database queried in Cypher (MIT licence; the maintained
continuation of Kuzu). It runs inside the process and stores one file. There is no server.
"""
from __future__ import annotations

import json
import os
import re
from collections import Counter, defaultdict
from pathlib import Path

from . import audit
from .util import clip, read_json, without_case_ids, write_json

SCHEMA_VERSION = 3
FILE, META, PRIOR = "graph.lbug", "graph.meta.json", "prior_graph.json"

# Node tables: every one has a string `id` as its key.
NODES = {
    "Problem": {},
    "Field": {"problem": "STRING"},
    "ErrorType": {"meaning": "STRING"},
    "Pattern": {"meaning": "STRING"},
    "FixKind": {},
    "Skill": {},
    "TrainCase": {"problem": "STRING"},
    "Note": {"text": "STRING", "fix": "STRING", "status": "STRING", "error_type": "STRING", "round": "INT64",
             "senior_verdict": "STRING", "problem": "STRING"},
    "Cause": {"name": "STRING", "text": "STRING", "cases": "INT64", "notes": "INT64", "suggested": "STRING", "problem": "STRING"},
    "Experiment": {"round": "INT64", "kind": "STRING", "verdict": "STRING", "gain": "DOUBLE", "unseen_gain": "DOUBLE",
                   "threshold": "DOUBLE", "predicted": "INT64", "fixed": "INT64", "broken": "INT64", "claim": "STRING",
                   "reason": "STRING", "repair": "STRING", "rethought": "BOOL", "escalated": "BOOL", "chosen_by": "STRING",
                   "why": "STRING", "problem": "STRING"},
    "Approach": {"text": "STRING", "tools": "STRING", "skills": "STRING", "asked_senior": "BOOL", "rethought": "BOOL", "problem": "STRING"},
    "Solution": {"kind": "STRING", "text": "STRING", "expect": "INT64", "outcome": "STRING", "named": "INT64", "turned": "INT64",
                 "problem": "STRING"},
    "Rival": {"text": "STRING", "ruled_out": "STRING", "problem": "STRING"},
    "Lesson": {"kind": "STRING", "scope": "STRING", "status": "STRING", "author": "STRING", "applies_when": "STRING",
               "statement": "STRING", "general": "STRING", "tried": "INT64", "worked": "INT64", "contradicted": "INT64",
               "from_problem": "STRING"},
    "Consultation": {"round": "INT64", "opened_by": "STRING", "topic": "STRING", "direction": "STRING", "prediction": "STRING",
                     "rounds": "INT64", "cost": "DOUBLE", "problem": "STRING"},
    "Bundle": {"parent": "STRING", "sealed_round": "INT64", "val_raw": "DOUBLE", "shipped": "BOOL", "problem": "STRING"},
}
# Relationship tables: the pairs of node tables each may join, and its properties.
RELS = {
    "ABOUT": ([("Note", "Field"), ("Cause", "Field"), ("Consultation", "Field")], {}),
    "IN_CASE": ([("Note", "TrainCase")], {}),
    "SHOWS": ([("Note", "Cause")], {}),
    "OF_TYPE": ([("Cause", "ErrorType")], {"n": "INT64"}),
    "MATCHES": ([("Note", "Pattern")], {"instance": "STRING"}),
    "HAS_PATTERN": ([("Cause", "Pattern")], {"n": "INT64"}),
    "TARGETS": ([("Experiment", "Field")], {"fixed": "INT64", "broken": "INT64"}),
    "AIMED_AT": ([("Experiment", "ErrorType")], {"cells": "INT64"}),
    # named, turned: the cells the edits of this kind named in their notes, and how many of them the run turned right.
    # The verdict and the gain belong to the whole proposal; these two belong to the kind.
    "USED_FIX": ([("Experiment", "FixKind")], {"named": "INT64", "turned": "INT64"}),
    "RESTS_ON": ([("Experiment", "Note")], {"edit": "STRING"}),
    "ADDRESSED": ([("Experiment", "Cause")], {}),
    "APPROACHED_BY": ([("Experiment", "Approach")], {}),
    "PROPOSED": ([("Experiment", "Solution")], {}),
    "ANSWERS": ([("Solution", "Cause")], {}),
    "OF_KIND": ([("Solution", "FixKind")], {}),
    "CONSIDERED": ([("Experiment", "Rival")], {}),
    "RIVAL_OF": ([("Rival", "Cause")], {}),
    "RELATED": ([("Cause", "Cause")], {"how": "STRING"}),
    "PRODUCED": ([("Experiment", "Bundle")], {}),
    "TESTED_ON": ([("Experiment", "Bundle")], {}),
    "CHILD_OF": ([("Bundle", "Bundle")], {}),
    "FOLLOWED": ([("Experiment", "Consultation")], {}),
    "USED_LESSON": ([("Experiment", "Lesson")], {}),
    "CONTRADICTED": ([("Experiment", "Lesson")], {}),
    "LEARNED": ([("Experiment", "Lesson")], {}),
    "EVIDENCE": ([("Lesson", "Experiment")], {}),
    "USED_SKILL": ([("Experiment", "Skill")], {}),
}
FIX_KINDS = ("rule", "tool", "memory", "keyed rule", "mapping", "group", "none", "other")
# What carries over to a later problem: the method, not the cases.
_TRANSFER_NODES = ("Problem", "Field", "ErrorType", "Pattern", "FixKind", "Skill", "Cause", "Experiment", "Approach", "Solution", "Rival")
_TRANSFER_RELS = ("OF_TYPE", "HAS_PATTERN", "TARGETS", "AIMED_AT", "USED_FIX", "ADDRESSED", "APPROACHED_BY", "PROPOSED", "ANSWERS", "OF_KIND",
                  "CONSIDERED", "RIVAL_OF", "RELATED", "USED_SKILL")
_GLOBAL = ("ErrorType", "Pattern", "FixKind", "Skill")


class GraphError(RuntimeError):
    pass


def available() -> bool:
    try:
        import real_ladybug  # noqa: F401
        return True
    except ImportError:
        return False


def _engine():
    try:
        import real_ladybug
        return real_ladybug
    except ImportError as e:
        raise GraphError("the journey graph needs the graph database package: pip install real-ladybug") from e


def slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", (name or "").lower()).strip("-")[:80] or "unnamed"


def cause_id(name: str) -> str:
    return "cause:" + slug(name)


# ---- from the records to nodes and relationships --------------------------------------------------------------

class _Data:
    def __init__(self):
        self.nodes: dict[str, dict[str, dict]] = {t: {} for t in NODES}
        self.rels: dict[str, dict[tuple, dict]] = {r: {} for r in RELS}

    def node(self, table: str, id_: str, **props) -> str:
        row = self.nodes[table].setdefault(id_, {"id": id_})
        row.update({k: v for k, v in props.items() if v is not None})
        return id_

    def rel(self, name: str, a: tuple[str, str], b: tuple[str, str], **props) -> None:
        if a[1] in self.nodes[a[0]] and b[1] in self.nodes[b[0]]:
            self.rels[name].setdefault((a[0], a[1], b[0], b[1]), {}).update({k: v for k, v in props.items() if v is not None})

    def as_json(self) -> dict:
        return {"nodes": {t: list(rows.values()) for t, rows in self.nodes.items()},
                "rels": {r: [[*k, v] for k, v in rows.items()] for r, rows in self.rels.items()}}


def _tools_used(e: dict) -> str:
    seq = [t["tool"] for t in e.get("tool_calls", []) if not t["tool"].startswith("(")]
    out = []
    for t in seq:                      # the order of first use, with a count
        if t not in out:
            out.append(t)
    return " > ".join(f"{t}×{seq.count(t)}" if seq.count(t) > 1 else t for t in out)


def collect(ctx) -> _Data:
    """Everything the graph holds, read from this workspace's files. Pure: it writes nothing."""
    ws, ds, d = ctx.ws, ctx.ds, _Data()
    P = ds.name
    d.node("Problem", P)
    for f in ds.fields:
        d.node("Field", f, problem=P)
    for k, v in audit.HINTS.items():
        if k != "ok":
            d.node("ErrorType", k, meaning=v)
    for k in FIX_KINDS:
        d.node("FixKind", k)
    for k, v in audit.PATTERNS.items():
        d.node("Pattern", k, meaning=v)

    # Notes, the cases they are about, and the causes they name.
    status = ws.state("note_status", {})
    verdicts = {c["note"]: c["senior_verdict"] for c in ws.read("ledger_changes") if c.get("kind") == "suspect_check" and c.get("note")}
    by_cause: dict[str, list[dict]] = defaultdict(list)
    for n in ws.read("notes"):
        d.node("TrainCase", n["case"], problem=P)
        d.node("Note", n["id"], text=clip(n.get("text", ""), 400), fix=n.get("fix", ""), status=status.get(n["id"], "open"),
               error_type=n.get("hint", ""), round=n.get("round", 0), senior_verdict=verdicts.get(n["id"], ""), problem=P)
        d.rel("ABOUT", ("Note", n["id"]), ("Field", n["field"]))
        d.rel("IN_CASE", ("Note", n["id"]), ("TrainCase", n["case"]))
        for pat, inst in audit.note_patterns(n):        # how the answer differs from the label, by code
            d.rel("MATCHES", ("Note", n["id"]), ("Pattern", pat), instance=inst)
        by_cause[cause_id(n.get("cause", ""))].append(n)
    for cid, ns in by_cause.items():
        d.node("Cause", cid, name=ns[0].get("cause", ""), cases=len({n["case"] for n in ns}), notes=len(ns),
               suggested=Counter(n.get("fix", "") for n in ns).most_common(1)[0][0], text="", problem=P)
        for n in ns:
            d.rel("SHOWS", ("Note", n["id"]), ("Cause", cid))
            d.rel("ABOUT", ("Cause", cid), ("Field", n["field"]))
        for hint, k in Counter(n.get("hint", "") for n in ns).items():
            if hint in d.nodes["ErrorType"]:
                d.rel("OF_TYPE", ("Cause", cid), ("ErrorType", hint), n=k)
        for pat, k in Counter(p for n in ns for p, _ in audit.note_patterns(n)).items():
            d.rel("HAS_PATTERN", ("Cause", cid), ("Pattern", pat), n=k)
    note_cause = {n["id"]: cause_id(n.get("cause", "")) for n in ws.read("notes")}

    # Bundle versions.
    seals = {s["version"]: s for s in ws.read("seals")}
    champion = ws.state("pointers", {}).get("champion")
    for p in sorted((ws.root / "bundles").glob("v[0-9]*")):
        b = read_json(p / "bundle.json")
        s = seals.get(b["version"])
        d.node("Bundle", b["version"], parent=b.get("parent") or "", sealed_round=s["round"] if s else None,
               val_raw=s["val_raw"] if s else None, shipped=b["version"] == champion, problem=P)
    for v, row in list(d.nodes["Bundle"].items()):
        if row.get("parent"):
            d.rel("CHILD_OF", ("Bundle", v), ("Bundle", row["parent"]))

    # Lessons and consultations.
    for it in ctx.kb.items(include_retired=True):
        d.node("Lesson", it["id"], kind=it.get("kind", ""), scope=it.get("scope", ""), status=it.get("status", ""),
               author=it.get("author") or "senior", applies_when=clip(it.get("applies_when", ""), 400),
               statement=clip(it.get("statement", ""), 500), general=clip(it.get("general", ""), 400), tried=it.get("tried", 0),
               worked=it.get("worked", 0), contradicted=it.get("contradicted", 0), from_problem=(it.get("origin") or {}).get("problem", P))
    for c in ws.read("consults"):
        d.node("Consultation", c["id"], round=c.get("round", 0), opened_by=c.get("opened_by", "the trainer"), topic=clip(c.get("topic", ""), 300),
               direction=clip(c.get("direction") or "", 600), prediction=clip(c.get("prediction") or "", 300),
               rounds=c.get("rounds", 0), cost=float(c.get("cost") or 0), problem=P)
        for f in c.get("targets", []):
            d.rel("ABOUT", ("Consultation", c["id"]), ("Field", f))

    # Experiments: the measured record of every proposal.
    journeys = {j["experiment"]: j for j in ws.read("journey")}
    moves = {}
    for e in ws.read("experiments"):
        r, mv = e.get("result") or {}, e.get("move") or {}
        eid = e["id"]
        d.node("Experiment", eid, round=e["round"], kind=e["kind"], verdict=e["verdict"], gain=r.get("target_gain"),
               unseen_gain=r.get("unseen_gain"), threshold=r.get("threshold"), predicted=e["prediction"].get("fixed"),
               fixed=r.get("fixed"), broken=r.get("broken"), claim=clip(e.get("claim", ""), 400),
               reason=clip("; ".join(e.get("reasons") or []), 300), repair=(e.get("repair") or {}).get("outcome", ""),
               rethought=bool(e.get("rethink")), escalated=bool(e.get("escalated")), chosen_by=mv.get("chosen_by", ""),
               why=clip(mv.get("reason", ""), 300), problem=P)
        me = ("Experiment", eid)
        per = r.get("per_field") or {}
        for f in e["targets"]:
            p = per.get(f) or {}
            d.rel("TARGETS", me, ("Field", f), fixed=len(p.get("fixed", [])) if p else None, broken=len(p.get("broken", [])) if p else None)
        for hint, k in (e.get("hints") or {}).items():
            d.rel("AIMED_AT", me, ("ErrorType", hint), cells=k)
        kinds = [k for k in e.get("fix_types", []) if k in FIX_KINDS] or (["none"] if e["kind"] == "fix" else [])
        credit = e.get("credit") or {}
        own: dict[str, set] = {}
        for c in credit.get("edits", []):
            own.setdefault(c["kind"], set()).update(c["notes"])
        for k in kinds:
            ids = own.get(k)
            d.rel("USED_FIX", me, ("FixKind", k), named=len(ids) if ids else None,
                  turned=sum(bool(credit["notes"].get(i)) for i in ids) if ids else None)
        for en in e.get("edit_notes", []):
            for i in en["notes"]:
                d.rel("RESTS_ON", me, ("Note", i), edit=en["edit"])
                if i in note_cause:
                    d.rel("ADDRESSED", me, ("Cause", note_cause[i]))
        d.rel("TESTED_ON", me, ("Bundle", e["base"]))
        if e.get("new_version"):
            d.rel("PRODUCED", me, ("Bundle", e["new_version"]))
        for c in e.get("consults", []):
            d.rel("FOLLOWED", me, ("Consultation", c))
        for k in e.get("kb_used", []):
            d.rel("USED_LESSON", me, ("Lesson", k))
        for k in e.get("kb_contradicted", []):
            d.rel("CONTRADICTED", me, ("Lesson", k))
        if e.get("heuristic_id"):
            d.rel("LEARNED", me, ("Lesson", e["heuristic_id"]))
        for s in e.get("skills_used", []):
            d.node("Skill", s)
            d.rel("USED_SKILL", me, ("Skill", s))

        # The trainer's own account of this step.
        j = journeys.get(eid) or {}
        tools = _tools_used(e)
        if j.get("approach") or tools:
            d.node("Approach", f"A:{eid}", text=clip(j.get("approach", ""), 700), tools=tools, skills=", ".join(e.get("skills_used", [])),
                   asked_senior=bool(e.get("consults")), rethought=bool(e.get("rethink")), problem=P)
            d.rel("APPROACHED_BY", me, ("Approach", f"A:{eid}"))
        for c in j.get("causes", []):
            cid = cause_id(c["name"])
            d.node("Cause", cid, name=d.nodes["Cause"].get(cid, {}).get("name") or c["name"], text=clip(c.get("text", ""), 400), problem=P)
            d.nodes["Cause"][cid].setdefault("cases", 0)
            d.nodes["Cause"][cid].setdefault("notes", 0)
            d.rel("ADDRESSED", me, ("Cause", cid))
            for f in e["targets"]:
                d.rel("ABOUT", ("Cause", cid), ("Field", f))
            if c.get("error") in d.nodes["ErrorType"] and not any(k[1] == cid for k in d.rels["OF_TYPE"]):
                d.rel("OF_TYPE", ("Cause", cid), ("ErrorType", c["error"]), n=0)     # the trainer's word; no note counted it
        for i, s in enumerate(j.get("solutions", []), 1):
            sid = f"S:{eid}:{i}"
            kind = s.get("kind", "") if s.get("kind") in FIX_KINDS else "other"
            # A solution answers a cause, and the notes say which cells show that cause. So each solution of a proposal
            # can be counted on its own cells, though the gate measured the proposal once.
            mine = [i for i in (credit.get("notes") or {}) if s.get("for") and note_cause.get(i) == cause_id(s["for"])]
            d.node("Solution", sid, kind=kind, text=clip(s.get("text", ""), 400), expect=s.get("expect"),
                   outcome="left alone" if kind == "none" else e["verdict"], named=len(mine) if mine else None,
                   turned=sum(bool(credit["notes"][i]) for i in mine) if mine else None, problem=P)
            d.rel("PROPOSED", me, ("Solution", sid))
            d.rel("OF_KIND", ("Solution", sid), ("FixKind", kind))
            if s.get("for"):
                cid = cause_id(s["for"])
                if cid not in d.nodes["Cause"]:
                    d.node("Cause", cid, name=s["for"], text="", cases=0, notes=0, problem=P)
                d.rel("ANSWERS", ("Solution", sid), ("Cause", cid))
                d.rel("ADDRESSED", me, ("Cause", cid))
        for i, rv in enumerate(j.get("rivals", []), 1):
            rid = f"R:{eid}:{i}"
            d.node("Rival", rid, text=clip(rv.get("text", ""), 300), ruled_out=clip(rv.get("ruled_out", ""), 300), problem=P)
            d.rel("CONSIDERED", me, ("Rival", rid))
            if rv.get("for") and cause_id(rv["for"]) in d.nodes["Cause"]:
                d.rel("RIVAL_OF", ("Rival", rid), ("Cause", cause_id(rv["for"])))
        moves[eid] = j
    for j in journeys.values():           # links between causes are made last, when every cause is known
        for rl in j.get("related", []):
            a, b = cause_id(rl.get("from", "")), cause_id(rl.get("to", ""))
            d.rel("RELATED", ("Cause", a), ("Cause", b), how=clip(rl.get("how", ""), 200))
    for it in ctx.kb.items(include_retired=True):
        for ev in it.get("evidence", []):
            d.rel("EVIDENCE", ("Lesson", it["id"]), ("Experiment", ev))

    # What earlier problems learned about method, copied in when this workspace was created.
    prior = ws.root / "kb" / PRIOR
    if prior.exists():
        _merge(d, read_json(prior))
    return d


def _merge(d: _Data, other: dict) -> None:
    for t, rows in other.get("nodes", {}).items():
        for row in rows:
            if t in d.nodes and row["id"] not in d.nodes[t]:
                d.nodes[t][row["id"]] = dict(row)
    for r, rows in other.get("rels", {}).items():
        for ta, a, tb, b, props in rows:
            if r in d.rels:
                d.rel(r, (ta, a), (tb, b), **props)


def export_method(ctx) -> dict:
    """The part of this workspace's graph that may travel to a later problem: error types, kinds of fix, causes,
    approaches, solutions and the measured outcome of each experiment. No notes, no cases, no bundles.
    Every id is prefixed with the problem it came from."""
    d, P = collect(ctx), ctx.ds.name

    def new(table: str, id_: str) -> str:
        return id_ if table in _GLOBAL or "/" in id_ else f"{P}/{id_}"

    ids = {c for cs in ctx.ds.splits.values() for c in cs}

    def clean(props: dict) -> dict:           # the words travel; the cases they point at do not
        return {k: without_case_ids(v, ids) if isinstance(v, str) and k != "id" else v for k, v in props.items()}

    out = {"nodes": {}, "rels": {}}
    for t in _TRANSFER_NODES:
        out["nodes"][t] = [{**clean(row), "id": new(t, row["id"])} for row in d.nodes[t].values()]
    for r in _TRANSFER_RELS:
        out["rels"][r] = [[ta, new(ta, a), tb, new(tb, b), clean(props)] for (ta, a, tb, b), props in d.rels[r].items()]
    return out


def import_from(ctx, source_ctx) -> int:
    """Called once, when a workspace is created with knowledge from an earlier one."""
    data = export_method(source_ctx)
    write_json(ctx.ws.root / "kb" / PRIOR, data)
    return sum(len(v) for v in data["nodes"].values())


# ---- the database ---------------------------------------------------------------------------------------------

def _fingerprint(ctx) -> str:
    root, parts = ctx.ws.root, [f"schema{SCHEMA_VERSION}"]
    files = [root / "log" / f"{n}.jsonl" for n in ("notes", "experiments", "journey", "consults", "seals", "ledger_changes", "kb_ops")]
    files += [root / "state" / "note_status.json", root / "state" / "pointers.json", root / "kb" / PRIOR]
    files += sorted((root / "kb" / "items").glob("*.md")) if (root / "kb" / "items").exists() else []
    for f in files:
        if f.exists():
            st = f.stat()
            parts.append(f"{f.name}:{st.st_size}:{st.st_mtime_ns}")
    parts.append("bundles:" + ",".join(sorted(p.name for p in (root / "bundles").glob("v[0-9]*"))))
    return "|".join(parts)


def _open(path: Path, read_only: bool):
    lb = _engine()
    db = lb.Database(str(path), read_only=read_only)
    return db, lb.Connection(db)


def _close(db, conn) -> None:
    for x in (conn, db):
        try:
            x.close()
        except Exception:  # noqa: BLE001  closing twice is harmless
            pass


def _ddl() -> list[str]:
    out = []
    for t, cols in NODES.items():
        out.append(f"CREATE NODE TABLE {t}(id STRING, " + "".join(f"{c} {ty}, " for c, ty in cols.items()) + "PRIMARY KEY(id))")
    for r, (pairs, props) in RELS.items():
        out.append(f"CREATE REL TABLE {r}(" + ", ".join(f"FROM {a} TO {b}" for a, b in pairs)
                   + "".join(f", {c} {ty}" for c, ty in props.items()) + ")")
    return out


def _load(path: Path, d: _Data) -> dict:
    """Write a complete graph to a new database file."""
    for p in path.parent.glob(path.name + "*"):
        p.unlink()
    db, conn = _open(path, read_only=False)
    try:
        for stmt in _ddl():
            conn.execute(stmt)
        counts = {}
        for t, cols in NODES.items():
            rows = [{"id": r["id"], **{c: r.get(c) for c in cols}} for r in d.nodes[t].values()]
            counts[t] = len(rows)
            if rows:
                conn.execute(f"UNWIND $rows AS r CREATE (:{t} {{id: r.id" + "".join(f", {c}: CAST(r.{c} AS {ty})" for c, ty in cols.items()) + "})",
                             {"rows": _typed(rows, cols)})
        for r, (pairs, props) in RELS.items():
            counts[r] = len(d.rels[r])
            for a, b in pairs:
                rows = [{"a": k[1], "b": k[3], **{c: v.get(c) for c in props}} for k, v in d.rels[r].items() if (k[0], k[2]) == (a, b)]
                if rows:
                    conn.execute(f"UNWIND $rows AS r MATCH (x:{a} {{id: r.a}}), (y:{b} {{id: r.b}}) CREATE (x)-[:{r}"
                                 + (" {" + ", ".join(f"{c}: CAST(r.{c} AS {ty})" for c, ty in props.items()) + "}" if props else "") + "]->(y)",
                                 {"rows": _typed(rows, props)})
        conn.execute("CHECKPOINT")
    finally:
        _close(db, conn)
    return counts


def _typed(rows: list[dict], cols: dict) -> list[dict]:
    """Every row gets every column, in the column's type. A missing value stays missing (NULL in the database)."""
    cast = {"STRING": str, "INT64": int, "DOUBLE": float, "BOOL": bool}
    out = []
    for r in rows:
        row = dict(r)
        for c, ty in cols.items():
            v = row.get(c)
            row[c] = None if v is None or (isinstance(v, float) and v != v) else cast[ty](v)
        out.append(row)
    return out


def ensure(ctx) -> Path:
    """Make the database current. Cheap when nothing has changed since it was last built."""
    root = ctx.ws.root
    path, meta = root / FILE, root / META
    fp = _fingerprint(ctx)
    if path.exists() and meta.exists() and read_json(meta).get("fingerprint") == fp:
        return path
    tmp = root / (FILE + ".building")
    counts = _load(tmp, collect(ctx))
    for p in root.glob(FILE + ".building*"):          # the database file and anything the engine left beside it
        os.replace(p, root / p.name.replace(".building", ""))
    write_json(meta, {"fingerprint": fp, "schema": SCHEMA_VERSION, "counts": counts, "engine": _engine().__version__})
    return path


def rebuild(ctx) -> dict:
    for p in ctx.ws.root.glob(FILE + "*"):
        p.unlink()
    (ctx.ws.root / META).unlink(missing_ok=True)
    ensure(ctx)
    return read_json(ctx.ws.root / META)["counts"]


def run(ctx, cypher: str, params: dict | None = None, timeout_ms: int = 5000) -> tuple[list[str], list[list]]:
    """A read-only query. The database is opened read-only, so no query can change it."""
    path = ensure(ctx)
    db, conn = _open(path, read_only=True)
    try:
        conn.set_query_timeout(timeout_ms)
        res = conn.execute(cypher, params or {})
        if isinstance(res, list):
            res = res[-1]
        cols, rows = res.get_column_names(), []
        while res.has_next() and len(rows) < 500:
            rows.append(res.get_next())
        return cols, rows
    except RuntimeError as e:
        raise GraphError(str(e).split("\n")[0][:300]) from e
    finally:
        _close(db, conn)


def dump(ctx) -> dict:
    """What the database holds now: ids per node table and a count per relationship table. Used to check it against the record."""
    out = {"nodes": {}, "rels": {}}
    for t in NODES:
        out["nodes"][t] = sorted(r[0] for r in run(ctx, f"MATCH (n:{t}) RETURN n.id")[1])
    for r in RELS:
        out["rels"][r] = run(ctx, f"MATCH ()-[x:{r}]->() RETURN count(x)")[1][0][0]
    return out


# ---- what agents and people ask of it ----------------------------------------------------------------------------

def table(cols: list[str], rows: list[list], limit: int = 40) -> str:
    def cell(v):
        if isinstance(v, float):
            return "" if v != v else f"{v:g}"
        return "" if v is None else clip(str(v).replace("\n", " "), 160)
    if not rows:
        return "(no rows)"
    out = [" | ".join(cols)] + [" | ".join(cell(v) for v in r) for r in rows[:limit]]
    if len(rows) > limit:
        out.append(f"... {len(rows) - limit} more rows; add LIMIT or a narrower WHERE")
    return "\n".join(out)


def cypher(ctx, text: str) -> str:
    """The trainer's and the senior's free query."""
    text = (text or "").strip().rstrip(";")
    if not text:
        return "error: put a Cypher query inside the call. " + SCHEMA_HINT
    try:
        return table(*run(ctx, text))
    except GraphError as e:
        return f"error: {e}\n{SCHEMA_HINT}"


def trace(ctx, node: str) -> list[str]:
    """Everything joined to one record: why it exists and what it touched."""
    node = node.strip()
    out = []
    _, rows = run(ctx, "MATCH (a)-[r]->(b) WHERE a.id = $id RETURN label(a), a.id, label(r), label(b), b.id LIMIT 200", {"id": node})
    out += [f"{a} --{r}--> {tb} {b}" for ta, a, r, tb, b in rows]
    _, rows = run(ctx, "MATCH (a)-[r]->(b) WHERE b.id = $id RETURN label(a), a.id, label(r), label(b), b.id LIMIT 200", {"id": node})
    out += [f"{ta} {a} --{r}--> {b}" for ta, a, r, tb, b in rows]
    return out


def _fmt_gain(v) -> str:
    return "" if v is None or v != v else f"{v:+.1f}"


def playbook(ctx, error: str = "", field: str = "") -> str:
    """For one error type: which kinds of fix were tried and how they fared, the causes found under it, the
    solutions proposed for each cause with their outcome, and how the accepted fixes were approached."""
    lines: list[str] = []
    if field and not error:
        _, rows = run(ctx, "MATCH (n:Note)-[:ABOUT]->(f:Field {id: $f}) WHERE n.status <> 'resolved' RETURN n.error_type, count(*) AS k ORDER BY k DESC", {"f": field})
        if not rows:
            _, rows = run(ctx, "MATCH (e:Experiment)-[:TARGETS]->(f:Field {id: $f}), (e)-[a:AIMED_AT]->(t:ErrorType) "
                               "RETURN t.id, sum(a.cells) AS n ORDER BY n DESC", {"f": field})
        if not rows:
            return f"The graph has no notes or experiments on `{field}` yet."
        lines.append(f"Error types among the open notes of `{field}`: " + ", ".join(f"{h} ({n})" for h, n in rows if h))
        error = next((h for h, _ in rows if h), "")
    _, known = run(ctx, "MATCH (t:ErrorType) RETURN t.id, t.meaning")
    names = {k: m for k, m in known}
    if error not in names:
        return "error: unknown error type. Known: " + ", ".join(sorted(names))
    lines += [f"PLAYBOOK for error type `{error}`: {names[error]}", ""]

    # 1. kinds of fix against this error type, by problem
    _, rows = run(ctx, "MATCH (e:Experiment)-[:AIMED_AT]->(t:ErrorType {id: $t}), (e)-[u:USED_FIX]->(k:FixKind) WHERE e.kind = 'fix' "
                       "RETURN e.problem, k.id, e.verdict, e.gain, e.id, u.named, u.turned", {"t": error})
    agg: dict[tuple, dict] = {}
    for prob, kind, verdict, gain, eid, named, turned in rows:
        prob = prob if "/" in eid else ""          # a record carried over from an earlier run has that run's problem in its id
        a = agg.setdefault((prob, kind), {"tried": 0, "accepted": 0, "gains": [], "ids": [], "named": 0, "turned": 0})
        a["tried"] += 1
        a["ids"].append(eid)
        if named:
            a["named"] += named
            a["turned"] += turned or 0
        if verdict == "accepted":
            a["accepted"] += 1
            if gain is not None and gain == gain:
                a["gains"].append(gain)
    if agg:
        lines.append("Kinds of fix tried on proposals aimed at this error type. \"Accepted\" and the gain are the verdict on the "
                     "whole proposal, so a proposal with two kinds counts for both. \"Own cells\" are the cells the edits of that "
                     "kind named, and how many the run turned right:")
        for (prob, kind), a in sorted(agg.items(), key=lambda kv: (kv[0][0] != "", -kv[1]["accepted"], kv[0][1])):
            where = "in this run" if not prob else f"earlier, on `{prob}`"
            mean = f", mean gain {sum(a['gains']) / len(a['gains']):+.1f} cells" if a["gains"] else ""
            what = "no edit proposed" if kind == "none" else kind
            own = f", own cells {a['turned']} of {a['named']} turned right" if a["named"] else ""
            lines.append(f"- {what}: accepted {a['accepted']} of {a['tried']}{mean}{own} ({where}; {', '.join(a['ids'][:4])})")
    else:
        lines.append("No proposal has been aimed at this error type yet.")

    # 2. causes found under it, and what was proposed for each
    where = "AND (c)-[:ABOUT]->(:Field {id: $f}) " if field else ""
    _, causes = run(ctx, "MATCH (c:Cause)-[o:OF_TYPE]->(t:ErrorType {id: $t}) WHERE true " + where +
                         "RETURN c.id, c.name, c.cases, c.suggested, c.problem, c.text ORDER BY c.cases DESC LIMIT 8", {"t": error, "f": field})
    if causes:
        lines += ["", "Causes named under this error type" + (f" for `{field}`" if field else "") + ":"]
    for cid, name, cases, suggested, prob, text in causes:
        tag = "" if "/" not in cid else f" [earlier, on `{prob}`]"
        _, pats = run(ctx, "MATCH (c:Cause {id: $c})-[h:HAS_PATTERN]->(p:Pattern) RETURN p.id, h.n ORDER BY h.n DESC LIMIT 3", {"c": cid})
        shape = " · pattern: " + ", ".join(f"{p} ×{k}" for p, k in pats) if pats else ""
        lines.append(f"- \"{name}\"{tag} · {cases} case(s)" + shape + (f" · notes suggest: {suggested}" if suggested else "") + (f" · {text}" if text else ""))
        _, sols = run(ctx, "MATCH (e:Experiment)-[:PROPOSED]->(s:Solution)-[:ANSWERS]->(c:Cause {id: $c}) "
                           "RETURN s.kind, s.text, s.outcome, e.id, e.gain, s.named, s.turned ORDER BY e.id", {"c": cid})
        for kind, stext, outcome, eid, gain, named, turned in sols:
            own = f" (proposal), its own cells {turned or 0} of {named} turned right" if named else ""
            lines.append(f"    solution ({kind}) in {eid}: {outcome} {_fmt_gain(gain)}{own} · {stext}")
        if not sols:
            _, exps = run(ctx, "MATCH (e:Experiment)-[:ADDRESSED]->(c:Cause {id: $c}) RETURN e.id, e.verdict, e.gain ORDER BY e.id", {"c": cid})
            if exps:
                lines.append("    addressed in " + ", ".join(f"{i} ({v} {_fmt_gain(g)})".replace(" )", ")") for i, v, g in exps))
        _, rel = run(ctx, "MATCH (c:Cause {id: $c})-[r:RELATED]-(o:Cause) RETURN o.name, r.how LIMIT 3", {"c": cid})
        for other, how in rel:
            lines.append(f"    related to \"{other}\": {how}")
        _, riv = run(ctx, "MATCH (r:Rival)-[:RIVAL_OF]->(c:Cause {id: $c}) RETURN r.text, r.ruled_out LIMIT 2", {"c": cid})
        for rtext, ruled in riv:
            lines.append(f"    rival ruled out: {rtext}" + (f" (by: {ruled})" if ruled else ""))

    # 2b. the patterns those causes share: the general form, the instances seen, and what was accepted against it
    _, prow = run(ctx, "MATCH (c:Cause)-[:OF_TYPE]->(t:ErrorType {id: $t}), (c)-[h:HAS_PATTERN]->(p:Pattern) "
                       "RETURN p.id, p.meaning, sum(h.n) AS n, count(DISTINCT c) AS causes ORDER BY n DESC LIMIT 6", {"t": error})
    if prow:
        lines += ["", "Patterns those causes share (how the answer differs from the label, counted by code). Causes with one "
                      "pattern are one cause with several faces: a fix written for the pattern covers them all."]
    for pat, meaning, n, ncauses in prow:
        _, inst = run(ctx, "MATCH (n:Note)-[m:MATCHES]->(p:Pattern {id: $p}) WHERE m.instance <> '' RETURN m.instance, count(*) AS k "
                           "ORDER BY k DESC LIMIT 6", {"p": pat})
        _, fx = run(ctx, "MATCH (e:Experiment)-[:ADDRESSED]->(c:Cause)-[:HAS_PATTERN]->(p:Pattern {id: $p}), (e)-[:USED_FIX]->(k:FixKind) "
                         "WHERE e.kind = 'fix' RETURN k.id, e.verdict, e.id", {"p": pat})
        tried: dict[str, list[int]] = {}
        for kind, verdict, eid in {(k, v, i) for k, v, i in fx}:
            a = tried.setdefault(kind, [0, 0])
            a[1] += 1
            a[0] += verdict == "accepted"
        lines.append(f"- {pat} ({meaning}) · {n} note(s) in {ncauses} cause(s)"
                     + (" · instances: " + ", ".join(f"{i} ×{k}" for i, k in inst) if inst else "")
                     + (" · fixes on its causes: " + "; ".join(f"{'no edit' if k == 'none' else k} accepted {a} of {t}"
                                                               for k, (a, t) in sorted(tried.items())) if tried else ""))

    # 3. how accepted fixes were approached
    _, apps = run(ctx, "MATCH (e:Experiment)-[:AIMED_AT]->(t:ErrorType {id: $t}), (e)-[:APPROACHED_BY]->(a:Approach) "
                       "WHERE e.verdict = 'accepted' AND e.kind = 'fix' RETURN e.id, e.problem, e.gain, a.text, a.tools, a.asked_senior, a.rethought "
                       "ORDER BY e.gain DESC LIMIT 4", {"t": error})
    if apps:
        lines += ["", "How accepted fixes for this error type were approached:"]
        for eid, prob, gain, text, tools, asked, rethought in apps:
            extra = "".join([" · asked the senior" if asked else "", " · after a rethink" if rethought else ""])
            lines.append(f"- {eid} ({_fmt_gain(gain)}): " + (text or "(no account written)")
                         + (f" · tools: {tools}" if tools else "") + extra)

    # 4. lessons that rest on experiments aimed at it
    _, les = run(ctx, "MATCH (l:Lesson)-[:EVIDENCE]->(e:Experiment)-[:AIMED_AT]->(t:ErrorType {id: $t}) WHERE l.status <> 'retired' "
                      "RETURN DISTINCT l.id, l.status, l.author, l.applies_when LIMIT 5", {"t": error})
    if les:
        lines += ["", "Lessons resting on those experiments (open one with kb_open):"]
        lines += [f"- {i} [{st}, by the {au}] {clip(aw, 160)}" for i, st, au, aw in les]
    return "\n".join(lines)


def push(ctx, hints: dict, fields: list[str]) -> list[str]:
    """A few lines for the trainer's evidence pack: what the graph already knows about the error types it faces."""
    out = []
    for hint, _ in Counter(hints).most_common(2):
        _, rows = run(ctx, "MATCH (e:Experiment)-[:AIMED_AT]->(t:ErrorType {id: $t}), (e)-[u:USED_FIX]->(k:FixKind) WHERE e.kind = 'fix' "
                           "RETURN e.problem, k.id, e.verdict, e.id, u.named, u.turned", {"t": hint})
        agg: dict[tuple, list[int]] = {}
        for prob, kind, verdict, eid, named, turned in rows:
            a = agg.setdefault(("in this run" if "/" not in eid else f"earlier, on {prob}", kind), [0, 0, 0, 0])
            a[1] += 1
            a[0] += verdict == "accepted"
            a[2] += named or 0
            a[3] += (turned or 0) if named else 0
        if agg:
            out.append(f"- `{hint}`: " + "; ".join(
                f"{'no edit' if k == 'none' else k} accepted {a} of {n}" + (f", own cells {t} of {m}" if m else "") + f" ({w})"
                for (w, k), (a, n, m, t) in sorted(agg.items(), key=lambda kv: (kv[0][0] != "in this run", -kv[1][0]))[:6]))
    _, rows = run(ctx, "MATCH (c:Cause)-[:ABOUT]->(f:Field) WHERE f.id IN $fs AND NOT c.id CONTAINS '/' "
                       "RETURN DISTINCT c.name, c.cases ORDER BY c.cases DESC LIMIT 6", {"fs": list(fields)})
    if rows:
        out.append("- causes already named for " + ", ".join(fields) + ": " + "; ".join(f"\"{n}\" ({k} cases)" for n, k in rows))
    return out


SCHEMA_HINT = (
    "Nodes (each has `id`): Field, ErrorType(meaning), Pattern(meaning), FixKind, TrainCase, Note(text, fix, status, error_type, senior_verdict), "
    "Cause(name, text, cases, notes, suggested, problem), Experiment(round, kind, verdict, gain, unseen_gain, predicted, fixed, broken, "
    "claim, reason, repair, rethought, escalated, problem), Approach(text, tools, asked_senior, rethought), "
    "Solution(kind, text, expect, outcome, named, turned), Rival(text, ruled_out), Lesson(kind, status, author, applies_when, statement, general), "
    "Consultation(opened_by, direction, prediction), Bundle(val_raw, shipped), Skill, Problem. "
    "Relationships: (Note)-[:ABOUT]->(Field), (Note)-[:IN_CASE]->(TrainCase), (Note)-[:SHOWS]->(Cause), (Cause)-[:ABOUT]->(Field), "
    "(Cause)-[:OF_TYPE {n}]->(ErrorType), (Note)-[:MATCHES {instance}]->(Pattern), (Cause)-[:HAS_PATTERN {n}]->(Pattern), "
    "(Cause)-[:RELATED {how}]->(Cause), (Experiment)-[:TARGETS {fixed, broken}]->(Field), "
    "(Experiment)-[:AIMED_AT {cells}]->(ErrorType), (Experiment)-[:USED_FIX {named, turned}]->(FixKind), (Experiment)-[:RESTS_ON {edit}]->(Note), "
    "(Experiment)-[:ADDRESSED]->(Cause), (Experiment)-[:APPROACHED_BY]->(Approach), (Experiment)-[:PROPOSED]->(Solution), "
    "(Solution)-[:ANSWERS]->(Cause), (Solution)-[:OF_KIND]->(FixKind), (Experiment)-[:CONSIDERED]->(Rival), (Rival)-[:RIVAL_OF]->(Cause), "
    "(Experiment)-[:PRODUCED|TESTED_ON]->(Bundle), (Bundle)-[:CHILD_OF]->(Bundle), (Experiment)-[:FOLLOWED]->(Consultation), "
    "(Consultation)-[:ABOUT]->(Field), (Experiment)-[:USED_LESSON|CONTRADICTED|LEARNED]->(Lesson), (Lesson)-[:EVIDENCE]->(Experiment), "
    "(Experiment)-[:USED_SKILL]->(Skill). Ids look like E-0003, N-0012, K-0004, C-0001, v002, cause:some-name; "
    "records from an earlier problem are prefixed with its name, as in quotes/E-0002.")


SENIOR_NOTE = (
    "## The journey graph\n\n"
    "The run keeps one graph database that joins the trainer's own account of each step (the causes it named, how it approached "
    "them, the solutions it proposed, the rivals it ruled out) to what was measured (verdict and gain of every experiment), and to "
    "the method level: which kind of fix fared how on which error type, here and on earlier problems. It is rebuilt from the "
    "records before every read. You may read it with three more tools:\n\n"
    '```\n<call tool="playbook" error="ERROR_TYPE"/>   or field="FIELD": kinds of fix tried and how they fared, causes, solutions, approaches\n'
    '<call tool="trace" id="E-0003"/>             everything joined to one record\n'
    "<call tool=\"graph\">MATCH ... RETURN ... LIMIT 20</call>   any read-only Cypher query\n```\n\n"
    "Use it to check a claim against the whole run before you rely on it: whether a kind of fix has in fact worked on this error "
    "type, whether a cause the trainer names has been seen in other fields, whether an approach it describes matches the tools it "
    "used.\n\n")


def mermaid(ctx, field: str = "", limit: int = 40) -> str:
    """The journey around one field (or the whole run) as a Mermaid flowchart, for a report."""
    where = "WHERE (e)-[:TARGETS]->(:Field {id: $f}) " if field else ""
    _, exps = run(ctx, "MATCH (e:Experiment) " + where + "RETURN e.id, e.verdict, e.gain, e.kind ORDER BY e.id LIMIT $n", {"f": field, "n": limit})
    ids = [r[0] for r in exps]
    out, seen = ["flowchart LR"], set()

    def nid(x: str) -> str:
        return re.sub(r"[^A-Za-z0-9]", "_", x)

    def lab(s: str, n: int = 46) -> str:
        s = (s or "").replace('"', "'").replace("\n", " ").replace("[", "(").replace("]", ")")
        return s if len(s) <= n else s[:n - 1].rstrip() + "…"

    for eid, verdict, gain, kind in exps:
        out.append(f'    {nid(eid)}["{eid} · {kind}<br/>{verdict} {_fmt_gain(gain)}"]:::{"ok" if verdict == "accepted" else "no"}')
    if not ids:
        return "flowchart LR\n    empty[\"nothing recorded yet\"]"
    _, rows = run(ctx, "MATCH (e:Experiment)-[:ADDRESSED]->(c:Cause) WHERE e.id IN $ids RETURN e.id, c.id, c.name, c.cases", {"ids": ids})
    for eid, cid, name, cases in rows:
        if cid not in seen:
            seen.add(cid)
            out.append(f'    {nid(cid)}(["{lab(name)}<br/>{cases} cases"]):::cause')
        out.append(f"    {nid(cid)} --> {nid(eid)}")
    _, rows = run(ctx, "MATCH (c:Cause)-[:OF_TYPE]->(t:ErrorType) WHERE c.id IN $ids RETURN c.id, t.id", {"ids": list(seen)})
    for cid, t in rows:
        if t not in seen:
            seen.add(t)
            out.append(f'    {nid(t)}{{{{"{t}"}}}}:::etype')
        out.append(f"    {nid(t)} --> {nid(cid)}")
    _, rows = run(ctx, "MATCH (e:Experiment)-[:PROPOSED]->(s:Solution) WHERE e.id IN $ids RETURN e.id, s.id, s.kind, s.text, s.outcome", {"ids": ids})
    for eid, sid, kind, text, outcome in rows:
        out.append(f'    {nid(sid)}[/"{kind}: {lab(text, 40)}"/]:::sol')
        out.append(f"    {nid(eid)} --> {nid(sid)}")
    _, rows = run(ctx, "MATCH (e:Experiment)-[:FOLLOWED]->(c:Consultation) WHERE e.id IN $ids RETURN e.id, c.id, c.opened_by", {"ids": ids})
    for eid, cid, by in rows:
        out.append(f'    {nid(cid)}(("{cid}<br/>senior, opened by {by}")):::senior')
        out.append(f"    {nid(cid)} --> {nid(eid)}")
    _, rows = run(ctx, "MATCH (e:Experiment)-[:PRODUCED]->(b:Bundle) WHERE e.id IN $ids RETURN e.id, b.id", {"ids": ids})
    for eid, b in rows:
        out.append(f'    {nid(b)}[("{b}")]:::bundle')
        out.append(f"    {nid(eid)} --> {nid(b)}")
    out += ["    classDef ok fill:#d8f5e9,stroke:#00b894,color:#191919", "    classDef no fill:#f3f3f3,stroke:#9a9a9a,color:#191919",
            "    classDef cause fill:#e3effd,stroke:#257de0,color:#191919", "    classDef etype fill:#fff3d6,stroke:#f2a600,color:#191919",
            "    classDef sol fill:#fde8de,stroke:#f47230,color:#191919", "    classDef senior fill:#fbe6ef,stroke:#ee7fac,color:#191919",
            "    classDef bundle fill:#ffffff,stroke:#666666,color:#191919"]
    return "\n".join(out)


def stats(ctx) -> dict:
    ensure(ctx)
    meta = read_json(ctx.ws.root / META)
    c = meta["counts"]
    return {"nodes": sum(c[t] for t in NODES), "relationships": sum(c[r] for r in RELS), "by_table": {k: v for k, v in c.items() if v},
            "engine": f"LadybugDB {meta.get('engine', '')}"}


def error_fix_matrix(ctx) -> list[dict]:
    """Error type against kind of fix: tried, accepted and mean gain. The method-level memory of the system."""
    _, rows = run(ctx, "MATCH (e:Experiment)-[:AIMED_AT]->(t:ErrorType), (e)-[u:USED_FIX]->(k:FixKind) WHERE e.kind = 'fix' "
                       "RETURN e.problem, t.id, k.id, e.verdict, e.gain, u.named, u.turned")
    agg: dict[tuple, dict] = {}
    for prob, t, k, verdict, gain, named, turned in rows:
        a = agg.setdefault((prob, t, k), {"problem": prob, "error_type": t, "fix": k, "tried": 0, "accepted": 0, "gain": 0.0,
                                          "own_cells": 0, "own_turned": 0})
        a["tried"] += 1
        if named:
            a["own_cells"] += named
            a["own_turned"] += turned or 0
        if verdict == "accepted":
            a["accepted"] += 1
            a["gain"] += gain if gain is not None and gain == gain else 0.0
    out = []
    for a in agg.values():
        a["mean_gain"] = round(a.pop("gain") / a["accepted"], 1) if a["accepted"] else None
        out.append(a)
    return sorted(out, key=lambda a: (a["problem"], a["error_type"], -a["accepted"]))


def to_json(ctx) -> str:
    return json.dumps(collect(ctx).as_json(), ensure_ascii=False, indent=1, sort_keys=True)
