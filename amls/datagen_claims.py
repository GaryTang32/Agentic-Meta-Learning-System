"""A third synthetic problem: insurance claim files.

It was written after the learning loop was frozen, and it is run once.
Its purpose is to test the system on a problem it was not developed
against. It shares the phenomena the real data is expected to have
(conventions, versions, a mapped code, values that must be derived,
unclean labels), but none of its conventions is a copy of the first two
problems:

  * dates are labelled YYYYMMDD
  * names are printed "SURNAME, Given" and labelled "Given Surname"
  * the claimed amount follows the ORIGINAL claim form, not the
    adjuster's revised estimate, while the status follows the LATEST letter
  * the settled amount is often a subtraction the documents do not carry
    out, and sometimes needs a standard excess that no document states
  * the loss type follows the prefix of the policy number
  * the number of days to settle is the difference between two printed dates
  * the status is a category that has to be read from the wording of a letter
"""
from __future__ import annotations

import datetime as dt
import random
from pathlib import Path

from .datagen import MONTHS, PEOPLE, fmt_date
from .util import write_json, write_jsonl

DESCRIPTION = "Each case is the file for one insurance claim."
FIELDS = ["claim_number", "policy_holder", "adjuster_name", "adjuster_code", "incident_date", "loss_type",
          "claimed_amount", "status", "settled_amount", "days_to_settle", "broker_ref"]

HOLDERS = [("Chidi", "Okafor"), ("Marta", "Lindqvist"), ("Rahul", "Deshmukh"), ("Elena", "Petrova"), ("Tobias", "Brandt"),
           ("Niamh", "Gallagher"), ("Hiroshi", "Tanabe"), ("Camille", "Laurent"), ("Mateus", "Carvalho"), ("Yasmin", "Haddad"),
           ("Oliver", "Whitcombe"), ("Zofia", "Kowalczyk"), ("Kwame", "Mensah"), ("Greta", "Nyberg"), ("Andrei", "Popescu"),
           ("Leila", "Farrokh"), ("Duncan", "Macrae"), ("Sunita", "Varghese"), ("Pablo", "Echeverria"), ("Ingeborg", "Dahl"),
           ("Nasser", "Aziz"), ("Bronwen", "Pritchard"), ("Thabo", "Nkosi"), ("Colette", "Marchand")]
ADJUSTERS = ["Rosalind Achebe", "Henrik Sorensen", "Maeve Corrigan", "Dario Bellini", "Joanna Wysocka",
             "Farid Rahimi", "Lotte Verhoeven", "Callum Strachan", "Imogen Faulkner", "Stefan Hristov"]
BRANCHES = [("Aldgate Mutual Insurance", "Claims Centre, 14 Tannery Row, Bristol"),
            ("Kingsmere Assurance Company", "Claims Department, 2 Quay Parade, Dublin"),
            ("Solway & North General", "Claims Office, 77 Foundry Lane, Glasgow")]
LOSS = {"MTR": ("MOTOR", "Motor vehicle damage", 250), "PRP": ("PROPERTY", "Household contents and buildings", 500),
        "TRV": ("TRAVEL", "Travel: baggage and cancellation", 100), "LIA": ("LIABILITY", "Third-party liability", 1000)}
STORIES = {"MTR": ["Rear-end collision at a junction; damage to bumper and tailgate.", "Vehicle struck while parked; nearside door and wing."],
           "PRP": ["Escape of water from a burst pipe; damage to flooring and units.", "Storm damage to roof tiles and guttering."],
           "TRV": ["Checked baggage not delivered on arrival; contents listed overleaf.", "Trip cancelled owing to illness; non-refundable costs."],
           "LIA": ["Visitor slipped on premises; claim for injury and loss of earnings.", "Damage to a neighbour's wall during building work."]}


def compact(d: dt.date) -> str:
    return f"{d.year}{d.month:02d}{d.day:02d}"


def gbp(x: float) -> str:
    return f"£{x:,.2f}"


def _make_case(rng: random.Random, adjuster: dict, idx: int) -> dict:
    pre = rng.choices(list(LOSS), weights=[40, 30, 18, 12])[0]
    given, surname = rng.choice(HOLDERS)
    incident = dt.date(2026, 1, 3) + dt.timedelta(days=rng.randint(0, 230))
    reported = incident + dt.timedelta(days=rng.randint(1, 10))
    excess = LOSS[pre][2]
    claimed = round(rng.uniform(2 * excess + 300, 16000), 2)   # large enough that something is left after the excess
    revised = round(claimed * rng.uniform(0.62, 0.97), 2) if rng.random() < 0.42 else None
    approved = revised if revised is not None else claimed
    status = rng.choices(["PAID", "REJECTED", "PENDING"], weights=[60, 20, 20])[0]
    earlier_pending = status != "PENDING" and rng.random() < 0.33
    pending_date = reported + dt.timedelta(days=rng.randint(3, 8))
    final_date = reported + dt.timedelta(days=rng.randint(11, 58))
    has_email = rng.random() < 0.62
    return {"adjuster": adjuster, "branch": rng.randrange(3), "pre": pre, "given": given, "surname": surname,
            "claim_no": f"CL-2026-{100000 + idx * 37 + rng.randint(0, 30):06d}", "policy_no": f"POL-{pre}-{rng.randint(100000, 999999)}",
            "incident": incident, "reported": reported, "inspected": reported + dt.timedelta(days=rng.randint(2, 9)),
            "claimed": claimed, "revised": revised, "approved": approved, "excess": excess, "settled": round(approved - excess, 2),
            "status": status, "earlier_pending": earlier_pending, "pending_date": pending_date, "final_date": final_date,
            "pay_mode": rng.choices(["explicit", "subtract", "standard"], weights=[40, 35, 25])[0],
            "type_printed": rng.random() < 0.5, "police": pre == "MTR" and rng.random() < 0.5,
            "has_email": has_email, "broker_ref": f"BRK-{rng.randint(10000, 99999)}" if has_email and rng.random() < 0.75 else None,
            "bank_ref": f"TRX-{rng.randint(1000000, 9999999)}" if has_email and rng.random() < 0.6 else None,
            "title": rng.choice(["Mr", "Ms", "Dr"]), "story": rng.choice(STORIES[pre]), "clerk": rng.choice(PEOPLE)}


def _head(case: dict) -> list[str]:
    name, addr = BRANCHES[case["branch"]]
    return [name, addr, "=" * 62]


def _form(case: dict) -> str:
    b = case["branch"]
    who = [f"Insured: {case['surname'].upper()}, {case['given']}", f"Policyholder: {case['surname']}, {case['given']}",
           f"Insured person: {case['given']} {case['surname']}"][b]
    lines = _head(case) + [["CLAIM FORM", "Notification of Claim", "CLAIM NOTIFICATION FORM"][b],
                           f"{['Claim no.', 'Claim reference', 'Our claim number'][b]}: {case['claim_no']}",
                           f"Policy number: {case['policy_no']}", who,
                           f"{['Date of incident', 'Incident occurred on', 'Date of loss'][b]}: {fmt_date(case['incident'], b)}",
                           f"{['Date reported', 'Reported to us on', 'Notified'][b]}: {fmt_date(case['reported'], b)}"]
    if case["type_printed"]:
        lines.append(f"Type of loss: {LOSS[case['pre']][1]}")
    if case["police"]:
        lines.append(f"Police report no.: PR-{case['claim_no'][-6:][::-1]}")
    lines += ["", f"What happened: {case['story']}", "",
              f"{['Amount claimed', 'Total claimed by the insured', 'Sum claimed'][b]}: {gbp(case['claimed'])}", "",
              "Declaration signed by the insured."]
    return "\n".join(lines) + "\n"


def _report(case: dict) -> str:
    b = case["branch"]
    lines = _head(case) + ["ADJUSTER'S REPORT", f"Claim: {case['claim_no']}",
                           f"{['Adjuster', 'Loss adjuster', 'Assessed by'][b]}: {case['adjuster']['name']}",
                           f"Inspection carried out: {fmt_date(case['inspected'], b)}", ""]
    if case["revised"] is not None:
        lines += [f"The amount claimed is not supported in full by the estimates supplied.",
                  f"Revised estimate: {gbp(case['revised'])}", ""]
    else:
        lines += ["The amount claimed is supported by the estimates supplied.", ""]
    lines.append({"PAID": "Recommendation: settle.", "REJECTED": "Recommendation: decline; the loss falls outside the cover.",
                  "PENDING": "Recommendation: hold until the outstanding documents are received."}[case["status"]])
    return "\n".join(lines) + "\n"


def _letter(case: dict, kind: str, date: dt.date) -> str:
    b = case["branch"]
    lines = _head(case) + [fmt_date(date, b), "", f"Our ref: {case['claim_no']}", "", f"Dear {case['title']} {case['surname']},", ""]
    if kind == "PENDING":
        lines += ["Thank you for your claim. It is under review and we are awaiting further documents.",
                  "We will write again once our assessment is complete."]
    elif kind == "REJECTED":
        lines += ["We have completed our assessment. We regret that we are unable to accept this claim,",
                  "because the loss is not covered under the terms of your policy. No payment will be made."]
    else:
        lines.append("We have completed our assessment and are pleased to confirm settlement of your claim.")
        if case["pay_mode"] == "explicit":
            lines.append(f"A payment of {gbp(case['settled'])} has been issued to your nominated account.")
        elif case["pay_mode"] == "subtract":
            lines += [f"Approved amount: {gbp(case['approved'])}", f"Policy excess: {gbp(case['excess'])}",
                      "Payment of the balance has been issued to your nominated account."]
        else:
            lines += [f"Approved amount: {gbp(case['approved'])}",
                      "Payment has been issued for this amount less the standard policy excess for this type of cover."]
    lines += ["", "Yours sincerely,", case["clerk"], "Claims handler"]
    return "\n".join(lines) + "\n"


def _email(case: dict, rng: random.Random) -> str:
    sent = case["reported"] + dt.timedelta(days=rng.randint(0, 2))
    lines = [f"From: {case['clerk'].split()[0].lower()}@harcourt-brokers.example", "To: claims intake",
             f"Sent: {sent.day} {MONTHS[sent.month - 1][:3]} {sent.year}", f"Subject: New claim for {case['given']} {case['surname']}", "",
             "Please register the attached claim for our client."]
    if case["broker_ref"]:
        lines.append(f"Broker reference: {case['broker_ref']}")
    if case["bank_ref"]:
        lines.append(f"Bank reference for any payment: {case['bank_ref']}")
    return "\n".join(lines + ["", "Regards,", "Harcourt Insurance Brokers"]) + "\n"


def _cells(case: dict) -> dict:
    cells = {}

    def put(field, truth, naive, needs):
        cells[field] = {"truth": str(truth), "naive": str(naive), "needs": needs, "planted": "none"}

    b = case["branch"]
    paid = case["status"] == "PAID"
    put("claim_number", case["claim_no"], case["claim_no"], [])
    printed = [f"{case['surname'].upper()}, {case['given']}", f"{case['surname']}, {case['given']}", f"{case['given']} {case['surname']}"][b]
    put("policy_holder", f"{case['given']} {case['surname']}", printed, [] if b == 2 else ["norm:name_order"])
    put("adjuster_name", case["adjuster"]["name"], case["adjuster"]["name"], [])
    put("adjuster_code", case["adjuster"]["code"], "", ["memory:code"])
    put("incident_date", compact(case["incident"]), fmt_date(case["incident"], b), ["format:date"])
    put("loss_type", LOSS[case["pre"]][0], LOSS[case["pre"]][1] if case["type_printed"] else "", ["map:prefix"])
    put("claimed_amount", f"{case['claimed']:.2f}", gbp(case["revised"] if case["revised"] is not None else case["claimed"]),
        ["format:amount"] + (["precedence:first"] if case["revised"] is not None else []))
    put("status", case["status"], "PENDING" if case["earlier_pending"] else "", ["norm:terms"] + (["precedence:latest"] if case["earlier_pending"] else []))
    if paid:
        put("settled_amount", f"{case['settled']:.2f}", gbp(case["settled"] if case["pay_mode"] == "explicit" else case["approved"]),
            ["format:amount"] + {"explicit": [], "subtract": ["derive:subtract"], "standard": ["default:excess"]}[case["pay_mode"]])
        put("days_to_settle", (case["final_date"] - case["reported"]).days, "", ["derive:int"])
    else:
        put("settled_amount", "0.00" if case["status"] == "REJECTED" else "", "", ["notfound"])
        put("days_to_settle", "", "", [])
    put("broker_ref", case["broker_ref"] or "", case["broker_ref"] or (case["bank_ref"] or ""), [] if case["broker_ref"] or not case["bank_ref"] else ["notfound"])
    return cells


def generate(out_dir: str | Path, seed: int = 7, n_train: int = 60, n_val: int = 30, n_test: int = 30,
             corrupt_rate: float = 0.03, unsupported_rate: float = 0.15, rare_per_split: int = 3) -> dict:
    rng = random.Random(f"claims-{seed}")
    out = Path(out_dir)
    codes = rng.sample(range(100, 999), len(ADJUSTERS))
    adjusters = [{"name": n, "code": f"ADJ-{c}", "rare": i >= 8} for i, (n, c) in enumerate(zip(ADJUSTERS, codes))]
    common, rare = [a for a in adjusters if not a["rare"]], [a for a in adjusters if a["rare"]]
    plan = [("train", None)] * n_train + [("val", None)] * (n_val - rare_per_split) + [("test", None)] * (n_test - rare_per_split)
    plan += [("val", "rare")] * rare_per_split + [("test", "rare")] * rare_per_split
    order = list(range(len(plan)))
    rng.shuffle(order)
    ids = [f"c{n + 1:04d}" for n in range(len(plan))]
    cases, splits = {}, {"train": [], "val": [], "test": []}
    for slot, cid in zip(order, ids):
        split, kind = plan[slot]
        adjuster = rng.choice(rare) if kind == "rare" else rng.choices(common, weights=[9, 8, 7, 6, 5, 4, 3, 3])[0]
        case = _make_case(rng, adjuster, int(cid[1:]))
        docs = [_form(case), _report(case)]
        if case["status"] == "PENDING" or case["earlier_pending"]:
            docs.append(_letter(case, "PENDING", case["pending_date"]))
        if case["status"] != "PENDING":
            docs.append(_letter(case, case["status"], case["final_date"]))
        if case["has_email"]:
            docs.append(_email(case, rng))
        rng.shuffle(docs)
        cases[cid] = {"case": case, "docs": docs, "split": split, "cells": _cells(case)}
        splits[split].append(cid)
    for s in splits.values():
        s.sort()

    for cid in ids:
        rec = cases[cid]; cells = rec["cells"]; case = rec["case"]
        if not case["broker_ref"] and rng.random() < unsupported_rate:
            cells["broker_ref"].update(truth=f"BRK-{rng.randint(10000, 99999)}", planted="unsupported", needs=["impossible"])
        if case["adjuster"]["rare"]:
            cells["adjuster_code"].update(planted="unseen_key", needs=["impossible"])
        for f in FIELDS:
            cells[f]["label"] = cells[f]["truth"]
    for f in FIELDS:
        pool = sorted({cases[c]["cells"][f]["truth"] for c in ids if cases[c]["cells"][f]["truth"]})
        for cid in ids:
            cell = cases[cid]["cells"][f]
            if cell["truth"] and cell["planted"] == "none" and len(pool) > 1 and rng.random() < corrupt_rate:
                cell["label"] = rng.choice([v for v in pool if v != cell["truth"]])
                cell["planted"] = "corrupt"

    label_rows, truth_rows = [], []
    for cid in ids:
        rec = cases[cid]
        cdir = out / "cases" / cid
        cdir.mkdir(parents=True, exist_ok=True)
        for n, text in enumerate(rec["docs"], 1):
            (cdir / f"doc{n}.txt").write_text(text, encoding="utf-8")
        label_rows.append({"case_id": cid, "split": rec["split"], "labels": {f: rec["cells"][f]["label"] for f in FIELDS}})
        truth_rows.append({"case_id": cid, "split": rec["split"], "party": rec["case"]["adjuster"]["name"],
                           "n_versions": len(rec["docs"]), "cells": rec["cells"]})
    write_jsonl(out / "labels.jsonl", label_rows)
    write_json(out / "splits.json", splits)
    write_jsonl(out / "sealed" / "truth.jsonl", truth_rows)
    write_json(out / "problem.json", {"name": "claims", "description": DESCRIPTION, "fields": FIELDS, "seed": seed,
                                      "sizes": {k: len(v) for k, v in splits.items()}})
    planted = {}
    for row in truth_rows:
        for c in row["cells"].values():
            planted[c["planted"]] = planted.get(c["planted"], 0) + 1
    return {"problem": "claims", "out": str(out), "cases": len(ids), "fields": len(FIELDS),
            "splits": {k: len(v) for k, v in splits.items()}, "planted": planted}
