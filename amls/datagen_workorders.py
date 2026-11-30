"""A fifth synthetic problem, kept apart for a pre-registered test: maintenance work orders.

It was written after the system was frozen for that test. No run of the system shaped it, and the agents'
instructions describe none of its conventions. Every data seed draws its own world (its own sites, codes,
technicians, rates and conventions), so that runs on different seeds are runs on different instances of the
problem and not repeats of one.

What a bundle has to learn, beyond copying what is printed:

  mapped        a site code that follows the site name, a technician id that follows the technician's name, and a
                fault code that follows the fault class. None of the three is printed
  keyed         two sites record asset tags without their leading zeros
  format        dates in the site's national style; time on site printed three ways, one per contractor
                (2 h 30 min, 2:30, 2.5 h) and recorded as decimal hours; downtime printed in hours at some
                sites and in minutes at others, and recorded in minutes
  derived       the priority from a response time when no priority word is printed; the parts cost from the
                parts list when no total is printed; the total cost from hours, rate and parts
  default       warranty, when the form is silent, follows the equipment maker
  precedence    the work order prints the planned date and the estimated hours, the technician's report prints
                the actual ones, and the label follows the report; a superseded draft of the order may differ
  reading       whether a follow-up is needed, from a tick box or from the technician's remark

Planted on top: wrong labels (half random, half another candidate from the same case), sites that appear only in
validation and test, and cases whose report is missing. The sealed truth records all of it. No agent reads it.
"""
from __future__ import annotations

import datetime as dt
import random
from pathlib import Path

from .datagen import MONTHS, PEOPLE
from .util import write_json, write_jsonl

DESCRIPTION = "Each case is the paperwork for one maintenance job on a piece of plant equipment."
FIELDS = ["work_order_number", "site_name", "site_code", "asset_tag", "manufacturer", "fault_class", "fault_code", "priority",
          "reported_date", "completed_date", "technician_name", "technician_id", "labour_hours", "downtime_minutes", "parts_cost",
          "total_cost", "warranty", "follow_up"]

SITE_POOL = ["Aldgate Bottling Plant", "Birchfield Foundry", "Corran Bay Terminal", "Dunmore Paper Mill", "Eskdale Pumping Station",
             "Fenwick Cold Store", "Garrow Hill Quarry", "Hollins Feed Mill", "Inverloch Distillery", "Juniper Lane Bakery",
             "Kirkstead Sawmill", "Lowther Glassworks", "Marlow Creek Dairy", "Northgate Press Shop"]
TECH_POOL = ["Callum Reyes", "Nadia Okafor", "Bram Vandersteen", "Yusuf Demir", "Elsie Thornbury", "Goran Petrovic",
             "Maeve Lindqvist", "Tariq Haddad", "Oksana Bilyk", "Rhys Calloway", "Joanna Meszaros", "Felix Aubert"]
CONTRACTORS = ["Trident Plant Services", "Corbel Engineering Ltd", "Ashgrove Maintenance"]
HOUR_STYLES = ["h_min", "colon", "decimal"]
MAKERS = [("Vossloh-Kern", "VK-220"), ("Hartwell Dynamics", "HD 40"), ("Sumida Pneumatics", "SP-7"), ("Calder & Rowe", "CR 310"),
          ("Orsini Motori", "OM-90"), ("Bexley Controls", "BX-12"), ("Tannhauser Pumps", "TP 55")]
FAULTS = {"Electrical": ["Drive motor tripped on overload", "Control cabinet breaker failed"],
          "Hydraulic": ["Hose burst on the main ram", "Pressure loss at the manifold"],
          "Mechanical": ["Gearbox bearing noisy and hot", "Conveyor belt running off track"],
          "Controls": ["PLC input card fault", "Sensor signal intermittent"],
          "Pneumatic": ["Air leak at the actuator", "Compressor not building pressure"],
          "Lubrication": ["Grease line blocked", "Oil level low, seal weeping"]}
PRIORITY_WORD = {"P1": "Urgent", "P2": "High", "P3": "Normal"}
RESPONSE_HOURS = {"P1": [2, 4], "P2": [8, 24], "P3": [48, 72]}
REMARKS = {False: ["No further action required.", "Unit returned to service, nothing outstanding.", "Tested under load, all in order.",
                   "Fault cleared and the job is closed."],
           True: ["Recommend replacing the coupling at the next shutdown.", "Temporary repair only, a return visit is needed.",
                  "Part on order, a second visit is needed to fit it.", "Monitor for a week and inspect again."]}
PARTS = [("Bearing 6205-2RS", 14.80), ("Hydraulic hose 2m", 62.50), ("Contactor 24V 40A", 88.00), ("Proximity sensor M18", 41.25),
         ("V-belt SPB 2000", 23.60), ("Seal kit SK-12", 37.90), ("Grease cartridge EP2", 6.40), ("Solenoid valve", 119.00),
         ("Fuse set 32A", 9.75), ("Coupling insert 95A", 28.30)]
RATES = {"corrupt": 0.06, "draft": 0.15, "conflict": 0.25, "missing": 0.04}


def show_date(d: dt.date, style: str) -> str:
    if style == "EU":
        return f"{d.day:02d}.{d.month:02d}.{d.year}"
    if style == "US":
        return f"{d.month:02d}/{d.day:02d}/{d.year}"
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}"


def show_hours(h: float, style: str) -> str:
    whole, minutes = int(h), int(round((h - int(h)) * 60))
    if style == "h_min":
        return f"{whole} h {minutes:02d} min"
    if style == "colon":
        return f"{whole}:{minutes:02d}"
    return f"{h:g} h"


def make_world(rng: random.Random) -> dict:
    """The facts of one instance of the problem. A different seed gives different facts."""
    names = rng.sample(SITE_POOL, 10)
    codes = rng.sample(range(1000, 9999), 10)
    strip = set(rng.sample(range(5), 2))                     # two of the five busiest sites
    sites = [{"i": i, "name": n, "code": f"S-{c}", "style": rng.choice(["EU", "US", "UK"]), "unit": rng.choice(["h", "min"]),
              "strip": i in strip, "rare": i >= 8} for i, (n, c) in enumerate(zip(names, codes))]
    styles = rng.sample(HOUR_STYLES, 3)
    rates = rng.sample([62.0, 68.5, 74.0, 85.0, 96.5, 110.0], 3)
    firms = [{"name": n, "hours": s, "rate": r} for n, s, r in zip(CONTRACTORS, styles, rates)]
    techs = [{"name": n, "id": f"T-{k}", "firm": firms[j % 3]}
             for j, (n, k) in enumerate(zip(rng.sample(TECH_POOL, 8), rng.sample(range(100, 999), 8)))]
    makers = rng.sample(MAKERS, 6)
    covered = {m[0] for m in rng.sample(makers, 2)}          # makers whose equipment is under warranty unless the form says otherwise
    fault_codes = {cls: f"F-{k}" for cls, k in zip(FAULTS, rng.sample(range(10, 99), len(FAULTS)))}
    return {"sites": sites, "techs": techs, "makers": makers, "covered": covered, "fault_codes": fault_codes}


def _make_case(rng: random.Random, w: dict, site: dict, idx: int) -> dict:
    tech, maker = rng.choice(w["techs"]), rng.choice(w["makers"])
    raised = dt.date(2026, 2, 2) + dt.timedelta(days=rng.randint(0, 200))
    done = raised + dt.timedelta(days=rng.randint(0, 6))
    planned = done if rng.random() < 0.4 else raised + dt.timedelta(days=rng.randint(0, 9))
    hours = rng.choice([0.5, 0.75, 1, 1.25, 1.5, 2, 2.5, 3, 3.5, 4, 5, 6.5, 8])
    est = hours if rng.random() < 0.35 else float(rng.choice([1, 2, 3, 4, 6, 8]))
    parts = [(n, rng.choice([1, 1, 2, 4]), p) for n, p in rng.sample(PARTS, rng.choice([0, 1, 1, 2, 3]))]
    cls, pri = rng.choice(list(FAULTS)), rng.choice(["P1", "P2", "P3"])
    covered = maker[0] in w["covered"]
    has_email = rng.random() < 0.5
    draft = None
    if rng.random() < RATES["draft"]:                        # a superseded draft of the order, raised with other details
        draft = {"cls": rng.choice([c for c in FAULTS if c != cls]), "pri": rng.choice([p for p in PRIORITY_WORD if p != pri]),
                 "planned": raised + dt.timedelta(days=rng.randint(0, 9))}
    return {"site": site, "tech": tech, "maker": maker, "number": f"WO-{40000 + idx * 17 + rng.randint(0, 9)}",
            "asset": rng.randint(12, 9800), "raised": raised, "done": done, "planned": planned, "hours": hours, "est": est,
            "down": rng.choice([30, 45, 60, 90, 120, 150, 180, 240, 300, 420]), "parts": parts,
            "parts_where": rng.choice(["list", "list", "report"]) if parts else None, "parts_total_printed": rng.random() < 0.5,
            "total_printed": rng.random() < 0.4, "cls": cls, "fault": rng.choice(FAULTS[cls]), "pri": pri,
            "pri_mode": "word" if rng.random() < 0.55 else "hours", "resp": rng.choice(RESPONSE_HOURS[pri]),
            "warranty": (rng.random() < 0.9) if covered else (rng.random() < 0.15), "warranty_printed": rng.random() < 0.55,
            "follow": rng.random() < 0.4, "follow_mode": "box" if rng.random() < 0.35 else "remark", "draft": draft,
            "has_email": has_email, "conflict": has_email and rng.random() < RATES["conflict"],
            "missing": rng.random() < RATES["missing"], "contact": rng.choice(PEOPLE)}


def _order(case: dict, draft: dict | None) -> str:
    s, i = case["site"], case["site"]["i"]
    cls = draft["cls"] if draft else case["cls"]
    pri = draft["pri"] if draft else case["pri"]
    planned = draft["planned"] if draft else case["planned"]
    out = [s["name"], "-" * 60, ["MAINTENANCE WORK ORDER", "JOB CARD", "Work request"][i % 3]]
    if draft:
        out.append("*** SUPERSEDED *** replaced by a revised order, do not action ***")
    out += [f"{['Order no.', 'Job no.', 'Reference'][i % 3]}: {case['number']}",
            f"{['Raised', 'Date raised', 'Reported on'][i % 3]}: {show_date(case['raised'], s['style'])}",
            f"Asset: AT-{case['asset']:05d}  {case['maker'][0]} {case['maker'][1]}",
            f"Fault class: {cls}", f"Fault reported: {case['fault'] if not draft else FAULTS[cls][0]}"]
    if case["pri_mode"] == "word":
        out.append(f"Priority: {PRIORITY_WORD[pri]}")
    else:
        out.append(f"Response required within {RESPONSE_HOURS[pri][0] if draft else case['resp']} hours")
    out += [f"Assigned to: {case['tech']['name']} ({case['tech']['firm']['name']})", f"Estimated labour: {case['est']:g} h",
            f"Planned completion: {show_date(planned, s['style'])}"]
    if case["warranty_printed"]:
        out.append(f"Warranty: {'Yes' if case['warranty'] else 'No'}")
    return "\n".join(out + [f"Requested by: {case['contact']}"]) + "\n"


def _report(case: dict) -> str:
    s, t = case["site"], case["tech"]
    firm = t["firm"]
    parts_cost = round(sum(q * p for _, q, p in case["parts"]), 2)
    down = f"{case['down'] / 60:g} h" if s["unit"] == "h" else f"{case['down']} min"
    out = [f"{firm['name']} - SERVICE REPORT", f"Job reference: {case['number']}", f"Site: {s['name']}", f"Technician: {t['name']}",
           f"Work completed on: {show_date(case['done'], s['style'])}", f"Time on site: {show_hours(case['hours'], firm['hours'])}",
           f"Rate: {firm['rate']:.2f} per hour", f"Downtime: {down}"]
    if not case["parts"]:
        out.append("Parts used: none")
    elif case["parts_where"] == "report":
        out += ["Parts used:"] + [f"  {q} x {n} at {p:.2f}" for n, q, p in case["parts"]]
    else:
        out.append("Parts used: see the parts list")
    if case["parts"] and case["parts_total_printed"]:
        out.append(f"Parts total: {parts_cost:.2f}")
    if case["total_printed"]:
        out.append(f"Total charge: {case['hours'] * firm['rate'] + parts_cost:.2f}")
    if case["follow_mode"] == "box":
        out.append(f"Follow-up required: [{'x' if case['follow'] else ' '}]")
    remark = REMARKS[case["follow"]][case["asset"] % 4] if case["follow_mode"] == "remark" else "Work carried out as described."
    return "\n".join(out + [f"Remarks: {remark}"]) + "\n"


def _email(case: dict) -> str:
    s = case["site"]
    lines = [f"From: {case['contact'].split()[0].lower()}@{s['name'].split()[0].lower()}.example", "To: maintenance desk",
             f"Subject: {case['number']}", "", f"The fault on AT-{case['asset']:05d} was reported on {show_date(case['raised'], s['style'])}."]
    if case["conflict"]:                         # written from the plan, not from what happened
        lines.append(f"The job took {case['est']:g} hours and was finished on {show_date(case['planned'], s['style'])}.")
    else:
        lines.append(f"We were told to expect about {case['est']:g} hours of work.")
    return "\n".join(lines + ["", "Regards,", case["contact"]]) + "\n"


def _parts_list(case: dict) -> str:
    return "\n".join(["part,qty,unit_price,amount"] + [f"{n},{q},{p:.2f},{q * p:.2f}" for n, q, p in case["parts"]]) + "\n"


def _cells(case: dict, w: dict) -> dict:
    s, t = case["site"], case["tech"]
    firm, st = t["firm"], s["style"]
    cells = {}

    def put(field, truth, naive, needs, scenario=()):
        cells[field] = {"truth": str(truth), "naive": str(naive), "needs": list(needs), "planted": "none", "scenario": list(scenario)}

    draft = ["precedence:current"] if case["draft"] else []
    dtag = ["draft"] if case["draft"] else []
    put("work_order_number", case["number"], case["number"], [])
    put("site_name", s["name"], s["name"], [])
    put("site_code", s["code"], "", ["memory:code"])
    printed = f"AT-{case['asset']:05d}"
    put("asset_tag", f"AT-{case['asset']}" if s["strip"] else printed, printed, ["convention:zeros"] if s["strip"] else [],
        ["keyed"] if s["strip"] else [])
    put("manufacturer", case["maker"][0], case["maker"][0], [])
    put("fault_class", case["cls"], case["cls"], draft, dtag)
    put("fault_code", w["fault_codes"][case["cls"]], "", ["memory:code"] + draft, dtag)
    word = case["pri_mode"] == "word"
    put("priority", case["pri"], PRIORITY_WORD[case["pri"]] if word else "", (["norm:priority"] if word else ["derive:priority"]) + draft,
        dtag + ([] if word else ["priority from response time"]))
    loc = ["locale"] if st != "UK" else []
    put("reported_date", case["raised"].isoformat(), show_date(case["raised"], st), ["format:date"], loc)
    moved = case["planned"] != case["done"]
    put("completed_date", case["done"].isoformat(), show_date(case["planned"], st), ["format:date", "precedence:actual"],
        loc + (["planned differs from actual"] if moved else []) + (["conflict"] if case["conflict"] else []))
    put("technician_name", t["name"], t["name"], [])
    put("technician_id", t["id"], "", ["memory:code"])
    put("labour_hours", f"{case['hours']:.2f}", show_hours(case["hours"], firm["hours"]), ["norm:hours", "precedence:actual"],
        [f"hours as {firm['hours']}"] + (["estimate differs from actual"] if case["est"] != case["hours"] else [])
        + (["conflict"] if case["conflict"] else []))
    put("downtime_minutes", case["down"], f"{case['down'] / 60:g} h" if s["unit"] == "h" else f"{case['down']} min", ["norm:minutes"],
        ["downtime in hours"] if s["unit"] == "h" else [])
    parts_cost = round(sum(q * p for _, q, p in case["parts"]), 2)
    shown = bool(case["parts"]) and case["parts_total_printed"]
    put("parts_cost", f"{parts_cost:.2f}", f"{parts_cost:.2f}" if shown else "", [] if shown else ["derive:sum"],
        [] if shown else ["parts cost not printed"])
    total = case["hours"] * firm["rate"] + parts_cost
    put("total_cost", f"{total:.2f}", f"{total:.2f}" if case["total_printed"] else "", [] if case["total_printed"] else ["derive:total"],
        [] if case["total_printed"] else ["total not printed"])
    yes = "YES" if case["warranty"] else "NO"
    put("warranty", yes, ("Yes" if case["warranty"] else "No") if case["warranty_printed"] else "",
        ["norm:yesno"] if case["warranty_printed"] else ["default:warranty"], [] if case["warranty_printed"] else ["warranty not printed"])
    put("follow_up", "YES" if case["follow"] else "NO", "", ["norm:box"] if case["follow_mode"] == "box" else ["derive:remark"],
        ["follow-up from the remark"] if case["follow_mode"] == "remark" else [])
    return cells


def generate(out_dir: str | Path, seed: int = 7, n_train: int = 60, n_val: int = 30, n_test: int = 30, rare_per_split: int = 3) -> dict:
    rng = random.Random(f"workorders-{seed}")
    nrng = random.Random(f"workorders-{seed}-labels")
    out = Path(out_dir)
    w = make_world(rng)
    common, rare = [s for s in w["sites"] if not s["rare"]], [s for s in w["sites"] if s["rare"]]
    plan = [("train", None)] * n_train + [("val", None)] * (n_val - rare_per_split) + [("test", None)] * (n_test - rare_per_split)
    plan += [("val", "rare")] * rare_per_split + [("test", "rare")] * rare_per_split
    order = list(range(len(plan)))
    rng.shuffle(order)
    ids = [f"c{n + 1:04d}" for n in range(len(plan))]
    cases, splits = {}, {"train": [], "val": [], "test": []}
    for slot, cid in zip(order, ids):
        split, kind = plan[slot]
        site = rng.choice(rare) if kind == "rare" else rng.choices(common, weights=[9, 8, 7, 6, 5, 4, 3, 3])[0]
        case = _make_case(rng, w, site, int(cid[1:]))
        docs = [_order(case, None)]
        if case["draft"]:
            docs.append(_order(case, case["draft"]))
        if not case["missing"]:
            docs.append(_report(case))
            if case["parts"] and case["parts_where"] == "list":
                docs.append(_parts_list(case))
        if case["has_email"]:
            docs.append(_email(case))
        rng.shuffle(docs)
        cases[cid] = {"case": case, "docs": docs, "split": split, "cells": _cells(case, w)}
        splits[split].append(cid)
    for s in splits.values():
        s.sort()

    # ---- plant the label problems; the truth keeps the right value -------------------------------------------
    from_report = ["completed_date", "labour_hours", "downtime_minutes", "parts_cost", "total_cost", "follow_up"]
    for cid in ids:
        cells, case = cases[cid]["cells"], cases[cid]["case"]
        if case["missing"]:                      # with the report gone, what only the report says has no source left
            for f in from_report:
                cells[f].update(planted="missing_doc", needs=["impossible"])
            for f in FIELDS:
                cells[f]["scenario"].append("report missing")
        if case["site"]["rare"]:
            cells["site_code"].update(planted="unseen_key", needs=["impossible"])
        for f in FIELDS:
            cells[f]["label"] = cells[f]["truth"]
    for f in FIELDS:
        pool = sorted({cases[c]["cells"][f]["truth"] for c in ids if cases[c]["cells"][f]["truth"]})
        for cid in ids:
            cell, case = cases[cid]["cells"][f], cases[cid]["case"]
            if not cell["truth"] or cell["planted"] != "none" or len(pool) < 2 or nrng.random() >= RATES["corrupt"]:
                continue
            d = case["draft"]
            same_case = {"completed_date": case["planned"].isoformat(), "labour_hours": f"{case['est']:.2f}",
                         "priority": d["pri"] if d else None, "fault_class": d["cls"] if d else None,
                         "total_cost": cases[cid]["cells"]["parts_cost"]["truth"],
                         "reported_date": case["done"].isoformat()}.get(f)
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
            (cdir / (f"doc{n}.csv" if text.startswith("part,qty") else f"doc{n}.txt")).write_text(text, encoding="utf-8")
        label_rows.append({"case_id": cid, "split": rec["split"], "labels": {f: rec["cells"][f]["label"] for f in FIELDS}})
        c = rec["case"]
        truth_rows.append({"case_id": cid, "split": rec["split"], "party": c["site"]["name"], "n_versions": len(rec["docs"]),
                           "noise": [k for k in ("conflict", "missing") if c[k]] + (["draft"] if c["draft"] else []), "cells": rec["cells"]})
    write_jsonl(out / "labels.jsonl", label_rows)
    write_json(out / "splits.json", splits)
    write_jsonl(out / "sealed" / "truth.jsonl", truth_rows)
    write_json(out / "problem.json", {"name": "workorders", "description": DESCRIPTION, "fields": FIELDS, "seed": seed,
                                      "sizes": {k: len(v) for k, v in splits.items()}})
    planted, scen = {}, {}
    for row in truth_rows:
        for tag in row["noise"]:
            scen[tag] = scen.get(tag, 0) + 1
        for cell in row["cells"].values():
            planted[cell["planted"]] = planted.get(cell["planted"], 0) + 1
    return {"problem": "workorders", "out": str(out), "cases": len(ids), "fields": len(FIELDS),
            "splits": {k: len(v) for k, v in splits.items()}, "planted_cells": planted, "cases_with": scen}
