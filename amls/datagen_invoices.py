"""A fourth synthetic problem, built to be noisy: supplier invoices.

The first three problems plant a few wrong labels in otherwise tidy
data. This one plants the kinds of error and inconsistency that real
document sets have, at three levels of severity, so that the system can
be measured as the noise rises:

  in the labels
    corrupt        a wrong value. Half are random; half are another
                   candidate from the same case (the net amount entered
                   as the gross, the superseded date), which no string
                   search can tell from a right label
    systematic     one labeller's habit: day and month swapped in the
                   invoice date whenever both readings are valid dates
    unsupported    a purchase-order number that is in no document
    keyed          two vendors whose invoice numbers are labelled without
                   their prefix. Consistent within the vendor, so it is a
                   convention to learn, not an error

  in the documents
    alias          the vendor's name printed in a shortened form
    ocr            a letter where a digit should be in the invoice number
    locale         dates and amounts printed in the vendor's national style:
                   03.04.2026 and 1.234,56, or 04/03/2026 and 1,234.56
    conflict       a cover email that quotes a stale total or due date
    void           a superseded draft of the invoice, marked void
    corrected      a corrected invoice that replaces the first one
    missing_doc    the invoice itself is absent; only the email remains

The hidden truth records, per cell, the true value, the label, what was
planted, and which scenarios touch it. No agent reads it.
"""
from __future__ import annotations

import datetime as dt
import random
from pathlib import Path

from .datagen import BUYERS, MONTHS, PEOPLE
from .util import write_json, write_jsonl

DESCRIPTION = "Each case is the paperwork for one supplier invoice."
FIELDS = ["invoice_number", "vendor_name", "vendor_code", "invoice_date", "due_date", "net_amount", "tax_amount",
          "gross_amount", "currency", "po_number", "payment_terms", "total_quantity"]

# name, short forms seen on documents, city and country, national style
VENDORS = [
    ("Halvorsen Industrial Supply AS", ["Halvorsen Ind. Supply", "HALVORSEN INDUSTRIAL"], "Bergen, Norway", "EU"),
    ("Meridian Fasteners GmbH", ["Meridian Fasteners", "MERIDIAN FASTENERS GMBH & CO"], "Stuttgart, Germany", "EU"),
    ("Kestrel Hydraulics Inc", ["Kestrel Hydraulics", "KESTREL HYDR. INC."], "Cleveland, OH, USA", "US"),
    ("Brightwater Polymers LLC", ["Brightwater Polymers", "BRIGHTWATER POLY."], "Houston, TX, USA", "US"),
    ("Orchard Valley Packaging Ltd", ["Orchard Valley Pkg", "ORCHARD VALLEY PACKAGING"], "Leeds, United Kingdom", "UK"),
    ("Ironbridge Castings plc", ["Ironbridge Castings", "IRONBRIDGE CAST."], "Telford, United Kingdom", "UK"),
    ("Lumen Electrical Wholesale BV", ["Lumen Electrical", "LUMEN ELEC. WHOLESALE"], "Rotterdam, Netherlands", "EU"),
    ("Quillon Aerospace Parts SAS", ["Quillon Aerospace", "QUILLON AERO PARTS"], "Toulouse, France", "EU"),
    ("Saffron Hill Chemicals NV", ["Saffron Hill Chem.", "SAFFRON HILL CHEMICALS"], "Antwerp, Belgium", "EU"),
    ("Tidewater Tooling Corp", ["Tidewater Tooling", "TIDEWATER TOOL. CORP"], "Halifax, NS, Canada", "US"),
]
ITEMS = ["Hex bolt M12x80 zinc", "Hydraulic seal kit HS-40", "Bearing housing 62mm", "Cable gland PG21", "Stainless bracket type C",
         "Polymer granulate PA6 25kg", "Control valve DN50", "Gasket set G-7", "Pallet wrap 500mm", "Machined flange F-200"]
TERMS = {"NET14": 14, "NET30": 30, "NET45": 45, "NET60": 60}
LEVELS = {  # rates per noise level
    "low":    {"corrupt": 0.03, "systematic": 0.00, "alias": 0.10, "ocr": 0.05, "conflict": 0.10, "missing": 0.03, "void": 0.08},
    "medium": {"corrupt": 0.08, "systematic": 0.50, "alias": 0.20, "ocr": 0.15, "conflict": 0.20, "missing": 0.06, "void": 0.12},
    "high":   {"corrupt": 0.15, "systematic": 0.90, "alias": 0.30, "ocr": 0.30, "conflict": 0.30, "missing": 0.10, "void": 0.15},
}
SYMBOL = {"USD": "$", "EUR": "€", "GBP": "£"}
OCR = {"0": "O", "1": "l", "5": "S", "8": "B"}


def show_date(d: dt.date, style: str) -> str:
    if style == "EU":
        return f"{d.day:02d}.{d.month:02d}.{d.year}"
    if style == "US":
        return f"{d.month:02d}/{d.day:02d}/{d.year}"
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}"


def show_amount(x: float, style: str) -> str:
    s = f"{x:,.2f}"
    return s.replace(",", "_").replace(".", ",").replace("_", ".") if style == "EU" else s


def _ocr(text: str, rng: random.Random) -> str:
    spots = [i for i, ch in enumerate(text) if ch in OCR]
    if not spots:
        return text
    i = rng.choice(spots)
    return text[:i] + OCR[text[i]] + text[i + 1:]


def _version(rng: random.Random) -> dict:
    lines = []
    for name in rng.sample(ITEMS, rng.randint(2, 5)):
        qty = rng.choice([1, 2, 4, 5, 10, 12, 20, 25, 50, 100])
        unit = round(rng.uniform(3, 640), 2)
        lines.append((name, qty, unit, round(qty * unit, 2)))
    net = round(sum(x[3] for x in lines), 2)
    rate = rng.choice([0, 7, 19, 20, 21])
    tax = round(net * rate / 100, 2)
    return {"lines": lines, "net": net, "rate": rate, "tax": tax, "gross": round(net + tax, 2), "qty": sum(x[1] for x in lines)}


def _make_case(rng: random.Random, vendor: dict, idx: int, rates: dict) -> dict:
    date = dt.date(2026, 1, 6) + dt.timedelta(days=rng.randint(0, 240))
    kind = rng.choices(["single", "corrected", "void"], weights=[1 - 0.25 - rates["void"], 0.25, rates["void"]])[0]
    good = _version(rng)
    other = _version(rng) if kind != "single" else None            # the superseded or void version
    other_date = date - dt.timedelta(days=rng.randint(3, 14)) if other else None
    terms = vendor["terms"] if rng.random() < 0.6 else rng.choice(list(TERMS))
    terms_stated = rng.random() < 0.65
    po = f"PO-{rng.randint(10000, 99999)}" if rng.random() < 0.75 else None
    has_email = rng.random() < 0.7
    return {"vendor": vendor, "number": f"INV-{20000 + idx * 13 + rng.randint(0, 9)}", "date": date, "kind": kind, "good": good,
            "other": other, "other_date": other_date, "terms": terms if terms_stated else vendor["terms"], "terms_stated": terms_stated,
            "due_printed": rng.random() < 0.55, "currency": vendor["currency"],
            "currency_mode": rng.choices(["code", "symbol", "silent"], weights=[45, 30, 25])[0],
            "po": po, "po_where": rng.choice(["invoice", "invoice", "email"]) if po else None,
            "has_email": has_email, "sheet": rng.random() < 0.3,
            "alias": rng.choice(vendor["aliases"]) if rng.random() < rates["alias"] else None,
            "ocr": rng.random() < rates["ocr"], "conflict": has_email and rng.random() < rates["conflict"],
            "missing": has_email and rng.random() < rates["missing"],
            "account": f"AC-{rng.randint(10000, 99999)}", "delivery": f"DN-{rng.randint(1000, 9999)}" if rng.random() < 0.5 else None,
            "buyer": rng.choice(BUYERS), "contact": rng.choice(PEOPLE)}


def _invoice(case: dict, version: dict, date: dt.date, mark: str, rng: random.Random) -> str:
    v = case["vendor"]
    st = v["style"]
    name = case["alias"] or v["name"]
    number = _ocr(case["number"], rng) if case["ocr"] and mark != "void" else case["number"]
    cur, mode = case["currency"], case["currency_mode"]
    head = [name, f"{len(v['name']) * 2 + 3} {['Harbour Road', 'Industrial Park', 'Mill Lane', 'Canal Street'][len(v['name']) % 4]}, {v['city']}",
            "-" * 64, ["INVOICE", "TAX INVOICE", "Invoice / Rechnung"][v["i"] % 3]]
    if mark == "corrected":
        head.append(f"CORRECTED INVOICE. This document replaces our invoice {case['number']} dated {show_date(case['other_date'], st)}.")
    if mark == "void":
        head.append("*** VOID *** superseded draft, do not pay ***")
    head += [f"{['Invoice no.', 'Invoice number', 'Document no.'][v['i'] % 3]}: {number}",
             f"{['Invoice date', 'Date', 'Date of issue'][v['i'] % 3]}: {show_date(date, st)}",
             f"Customer account: {case['account']}"]
    if case["po"] and case["po_where"] == "invoice":
        head.append(f"{['PO number', 'Your order', 'Purchase order'][v['i'] % 3]}: {case['po']}")
    if case["delivery"]:
        head.append(f"Delivery note: {case['delivery']}")
    head += [f"Bill to: {case['buyer']}", "", f"{'Item':<30}{'Qty':>6}{'Unit price':>14}{'Amount':>14}"]
    body = [f"{n:<30}{q:>6}{show_amount(u, st):>14}{show_amount(a, st):>14}" for n, q, u, a in version["lines"]]
    money = show_amount(version["gross"], st)
    money = f"{cur} {money}" if mode == "code" else (f"{SYMBOL[cur]}{money}" if mode == "symbol" else money)
    foot = ["", f"{['Net total', 'Subtotal', 'Net amount'][v['i'] % 3]:>50}{show_amount(version['net'], st):>14}",
            f"{'VAT ' + str(version['rate']) + '%':>50}{show_amount(version['tax'], st):>14}",
            f"{['Total due', 'Invoice total', 'Amount payable'][v['i'] % 3]:>50}{money:>18}", ""]
    if case["terms_stated"]:
        n = TERMS[case["terms"]]
        foot.append([f"Payment terms: {n} days net", f"Terms: Net {n}", f"Payable within {n} days of the invoice date"][v["i"] % 3])
    if case["due_printed"]:
        foot.append(f"Due date: {show_date(date + dt.timedelta(days=TERMS[case['terms']]), st)}")
    return "\n".join(head + body + foot) + "\n"


def _email(case: dict, rng: random.Random) -> str:
    v = case["vendor"]
    st = v["style"]
    good, date = case["good"], case["date"]
    quoted, due = good["gross"], date + dt.timedelta(days=TERMS[case["terms"]])
    if case["conflict"]:                       # the email was written before the correction, or from a pro-forma
        quoted = case["other"]["gross"] if case["other"] else round(good["gross"] * rng.choice([0.9, 1.05, 1.1]), 2)
        due = due - dt.timedelta(days=rng.choice([7, 14]))
    sent = date + dt.timedelta(days=rng.randint(0, 2))
    lines = [f"From: accounts@{v['name'].split()[0].lower()}.example", f"To: {case['contact']}",
             f"Sent: {sent.day} {MONTHS[sent.month - 1][:3]} {sent.year}", f"Subject: Invoice {case['number']}", "",
             f"Dear {case['contact'].split()[0]},", "", f"Please find attached our invoice {case['number']}.",
             f"The total of {show_amount(quoted, st)} is due by {show_date(due, st)}."]
    if case["po"] and case["po_where"] == "email":
        lines.append(f"Your purchase order: {case['po']}")
    return "\n".join(lines + ["", "Kind regards,", "Accounts receivable", v["name"]]) + "\n"


def _sheet(case: dict) -> str:
    return "\n".join(["item,qty,unit_price,amount"] + [f"{n},{q},{u:.2f},{a:.2f}" for n, q, u, a in case["good"]["lines"]]) + "\n"


def _cells(case: dict) -> dict:
    v, good, date = case["vendor"], case["good"], case["date"]
    st = v["style"]
    cells = {}

    def put(field, truth, naive, needs, scenario=()):
        tags = list(scenario)
        if case["kind"] != "single" and field in ("invoice_date", "due_date", "net_amount", "tax_amount", "gross_amount", "total_quantity"):
            tags.append(case["kind"])
        cells[field] = {"truth": str(truth), "naive": str(naive), "needs": list(needs), "planted": "none", "scenario": tags}

    multi = ["precedence:valid"] if case["kind"] != "single" else []
    number = case["number"][4:] if v["strip_prefix"] else case["number"]
    put("invoice_number", number, case["number"], (["convention:prefix"] if v["strip_prefix"] else []) + (["ocr"] if case["ocr"] else []),
        (["keyed"] if v["strip_prefix"] else []) + (["ocr"] if case["ocr"] else []))
    put("vendor_name", v["name"], case["alias"] or v["name"], ["alias"] if case["alias"] else [], ["alias"] if case["alias"] else [])
    put("vendor_code", v["code"], "", ["memory:code"] + (["alias"] if case["alias"] else []), ["alias"] if case["alias"] else [])
    loc = ["locale"] if st != "UK" else []
    put("invoice_date", date.isoformat(), show_date(date, st), ["format:date"] + multi, loc)
    due = date + dt.timedelta(days=TERMS[case["terms"]])
    put("due_date", due.isoformat(), show_date(due, st) if case["due_printed"] else "",
        (["format:date"] if case["due_printed"] else ["derive:date"]) + multi, loc + (["conflict"] if case["conflict"] else []))
    amt = ["locale"] if st == "EU" else []
    put("net_amount", f"{good['net']:.2f}", show_amount(good["net"], st), ["format:amount"] + multi, amt)
    put("tax_amount", f"{good['tax']:.2f}", show_amount(good["tax"], st), ["format:amount"] + multi, amt)
    put("gross_amount", f"{good['gross']:.2f}", show_amount(good["gross"], st), ["format:amount"] + multi,
        amt + (["conflict"] if case["conflict"] else []))
    mode = case["currency_mode"]
    put("currency", case["currency"], {"code": case["currency"], "symbol": SYMBOL[case["currency"]], "silent": ""}[mode],
        {"code": [], "symbol": ["map:currency"], "silent": ["default:currency"]}[mode])
    put("po_number", case["po"] or "", case["po"] or case["account"], [] if case["po"] else ["notfound"])
    put("payment_terms", case["terms"], "" if not case["terms_stated"] else str(TERMS[case["terms"]]),
        ["norm:terms"] if case["terms_stated"] else ["default:terms"])
    put("total_quantity", good["qty"], "", ["derive:int"] + multi)
    return cells


def generate(out_dir: str | Path, seed: int = 7, n_train: int = 60, n_val: int = 30, n_test: int = 30,
             noise: str = "medium", unsupported_rate: float = 0.15, rare_per_split: int = 3) -> dict:
    if noise not in LEVELS:
        raise ValueError(f"unknown noise level {noise!r}; choose from {', '.join(LEVELS)}")
    rates = LEVELS[noise]
    rng = random.Random(f"invoices-{seed}")          # the cases are the same at every noise level ...
    nrng = random.Random(f"invoices-{seed}-{noise}")  # ... only the noise differs
    out = Path(out_dir)
    codes = rng.sample(range(10000, 99999), len(VENDORS))
    vendors = [{"i": i, "name": n, "aliases": al, "city": city, "style": st, "code": f"V-{c}", "rare": i >= 8,
                "terms": list(TERMS)[i % 4], "currency": {"EU": "EUR", "US": "USD", "UK": "GBP"}[st], "strip_prefix": i in (1, 5)}
               for i, ((n, al, city, st), c) in enumerate(zip(VENDORS, codes))]
    common, rare = [v for v in vendors if not v["rare"]], [v for v in vendors if v["rare"]]
    plan = [("train", None)] * n_train + [("val", None)] * (n_val - rare_per_split) + [("test", None)] * (n_test - rare_per_split)
    plan += [("val", "rare")] * rare_per_split + [("test", "rare")] * rare_per_split
    order = list(range(len(plan)))
    rng.shuffle(order)
    ids = [f"c{n + 1:04d}" for n in range(len(plan))]
    cases, splits = {}, {"train": [], "val": [], "test": []}
    for slot, cid in zip(order, ids):
        split, kind = plan[slot]
        vendor = rng.choice(rare) if kind == "rare" else rng.choices(common, weights=[9, 8, 7, 6, 5, 4, 3, 3])[0]
        base = _make_case(rng, vendor, int(cid[1:]), LEVELS["high"])     # drawn once, at the highest rates ...
        gate = random.Random(f"invoices-{seed}-{cid}")
        for key, rate_key in (("alias", "alias"), ("ocr", "ocr"), ("conflict", "conflict"), ("missing", "missing")):
            keep = gate.random() < rates[rate_key] / LEVELS["high"][rate_key]   # ... and thinned for the lower levels
            if not keep:
                base[key] = None if key == "alias" else False
        if base["kind"] == "void" and gate.random() >= rates["void"] / LEVELS["high"]["void"]:
            base["kind"], base["other"], base["other_date"] = "single", None, None
        case = base
        docs = []
        if not case["missing"]:
            docs.append(_invoice(case, case["good"], case["date"], "corrected" if case["kind"] == "corrected" else "", nrng))
        if case["other"] and not case["missing"]:
            docs.append(_invoice(case, case["other"], case["other_date"], "void" if case["kind"] == "void" else "", nrng))
        if case["has_email"]:
            docs.append(_email(case, nrng))
        if case["sheet"] and not case["missing"]:
            docs.append(_sheet(case))
        nrng.shuffle(docs)
        cases[cid] = {"case": case, "docs": docs, "split": split, "cells": _cells(case)}
        splits[split].append(cid)
    for s in splits.values():
        s.sort()

    # ---- plant the label problems; the truth keeps the right value -------------------------------------------
    for cid in ids:
        rec = cases[cid]
        cells, case = rec["cells"], rec["case"]
        if case["missing"]:                      # with the invoice gone, most values have no source left
            keep = {"invoice_number", "vendor_name", "vendor_code"} | ({"po_number"} if case["po_where"] == "email" else set())
            if not case["conflict"]:
                keep |= {"gross_amount", "due_date"}
            for f in FIELDS:
                if f not in keep and cells[f]["truth"]:
                    cells[f].update(planted="missing_doc", needs=["impossible"])
                cells[f]["scenario"].append("missing_doc")
        if not case["po"] and nrng.random() < unsupported_rate:
            cells["po_number"].update(truth=f"PO-{nrng.randint(10000, 99999)}", planted="unsupported", needs=["impossible"])
        if case["vendor"]["rare"]:
            cells["vendor_code"].update(planted="unseen_key", needs=["impossible"])
            for f in ("payment_terms", "currency"):
                if any(n.startswith("default:") for n in cells[f]["needs"]):
                    cells[f].update(planted="unseen_key", needs=["impossible"])
        for f in FIELDS:
            cells[f]["label"] = cells[f]["truth"]
    for cid in ids:                              # one labeller's habit: day and month the wrong way round
        cell, d = cases[cid]["cells"]["invoice_date"], cases[cid]["case"]["date"]
        if cell["planted"] == "none" and d.day <= 12 and d.day != d.month and nrng.random() < rates["systematic"] * 0.5:
            cell.update(label=f"{d.year}-{d.day:02d}-{d.month:02d}", planted="systematic")
    for f in FIELDS:
        pool = sorted({cases[c]["cells"][f]["truth"] for c in ids if cases[c]["cells"][f]["truth"]})
        for cid in ids:
            cell, case = cases[cid]["cells"][f], cases[cid]["case"]
            if not cell["truth"] or cell["planted"] != "none" or len(pool) < 2 or nrng.random() >= rates["corrupt"]:
                continue
            same_case = {"gross_amount": f"{case['good']['net']:.2f}", "net_amount": f"{case['good']['gross']:.2f}",
                         "invoice_date": case["other_date"].isoformat() if case["other_date"] else None,
                         "po_number": case["account"], "tax_amount": f"{case['other']['tax']:.2f}" if case["other"] else None}.get(f)
            if same_case and same_case != cell["truth"] and nrng.random() < 0.5:
                cell.update(label=same_case, planted="corrupt", corrupt_kind="another candidate from the same case")
            else:
                cell.update(label=nrng.choice([x for x in pool if x != cell["truth"]]), planted="corrupt", corrupt_kind="random")

    label_rows, truth_rows = [], []
    for cid in ids:
        rec = cases[cid]
        cdir = out / "cases" / cid
        cdir.mkdir(parents=True, exist_ok=True)
        for n, text in enumerate(rec["docs"], 1):
            (cdir / (f"doc{n}.csv" if text.startswith("item,qty") else f"doc{n}.txt")).write_text(text, encoding="utf-8")
        label_rows.append({"case_id": cid, "split": rec["split"], "labels": {f: rec["cells"][f]["label"] for f in FIELDS}})
        c = rec["case"]
        truth_rows.append({"case_id": cid, "split": rec["split"], "party": c["vendor"]["name"], "n_versions": len(rec["docs"]),
                           "noise": [k for k in ("alias", "ocr", "conflict", "missing") if c[k]] + ([c["kind"]] if c["kind"] != "single" else []),
                           "cells": rec["cells"]})
    write_jsonl(out / "labels.jsonl", label_rows)
    write_json(out / "splits.json", splits)
    write_jsonl(out / "sealed" / "truth.jsonl", truth_rows)
    write_json(out / "problem.json", {"name": f"invoices-{noise}", "description": DESCRIPTION, "fields": FIELDS, "seed": seed,
                                      "noise": noise, "sizes": {k: len(v) for k, v in splits.items()}})
    planted, scen = {}, {}
    for row in truth_rows:
        for tag in row["noise"]:
            scen[tag] = scen.get(tag, 0) + 1
        for cell in row["cells"].values():
            planted[cell["planted"]] = planted.get(cell["planted"], 0) + 1
    return {"problem": f"invoices-{noise}", "out": str(out), "cases": len(ids), "fields": len(FIELDS),
            "splits": {k: len(v) for k, v in splits.items()}, "planted_cells": planted, "cases_with": scen}
