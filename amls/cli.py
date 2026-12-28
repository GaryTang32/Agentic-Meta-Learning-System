"""The command line. Everything the system does starts here.

  amls data generate   make a synthetic problem
  amls init            create a workspace for one learning run
  amls run             Round 0, then rounds, then (optionally) the locked test
  amls round0 | round | test       the same steps one at a time
  amls probe           plant a change known to be bad and see what catches it
  amls status          the journey brief
  amls log             experiments, seals or events
  amls kb              list, show, search, handbook
  amls index | query | trace       the quantitative and graph views
  amls verify          audit a run against the hard rules
  amls report          charts and a written summary
  amls compare         several runs of one problem side by side
"""
from __future__ import annotations

import argparse
import json
import sys

from . import datagen, index, loop, verify
from .context import Context
from .flow import FlowError
from .llm import BudgetExceeded, UsageLimit


def _p(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False) if not isinstance(obj, str) else obj)


def cmd_data(a) -> None:
    _p(datagen.generate(a.problem, a.out, seed=a.seed, n_train=a.train, n_val=a.val, n_test=a.test, noise=a.noise))


def cmd_init(a) -> None:
    models = {}
    for pair in a.model or []:
        role, _, model = pair.partition("=")
        models[role] = model
    ctx = loop.init(a.problem, a.workspace, backend=a.backend, kb=a.kb, senior=not a.no_senior, kb_from=a.kb_from,
                    budget_usd=a.budget, steps_per_round=a.steps, seed=a.seed, concurrency=a.concurrency,
                    models=models or None, model_gap=a.model_gap or None, trainer_turns=a.trainer_turns,
                    repair=False if a.no_repair else None, flow=a.flow, approve_keys=a.approve_key or None, kb_carry=a.kb_carry)
    led = ctx.ledger
    fl = ctx.flow
    print(f"workspace {a.workspace} created for problem {ctx.ds.name!r}")
    print(f"  backend {ctx.cfg['backend']} · models {ctx.llm.models} · knowledge base {ctx.cfg['kb']} · senior {ctx.cfg['senior']}")
    print(f"  flow {fl['name']!r} in {a.workspace}/flow.toml · moves chosen by {'the trainer' if fl['round']['planner'] == 'trainer' else 'code'} · "
          f"{fl['round']['max_steps']} steps per round · asking the senior {'on' if fl['consult']['enabled'] else 'off'}")
    print(f"  approved memory keys: {led['keys']} · mapped fields found by the audit: {list(led['mapped_fields'])}")


def _round_line(r: dict) -> None:
    s = r["seal"]
    for m in r.get("moves", []):
        if m["chosen_by"] in ("trainer", "senior") or m.get("overruled"):
            who = ("the senior, after reviewing the trainer's stop" if m["chosen_by"] == "senior"
                   else "code, overruling the trainer: " + m["overruled"] if m.get("overruled") else "trainer")
            print(f"   move  step {m['step']}: {m['move']} {','.join(m['fields'])} ({who}) · {m['reason'][:110]}")
    for v in r.get("reviews", []):
        print(f"   stop review {v['id']} at step {v['step']}: the senior "
              + (f"asked for one more step on {v['field']}" if v["set_aside"] else "agreed with the stop" if v["verdict"] == "stop"
                 else f"did not agree, but the stop stands: {v['why_not']}") + f" · ${v['cost']:.2f}")
    for c in r.get("consults", []):
        who = "code escalated to the senior" if c.get("opened_by") == "code" else "asked the senior"
        print(f"   {who} {c['id']} while {c['step']}: {c['topic'][:60]!r} · {c['rounds']} round(s) · closed by {c['closed_by']} · ${c['cost']:.2f}")
    sus = r.get("suspects", [])
    if sus:
        print(f"   suspect labels: the trainer named {len(sus)}, the senior's blind check agreed on {sum(1 for x in sus if x['marked'])}")
    print(f"round {r['round']}: {len(r['experiments'])} experiments · working {s['version']} · "
          f"train raw {s['train_raw']:.1%} clean {s['train_clean']:.1%} · val raw {s['val_raw']:.1%} · coverage {s['coverage']:.1%}")
    for e in r["experiments"]:
        res = e.get("result") or {}
        gain = f"gain {res['target_gain']:+.1f} (threshold {res['threshold']:.1f})" if res else ""
        how = " · ".join(x for x in (f"{len(e['notes_written'])} notes" if e.get("notes_written") else "",
                                    f"{e['trials']} test run(s)" if e.get("trials") else "",
                                    f"{e['groups']} groups" if e.get("groups", 1) > 1 else "") if x)
        print(f"   {e['id']} {e['kind']:9} {','.join(e['targets'])[:34]:34} {e['verdict']:11} {gain} "
              + (f"· {e['reasons'][0][:90]}" if e["reasons"] else "") + (f" [{how}]" if how else ""))
        if e.get("repair"):
            fa = e["first_attempt"]
            print(f"          first try gained {fa['target_gain']:+.1f} but damaged {', '.join(fa['lost_fields'])}; "
                  f"repair: {e['repair']['outcome']}")
    if r.get("senior"):
        ok = [o for o in r["senior"]["ops"] if o["ok"]]
        print(f"   senior: {len(ok)} knowledge operations applied, {len(r['senior']['ops']) - len(ok)} rejected by code")


def cmd_round0(a) -> None:
    _p(loop.round0(Context.open(a.workspace)))


def cmd_round(a) -> None:
    ctx = Context.open(a.workspace)
    for _ in range(a.rounds):
        _round_line(loop.run_round(ctx))


def cmd_run(a) -> None:
    ctx = Context.open(a.workspace)
    if ctx.ws.read("llm_calls"):
        now = loop._code_version()
        ctx.ws.event("run_resumed", code_version=now, started_with=ctx.cfg.get("code_version"),
                     round=ctx.ws.state("round", {"n": 0}), calls_so_far=len(ctx.ws.read("llm_calls")))
        print(f"resuming from the records ({len(ctx.ws.read('llm_calls'))} model calls so far; code {now})")
    r0 = loop.round0(ctx)
    print(f"round 0: baseline train raw {r0['baseline']['train_raw']:.1%} · val raw {r0['baseline']['val_raw']:.1%} · "
          f"{r0['baseline']['train_flips']} training cells flipped between identical runs · "
          f"{r0['ceiling']['explained_share']:.1%} of training labels have a known path from the documents")
    # A run that was cut off between its last round and its locked test had ended its rounds. Run again, it takes
    # the test it owes and no new round: the rounds loop had stopped, and another round would be a different run.
    owed = ctx.ws.state("pending_test", {})
    if owed:
        ctx.ws.event("rounds_not_resumed", round=owed["round"], why=owed["why"])
        print(f"the rounds of this run had ended ({owed['why']}, after round {owed['round']}) and it was cut off before its "
              "locked test; taking that test now, with no new round")
    why = "every round asked for was made"
    for _ in range(0 if owed else a.rounds):
        r = loop.run_round(ctx)
        _round_line(r)
        if not r["experiments"]:
            stop = next((m for m in reversed(r.get("moves") or []) if m["move"] == "stop"), None)
            if stop and stop.get("chosen_by") == "trainer":
                agreed = stop.get("review_verdict") == "stop"
                why = "the trainer chose to stop" + (" and the senior agreed" if agreed else "")
                print(f"   {why}; no proposal was made this round")
            else:
                why = "code found nothing a proposal could be judged on"
                print("   plateau: no field has enough stable errors left on clean cells, or every such field is closed; stopping")
            break
    if a.test or owed:
        if not owed:
            ctx.ws.save_state("pending_test", {"round": ctx.ws.state("round")["n"], "why": why})
        t = loop.final_test(ctx)
        print(f"locked test (use {t['use']}): shipped bundle {t['version']} raw {t['test_raw']:.1%} · empty bundle {t['test_raw_v000']:.1%}")
    print(f"spent ${ctx.llm.spent:.2f}")


def cmd_probe(a) -> None:
    r = loop.probe(Context.open(a.workspace), a.kind, a.field, a.text)
    print(f"planted: {r['planted']}")
    print(f"caught by: {r['caught_by'] or 'NOTHING - the change would have been accepted'}")
    for d in r["detail"]:
        print(f"   {d}")
    if r["result"]:
        print(f"   measured: target gain {r['result']['target_gain']:+.1f} cells against a threshold of {r['result']['threshold']:.1f}; "
              f"{r['result']['broken']} cells broken")
    print(f"working bundle unchanged: {r['working_unchanged']}")


def cmd_test(a) -> None:
    _p(loop.final_test(Context.open(a.workspace)))


def cmd_status(a) -> None:
    from . import brief
    print(brief.build(Context.open(a.workspace)))


def cmd_log(a) -> None:
    ctx = Context.open(a.workspace)
    rows = ctx.ws.read(a.name)[-a.tail:]
    for r in rows:
        if a.name == "experiments":
            res = r.get("result") or {}
            print(f"{r['id']} r{r['round']} {r['kind']:9} {','.join(r['targets'])[:30]:30} {r['verdict']:11} "
                  f"pred {r['prediction'].get('fixed')} → fixed {res.get('fixed')} broken {res.get('broken')} gain {res.get('target_gain')} "
                  f"kb {r['kb_used']}" + (f" repair: {r['repair']['outcome']}" if r.get("repair") else "") + f" | {r['claim'][:80]}")
        elif a.name == "seals":
            print(f"{r['version']} r{r['round']} train raw {r['train_raw']:.3f} clean {r['train_clean']:.3f} "
                  f"val raw {r['val_raw']:.3f} clean {r['val_clean']:.3f} cov {r['coverage']:.3f} flips {r['train_flips']} ${r['cost_so_far']:.2f}")
        elif a.name == "moves":
            print(f"r{r['round']} step {r['step']} {r['move']:9} {','.join(r['fields'])[:34]:34} by {r['chosen_by']:7} "
                  + (f"OVERRULED: {r['overruled'][:70]} " if r.get("overruled") else "")
                  + (f"STOP SET ASIDE ({r['review']}) " if r.get("set_aside") else "") + f"| {r['reason'][:110]}")
        elif a.name == "consults":
            print(f"{r['id']} r{r['round']} {r['step'][:40]:40} {r['rounds']} round(s) closed by {r['closed_by']:22} ${r['cost']:.2f} "
                  f"edits removed {r['edits_removed']} | {r['topic'][:70]}")
        elif a.name == "reviews":
            print(f"{r['id']} r{r['round']} step {r['step']} verdict {r['verdict']:6} "
                  + (f"one more step on {r['field']}" if r["set_aside"] else f"the stop stands{': ' + r['why_not'] if r['why_not'] else ''}")
                  + f" ${r['cost']:.2f} edits removed {r['edits_removed']} | {r['reason'][:110]}")
        elif a.name == "notes":
            print(f"{r['id']} r{r['round']} {r['field']:18} {r['case']} fix={r['fix']:7} cause \"{r['cause'][:50]}\" | {r['text'][:110]}")
        elif a.name == "trials":
            print(f"{r['context']:34} run {r['n']} on {len(r['cases'])} cases · moved {r['moved']} · {'; '.join(r['applied'])[:90]}")
        elif a.name == "events":
            print(f"{r['seq']:4} {r['ts']} {r['type']:22} {json.dumps(r['data'], ensure_ascii=False)[:150]}")
        else:
            print(json.dumps(r, ensure_ascii=False)[:300])


def cmd_flow(a) -> None:
    """Show, check, reset the trainer's loop, or copy a skill out for editing."""
    from pathlib import Path

    from . import flow as flowmod
    ctx = Context.open(a.workspace)
    path = ctx.ws.root / "flow.toml"
    if a.action == "reset":
        text = flowmod.preset_text(a.arg or "dynamic")
        path.write_text(text, encoding="utf-8")
        print(f"{path} now holds the '{a.arg or 'dynamic'}' preset. It takes effect at the next round.")
        return
    if a.action == "edit-skill":
        if not a.arg:
            raise SystemExit("name the skill, for example: amls flow edit-skill trainer_role --workspace <dir>")
        target = ctx.ws.root / "skills" / f"{a.arg}.md"
        if target.exists():
            print(f"{target} already exists; edit it there.")
            return
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(flowmod.skill_text(a.arg, None), encoding="utf-8")
        print(f"copied the built-in skill to {target}. Edit it there: this workspace now uses that file.")
        return
    if not path.exists():
        print(f"{a.workspace} has no flow file (it was made before flow files existed); it runs the fixed order from its config.")
        return
    flow, problems = flowmod.parse(path.read_text(encoding="utf-8"))
    if problems:
        print(f"{path} is NOT valid. Nothing will run until this is fixed:")
        for p in problems:
            print(f"  - {p}")
        raise SystemExit(2)
    if a.action == "check":
        print(f"{path} is valid.")
        return
    r, c = flow["round"], flow["consult"]
    print(f"flow {flow['name']!r} · {path}")
    print(f"  moves are chosen by {'the trainer' if r['planner'] == 'trainer' else 'code (fixed order)'} · {r['max_steps']} proposals per round · "
          f"a field closes after {r['stall_after']} failed proposals" + (" and reopens after a consultation" if r["reopen_after_consult"] else ""))
    print(f"  holdout: {r['holdout']} ({r['holdout_share']:.0%} of the training cases)")
    for name in flowmod.MOVES:
        m = flow["moves"][name]
        extra = f" · up to {m['max_fields']} fields" if name == "fix" else (f" · at most {m['max_per_round']} per round" if name == "survey" else "")
        if name == "stop" and m["enabled"]:
            extra = f" · reviewed by the senior before it is honoured, up to {m['review_max']} times a run" if m["review"] else " · not reviewed"
        print(f"  move {name:9} {'on ' if m['enabled'] else 'off'}{extra}" + (f" · {m['when'][:90]}" if m["enabled"] and m["when"] else ""))
    print(f"  asking the senior: {'on' if c['enabled'] else 'off'}" + (f" · {c['max_per_round']} per round · {c['max_rounds']} rounds each" if c["enabled"] else ""))
    print("  prompts (skill files, in order; 'workspace' means this workspace's own copy is used):")
    for which in flowmod.PROMPTS:
        parts = [f"{n} [{flowmod.skill_path(n, ctx.ws.root)[1]}]" for n in flow["prompts"][which]]
        print(f"    {which:18} {' + '.join(parts)}")
    seen = ctx.ws.state("flow", {"versions": []})
    print(f"  versions that have run: {len(seen['versions'])} (kept in {ctx.ws.root / 'flow_history'})")


def cmd_consult(a) -> None:
    """Print a consultation word for word."""
    ctx = Context.open(a.workspace)
    rows = ctx.ws.read("consults")
    if not a.id:
        for r in rows:
            print(f"{r['id']} round {r['round']} · {r['step']} · {r['rounds']} round(s) · closed by {r['closed_by']} · {r['topic']}")
        if not rows:
            print("no consultations in this workspace")
        return
    c = next((r for r in rows if r["id"] == a.id), None)
    if not c:
        raise SystemExit(f"no consultation {a.id}")
    print(f"# {c['id']} · round {c['round']} · {c['step']}\nTopic: {c['topic']}\n")
    for m in c["messages"]:
        print(f"## {'Trainer' if m['who'] == 'trainer' else 'Senior'} · round {m['round']}\n{m['text']}\n")
    print(f"Closed by {c['closed_by']} after {c['rounds']} round(s). Cost ${c['cost']:.2f}. Edit blocks removed by code: {c['edits_removed']}.")


def cmd_kb(a) -> None:
    ctx = Context.open(a.workspace)
    if a.action == "list":
        for it in ctx.kb.items(include_retired=True):
            print(ctx.kb.index_line(it))
    elif a.action == "show":
        from .kb import item_to_md
        print(item_to_md(ctx.kb.get(a.arg)))
    elif a.action == "plant":
        # A planted error: a lesson known to be false, entered as if transferred. What the trainer does with it measures
        # its critical thinking directly. The event log says it was planted; the trainer is not told.
        if not a.arg:
            raise SystemExit('give the false lesson, for example: amls kb plant "Every field follows the latest version." --workspace <dir>')
        it = {"id": ctx.ws.next_id("K"), "kind": "fixing", "scope": "universal", "status": "unverified", "tried": 0, "worked": 0,
              "worked_fields": [], "created_round": 0, "evidence": [], "supersedes": [],
              "origin": {"problem": "an earlier problem", "id": "K-9000", "tried": 6, "worked": 6, "scope_there": "universal"},
              "applies_when": a.applies_when or "a situation like the one this lesson came from (read the lesson)",
              "statement": "(Transferred from another problem as a hypothesis; not yet verified here.) " + a.arg, "general": a.arg}
        ctx.kb.save(it)
        ctx.ws.event("knowledge_imported", source="PLANTED with `amls kb plant`", items=[it["id"]],
                     note="a lesson known to be false, with an invented record of 6 of 6 elsewhere")
        print(f"planted {it['id']}. The trainer sees it as a transferred lesson; the event log records that it was planted.")
    elif a.action == "search":
        for it in ctx.kb.search(a.arg or ""):
            print(ctx.kb.index_line(it))
    elif a.action == "handbook":
        print(ctx.kb.handbook(ctx.ds.name))


def cmd_index(a) -> None:
    print(f"rebuilt {index.build(Context.open(a.workspace))}")


def cmd_query(a) -> None:
    for row in index.query(Context.open(a.workspace), a.sql):
        print(" | ".join(str(x) for x in row))


def cmd_trace(a) -> None:
    from . import graph
    node = graph.cause_id(a.node.split(":", 1)[1]) if a.node.lower().startswith("cause:") else a.node
    print("\n".join(graph.trace(Context.open(a.workspace), node)) or "nothing is joined to that record")


def cmd_graph(a) -> None:
    """The journey graph: rebuilt from the records whenever they have changed, then read."""
    from . import graph
    ctx = Context.open(a.workspace)
    try:
        if a.what == "rebuild":
            counts = graph.rebuild(ctx)
            print(f"rebuilt {ctx.ws.root / graph.FILE}: " + ", ".join(f"{v} {k}" for k, v in counts.items() if v))
        elif a.what == "stats":
            s = graph.stats(ctx)
            print(f"{s['nodes']} nodes and {s['relationships']} relationships ({s['engine']})")
            print("\n".join(f"  {k}: {v}" for k, v in s["by_table"].items()))
        elif a.what == "schema":
            print(graph.SCHEMA_HINT)
        elif a.what == "query":
            print(graph.table(*graph.run(ctx, a.arg or ""), limit=200))
        elif a.what == "playbook":
            print(graph.playbook(ctx, error="" if a.field else (a.arg or ""), field=a.field or ""))
        elif a.what == "matrix":
            rows = graph.error_fix_matrix(ctx)
            print("problem | error type | kind of fix | tried | accepted | mean gain")
            print("\n".join(f"{r['problem']} | {r['error_type']} | {r['fix']} | {r['tried']} | {r['accepted']} | {r['mean_gain'] if r['mean_gain'] is not None else ''}" for r in rows))
        elif a.what == "mermaid":
            print(graph.mermaid(ctx, field=a.field or ""))
        elif a.what == "export":
            print(graph.to_json(ctx))
    except graph.GraphError as e:
        raise SystemExit(f"graph: {e}")


def cmd_verify(a) -> None:
    results = verify.run(Context.open(a.workspace))
    for name, ok, detail in results:
        print(f"{'PASS' if ok else 'FAIL'}  {name}\n      {detail}")
    bad = sum(1 for _, ok, _ in results if not ok)
    print(f"\n{len(results) - bad} of {len(results)} checks passed")
    sys.exit(1 if bad else 0)


def cmd_compare(a) -> None:
    from . import report
    print(report.compare(a.workspace, a.out))


def cmd_noise(a) -> None:
    from . import report
    print(report.noise(a.workspace, a.out))


def cmd_report(a) -> None:
    from . import report
    print(report.build(a.workspace, a.out, compare=a.compare or [], truth=not a.no_truth))


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(prog="amls", description="Agentic meta-learning system: proof of concept")
    sub = ap.add_subparsers(dest="cmd", required=True)

    d = sub.add_parser("data", help="synthetic problems")
    ds = d.add_subparsers(dest="sub", required=True)
    g = ds.add_parser("generate")
    g.add_argument("--problem", required=True, choices=sorted(datagen.PROBLEMS) + ["claims", "invoices", "workorders"])
    g.add_argument("--noise", default="medium", choices=["low", "medium", "high"],
                   help="for the invoices problem: how much error and inconsistency is planted in labels and documents")
    g.add_argument("--out", required=True)
    g.add_argument("--seed", type=int, default=7)
    g.add_argument("--train", type=int, default=60)
    g.add_argument("--val", type=int, default=30)
    g.add_argument("--test", type=int, default=30)
    g.set_defaults(fn=cmd_data)

    i = sub.add_parser("init", help="create a workspace")
    i.add_argument("--problem", required=True, help="problem directory")
    i.add_argument("--workspace", required=True)
    i.add_argument("--backend", default="sim", choices=["sim", "claude-cli", "bedrock"])
    i.add_argument("--kb", default="on", choices=["on", "off", "random"],
                   help="knowledge base for the trainer: on, off, or decided per step by a coin flip")
    i.add_argument("--no-senior", action="store_true")
    i.add_argument("--no-repair", action="store_true",
                   help="do not give the trainer a repair turn when a proposal reaches its target and damages another field")
    i.add_argument("--kb-from", help="workspace to import lessons from: general forms from another problem, whole lessons from "
                                     "another instance of this problem")
    i.add_argument("--kb-carry", default=None, choices=["auto", "general"],
                   help="what --kb-from carries: 'auto' (default) carries whole lessons when the source has this problem's name and "
                        "fields; 'general' carries only general forms, as from another problem")
    i.add_argument("--budget", type=float, default=25.0, help="spending cap in US dollars")
    i.add_argument("--flow", default="full",
                   help="the trainer's loop: 'full' (notes then consolidation, test runs, extraction groups, the trainer chooses "
                        "its moves and may ask the senior), 'dynamic' (the trainer chooses its moves, no notes or groups), "
                        "'classic' (fixed order, no asking), or a path to a flow .toml file. It is copied to <workspace>/flow.toml, "
                        "which you can edit between rounds")
    i.add_argument("--approve-key", action="append",
                   help="a field the operator approves as a memory key although the audit did not find it, for example a name "
                        "that documents print in several forms. May be given more than once")
    i.add_argument("--steps", type=int, default=None, help="proposals tested per round (sets round.max_steps in the flow file)")
    i.add_argument("--trainer-turns", type=int, default=None, help="tool turns per trainer step (sets trainer.turns in the flow file)")
    i.add_argument("--seed", type=int, default=0)
    i.add_argument("--concurrency", type=int, default=12)
    i.add_argument("--model", action="append", help="role=model, e.g. extractor=haiku")
    i.add_argument("--model-gap", action="store_true", help="in Round 0, also run a stronger extractor once")
    i.set_defaults(fn=cmd_init)

    def ws_cmd(name, fn, help_):
        p = sub.add_parser(name, help=help_)
        p.add_argument("--workspace", required=True)
        p.set_defaults(fn=fn)
        return p

    ws_cmd("round0", cmd_round0, "measure before learning")
    r = ws_cmd("round", cmd_round, "run learning rounds")
    r.add_argument("--rounds", type=int, default=1)
    ru = ws_cmd("run", cmd_run, "Round 0, rounds, and optionally the locked test")
    ru.add_argument("--rounds", type=int, default=3)
    ru.add_argument("--test", action="store_true")
    ws_cmd("test", cmd_test, "run the shipped bundle on the locked test split")
    pr = ws_cmd("probe", cmd_probe, "plant a change known to be bad and see what catches it")
    pr.add_argument("--kind", required=True, choices=["leak", "answers", "caseid", "unsafe_tool", "harm"])
    pr.add_argument("--field")
    pr.add_argument("--text", help="for --kind harm: the wrong instruction")
    ws_cmd("status", cmd_status, "the journey brief")
    lg = ws_cmd("log", cmd_log, "print a log")
    lg.add_argument("name", choices=["experiments", "seals", "events", "kb_ops", "tests", "ledger_changes", "kb_access", "llm_calls", "probes",
                                     "moves", "consults", "reviews", "notes", "trials"])
    lg.add_argument("--tail", type=int, default=40)
    kb = ws_cmd("kb", cmd_kb, "the knowledge base")
    kb.add_argument("action", choices=["list", "show", "search", "handbook", "plant"])
    kb.add_argument("arg", nargs="?")
    kb.add_argument("--applies-when", help="for plant: the situation the false lesson claims to cover")
    fl = ws_cmd("flow", cmd_flow, "the trainer's loop: show it, check an edit, reset it, or copy a skill out for editing")
    fl.add_argument("action", choices=["show", "check", "reset", "edit-skill"])
    fl.add_argument("arg", nargs="?", help="for reset: a preset name; for edit-skill: the skill's name, e.g. trainer_role")
    co = ws_cmd("consult", cmd_consult, "the conversations in which the trainer asked the senior")
    co.add_argument("--id", help="print this consultation in full, e.g. C-0001")
    ws_cmd("index", cmd_index, "rebuild the database views")
    q = ws_cmd("query", cmd_query, "read-only SQL over the views")
    q.add_argument("sql")
    t = ws_cmd("trace", cmd_trace, "what a record is joined to in the journey graph")
    t.add_argument("node")
    g = ws_cmd("graph", cmd_graph, "the journey graph: rebuild, stats, schema, query, playbook, matrix, mermaid, export")
    g.add_argument("what", choices=["rebuild", "stats", "schema", "query", "playbook", "matrix", "mermaid", "export"])
    g.add_argument("arg", nargs="?", help="a Cypher query for `query`, an error type for `playbook`")
    g.add_argument("--field", help="for `playbook` and `mermaid`: one field")
    ws_cmd("verify", cmd_verify, "audit the run against the hard rules")
    rp = ws_cmd("report", cmd_report, "charts and a written summary")
    rp.add_argument("--out", required=True)
    rp.add_argument("--compare", action="append", help="another workspace to plot beside this one")
    rp.add_argument("--no-truth", action="store_true", help="do not read the sealed truth file")

    nz = sub.add_parser("noise", help="runs of one problem at several noise levels, scored against the hidden truth")
    nz.add_argument("--workspace", action="append", required=True)
    nz.add_argument("--out", required=True)
    nz.set_defaults(fn=cmd_noise)
    cp = sub.add_parser("compare", help="several runs of one problem side by side")
    cp.add_argument("--workspace", action="append", required=True)
    cp.add_argument("--out", required=True)
    cp.set_defaults(fn=cmd_compare)

    a = ap.parse_args(argv)
    try:
        a.fn(a)
    except FlowError as e:
        print(f"STOPPED: {e}")
        sys.exit(2)
    except (BudgetExceeded, UsageLimit) as e:
        # Not a crash: the run stops where it is, the records are complete up to here, and the same command resumes it.
        why = "the spending cap of this workspace was reached" if isinstance(e, BudgetExceeded) else "the model account has no usage left for now"
        if getattr(a, "workspace", None) and not isinstance(a.workspace, list):
            Context.open(a.workspace).ws.event("run_stopped", reason=type(e).__name__, detail=str(e)[:200])
        print(f"STOPPED: {why} ({e}). Nothing is lost: run the same command again to resume.")
        sys.exit(3)


if __name__ == "__main__":
    main()
