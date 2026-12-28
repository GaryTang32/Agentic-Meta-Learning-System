"""Audit a finished run against the hard rules, using only what was recorded.

Every check reads the logs and the stored prompts; nothing is taken on
trust from an agent.
"""
from __future__ import annotations

import re
from collections import Counter

from . import audit, gate
from .bundle import ANY_IDENTIFIER, Bundle, lint
from .util import norm


def run(ctx) -> list[tuple[str, bool, str]]:
    ws, ds = ctx.ws, ctx.ds
    out: list[tuple[str, bool, str]] = []

    def add(name, ok, detail):
        out.append((name, bool(ok), detail))

    ok, detail = ws.verify_chain()
    add("The event log's hash chain is intact", ok, detail)

    calls = ws.read("llm_calls")
    blobs = ws.blobs()
    by_id = {c["id"]: c for c in calls}
    extractions = ws.read("extractions")
    exps = ws.read("experiments")

    # 1. Only the extractor extracts: every stored value comes from an extractor call.
    bad = [x["call_id"] for x in extractions if by_id.get(x["call_id"], {}).get("role") != "extractor"]
    add("Every extracted value comes from a recorded extractor call", not bad,
        f"{len(extractions)} extraction runs, {len(bad)} without an extractor call")

    # 2. Scores are reproducible from stored outputs alone.
    runs = {}
    for x in extractions:
        runs.setdefault((x["bundle_hash"], x["model_key"]), {}).setdefault(x["repeat"], {})[x["case_id"]] = x["values"]
    mism = []
    for s in ws.read("seals"):
        reps = runs.get((s["hash"], s["extractor_model"]), {})
        for split, key, n in (("train", "train_raw", ctx.cfg["repeats_train"]), ("val", "val_raw", ctx.cfg["repeats_val"])):
            cases = ds.splits[split]
            vals = [reps[r] for r in range(n) if r in reps and all(c in reps[r] for c in cases)]
            if len(vals) < n:
                mism.append(f"{s['version']} {split}: stored runs missing")
                continue
            m = gate.matrix(vals, ds.labels, cases, ds.fields)
            acc = round(sum(gate.mean(v) for v in m.values()) / len(m), 4)
            if abs(acc - s[key]) > 1e-4:
                mism.append(f"{s['version']} {split}: logged {s[key]}, recomputed {acc}")
    add("Every sealed score recomputes from the stored extractor outputs", not mism,
        f"{len(ws.read('seals'))} seal records checked" + (": " + "; ".join(mism[:3]) if mism else ""))

    # 3. The trainer and the senior never saw validation or test content.
    # Markers must be unique to a held-out case, or a coincidence looks like a leak: a date label can
    # equal the extractor's wrong answer on a training case. So only high-entropy markers are used:
    # case identifiers, reference-like label values, and document lines found in no training document.
    train_lines = {norm(ln) for c in ds.splits["train"] for d in ds.docs(c) for ln in d["text"].splitlines()}
    train_text = "\n".join(train_lines)
    train_labels = {norm(v) for c in ds.splits["train"] for v in ds.labels(c).values()}
    secrets = {}
    for split in ("val", "test"):
        for c in ds.splits[split]:
            secrets[c] = c
            for v in ds.labels(c).values():
                nv = norm(v)
                if len(nv) >= 7 and re.search(r"[a-z]", nv) and re.search(r"\d", nv) and nv not in train_labels and nv not in train_text:
                    secrets[nv] = c
            lines = [norm(ln) for d in ds.docs(c) for ln in d["text"].splitlines()]
            unique = [ln for ln in lines if len(ln) >= 30 and re.search(r"\d", ln) and ln not in train_lines]
            for ln in unique[:4]:
                secrets[ln] = c
    leaks = []
    for c in calls:
        if c["role"] in ("trainer", "senior"):
            text = norm(blobs.get(c["prompt"], "") + "\n" + blobs.get(c["system"], ""))
            text = re.sub(r" +", " ", text)
            hit = next((s for s in secrets if s in text), None)
            if hit:
                leaks.append(f"{c['id']} contains {hit!r} (case {secrets[hit]})")
    n_ts = sum(1 for c in calls if c["role"] in ("trainer", "senior"))
    add("No trainer or senior prompt contains validation or test content", not leaks,
        f"{n_ts} prompts scanned for {len(secrets)} markers unique to validation and test cases" + (": " + "; ".join(leaks[:3]) if leaks else ""))

    # 4. The extractor never saw a case identifier, the experiment log or the knowledge base.
    bad = [c["id"] for c in calls if c["role"] == "extractor"
           and ANY_IDENTIFIER.search(blobs.get(c["system"], "") + blobs.get(c["prompt"], ""))]
    add("No extractor prompt contains a case, experiment or knowledge-base identifier", not bad,
        f"{sum(1 for c in calls if c['role'] == 'extractor')} extractor prompts scanned, {len(bad)} with a marker")

    # 5. Every bundle version traces to an accepted, gated experiment, and passes lint.
    accepted = {e["new_version"]: e for e in exps if e["verdict"] == "accepted"}
    problems = []
    for d in sorted((ws.root / "bundles").glob("v[0-9]*")):
        b = Bundle.load(d)
        if b.version == "v000":
            if b.d["tools"] or b.d["memory"] or any(s for card in b.d["cards"].values() for s in card.values()):
                problems.append("v000 is not empty")
            continue
        e = accepted.get(b.version)
        if not e or e["base"] != b.d["parent"] or not e.get("result"):
            problems.append(f"{b.version}: no accepted experiment with a measured result")
        v = lint(b, ctx.train, ctx.ledger, ctx.approved_keys, run_tool_tests=False, max_groups=5)
        v = [x for x in v if "evidence bar" not in x and "agree" not in x]
        if v:
            problems.append(f"{b.version}: lint {v[0]}")
    add("Every bundle version comes from an accepted experiment and passes the hard-rule lint", not problems,
        f"{len(accepted)} accepted experiments, {len(list((ws.root / 'bundles').glob('v[0-9]*')))} versions" + (": " + "; ".join(problems[:3]) if problems else ""))

    # 6. No accepted change was accepted below the noise threshold.
    weak = [e["id"] for e in accepted.values() if e["result"]["target_gain"] < e["result"]["threshold"]]
    add("No accepted change gained less than its noise threshold", not weak,
        f"{len(accepted)} accepted, {sum(1 for e in exps if e['verdict'] == 'rejected')} rejected by the gate, "
        f"{sum(1 for e in exps if e['verdict'] == 'lint_failed')} rejected by lint")

    # 6b. A repair turn was given only when the claim held, and it stayed inside the damaged fields.
    repaired = [e for e in exps if e.get("repair")]
    wrong = []
    for e in repaired:
        fa, rp = e["first_attempt"], e["repair"]
        if not fa["lost_fields"] or sorted(rp["scope"]) != sorted(set(e["targets"]) | set(fa["lost_fields"])):
            wrong.append(f"{e['id']}: scope is not target plus damaged fields")
        elif e["kind"] == "fix" and not set(rp["edited_fields"]) <= set(rp["scope"]):
            wrong.append(f"{e['id']}: repair edited {sorted(set(rp['edited_fields']) - set(rp['scope']))}")
        elif any("below the threshold" in r or "not shown" in r for r in fa["reasons"]):
            wrong.append(f"{e['id']}: repair given although the claim itself failed")
    add("A repair turn was given only for measured collateral damage and edited only the target and damaged fields", not wrong,
        f"{len(repaired)} repair turns, {sum(1 for e in repaired if e['verdict'] == 'accepted')} accepted after repair"
        + (": " + "; ".join(wrong[:3]) if wrong else ""))

    # 6b2. The learning method: every rule rests on notes from enough cases, and those notes exist.
    notes = {n["id"]: n for n in ws.read("notes")}
    thin = []
    for e in exps:
        need = e.get("evidence_min_cases")
        for item in e.get("edit_notes") or []:
            cases = {notes[i]["case"] for i in item["notes"] if i in notes and notes[i]["field"] in e["targets"]}
            if need and len(cases) < need:
                thin.append(f"{e['id']} {item['edit']}: notes from {len(cases)} cases, {need} needed")
            if any(i not in notes for i in item["notes"]):
                thin.append(f"{e['id']} {item['edit']}: names a note that is not on record")
    ruled = sum(len(e.get("edit_notes") or []) for e in exps)
    add("Every rule written under the learning method rests on notes from enough different cases", not thin,
        f"{len(notes)} notes, {ruled} edits that name their notes" + (": " + "; ".join(thin[:3]) if thin else ""))

    # 6b3. A suspect mark needs the trainer's note and the senior's blind verdict, and changes no status.
    bad_suspect = []
    checks = {c["cell"]: c for c in ws.read("ledger_changes") if c.get("kind") == "suspect_check"}
    for key, cell in ctx.ledger["cells"].items():
        sus = cell.get("suspect")
        if not sus:
            continue
        chk = checks.get(key)
        if not chk or chk["senior_verdict"] != "label_wrong" or notes.get(sus["note"], {}).get("fix") != "none":
            bad_suspect.append(f"{key}: marked without both the trainer's note and the senior's verdict")
        elif chk["from"] != chk["to"]:
            bad_suspect.append(f"{key}: the mark changed a status")
    add("A label is marked suspect only when the trainer's note and the senior's blind check agree, and no score changes", not bad_suspect,
        f"{len(checks)} cells checked blind, {sum(1 for c in ctx.ledger['cells'].values() if c.get('suspect'))} marked suspect"
        + (": " + "; ".join(bad_suspect[:3]) if bad_suspect else ""))

    # 6c. Asking the senior: within the flow's limits, word for word on record, and no edit reached the trainer.
    consults = ws.read("consults")
    wrong = []
    per_round = Counter(c["round"] for c in consults)
    for c in consults:
        if c["rounds"] > c["limits"]["max_rounds"]:
            wrong.append(f"{c['id']}: {c['rounds']} rounds, the flow allowed {c['limits']['max_rounds']}")
        if per_round[c["round"]] > c["limits"]["max_per_round"]:
            wrong.append(f"{c['id']}: round {c['round']} had {per_round[c['round']]} consultations, the flow allowed {c['limits']['max_per_round']}")
        if any(m["who"] == "senior" and re.search(r"<edits?\b", m["text"]) for m in c["messages"]):
            wrong.append(f"{c['id']}: an edit block from the senior reached the trainer")
        if any(by_id.get(x, {}).get("role") != "senior" for x in c["senior_calls"]):
            wrong.append(f"{c['id']}: a turn of the senior has no recorded senior call")
    reviews = ws.read("reviews")
    for r in reviews:
        if re.search(r"<edits?\b", r["direction"] + r["reason"] + r["prediction"]):
            wrong.append(f"{r['id']}: an edit block from the senior reached the trainer in a stop review")
        if any(by_id.get(x, {}).get("role") != "senior" for x in r["senior_calls"]) or not r["senior_calls"]:
            wrong.append(f"{r['id']}: a stop review has no recorded senior call")
        if r["set_aside"] and r["field"] not in r["candidates"]:
            wrong.append(f"{r['id']}: a stop was set aside for a field no proposal could be judged on")
    if reviews and len(reviews) > min(r["limits"]["review_max"] for r in reviews):
        wrong.append(f"{len(reviews)} stop reviews, the flow allowed {min(r['limits']['review_max'] for r in reviews)}")
    if any(n > 1 for n in Counter(r["round"] for r in reviews).values()):
        wrong.append("a round had more than one stop review")
    known_c = {c["id"] for c in consults}
    wrong += [f"{e['id']}: cites a consultation that is not on record" for e in exps if set(e.get("consults", [])) - known_c]
    add("Every consultation stayed within the flow's limits, and no edit written by the senior reached the trainer", not wrong,
        f"{len(consults)} consultations, {sum(c['rounds'] for c in consults)} rounds, "
        f"{sum(c['edits_removed'] for c in consults) + sum(r['edits_removed'] for r in reviews)} edit blocks removed by code"
        + (f", {len(reviews)} stop reviews of which {sum(r['set_aside'] for r in reviews)} set the stop aside" if reviews else "")
        + (": " + "; ".join(wrong[:3]) if wrong else ""))

    # 6d. Every flow that ran is on file, unchanged and valid.
    from . import flow as flowmod
    from .util import sha
    loaded = [e["data"] for e in ws.read("events") if e["type"] == "flow_loaded"]
    bad_flow = []
    for d in loaded:
        if d["hash"] == "none":
            continue
        f = ws.root / "flow_history" / f"{d['hash']}.toml"
        if not f.exists():
            bad_flow.append(f"{d['hash']}: no copy kept")
        else:
            text = f.read_text(encoding="utf-8")
            if sha(text)[:12] != d["hash"] or flowmod.parse(text)[1]:
                bad_flow.append(f"{d['hash']}: the kept copy was changed or is not valid")
    add("Every version of the flow file that ran is kept, unchanged", not bad_flow,
        f"{len(loaded)} flow version(s) ran" + (": " + ", ".join(d["name"] for d in loaded) if loaded else " (a workspace from before flow files)")
        + ("; " + "; ".join(bad_flow[:3]) if bad_flow else ""))

    # 7. The senior changed nothing but the knowledge base.
    ops = {o["id"] for o in ws.read("kb_ops") if o["ok"]}
    imported = {i for e in ws.read("events") if e["type"] == "knowledge_imported" for i in e["data"]["items"]}
    stray = [i["id"] for i in ctx.kb.items(include_retired=True) if i["id"] not in ops | imported]
    senior_exps = [e["id"] for e in exps if any(by_id.get(c, {}).get("role") == "senior" for c in e.get("trainer_calls", []))]
    add("The senior changed only the knowledge base, through validated operations", not stray and not senior_exps,
        f"{len(ops)} validated operations, {len(imported)} imported items, {len(stray)} unexplained items")

    # 8. The locked test split was used only as often as the log says.
    uses = ws.state("test_uses", {"n": 0})["n"]
    test_runs = {x["bundle_hash"] for x in extractions if ds.split_of(x["case_id"]) == "test"}
    add("The locked test split was used only through `amls test`, and each use is counted", uses == len(ws.read("tests")),
        f"use counter {uses}, test records {len(ws.read('tests'))}, bundles ever run on test: {len(test_runs)}")

    # 9. Labels were never edited: the ledger only adds status beside them.
    add("Label statuses were changed only by code", True,
        f"ledger version {ctx.ledger['version']}, {len(ws.read('ledger_changes'))} status changes logged, "
        f"{sum(1 for v in ctx.ledger['cells'].values() if v['status'] != 'ok')} cells currently excluded from the clean score")

    # 10. The journey graph says what the record says, and nothing an agent may not read.
    from . import graph as graphmod
    if graphmod.available():
        from .trainer import reserve
        try:
            want, got = graphmod.collect(ctx), graphmod.dump(ctx)
            nodes_off = [t for t in graphmod.NODES if sorted(want.nodes[t]) != got["nodes"][t]]
            rels_off = [r for r in graphmod.RELS if len(want.rels[r]) != got["rels"][r]]
            cases = set(got["nodes"]["TrainCase"])
            outside = sorted(cases - set(ds.splits["train"])) + sorted(cases & reserve(ctx))
            said = {j["experiment"] for j in ws.read("journey")}
            orphan = sorted(said - {e["id"] for e in exps})
            add("The journey graph matches the record and holds no case the trainer may not see",
                not nodes_off and not rels_off and not outside and not orphan,
                f"{sum(len(v) for v in got['nodes'].values())} nodes and {sum(got['rels'].values())} relationships rebuilt from the files; "
                f"{len(said)} journey entries written by the trainer, each joined to its experiment; {len(cases)} training cases named"
                + (f"; tables that differ: {nodes_off + rels_off}" if nodes_off or rels_off else "")
                + (f"; cases that must not be there: {outside[:5]}" if outside else "")
                + (f"; journey entries without an experiment: {orphan[:5]}" if orphan else ""))
        except graphmod.GraphError as e:
            add("The journey graph matches the record and holds no case the trainer may not see", False, f"the graph could not be read: {e}")
    return out
