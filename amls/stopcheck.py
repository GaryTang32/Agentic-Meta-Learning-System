"""The stop check: the senior reviews the trainer's decision to stop before code honours it.

A run ends when a round makes no proposal, and the usual way to that is the trainer choosing `stop`. A registered test
(docs/prereg/T7.md) switched the stop off in five runs that had stopped. Its verdict was "not shown": two of the five
gained. Those two had stopped earliest, and then had seven more proposals accepted between them; the other three had
none. So a stop can be early, and switching it off is no design: it takes the trainer's choice away and costs a step
where the stop was right.

With `moves.stop.review` on, the choice stays the trainer's and is checked once:

  * the senior reads the board, the trainer's reason and the open errors, and answers `stop` or `go_on`;
  * with `go_on` it names one field code can still judge a proposal on, and gives a direction for it;
  * the stop is then set aside and the next step is a fix on that field, with the direction in front of the trainer.

What does not change: the senior writes no edit (code removes any edit block), it sees only what the trainer may see,
and the step it asked for is judged by the gate like any other.

The check is bounded so that it cannot keep a run alive: at most `moves.stop.review_max` reviews in a run, one in a
round, and none while nothing has been accepted since the last stop the senior set aside. Every review is stored in
log/reviews.jsonl.
"""
from __future__ import annotations

import re

from . import brief, flow as flowmod, trainer
from .consult import Consult, strip_edits
from .protocol import case_guard, run_agent, tag
from .util import clip

SHOWN_FIELDS = 3      # fields whose open errors are printed in the review, most errors first
STEP = "reviewing the trainer's stop"


def due(ctx, round_no: int, candidates: dict) -> tuple[bool, str]:
    """Is this stop reviewed? Returns (yes or no, why not)."""
    stop = ctx.flow["moves"]["stop"]
    if not stop.get("review"):
        return False, "the flow does not review stops"
    if not ctx.cfg.get("senior", True):
        return False, "the run has no senior"
    if not candidates:
        return False, "no field has enough stable errors for a proposal to be judged on"
    reviews = ctx.ws.read("reviews")
    if len(reviews) >= stop["review_max"]:
        return False, f"the run has had its {stop['review_max']} stop reviews"
    if any(r["round"] == round_no for r in reviews):
        return False, "a stop was already reviewed in this round"
    last = next((r for r in reversed(reviews) if r["set_aside"]), None)
    if last and _accepted(ctx) <= last["accepted_before"]:
        return False, f"nothing has been accepted since the senior set a stop aside in round {last['round']}"
    return True, ""


def candidates(ctx, errors: dict, need: int) -> dict:
    """The fields the senior may name: enough stable errors for the gate to judge a change, and not already left as
    they are after the senior was asked about them. `errors` has nothing for a field code closed as settled."""
    stall, judged = ctx.ws.state("stall", {}), ctx.ws.state("judged", {})
    limit = ctx.flow["round"]["stall_after"]
    return {f: v for f, v in errors.items() if v >= need and not (f in judged and stall.get(f, 0) >= limit)}


def unused(ctx, round_no: int, candidates: dict) -> dict | None:
    """A review of this round that set the stop aside, when the step it asked for was never judged: the run was cut off
    in between. The senior is not asked twice; its answer is used when the trainer chooses to stop again."""
    done = {(e.get("move") or {}).get("review") for e in ctx.ws.read("experiments")}
    return next((r for r in ctx.ws.read("reviews") if r["round"] == round_no and r["set_aside"] and r["id"] not in done
                 and r["field"] in candidates), None)


def _accepted(ctx) -> int:
    return sum(1 for e in ctx.ws.read("experiments") if e["verdict"] == "accepted")


def review(ctx, round_no: int, step_no: int, runs: list[dict], reason: str, candidates: dict) -> dict:
    """One review. `candidates` maps each field a proposal could still be judged on to its count of stable errors.
    Returns the record, already stored. `set_aside` says whether the stop is overruled."""
    ws, flow = ctx.ws, ctx.flow
    hidden = trainer.reserve(ctx)
    tools = trainer.TrainerTools(ctx, runs, hidden, f"stop-review-r{round_no}-s{step_no}")
    text, facts = trainer.board(ctx, tools.values, hidden)
    shown = sorted(candidates, key=lambda f: -candidates[f])[:SHOWN_FIELDS]
    rid = ws.next_id("R")
    rows = []
    for f in shown:
        rows += [f"### {f} · {candidates[f]} stable errors", tools.errors({"field": f}, ""), tools.card({"field": f}, ""),
                 tools.history({"field": f}, "")]
    prompt = "\n".join([
        f"# Stop review {rid} · round {round_no}", "", brief.build(ctx), "",
        "## The trainer has chosen to stop", "Its reason, in its own words:", clip(reason, 600) or "(it gave none)", "",
        "## Situation board, measured by code on the training cases the trainer may see", text, "",
        "## Fields a proposal could still be judged on", "Only one of these may be named. A field that is not listed has too few "
        "stable errors for the gate to judge a change to it, or code has closed it because no fix can rest on its errors.",
        *[f"- {f}: {n} stable errors" + (" · closed to the trainer after failed proposals; naming it opens it for one more try"
                                         if facts[f]["closed"] else "") for f, n in sorted(candidates.items(), key=lambda kv: -kv[1])], "",
        f"## The open errors of the {len(shown)} field(s) with the most", *rows, "",
        "Check the stop as your role page says, then end with the <review> block."])
    helper = Consult(ctx, tools, flow, round_no, STEP, shown, "")      # only for the senior's tool table: no session is opened
    system = flowmod.prompt(flow, "senior_stop_review", ws.root)
    g = flow["graph"]
    if g["enabled"] and g["tools"]:
        from . import graph as graphmod
        system += "\n\n" + graphmod.SENIOR_NOTE + graphmod.SCHEMA_HINT
    agent = run_agent(ctx.llm, "senior", system, prompt, helper._senior_tools(), "review", purpose=f"senior stop review {rid}",
                      max_turns=flow["consult"]["senior_turns"], guard=case_guard(ctx, hidden, where=f"senior stop review {rid}"),
                      sim_meta={"step": "stop_review", "problem_root": str(ctx.ds.root), "bundle": ctx.working().d,
                                "candidates": dict(candidates)})
    body = tag(agent["text"], "review") or agent["text"]
    removed = 0
    got = {}
    for key in ("verdict", "field", "direction", "prediction", "reason"):
        got[key], n = strip_edits((tag(body, key) or "").strip())
        removed += n
    verdict = "go_on" if re.search(r"go[\s_-]?on", got["verdict"], re.I) else "stop"
    field = got["field"].strip().strip("`").strip()
    why_not = ""
    if verdict == "go_on":
        if field not in candidates:
            why_not = (f"the senior named `{clip(field, 40)}`, which is not a field a proposal could be judged on" if field
                       else "the senior named no field")
        elif not got["direction"]:
            why_not = "the senior gave no direction"
    set_aside = verdict == "go_on" and not why_not
    rec = {"id": rid, "round": round_no, "step": step_no, "trainer_reason": clip(reason, 600), "candidates": dict(candidates),
           "shown": shown, "verdict": verdict, "field": field if verdict == "go_on" else "",
           "direction": clip(got["direction"], flow["consult"]["max_answer_chars"] or 4000) if verdict == "go_on" else "",
           "prediction": clip(got["prediction"], 300), "reason": clip(got["reason"], 1200), "set_aside": set_aside, "why_not": why_not,
           "reopened": bool(set_aside and facts[field]["closed"]), "accepted_before": _accepted(ctx),
           "senior_calls": agent["call_ids"], "cost": round(agent["cost"], 4), "edits_removed": removed,
           "limits": {"review_max": flow["moves"]["stop"]["review_max"]}, "flow": flow.get("_hash")}
    ws.append("reviews", rec)
    ws.event("stop_reviewed", id=rid, round=round_no, step=step_no, verdict=verdict, field=rec["field"], set_aside=set_aside,
             why_not=why_not, cost=rec["cost"], edits_removed=removed)
    return rec


def direction_text(rec: dict) -> str:
    """What the trainer reads at the top of the step the senior asked for."""
    return (f"You chose to stop. The senior checked that before code honoured it (review {rec['id']}) and asks for one more step, "
            f"on `{rec['field']}`.\n\nWhy it does not agree yet:\n{rec['reason'] or '-'}\n\nIts direction, the smallest next experiment:\n"
            f"{rec['direction']}" + (f"\n\nIts own prediction: {rec['prediction']}" if rec["prediction"] else "")
            + "\n\nThe decision is still yours and the gate still judges it: if the check the senior names shows nothing a rule could "
              "rest on, propose no edit and say what you found.")
