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
from .llm import BudgetExceeded, UsageLimit


def _p(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False) if not isinstance(obj, str) else obj)


def cmd_data(a) -> None:
    _p(datagen.generate(a.problem, a.out, seed=a.seed, n_train=a.train, n_val=a.val, n_test=a.test))


def cmd_init(a) -> None:
    models = {}
    for pair in a.model or []:
        role, _, model = pair.partition("=")
        models[role] = model
    ctx = loop.init(a.problem, a.workspace, backend=a.backend, kb=a.kb, senior=not a.no_senior, kb_from=a.kb_from,
                    budget_usd=a.budget, steps_per_round=a.steps, seed=a.seed, concurrency=a.concurrency,
                    models=models or None, model_gap=a.model_gap or None, trainer_turns=a.trainer_turns,
                    repair=False if a.no_repair else None)
    led = ctx.ledger
    print(f"workspace {a.workspace} created for problem {ctx.ds.name!r}")
    print(f"  backend {ctx.cfg['backend']} · models {ctx.llm.models} · knowledge base {ctx.cfg['kb']} · senior {ctx.cfg['senior']}")
    print(f"  approved memory keys: {led['keys']} · mapped fields found by the audit: {list(led['mapped_fields'])}")


def _round_line(r: dict) -> None:
    s = r["seal"]
    print(f"round {r['round']}: {len(r['experiments'])} experiments · working {s['version']} · "
          f"train raw {s['train_raw']:.1%} clean {s['train_clean']:.1%} · val raw {s['val_raw']:.1%} · coverage {s['coverage']:.1%}")
    for e in r["experiments"]:
        res = e.get("result") or {}
        gain = f"gain {res['target_gain']:+.1f} (threshold {res['threshold']:.1f})" if res else ""
        print(f"   {e['id']} {e['kind']:9} {','.join(e['targets'])[:34]:34} {e['verdict']:11} {gain} "
              + (f"· {e['reasons'][0][:90]}" if e["reasons"] else ""))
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
    for _ in range(a.rounds):
        r = loop.run_round(ctx)
        _round_line(r)
        if not r["experiments"]:
            print("   plateau: no field has two stable errors left on clean cells, or every such field is stalled; stopping")
            break
    if a.test:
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
        elif a.name == "events":
            print(f"{r['seq']:4} {r['ts']} {r['type']:22} {json.dumps(r['data'], ensure_ascii=False)[:150]}")
        else:
            print(json.dumps(r, ensure_ascii=False)[:300])


def cmd_kb(a) -> None:
    ctx = Context.open(a.workspace)
    if a.action == "list":
        for it in ctx.kb.items(include_retired=True):
            print(ctx.kb.index_line(it))
    elif a.action == "show":
        from .kb import item_to_md
        print(item_to_md(ctx.kb.get(a.arg)))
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
    print("\n".join(index.trace(Context.open(a.workspace), a.node)) or "no links")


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


def cmd_report(a) -> None:
    from . import report
    print(report.build(a.workspace, a.out, compare=a.compare or [], truth=not a.no_truth))


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(prog="amls", description="Agentic meta-learning system: proof of concept")
    sub = ap.add_subparsers(dest="cmd", required=True)

    d = sub.add_parser("data", help="synthetic problems")
    ds = d.add_subparsers(dest="sub", required=True)
    g = ds.add_parser("generate")
    g.add_argument("--problem", required=True, choices=sorted(datagen.PROBLEMS) + ["claims"])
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
    i.add_argument("--kb-from", help="workspace to import domain and universal lessons from")
    i.add_argument("--budget", type=float, default=25.0, help="spending cap in US dollars")
    i.add_argument("--steps", type=int, default=3, help="trainer steps per round")
    i.add_argument("--trainer-turns", type=int, default=5)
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
    lg.add_argument("name", choices=["experiments", "seals", "events", "kb_ops", "tests", "ledger_changes", "kb_access", "llm_calls", "probes"])
    lg.add_argument("--tail", type=int, default=40)
    kb = ws_cmd("kb", cmd_kb, "the knowledge base")
    kb.add_argument("action", choices=["list", "show", "search", "handbook"])
    kb.add_argument("arg", nargs="?")
    ws_cmd("index", cmd_index, "rebuild the database views")
    q = ws_cmd("query", cmd_query, "read-only SQL over the views")
    q.add_argument("sql")
    t = ws_cmd("trace", cmd_trace, "what a record is linked to")
    t.add_argument("node")
    ws_cmd("verify", cmd_verify, "audit the run against the hard rules")
    rp = ws_cmd("report", cmd_report, "charts and a written summary")
    rp.add_argument("--out", required=True)
    rp.add_argument("--compare", action="append", help="another workspace to plot beside this one")
    rp.add_argument("--no-truth", action="store_true", help="do not read the sealed truth file")

    cp = sub.add_parser("compare", help="several runs of one problem side by side")
    cp.add_argument("--workspace", action="append", required=True)
    cp.add_argument("--out", required=True)
    cp.set_defaults(fn=cmd_compare)

    a = ap.parse_args(argv)
    try:
        a.fn(a)
    except (BudgetExceeded, UsageLimit) as e:
        # Not a crash: the run stops where it is, the records are complete up to here, and the same command resumes it.
        why = "the spending cap of this workspace was reached" if isinstance(e, BudgetExceeded) else "the model account has no usage left for now"
        if getattr(a, "workspace", None) and not isinstance(a.workspace, list):
            Context.open(a.workspace).ws.event("run_stopped", reason=type(e).__name__, detail=str(e)[:200])
        print(f"STOPPED: {why} ({e}). Nothing is lost: run the same command again to resume.")
        sys.exit(3)


if __name__ == "__main__":
    main()
