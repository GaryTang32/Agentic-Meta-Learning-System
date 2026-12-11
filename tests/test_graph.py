"""The journey graph: a graph database rebuilt from the records, read by the agents during a run."""
import json

import pytest

from amls import graph, loop, verify
from amls.context import Context
from amls.protocol import parse_journey
from amls.trainer import TrainerTools, reserve, system_prompt
from conftest import offering

pytestmark = pytest.mark.skipif(not graph.available(), reason="the graph database package is not installed")

JOURNEY = """<journey>
<cause name="Letter printed for a digit" error="wrong_candidate">A letter sits inside the digit run.</cause>
<approach>label_profile for the shapes, then two transcripts: the extractor copies the page.</approach>
<solution for="Letter printed for a digit" kind="tool" expect="2">Post tool mapping lookalike letters to digits.</solution>
<solution for="label drops the prefix" kind="none">No visible cue, so no rule.</solution>
<rival for="Letter printed for a digit" ruled_out="the transcript shows an exact copy">The extractor misreads.</rival>
<related from="Letter printed for a digit" to="label drops the prefix" how="both are about the form of the number"/>
</journey>"""


def test_the_journey_block_is_parsed_into_linked_items():
    j = parse_journey("<edits></edits>\n" + JOURNEY)
    assert j["approach"].startswith("label_profile") and [c["name"] for c in j["causes"]] == ["Letter printed for a digit"]
    assert [(s["for"], s["kind"], s["expect"]) for s in j["solutions"]] == [("Letter printed for a digit", "tool", 2), ("label drops the prefix", "none", None)]
    assert j["rivals"][0]["ruled_out"] == "the transcript shows an exact copy" and j["related"][0]["how"].startswith("both")
    assert parse_journey("<edits></edits>") is None and parse_journey("<journey></journey>") is None
    assert graph.cause_id("Letter printed for a digit") == "cause:letter-printed-for-a-digit"


def test_the_full_flow_keeps_a_graph_and_the_other_flows_do_not(full, finished, dyn):
    assert full.flow["graph"] == {"enabled": True, "journey": True, "tools": True, "push": True}
    assert not finished.flow["graph"]["enabled"] and not dyn.flow["graph"]["enabled"]
    runs = full.runner.ensure(full.working(), full.train.case_ids, 2)
    assert not {"playbook", "trace", "graph"} & set(TrainerTools(full, runs, set(), "t").table())      # read by code, shown in the step
    assert {"playbook", "trace", "graph"} <= set(TrainerTools(offering(full, "playbook", "trace", "graph"), runs, set(), "t").table())
    assert "playbook" not in TrainerTools(dyn, dyn.runner.ensure(dyn.working(), dyn.train.case_ids, 2), set(), "t").table()
    assert "The journey graph" in system_prompt(full) and "Write your part of it" in system_prompt(full)
    assert "TrainCase" not in system_prompt(full) and "TrainCase" in system_prompt(offering(full, "graph"))   # the schema is for queries
    assert "The journey graph" not in system_prompt(dyn)


def test_the_trainer_writes_its_journey_and_code_joins_the_measured_outcome(full):
    ctx = full
    journeys = ctx.ws.read("journey")
    exps = {e["id"]: e for e in ctx.ws.read("experiments")}
    assert journeys and all(j["experiment"] in exps for j in journeys)
    j = journeys[0]
    e = exps[j["experiment"]]
    cols, rows = graph.run(ctx, "MATCH (e:Experiment {id: $id})-[:PROPOSED]->(s:Solution)-[:ANSWERS]->(c:Cause) "
                                "RETURN s.kind, s.outcome, s.expect, c.name, e.verdict, e.gain", {"id": e["id"]})
    assert rows and rows[0][0] == j["solutions"][0]["kind"] and rows[0][1] == e["verdict"] == rows[0][4]      # the outcome is the gate's, not the trainer's
    assert rows[0][3] and rows[0][2] == j["solutions"][0]["expect"]
    _, app = graph.run(ctx, "MATCH (e:Experiment {id: $id})-[:APPROACHED_BY]->(a:Approach) RETURN a.text, a.tools", {"id": e["id"]})
    assert app and app[0][0] == j["approach"]
    _, riv = graph.run(ctx, "MATCH (r:Rival)-[:RIVAL_OF]->(c:Cause) RETURN count(*)")
    assert riv[0][0] >= 1


def test_the_graph_joins_error_types_to_kinds_of_fix_with_what_was_measured(full):
    ctx = full
    matrix = graph.error_fix_matrix(ctx)
    assert matrix and all(r["tried"] >= r["accepted"] for r in matrix)
    exps = [e for e in ctx.ws.read("experiments") if e["kind"] == "fix"]
    top = max(matrix, key=lambda r: r["tried"])
    want = sum(1 for e in exps if top["error_type"] in (e.get("hints") or {}) and top["fix"] in (e["fix_types"] or ["none"]))
    assert top["tried"] == want                                                    # counted from the experiment log, nothing else
    text = graph.playbook(ctx, error=top["error_type"])
    assert f"PLAYBOOK for error type `{top['error_type']}`" in text and "accepted" in text and "Causes named under this error type" in text
    assert "How accepted fixes for this error type were approached" in text
    assert graph.playbook(ctx, error="no_such_type").startswith("error: unknown error type")
    f = exps[0]["targets"][0]
    assert "PLAYBOOK" in graph.playbook(ctx, field=f) or "no notes or experiments" in graph.playbook(ctx, field=f)


def test_the_trainers_tools_read_the_graph_and_cannot_write_it(full):
    ctx = full
    t = TrainerTools(ctx, ctx.runner.ensure(ctx.working(), ctx.train.case_ids, 2), reserve(ctx), "t-graph")
    e = ctx.ws.read("experiments")[0]["id"]
    assert f"{e} --TESTED_ON--> Bundle" in t.trace({"id": e}, "")
    assert "experiments" in t.graph({}, "MATCH (e:Experiment) RETURN count(e) AS experiments")
    before = graph.dump(ctx)
    for attack in ("CREATE (:Field {id: 'x'})", "MATCH (n:Note) DETACH DELETE n", "MATCH (e:Experiment) SET e.verdict = 'accepted'"):
        assert t.graph({}, attack).startswith("error:")
    assert graph.dump(ctx) == before                                              # opened read-only: nothing changed
    assert t.graph({}, "").startswith("error:") and "Nodes (each has `id`)" in t.graph({}, "MATCH (x:Nope) RETURN x")
    with pytest.raises(ValueError):
        t.playbook({}, "")
    assert t.graph_calls and "nothing in the graph" in t.trace({"id": "Z-9999"}, "")


def test_the_graph_is_rebuilt_from_the_records_and_never_disagrees_with_them(full):
    ctx = full
    path = graph.ensure(ctx)
    meta = json.loads((ctx.ws.root / graph.META).read_text())
    assert path.exists() and graph.ensure(ctx) == path and json.loads((ctx.ws.root / graph.META).read_text()) == meta    # nothing changed: not rebuilt
    want, got = graph.collect(ctx), graph.dump(ctx)
    assert all(sorted(want.nodes[t]) == got["nodes"][t] for t in graph.NODES) and all(len(want.rels[r]) == got["rels"][r] for r in graph.RELS)
    n = len(got["nodes"]["Experiment"])
    counts = graph.rebuild(ctx)                                                    # delete it and it comes back the same
    assert counts["Experiment"] == n and graph.dump(ctx) == got
    results = dict((name, ok) for name, ok, _ in verify.run(ctx))
    assert results["The journey graph matches the record and holds no case the trainer may not see"]


def test_the_graph_holds_no_case_the_trainer_may_not_see_and_no_label_value(full):
    ctx = full
    cases = set(graph.dump(ctx)["nodes"]["TrainCase"])
    assert cases and cases <= set(ctx.ds.splits["train"]) and not cases & reserve(ctx)
    cols = {c for t in graph.NODES.values() for c in t}
    assert not {"label", "output", "value"} & cols                                 # the schema has nowhere to put an answer
    held = sorted(set(ctx.ds.splits["val"]) | set(ctx.ds.splits["test"]))[:6]
    dumped = graph.to_json(ctx)
    assert not any(f'"{c}"' in dumped for c in held)


def test_a_new_record_reaches_the_graph_the_next_time_it_is_read(problem, tmp_path):
    ctx = loop.init(str(problem), str(tmp_path / "ws"), backend="sim", flow="full")
    loop.round0(ctx)
    assert graph.dump(ctx)["nodes"]["Experiment"] == []
    loop.run_round(ctx)
    ctx = Context.open(str(tmp_path / "ws"))
    ids = [e["id"] for e in ctx.ws.read("experiments")]
    assert graph.dump(ctx)["nodes"]["Experiment"] == sorted(ids) and ids
    assert [e["type"] for e in ctx.ws.read("events") if e["type"].startswith("graph")] == ["graph_built"]


def test_what_an_earlier_problem_learned_about_method_travels_and_its_cases_do_not(full, problem, tmp_path):
    ctx = loop.init(str(problem), str(tmp_path / "ws2"), backend="sim", flow="full", kb_from=str(full.ws.root))
    prior = json.loads((ctx.ws.root / "kb" / graph.PRIOR).read_text())
    assert set(prior["nodes"]) == set(graph._TRANSFER_NODES) and not {"Note", "TrainCase", "Bundle", "Lesson"} & set(prior["nodes"])
    name = full.ds.name
    assert all(r["id"].startswith(name + "/") for r in prior["nodes"]["Experiment"]) and prior["nodes"]["Experiment"]
    assert "journey_graph_imported" in [e["type"] for e in ctx.ws.read("events")]
    _, rows = graph.run(ctx, "MATCH (e:Experiment) RETURN e.id, e.problem")
    assert rows and all(i.startswith(name + "/") for i, _ in rows)                 # nothing of its own yet
    kind = next(r for r in graph.error_fix_matrix(ctx))
    assert "earlier, on `" + name in graph.playbook(ctx, error=kind["error_type"])
    assert graph.dump(ctx)["nodes"]["TrainCase"] == [] and graph.dump(ctx)["nodes"]["Note"] == []


def test_the_fix_step_is_shown_what_the_graph_knows_and_asked_for_a_journey_entry(full):
    ctx = full
    lines = graph.push(ctx, {r["error_type"]: 3 for r in graph.error_fix_matrix(ctx)[:1]}, [ctx.ds.fields[0]])
    assert lines and "accepted" in lines[0]
    calls = {c["id"]: c for c in ctx.ws.read("llm_calls")}
    blobs = ctx.ws.blobs()
    fix_calls = [c for c in calls.values() if c["role"] == "trainer" and " fix " in c["purpose"]]
    assert fix_calls and any("## Your journey entry" in blobs[c["prompt"]] for c in fix_calls)


def test_the_graph_can_be_drawn(full):
    m = graph.mermaid(full)
    assert m.startswith("flowchart LR") and "classDef ok" in m and "E_0001" in m
    assert graph.stats(full)["nodes"] > 20 and "LadybugDB" in graph.stats(full)["engine"]
