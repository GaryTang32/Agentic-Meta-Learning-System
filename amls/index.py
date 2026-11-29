"""The three views of the one store, rebuilt from the files and the logs.

  quantitative  tables: every cell's result under every bundle, experiments, seals
  graph         one table of typed links between records
  semantic      a full-text index over knowledge items (keyword search;
                an embedding index is the planned next step)

The database is disposable. Delete it and `amls index` builds it again,
so it can never disagree with the record.
"""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from .scoring import is_correct
from .util import read_json


def build(ctx) -> Path:
    ws, ds = ctx.ws, ctx.ds
    path = ws.root / "index.sqlite"
    if path.exists():
        path.unlink()
    db = sqlite3.connect(path)
    db.executescript("""
    create table seals(version, round, train_raw, train_clean, val_raw, val_clean, coverage, train_flips, cost_so_far);
    create table experiments(id primary key, round, kind, targets, verdict, top_hint, fix_types, predicted_fixed,
        fixed, broken, target_gain, unseen_gain, threshold, new_version, base, kb_used, trainer_cost, claim, repair);
    create table cells(bundle, bundle_hash, model, split, case_id, field, repeat, value, label, correct);
    create table ledger(cell primary key, case_id, field, support, status, reason);
    create table kb_items(id primary key, kind, scope, status, tried, worked, applies_when, statement, general);
    create virtual table kb_fts using fts5(id, applies_when, statement, general);
    create table llm_calls(id primary key, role, model, purpose, cost, seconds, input_tokens, output_tokens);
    create table moves(round, step, move, fields, chosen_by, overruled, reason);
    create table consults(id primary key, round, step, topic, rounds, closed_by, cost, edits_removed, settled);
    create table links(src, type, dst);
    create index links_src on links(src); create index links_dst on links(dst);
    create index cells_cf on cells(case_id, field);
    """)
    for s in ws.read("seals"):
        db.execute("insert into seals values(?,?,?,?,?,?,?,?,?)", (s["version"], s["round"], s["train_raw"], s["train_clean"],
                   s["val_raw"], s["val_clean"], s["coverage"], s["train_flips"], s["cost_so_far"]))
    versions = {}
    for d in sorted((ws.root / "bundles").glob("v[0-9]*")):
        b = read_json(d / "bundle.json")
        versions[b["content_hash"]] = b["version"]
        if b.get("parent"):
            db.execute("insert into links values(?,?,?)", (b["version"], "child_of", b["parent"]))
        for item, exp in b.get("provenance", {}).items():
            db.execute("insert into links values(?,?,?)", (f"{b['version']}:{item}", "produced_in", exp))
        for m in b["memory"]:
            db.execute("insert into links values(?,?,?)", (f"{b['version']}:memory:{m['field']}", "keyed_on", f"{m['key_field']}={m['key']}"))
    for m in ws.read("moves"):
        db.execute("insert into moves values(?,?,?,?,?,?,?)", (m["round"], m["step"], m["move"], ",".join(m["fields"]), m["chosen_by"],
                                                               m.get("overruled"), m["reason"]))
    for c in ws.read("consults"):
        db.execute("insert into consults values(?,?,?,?,?,?,?,?,?)", (c["id"], c["round"], c["step"], c["topic"], c["rounds"], c["closed_by"],
                                                                     c["cost"], c["edits_removed"], c["settled"]))
    for e in ws.read("experiments"):
        r = e.get("result") or {}
        for cid in e.get("consults", []):
            db.execute("insert into links values(?,?,?)", (e["id"], "followed_consultation", cid))
        db.execute("insert into experiments values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (
            e["id"], e["round"], e["kind"], ",".join(e["targets"]), e["verdict"], e.get("top_hint", ""), ",".join(e["fix_types"]),
            e["prediction"].get("fixed"), r.get("fixed"), r.get("broken"), r.get("target_gain"), r.get("unseen_gain"),
            r.get("threshold"), e["new_version"], e["base"], ",".join(e["kb_used"]), e["trainer_cost"], e["claim"],
            (e.get("repair") or {}).get("outcome")))
        db.execute("insert into links values(?,?,?)", (e["id"], "tested_against", e["base"]))
        if e["new_version"]:
            db.execute("insert into links values(?,?,?)", (e["id"], "produced", e["new_version"]))
        for k in e["kb_used"]:
            db.execute("insert into links values(?,?,?)", (e["id"], "used", k))
        for f, p in r.get("per_field", {}).items():
            for c in p["fixed"]:
                db.execute("insert into links values(?,?,?)", (e["id"], "fixed", f"{c}|{f}"))
            for c in p["broken"]:
                db.execute("insert into links values(?,?,?)", (e["id"], "broke", f"{c}|{f}"))
    for x in ws.read("extractions"):
        cid = x["case_id"]
        lab = ds.labels(cid)
        for f, v in x["values"].items():
            db.execute("insert into cells values(?,?,?,?,?,?,?,?,?,?)", (
                versions.get(x["bundle_hash"], x["bundle"]), x["bundle_hash"], x["model"], ds.split_of(cid), cid, f, x["repeat"], v,
                lab.get(f, ""), int(is_correct(v, lab.get(f, "")))))
    for cell, v in ctx.ledger["cells"].items():
        c, f = cell.split("|")
        db.execute("insert into ledger values(?,?,?,?,?,?)", (cell, c, f, v["support"], v["status"], v["reason"]))
    for it in ctx.kb.items(include_retired=True):
        db.execute("insert into kb_items values(?,?,?,?,?,?,?,?,?)", (it["id"], it["kind"], it["scope"], it["status"], it.get("tried", 0),
                   it.get("worked", 0), it.get("applies_when", ""), it.get("statement", ""), it.get("general", "")))
        db.execute("insert into kb_fts values(?,?,?,?)", (it["id"], it.get("applies_when", ""), it.get("statement", ""), it.get("general", "")))
        for ev in it.get("evidence", []):
            db.execute("insert into links values(?,?,?)", (it["id"], "evidence", ev))
        if it.get("origin"):
            db.execute("insert into links values(?,?,?)", (it["id"], "transferred_from", f"{it['origin']['problem']}:{it['origin']['id']}"))
    for c in ws.read("llm_calls"):
        db.execute("insert into llm_calls values(?,?,?,?,?,?,?,?)", (c["id"], c["role"], c["model"], c["purpose"], c["cost"], c["seconds"],
                   c["input_tokens"], c["output_tokens"]))
    db.commit()
    db.close()
    return path


def query(ctx, sql: str) -> list[tuple]:
    path = ctx.ws.root / "index.sqlite"
    if not path.exists():
        build(ctx)
    db = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        cur = db.execute(sql)
        cols = [d[0] for d in cur.description] if cur.description else []
        return [tuple(cols)] + cur.fetchall()
    finally:
        db.close()


def trace(ctx, node: str) -> list[str]:
    """Everything linked to a record: why it exists and what it touched."""
    rows = query(ctx, "select src, type, dst from links where src = %s or dst = %s or src like %s"
                 % (json.dumps(node), json.dumps(node), json.dumps(node + ":%")))[1:]
    return [f"{s} --{t}--> {d}" for s, t, d in rows]
