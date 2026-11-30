"""The label audit and the error hints. All of it is code.

A label is treated as evidence with a support class, not as truth:

  direct       the label text appears in the documents
  normalised   it appears after generic normalising of dates, numbers, spacing
  mapped       a visible key maps consistently to it (measured on training labels)
  empty        the label is empty
  unexplained  nothing found yet

A cell also has a status that decides whether the clean score counts it:

  ok           counted
  conflicting  the label disagrees with a consistent mapping; or the label
               itself has no support in the documents while the extractor
               gives the same document-backed answer in every repeat
  unsupported  no path from the documents to the label has been found and
               the extractor cannot reproduce it

The last two apply only in a field that is otherwise at least 90% right,
and only to a few cells: if more than about one cell in eight of a field
would be excluded, none are. Many exceptions are a pattern still to be
learned, not noise. (The first real run used looser rules and excluded
wrong-candidate errors that were perfectly fixable, which stopped the
learning early. A label that IS printed in the documents is never
excluded now: the extractor picked the wrong candidate, and that is an
extraction error.)

Only this module changes a status. The trainer cannot grade its own exam.
Statuses are recomputed at every sealed bundle and are never final.
"""
from __future__ import annotations

import datetime as dt
import re
from collections import Counter, defaultdict

from .scoring import clean_value, is_correct
from .util import norm

MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august",
          "september", "october", "november", "december"]
_MON = {m: i + 1 for i, m in enumerate(MONTHS)} | {m[:3]: i + 1 for i, m in enumerate(MONTHS)}


def parse_date(value: str) -> dt.date | None:
    s = norm(value)
    pats = [
        (r"^(\d{4})-(\d{1,2})-(\d{1,2})$", "ymd"), (r"^(\d{4})\.(\d{1,2})\.(\d{1,2})$", "ymd"),
        (r"^(\d{4})/(\d{1,2})/(\d{1,2})$", "ymd"), (r"^(\d{1,2})/(\d{1,2})/(\d{4})$", "dmy"),
        (r"^(\d{1,2})[ -]([a-z]+)[ -](\d{4})$", "dMy"), (r"^([a-z]+) (\d{1,2}), ?(\d{4})$", "Mdy"),
    ]
    for pat, kind in pats:
        m = re.match(pat, s)
        if not m:
            continue
        try:
            a, b, c = m.groups()
            if kind == "ymd":
                return dt.date(int(a), int(b), int(c))
            if kind == "dmy":
                return dt.date(int(c), int(b), int(a))
            if kind == "dMy" and b in _MON:
                return dt.date(int(c), _MON[b], int(a))
            if kind == "Mdy" and a in _MON:
                return dt.date(int(c), _MON[a], int(b))
        except ValueError:
            return None
    return None


def date_variants(d: dt.date) -> list[str]:
    mon = MONTHS[d.month - 1]
    return [d.isoformat(), f"{d.year}.{d.month:02d}.{d.day:02d}", f"{d.day:02d}/{d.month:02d}/{d.year}",
            f"{d.day} {mon} {d.year}", f"{d.day:02d} {mon} {d.year}", f"{mon} {d.day}, {d.year}",
            f"{d.day:02d}-{mon[:3]}-{d.year}", f"{d.day} {mon[:3]} {d.year}"]


def parse_number(value: str) -> float | None:
    s = norm(value)
    s = re.sub(r"^(usd|eur|gbp|[$€£])\s*", "", s)
    s = re.sub(r"\s*(usd|eur|gbp|kg|days?)$", "", s)
    if re.fullmatch(r"-?\d{1,3}(,\d{3})+(\.\d+)?", s):
        s = s.replace(",", "")
    if re.fullmatch(r"-?\d+(\.\d+)?", s):
        return float(s)
    return None


def number_variants(x: float) -> list[str]:
    out = {f"{x:,.2f}", f"{x:.2f}"}
    if x == int(x):
        out |= {f"{int(x):,}", str(int(x))}
    return sorted(out)


def compact(value: str) -> str:
    return re.sub(r"[^a-z0-9]", "", norm(value))


def canonical_value(value: str) -> str:
    """A form that ignores how a value is written: used to spot format-only errors."""
    v = clean_value(value)
    if not v:
        return ""
    d = parse_date(v)
    if d:
        return "date:" + d.isoformat()
    n = parse_number(v)
    if n is not None:
        return f"num:{n:.4f}"
    return "txt:" + compact(v)


def _has(text: str, needle: str) -> bool:
    """needle appears in text as a whole token (not inside a longer number or word)."""
    if not needle:
        return False
    return re.search(r"(?<![\w.,])" + re.escape(needle) + r"(?![\w]|[.,]\d)", text) is not None


def docs_text(docs: list[dict]) -> str:
    return norm("\n".join(d["text"] for d in docs))


def support_class(value: str, text: str) -> str:
    """How the documents (already normalised into `text`) support a value."""
    v = clean_value(value)
    if not v:
        return "empty"
    if _has(text, v):
        return "direct"
    d = parse_date(v)
    if d and any(_has(text, norm(x)) for x in date_variants(d)):
        return "normalised"
    n = parse_number(v)
    if n is not None and any(_has(text, x) for x in number_variants(n)):
        return "normalised"
    cv = compact(v)
    if len(cv) >= 4 and cv in compact(text):
        return "normalised"
    return "unexplained"


def supported(value: str, text: str) -> bool:
    return support_class(value, text) in ("direct", "normalised")


HINTS = {
    "ok": "correct",
    "format": "output equals the label after normalising: a format or scoring issue",
    "wrong_candidate": "label and output both appear in the documents: the wrong candidate was chosen",
    "reading": "the label appears in the documents but the output does not: a reading error",
    "empty_output": "the output is empty: the value was not located",
    "should_be_empty": "the label is empty but the extractor returned a value",
    "label_not_in_docs": "the label appears nowhere in the documents: mapped, derived, default or unsupported",
}


def hint(label: str, output: str, text: str) -> str:
    """A first guess at the error type, by string matching only."""
    if is_correct(output, label):
        return "ok"
    lab, out = clean_value(label), clean_value(output)
    if lab and out and canonical_value(lab) == canonical_value(out):
        return "format"
    if not lab:
        return "should_be_empty"
    lab_sup = supported(lab, text)
    if not out:
        return "empty_output" if lab_sup else "label_not_in_docs"
    if lab_sup:
        return "wrong_candidate" if supported(out, text) else "reading"
    return "label_not_in_docs"


def shape(value: str) -> str:
    s = re.sub(r"[0-9]", "9", str(value))
    s = re.sub(r"[A-Z]", "A", s)
    s = re.sub(r"[a-z]", "a", s)
    return s if len(s) <= 24 else s[:24] + "…"


def label_profile(field: str, view, ledger: dict | None = None) -> dict:
    """What the labels of one field look like, measured by code."""
    vals = [view.labels(c).get(field, "") for c in view.case_ids]
    shapes = Counter(shape(v) if v else "(empty)" for v in vals)
    distinct = Counter(v for v in vals if v)
    prof = {"field": field, "n": len(vals), "empty": sum(1 for v in vals if not v),
            "distinct_values": len(distinct),
            "shapes": [{"shape": s, "n": n} for s, n in shapes.most_common(5)],
            "examples": [v for v, _ in distinct.most_common(4)]}
    if len(distinct) <= 8:
        prof["value_counts"] = dict(distinct.most_common())
    if ledger:
        sup = Counter(ledger["cells"][f"{c}|{field}"]["support"] for c in view.case_ids)
        prof["support"] = dict(sup)
    return prof


def crosstab(key_field: str, target_field: str, view, ledger: dict | None = None, only_unexplained: bool = False,
             shapes: bool = False) -> list[dict]:
    """For each value of key_field, how consistently it leads to one label of target_field.
    `shapes`: compare what the labels look like (digits, letters, punctuation) and not their values. A field whose values
    never repeat can still be recorded in one form for one key and in another form for the rest."""
    groups: dict[str, Counter] = defaultdict(Counter)
    for c in view.case_ids:
        lab = view.labels(c)
        if only_unexplained and ledger and ledger["cells"][f"{c}|{target_field}"]["support"] in ("direct", "normalised"):
            continue
        value = lab.get(target_field, "")
        groups[lab.get(key_field, "")][(shape(value) if value else "(empty)") if shapes else value] += 1
    rows = []
    for key, cnt in sorted(groups.items(), key=lambda kv: -sum(kv[1].values())):
        n = sum(cnt.values())
        top, top_n = cnt.most_common(1)[0]
        rows.append({"key": key, "n": n, "majority": top, "consistency": round(top_n / n, 3),
                     "distribution": dict(cnt.most_common(3))})
    return rows


def discover_keys(view, ledger: dict, min_direct: float = 0.9) -> list[str]:
    """Fields that could key a memory entry: visible in the documents and recurring."""
    keys = []
    n = len(view.case_ids)
    for f in view.fields:
        vals = [view.labels(c).get(f, "") for c in view.case_ids]
        direct = sum(1 for c in view.case_ids if ledger["cells"][f"{c}|{f}"]["support"] == "direct") / n
        distinct = len(set(vals))
        if direct >= min_direct and 2 <= distinct <= n * 0.5:
            keys.append(f)
    return keys


def initial_ledger(ds, splits=("train", "val", "test")) -> dict:
    """Classify every label by document support. Applied to every split by code;
    no agent sees the validation or test part."""
    cells = {}
    for s in splits:
        for c in ds.splits[s]:
            text = docs_text(ds.docs(c))
            for f in ds.fields:
                cells[f"{c}|{f}"] = {"support": support_class(ds.labels(c).get(f, ""), text), "status": "ok", "reason": ""}
    return {"version": 1, "cells": cells, "keys": [], "mapped_fields": {}}


def apply_mappings(ds, ledger: dict, keys: list[str], min_cases: int = 3, min_consistency: float = 0.8,
                   min_field_share: float = 0.8) -> dict:
    """Mark labels explained by a consistent key -> value mapping learned from
    training labels, and flag the minority that disagrees with it."""
    train = ds.view("train")
    mapped_fields = {}
    for key in keys:
        for f in ds.fields:
            if f == key:
                continue
            unexplained = [c for c in train.case_ids if ledger["cells"][f"{c}|{f}"]["support"] == "unexplained"]
            if len(unexplained) < 0.5 * len(train.case_ids):
                continue  # the documents already explain this field
            table = {r["key"]: r for r in crosstab(key, f, train)}
            good = {k: r for k, r in table.items() if r["n"] >= min_cases and r["consistency"] >= min_consistency and r["majority"]}
            covered = sum(r["n"] for r in good.values())
            if covered < min_field_share * len(train.case_ids):
                continue
            mapped_fields[f] = {"key": key, "keys": {k: r["majority"] for k, r in good.items()}}
    for f, m in mapped_fields.items():
        for s in ("train", "val", "test"):
            for c in ds.splits[s]:
                lab = ds.labels(c)
                k = lab.get(m["key"], "")
                cell = ledger["cells"][f"{c}|{f}"]
                if k in m["keys"]:
                    if clean_value(lab.get(f, "")) == clean_value(m["keys"][k]):
                        if cell["support"] == "unexplained":
                            cell["support"] = "mapped"
                    else:
                        cell["status"] = "conflicting"
                        cell["reason"] = f"disagrees with the consistent mapping {m['key']} -> {f}"
    ledger["keys"] = keys
    ledger["mapped_fields"] = mapped_fields
    return ledger


def explain_with_bundle(cell: dict, label: str, rec: dict, field: str, text: str, notes: str) -> None:
    """A label that string search could not explain is explained once the bundle's own deterministic parts reproduce it:
    a memory entry keyed on something visible (mapped), a tool that computes it from the documents (derived), or a tool
    that rewrites a printed value into the label's form (pattern). These are the trainer's explanations, verified by code."""
    base = cell.get("support0", cell["support"])
    if base != "unexplained":
        return
    cell["support0"] = "unexplained"
    how = "unexplained"
    lab = clean_value(label)
    if lab:
        if any(clean_value(m.split("=", 1)[-1]) == lab and m.split("=", 1)[0] == field for m in rec.get("memory", [])):
            how = "mapped"
        elif notes and supported(lab, notes):
            how = "derived"
        elif rec.get("tool_trace", {}).get(field) and clean_value(rec["values"].get(field, "")) == lab \
                and supported(rec.get("raw", {}).get(field, {}).get("value", ""), text):
            how = "pattern"
    cell["support"] = how


def update_statuses(ds, ledger: dict, runs_by_split: dict, min_field_acc: float = 0.9, max_share: float = 0.12,
                    records_by_split: dict | None = None, max_share_conflicting: float = 0.25) -> tuple[dict, list[dict]]:
    """Recompute statuses from the latest sealed bundle's runs.

    runs_by_split: split -> list of repeats, each case -> field -> value.
    records_by_split: the same runs as full records. With them, what the bundle's tools computed from the documents
    counts as evidence beside the documents themselves.
    Returns the new ledger and the list of changes.
    """
    changes = []
    mapped_conflicts = {k for k, v in ledger["cells"].items() if v["status"] == "conflicting" and "mapping" in v["reason"]}
    for split, repeats in runs_by_split.items():
        if not repeats:
            continue
        cases = [c for c in ds.splits[split] if all(c in r for r in repeats)]
        # How good the bundle is at a field is judged on the cells whose label has support. A label with no support
        # may be wrong, and a field with many wrong labels would otherwise never count as learned.
        field_acc = {}
        for f in ds.fields:
            known = [c for c in cases if ledger["cells"][f"{c}|{f}"].get("support0", ledger["cells"][f"{c}|{f}"]["support"]) != "unexplained"] or cases
            tot = [is_correct(r[c].get(f, ""), ds.labels(c).get(f, "")) for r in repeats for c in known]
            field_acc[f] = sum(tot) / len(tot) if tot else 0.0
        proposed: dict[str, dict[str, tuple[str, str]]] = {f: {} for f in ds.fields}
        recs = (records_by_split or {}).get(split)
        for c in cases:
            text = docs_text(ds.docs(c))
            notes = norm(recs[0][c].get("tool_notes", "")) if recs else ""
            loaded = norm("\n".join(recs[0][c].get("memory", []))) if recs else ""   # facts a visible key brought in
            evidence = text + "\n" + notes + "\n" + loaded
            for f in ds.fields:
                key = f"{c}|{f}"
                cell = ledger["cells"][key]
                if recs:
                    explain_with_bundle(cell, ds.labels(c).get(f, ""), recs[0][c], f, text, notes)
                if key in mapped_conflicts:
                    continue
                label = ds.labels(c).get(f, "")
                outs = [clean_value(r[c].get(f, "")) for r in repeats]
                any_right = any(is_correct(o, label) for o in outs)
                stable = len(set(outs)) == 1
                label_printed = cell["support"] != "unexplained"       # found, or reproduced by the bundle
                if any_right or field_acc[f] < min_field_acc or not clean_value(label) or label_printed:
                    continue
                if stable and outs[0] and supported(outs[0], evidence):
                    proposed[f][key] = ("conflicting", "the label has no support in the documents, and the extractor gives "
                                                       "the same document-backed answer in every repeat")
                else:
                    proposed[f][key] = ("unsupported", "no path from the documents to the label, and the bundle cannot reproduce it")
        cap = max(2, round(max_share * len(cases)))
        cap_c = max(2, round(max_share_conflicting * len(cases)))
        for f in ds.fields:
            # Many cells the bundle cannot answer are a pattern still to be learned, not noise: none is set aside.
            # Cells where the bundle has a stable answer backed by the documents get a wider allowance, because
            # there the evidence points at the label.
            silent = {k: v for k, v in proposed[f].items() if v[0] == "unsupported"}
            backed = {k: v for k, v in proposed[f].items() if v[0] == "conflicting"}
            keep = {**(silent if len(silent) <= cap else {}), **(backed if len(backed) <= cap_c else {})}
            for c in cases:
                key = f"{c}|{f}"
                if key in mapped_conflicts:
                    continue
                cell = ledger["cells"][key]
                new_status, reason = keep.get(key, ("ok", ""))
                if new_status != cell["status"]:
                    changes.append({"cell": key, "split": split, "from": cell["status"], "to": new_status, "reason": reason})
                    cell["status"], cell["reason"] = new_status, reason
    if changes:
        ledger["version"] += 1
    return ledger, changes


def clean_cells(ledger: dict, case_ids, fields) -> list[tuple[str, str]]:
    return [(c, f) for c in case_ids for f in fields if ledger["cells"][f"{c}|{f}"]["status"] == "ok"]


def ceiling(ledger: dict, case_ids, fields) -> dict:
    """What share of cells has any known path from documents to label."""
    sup = Counter(ledger["cells"][f"{c}|{f}"]["support"] for c in case_ids for f in fields)
    n = sum(sup.values())
    return {"cells": n, "support": dict(sup), "explained_share": round(1 - sup.get("unexplained", 0) / n, 4) if n else 0.0}
