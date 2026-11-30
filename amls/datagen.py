"""Synthetic problems with known ground truth.

Two problems share deep structure but differ on the surface:

  quotes     supplier quotations   (dates labelled YYYY-MM-DD)
  shipments  freight bookings      (dates labelled DD/MM/YYYY, and one
                                    field follows the FIRST version, not
                                    the latest)

Each case is a handful of text documents plus a row of labels. The
generator plants the things the real data is expected to contain:

  * a labelling convention that differs from how documents print values
  * several versions of a document, where the label follows one of them
  * a code that appears in no document and maps from a visible name
  * a default that depends on the party when the documents are silent
  * values that have to be derived (date + days, upper bound of a range)
  * distractors (other dates, other totals, other reference numbers)
  * labels that nothing in the documents supports
  * labels that are simply wrong (planted corruption)
  * parties that never appear in training

The hidden truth is written to sealed/truth.jsonl. No agent ever reads
it. It is used only to evaluate the audit afterwards and by the offline
simulator.
"""
from __future__ import annotations

import datetime as dt
import random
from pathlib import Path

from .util import write_json, write_jsonl

MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]
SYMBOL = {"USD": "$", "EUR": "€", "GBP": "£"}

BUYERS = ["Northwind Procurement Ltd", "Castellan Manufacturing Group", "Redfern & Hale Engineering",
          "Polar Ridge Distribution", "Amberley Works plc", "Gantry Point Industries"]
PEOPLE = ["Ingrid Solberg", "Marcus Oyelaran", "Priya Raman", "Tomasz Wieczorek", "Helena Duarte",
          "Kenji Morita", "Aoife Brennan", "Samuel Achterberg", "Lucia Ferrante", "Dmitri Volkov"]

PROBLEMS = {
    "quotes": {
        "description": "Each case is the paperwork for one supplier quotation.",
        "fields": ["quote_number", "supplier_name", "supplier_code", "quote_date", "total_amount",
                   "currency", "payment_terms", "valid_until", "lead_time_days", "rfq_reference"],
        "roles": {"ref": "quote_number", "party_name": "supplier_name", "party_code": "supplier_code",
                  "date": "quote_date", "amount": "total_amount", "currency": "currency",
                  "terms": "payment_terms", "derived_date": "valid_until", "derived_int": "lead_time_days",
                  "ext_ref": "rfq_reference"},
        "label_date": "iso",
        "parties": [
            ("Halvorsen Industrial Supply Ltd", "Bergen"), ("Meridian Fasteners GmbH", "Stuttgart"),
            ("Kestrel Hydraulics Inc", "Cleveland"), ("Brightwater Polymers LLC", "Houston"),
            ("Tanaka Precision Co., Ltd", "Osaka"), ("Orchard Valley Packaging", "Leeds"),
            ("Ironbridge Castings plc", "Telford"), ("Lumen Electrical Wholesale", "Rotterdam"),
            ("Quillon Aerospace Parts", "Toulouse"), ("Saffron Hill Chemicals", "Antwerp")],
        "terms": ["NET30", "NET45", "NET60", "COD"],
        "items": ["Hex bolt M12x80 zinc", "Hydraulic seal kit HS-40", "Bearing housing 62mm", "Cable gland PG21",
                  "Stainless bracket type C", "Polymer granulate PA6 25kg", "Control valve DN50", "Gasket set G-7"],
    },
    "shipments": {
        "description": "Each case is the paperwork for one freight booking.",
        "fields": ["booking_ref", "carrier_name", "carrier_code", "ship_date", "freight_cost", "currency",
                   "incoterm", "eta_date", "transit_days", "customs_ref", "booked_weight_kg"],
        "roles": {"ref": "booking_ref", "party_name": "carrier_name", "party_code": "carrier_code",
                  "date": "ship_date", "amount": "freight_cost", "currency": "currency", "terms": "incoterm",
                  "derived_date": "eta_date", "derived_int": "transit_days", "ext_ref": "customs_ref",
                  "first_int": "booked_weight_kg"},
        "label_date": "dmy",
        "parties": [
            ("Northstar Ocean Lines", "Oslo"), ("Pelican Freight Forwarding", "Miami"),
            ("Blue Meridian Shipping Co", "Piraeus"), ("Atlas Intermodal Logistics", "Hamburg"),
            ("Coral Bay Container Lines", "Singapore"), ("Vantage Air & Sea Cargo", "Dubai"),
            ("Harbourgate Transport", "Liverpool"), ("Silverline Global Freight", "Genoa"),
            ("Tidewater Express Lines", "Halifax"), ("Zephyr Cargo Partners", "Valencia")],
        "terms": ["FOB", "CIF", "DAP", "EXW"],
        "items": ["Ocean freight 40ft HC", "Terminal handling charge", "Documentation fee", "Bunker surcharge",
                  "Inland haulage", "Customs clearance", "Security surcharge", "Chassis usage"],
    },
}
INCOTERM_NAME = {"FOB": "Free On Board", "CIF": "Cost, Insurance and Freight", "DAP": "Delivered At Place", "EXW": "Ex Works"}
PORTS = ["Shanghai", "Ningbo", "Rotterdam", "Felixstowe", "Los Angeles", "Santos", "Durban", "Busan"]


def fmt_date(d: dt.date, style: int) -> str:
    if style == 0:
        return f"{d.day} {MONTHS[d.month - 1]} {d.year}"
    if style == 1:
        return f"{MONTHS[d.month - 1]} {d.day}, {d.year}"
    if style == 2:
        return f"{d.day:02d}-{MONTHS[d.month - 1][:3]}-{d.year}"
    return f"{d.year}.{d.month:02d}.{d.day:02d}"


def label_date(d: dt.date, kind: str) -> str:
    return d.isoformat() if kind == "iso" else f"{d.day:02d}/{d.month:02d}/{d.year}"


def money(x: float, currency: str, mode: str) -> str:
    body = f"{x:,.2f}"
    if mode == "code":
        return f"{currency} {body}"
    if mode == "symbol":
        return f"{SYMBOL[currency]}{body}"
    return body


def _make_parties(problem: str, rng: random.Random) -> list[dict]:
    spec = PROBLEMS[problem]
    parties = []
    used = set()
    for i, (name, city) in enumerate(spec["parties"]):
        if problem == "quotes":
            code = None
            while code is None or code in used:
                code = f"SUP-{rng.randint(1000, 9999)}"
        else:
            code = None
            while code is None or code in used:
                code = "".join(rng.choice("ABCDEFGHJKLMNPRSTUVWXZ") for _ in range(4))
        used.add(code)
        parties.append({
            "name": name, "city": city, "code": code,
            "default_terms": spec["terms"][i % len(spec["terms"])] if i % 5 else rng.choice(spec["terms"]),
            "default_currency": ["USD", "EUR", "GBP"][i % 3],
            "style": i % 3, "date_style": i % 4, "rare": i >= 8,
        })
    return parties


def _terms_phrase(problem: str, value: str, style: int, rng: random.Random) -> str:
    if problem == "quotes":
        if value == "COD":
            return ["Payment terms: cash on delivery", "Payment: C.O.D.", "Terms of payment: cash on delivery"][style]
        n = value[3:]
        return [f"Payment terms: {n} days net", f"Payment: Net {n}",
                f"Terms of payment: within {n} days of invoice date"][style]
    port = rng.choice(PORTS)
    return [f"Incoterm: {value} {port}", f"Terms of delivery: {INCOTERM_NAME[value]}, {port}",
            f"Delivery basis: {value} {port}"][style]


def _int_phrase(problem: str, rng: random.Random) -> tuple[str, int]:
    """A lead-time or transit-time sentence and the labelled number of days.
    Convention: a range is labelled by its upper bound; weeks count as 7 days."""
    kind = rng.choice(["range_weeks", "weeks", "days", "range_days"])
    if problem == "quotes":
        if kind == "range_weeks":
            a = rng.randint(2, 6); b = a + rng.randint(1, 3)
            return f"Delivery: {a}-{b} weeks after receipt of order", b * 7
        if kind == "weeks":
            a = rng.randint(2, 8)
            return f"Delivery within {a} weeks of order", a * 7
        if kind == "days":
            a = rng.choice([5, 10, 12, 15, 20, 25])
            return f"Lead time: {a} working days", a
        a = rng.choice([7, 10, 14, 20]); b = a + rng.choice([3, 5, 7])
        return f"Lead time: {a}-{b} days", b
    if kind in ("range_weeks", "range_days"):
        a = rng.randint(12, 30); b = a + rng.randint(2, 6)
        return f"Estimated transit time: {a}-{b} days", b
    if kind == "weeks":
        a = rng.randint(2, 6)
        return f"Transit time: approx. {a} weeks", a * 7
    a = rng.randint(9, 35)
    return f"Transit: {a} days port to port", a


def _make_case(problem: str, party: dict, rng: random.Random, idx: int) -> dict:
    spec = PROBLEMS[problem]
    n_versions = rng.choices([1, 2, 3], weights=[50, 38, 12])[0]
    base = dt.date(2026, 1, 5) + dt.timedelta(days=rng.randint(0, 250))
    versions = []
    d = base
    weight = rng.randint(18, 260) * 100
    for v in range(n_versions):
        if v:
            d = d + dt.timedelta(days=rng.randint(2, 12))
            if rng.random() < 0.6:
                weight = max(500, weight + rng.choice([-1, 1]) * rng.randint(3, 40) * 100)
        items = []
        for name in rng.sample(spec["items"], rng.randint(2, 4)):
            qty = rng.choice([1, 2, 5, 10, 20, 50, 100, 250])
            unit = round(rng.uniform(4, 900), 2)
            items.append((name, qty, unit, round(qty * unit, 2)))
        sub = round(sum(i[3] for i in items), 2)
        rate = rng.choice([0, 7, 10, 19, 20])
        tax = round(sub * rate / 100, 2)
        versions.append({"date": d, "items": items, "sub": sub, "rate": rate, "tax": tax,
                         "total": round(sub + tax, 2), "weight": weight})
    if problem == "quotes":
        ref = f"QT-2026-{1000 + idx * 7 + rng.randint(0, 6):04d}"
    else:
        ref = f"BK-{400000 + idx * 131 + rng.randint(0, 99)}"
    terms_stated = None
    if rng.random() < 0.70:
        terms_stated = party["default_terms"] if rng.random() < 0.65 else rng.choice(spec["terms"])
    currency_mode = rng.choices(["code", "symbol", "silent"], weights=[40, 35, 25])[0]
    int_text, int_value = _int_phrase(problem, rng)
    derived_explicit = rng.random() < 0.45
    period = rng.choice([14, 30, 45, 60, 90]) if problem == "quotes" else int_value
    has_email = rng.random() < 0.72
    ext_ref = None
    if has_email and rng.random() < 0.8:
        ext_ref = f"RFQ-{rng.randint(10000, 99999)}" if problem == "quotes" else f"CE-{rng.randint(1000000, 9999999)}"
    distractor = None
    if has_email and rng.random() < 0.6:
        distractor = (f"PO-{rng.randint(10000, 99999)}" if problem == "quotes"
                      else "".join(rng.choice("ABCDEFGHJKLMNPRSTU") for _ in range(4)) + str(rng.randint(1000000, 9999999)))
    return {"party": party, "ref": ref, "versions": versions, "terms_stated": terms_stated,
            "currency": party["default_currency"], "currency_mode": currency_mode,
            "int_text": int_text, "int_value": int_value, "derived_explicit": derived_explicit,
            "period": period, "has_email": has_email, "ext_ref": ext_ref, "distractor": distractor,
            "buyer": rng.choice(BUYERS), "contact": rng.choice(PEOPLE), "buyer_contact": rng.choice(PEOPLE),
            "sheet": rng.random() < 0.3}


def _render_version(problem: str, case: dict, v: int, rng: random.Random) -> str:
    p = case["party"]; ver = case["versions"][v]; style = p["style"]; ds = p["date_style"]
    cur, mode = case["currency"], case["currency_mode"]
    street = ["Harbour Road", "Industrial Park", "Mill Lane", "Canal Street"][len(p["name"]) % 4]
    lines = [p["name"], f"{len(p['name']) * 3 + 2} {street}, {p['city']}", "-" * 60]
    if problem == "quotes":
        title = ["QUOTATION", "Sales Quotation", "QUOTE"][style]
        ref_lbl = ["Quote No.", "Quotation #", "Our ref"][style]
        date_lbl = ["Date", "Issued", "Date of issue"][style]
        lines.append(title + (f"   -   Revision {v + 1}" if v else ""))
        if v:
            lines.append(f"This revision supersedes our quotation dated {fmt_date(case['versions'][v - 1]['date'], ds)}.")
        lines += [f"{ref_lbl}: {case['ref']}", f"{date_lbl}: {fmt_date(ver['date'], ds)}",
                  f"To: {case['buyer']}", f"Attn: {case['buyer_contact']}", ""]
    else:
        title = ["BOOKING CONFIRMATION", "Freight Booking Confirmation", "CONFIRMATION OF BOOKING"][style]
        ref_lbl = ["Booking ref", "Booking no.", "Reference"][style]
        date_lbl = ["Vessel departure", "Sailing date", "Departure date"][style]
        lines.append(title + (f"   -   Amendment {v}" if v else ""))
        if v:
            lines.append(f"This amendment replaces the confirmation with departure {fmt_date(case['versions'][v - 1]['date'], ds)}.")
        issued = ver["date"] - dt.timedelta(days=rng.randint(6, 20))
        lines += [f"{ref_lbl}: {case['ref']}", f"Document issued: {fmt_date(issued, ds)}",
                  f"{date_lbl}: {fmt_date(ver['date'], ds)}", f"Shipper: {case['buyer']}",
                  f"Gross weight: {ver['weight']:,} kg", ""]
    lines.append(f"{'Item':<32}{'Qty':>6}{'Unit price':>14}{'Amount':>14}")
    for name, qty, unit, amt in ver["items"]:
        lines.append(f"{name:<32}{qty:>6}{unit:>14,.2f}{amt:>14,.2f}")
    tot_lbl = ["TOTAL", "Grand total", "Amount due"][style]
    lines += ["", f"{'Subtotal':>52}{ver['sub']:>14,.2f}", f"{'Tax (' + str(ver['rate']) + '%)':>52}{ver['tax']:>14,.2f}",
              f"{tot_lbl:>52}{money(ver['total'], cur, mode):>18}", ""]
    if case["terms_stated"]:
        lines.append(_terms_phrase(problem, case["terms_stated"], style, rng))
    lines.append(case["int_text"])
    derived = ver["date"] + dt.timedelta(days=case["period"])
    if problem == "quotes":
        lines.append(f"Valid until: {fmt_date(derived, ds)}" if case["derived_explicit"]
                     else f"This quotation is valid for {case['period']} days from the date of issue.")
    elif case["derived_explicit"]:
        lines.append(f"ETA destination: {fmt_date(derived, ds)}")
    lines += ["", f"Contact: {case['contact']}"]
    return "\n".join(lines) + "\n"


def _render_email(problem: str, case: dict, rng: random.Random) -> str:
    last = case["versions"][-1]["date"]
    sent = last + dt.timedelta(days=rng.randint(0, 3))
    day = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"][sent.weekday()]
    head = [f"From: {case['contact']} <{case['contact'].split()[0].lower()}@{case['party']['name'].split()[0].lower()}.example>",
            f"To: {case['buyer_contact']}", f"Sent: {day}, {sent.day} {MONTHS[sent.month - 1][:3]} {sent.year}"]
    if problem == "quotes":
        subj = f"Subject: RE: {case['ext_ref']} / quotation {case['ref']}" if case["ext_ref"] else f"Subject: Quotation {case['ref']}"
        body = [f"Dear {case['buyer_contact'].split()[0]},", "",
                "Please find our quotation attached" + (" (revised as discussed)." if len(case["versions"]) > 1 else "."),
                "Prices are ex works unless stated otherwise."]
        if case["distractor"]:
            body.append(f"Your purchase order reference {case['distractor']} should be quoted on any order.")
    else:
        subj = f"Subject: Booking {case['ref']} confirmed"
        body = [f"Dear {case['buyer_contact'].split()[0]},", "",
                "Your booking is confirmed" + (", amended as requested." if len(case["versions"]) > 1 else ".")]
        if case["ext_ref"]:
            body.append(f"Customs entry number: {case['ext_ref']}")
        if case["distractor"]:
            body.append(f"Container no. {case['distractor']}")
    return "\n".join(head + [subj, ""] + body + ["", "Kind regards,", case["contact"]]) + "\n"


def _render_sheet(case: dict) -> str:
    rows = ["item,qty,unit_price,amount"]
    for name, qty, unit, amt in case["versions"][-1]["items"]:
        rows.append(f"{name},{qty},{unit:.2f},{amt:.2f}")
    return "\n".join(rows) + "\n"


def _cells(problem: str, case: dict) -> dict:
    """Truth, a naive reading, and what a reader needs in order to get each cell right."""
    spec = PROBLEMS[problem]; roles = spec["roles"]; p = case["party"]
    first, last = case["versions"][0], case["versions"][-1]
    multi = len(case["versions"]) > 1
    kind = spec["label_date"]; ds = p["date_style"]
    cells = {}

    def put(role, truth, naive, needs):
        cells[roles[role]] = {"truth": str(truth), "naive": str(naive), "needs": needs, "planted": "none"}

    put("ref", case["ref"], case["ref"], [])
    put("party_name", p["name"], p["name"], [])
    put("party_code", p["code"], "", ["memory:code"])
    put("date", label_date(last["date"], kind), fmt_date(first["date"], ds),
        ["format:date"] + (["precedence:latest"] if multi else []))
    put("amount", f"{last['total']:.2f}", money(first["total"], case["currency"], case["currency_mode"]),
        ["format:amount"] + (["precedence:latest"] if multi else []))
    mode = case["currency_mode"]
    put("currency", case["currency"], {"code": case["currency"], "symbol": SYMBOL[case["currency"]], "silent": ""}[mode],
        {"code": [], "symbol": ["map:currency"], "silent": ["default:currency"]}[mode])
    if case["terms_stated"]:
        put("terms", case["terms_stated"], _terms_phrase(problem, case["terms_stated"], p["style"], random.Random(0)).split(": ", 1)[-1],
            ["norm:terms"])
    else:
        put("terms", p["default_terms"], "", ["default:terms"])
    derived = last["date"] + dt.timedelta(days=case["period"])
    if case["derived_explicit"]:
        put("derived_date", label_date(derived, kind), fmt_date(first["date"] + dt.timedelta(days=case["period"]), ds),
            ["format:date"] + (["precedence:latest"] if multi else []))
    else:
        put("derived_date", label_date(derived, kind), "", ["derive:date"])
    put("derived_int", case["int_value"], case["int_text"].split(": ", 1)[-1], ["derive:int"])
    if case["ext_ref"]:
        put("ext_ref", case["ext_ref"], case["ext_ref"], [])
    else:
        put("ext_ref", "", case["distractor"] or "", ["notfound"] if case["distractor"] else [])
    if "first_int" in roles:
        changed = multi and last["weight"] != first["weight"]
        put("first_int", first["weight"], f"{last['weight']:,}", ["format:int"] + (["precedence:first"] if changed else []))
    return cells


def generate(problem: str, out_dir: str | Path, seed: int = 7, n_train: int = 60, n_val: int = 30,
             n_test: int = 30, corrupt_rate: float = 0.03, unsupported_rate: float = 0.15,
             rare_per_split: int = 3, noise: str = "medium") -> dict:
    """Write a synthetic problem to disk and return a summary."""
    if problem == "claims":   # the third problem has its own generator and shares no code path with the first two
        from . import datagen_claims
        return datagen_claims.generate(out_dir, seed, n_train, n_val, n_test, corrupt_rate, unsupported_rate, rare_per_split)
    if problem == "workorders":  # the problem kept apart for the pre-registered test; each seed is its own world
        from . import datagen_workorders
        return datagen_workorders.generate(out_dir, seed, n_train, n_val, n_test, rare_per_split)
    if problem == "invoices":  # the noisy problem: label and document noise at three levels
        from . import datagen_invoices
        return datagen_invoices.generate(out_dir, seed, n_train, n_val, n_test, noise, unsupported_rate, rare_per_split)
    if problem not in PROBLEMS:
        raise ValueError(f"unknown problem {problem!r}; choose from {sorted(PROBLEMS)}")
    spec = PROBLEMS[problem]; rng = random.Random(f"{problem}-{seed}")
    out = Path(out_dir)
    parties = _make_parties(problem, rng)
    common = [p for p in parties if not p["rare"]]; rare = [p for p in parties if p["rare"]]
    weights = [9, 8, 7, 6, 5, 4, 3, 3]
    plan = [("train", None)] * n_train + [("val", None)] * (n_val - rare_per_split) + [("test", None)] * (n_test - rare_per_split)
    plan += [("val", "rare")] * rare_per_split + [("test", "rare")] * rare_per_split
    order = list(range(len(plan)))
    rng.shuffle(order)
    ids = [f"c{n + 1:04d}" for n in range(len(plan))]
    cases, truth_rows, label_rows = {}, [], []
    splits = {"train": [], "val": [], "test": []}
    for slot, cid in zip(order, ids):
        split, kind = plan[slot]
        party = rng.choice(rare) if kind == "rare" else rng.choices(common, weights=weights)[0]
        case = _make_case(problem, party, rng, int(cid[1:]))
        docs = [_render_version(problem, case, v, rng) for v in range(len(case["versions"]))]
        if case["has_email"]:
            docs.append(_render_email(problem, case, rng))
        if case["sheet"]:
            docs.append(_render_sheet(case))
        rng.shuffle(docs)
        cases[cid] = {"case": case, "docs": docs, "split": split, "cells": _cells(problem, case)}
        splits[split].append(cid)
    for s in splits.values():
        s.sort()

    # Plant label problems. The truth keeps the original value.
    ext_field = spec["roles"]["ext_ref"]; code_field = spec["roles"]["party_code"]
    for cid in ids:
        rec = cases[cid]; cells = rec["cells"]; case = rec["case"]
        if not case["ext_ref"] and rng.random() < unsupported_rate:
            v = f"RFQ-{rng.randint(10000, 99999)}" if problem == "quotes" else f"CE-{rng.randint(1000000, 9999999)}"
            cells[ext_field].update(truth=v, planted="unsupported", needs=["impossible"])
        if case["party"]["rare"]:
            cells[code_field].update(planted="unseen_key", needs=["impossible"])
            for role in ("terms", "currency"):
                f = spec["roles"][role]
                if any(n.startswith("default:") for n in cells[f]["needs"]):
                    cells[f].update(planted="unseen_key", needs=["impossible"])
        for f in spec["fields"]:
            cells[f]["label"] = cells[f]["truth"]
    for f in spec["fields"]:
        pool = sorted({cases[c]["cells"][f]["truth"] for c in ids if cases[c]["cells"][f]["truth"]})
        for cid in ids:
            cell = cases[cid]["cells"][f]
            if cell["truth"] and cell["planted"] == "none" and len(pool) > 1 and rng.random() < corrupt_rate:
                cell["label"] = rng.choice([v for v in pool if v != cell["truth"]])
                cell["planted"] = "corrupt"

    for cid in ids:
        rec = cases[cid]
        cdir = out / "cases" / cid
        cdir.mkdir(parents=True, exist_ok=True)
        for n, text in enumerate(rec["docs"], 1):
            name = f"doc{n}.csv" if text.startswith("item,qty") else f"doc{n}.txt"
            (cdir / name).write_text(text, encoding="utf-8")
        label_rows.append({"case_id": cid, "split": rec["split"],
                           "labels": {f: rec["cells"][f]["label"] for f in spec["fields"]}})
        truth_rows.append({"case_id": cid, "split": rec["split"], "party": rec["case"]["party"]["name"],
                           "n_versions": len(rec["case"]["versions"]), "cells": rec["cells"]})
    write_jsonl(out / "labels.jsonl", label_rows)
    write_json(out / "splits.json", splits)
    write_jsonl(out / "sealed" / "truth.jsonl", truth_rows)
    write_json(out / "problem.json", {"name": problem, "description": spec["description"], "fields": spec["fields"],
                                      "seed": seed, "sizes": {k: len(v) for k, v in splits.items()}})
    planted = {}
    for row in truth_rows:
        for c in row["cells"].values():
            planted[c["planted"]] = planted.get(c["planted"], 0) + 1
    return {"problem": problem, "out": str(out), "cases": len(ids), "fields": len(spec["fields"]),
            "splits": {k: len(v) for k, v in splits.items()}, "planted": planted}
