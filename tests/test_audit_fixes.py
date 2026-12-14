"""The six design weaknesses the audit of the evidence listed, and the fix for each."""
import math

import pytest

from amls import flow as flowmod
from amls import gate, graph, loop, senior, trainer
from amls.trainer import TrainerTools, _hit_list, nothing_to_rest_on, offered, open_cells, reserve, settled_fields, system_prompt
from conftest import offering


# ---- 6. the noise of a target of several fields is counted by case ---------------------------------------------

def test_the_noise_of_one_field_is_the_same_by_case_and_by_cell():
    old = {("c1", "a"): [1, 0], ("c2", "a"): [1, 1], ("c3", "a"): [0, 1]}
    new = {("c1", "a"): [1, 1], ("c2", "a"): [0, 1], ("c3", "a"): [1, 1]}
    assert gate.std_error(old, new, old) == pytest.approx(gate.std_error_by_cell(old, new, old))
    assert gate.floor_by_case(old, ["a"]) == pytest.approx(gate.floor_from_flips(gate.flips(old, old)))


def test_cells_of_one_case_that_flip_together_count_as_one_event():
    # One case, three fields, one model call: right in one repeat and wrong in the other, all three together.
    old = {("c1", f): [1, 0] for f in "abc"}
    new = {("c1", f): [1, 1] for f in "abc"}
    by_cell, by_case = gate.std_error_by_cell(old, new, old), gate.std_error(old, new, old)
    assert by_cell == pytest.approx(math.sqrt(0.75)) and by_case == pytest.approx(1.5)      # 3 cells as 3 events, or as the 1 it is
    assert gate.floor_by_case(old, ["a", "b", "c"]) == pytest.approx(math.sqrt(9 / 2))
    assert gate.floor_by_case(old, ["a", "b", "c"]) > math.sqrt(3 * gate.floor_from_flips(1) ** 2)
    # Flips in opposite directions inside a case cancel in the count, and so in the noise of the count.
    mixed = {("c1", "a"): [1, 0], ("c1", "b"): [0, 1]}
    assert gate.std_error(mixed, mixed, mixed) == 0 and gate.std_error_by_cell(mixed, mixed, mixed) > 0


def test_a_target_of_several_fields_needs_a_gain_above_its_noise_by_case():
    fields = ["a", "b", "c"]
    cases = [f"c{i}" for i in range(8)]
    old = {(c, f): [0, 0] for c in cases for f in fields}
    new = {(c, f): [0, 0] for c in cases for f in fields}
    for c in cases[:2]:                      # two cases turn right in all three fields: a gain of 6 cells
        for f in fields:
            new[(c, f)] = [1, 1]
    for f in fields:                         # one case that is right in one repeat only, in all three fields at once
        old[(cases[7], f)] = [1, 0]
        new[(cases[7], f)] = [0, 1]
    cmp = gate.compare(old, new, fields, list(old), fields, set())
    assert cmp["target_gain"] == 6.0 and cmp["target_noise"] == pytest.approx(2.12, abs=0.01)
    assert gate.std_error_by_cell(old, new, old) == pytest.approx(1.22, abs=0.01)
    floor = {f: 0.0 for f in fields}
    assert gate.decide(cmp, floor)["accept"]                                     # 6.0 against 2 x 2.12
    dec = gate.decide(cmp, floor, target_floor=3.5)                              # Round 0 showed more noise than this pair did
    assert not dec["accept"] and dec["threshold"] == 7.0 and "below the threshold" in dec["reasons"][0]


def test_the_loop_takes_the_floor_of_several_fields_by_case_from_round_0(finished):
    ctx = finished
    one = ctx.ds.fields[0]
    assert loop.target_floor(ctx, [one]) is None                                 # one field: the stored floor is that number
    several = loop.target_floor(ctx, list(ctx.ds.fields))
    floor = ctx.ws.state("noise")["floor"]
    v0 = ctx.runner.values(ctx.runner.ensure(loop.Bundle.load(ctx.ws.root / "bundles" / "v000"), ctx.ds.splits["train"], 2))
    m0 = gate.matrix(v0, ctx.ds.labels, ctx.ds.splits["train"], ctx.ds.fields)
    assert several == round(gate.floor_by_case(m0, ctx.ds.fields), 2)
    assert all(floor[f] == round(gate.floor_by_case(m0, [f]), 2) for f in ctx.ds.fields)
    multi = [e for e in ctx.ws.read("experiments") if e["result"] and len(e["targets"]) > 1]
    assert multi and all(e["result"]["noise_unit"] == "case" for e in multi)


# ---- 3. a loss near what a field may lose is measured again before it rejects a gain ---------------------------

def _two_fields(reps_new_a, reps_new_b, n=4):
    """Target `t` gains ten cells. Field `o` has two cells that matter: `a` and `b`."""
    old, new = {}, {}
    for i in range(10):
        old[(f"g{i}", "t")], new[(f"g{i}", "t")] = [0] * n, [1] * n
        old[(f"g{i}", "o")], new[(f"g{i}", "o")] = [1] * n, [1] * n
    old[("a", "o")], old[("b", "o")] = [1] * n, [1] * n
    new[("a", "o")], new[("b", "o")] = reps_new_a, reps_new_b
    old[("a", "t")] = new[("a", "t")] = old[("b", "t")] = new[("b", "t")] = [0] * n
    return gate.compare(old, new, ["t", "o"], list(old), ["t"], {"g0", "g1"})


def test_a_loss_within_one_cell_of_the_allowance_is_borderline_and_a_larger_one_is_not():
    near = gate.decide(_two_fields([0, 0], [1, 0], n=2), {"t": 0.0, "o": 0.0})
    assert not near["accept"] and near["lost_fields"] == ["o"] and "lost 1.5 cells (allowed 1.2" in near["reasons"][0]
    assert near["collateral_only"] and near["damage_borderline"] and not near["borderline"]
    cmp = _two_fields([0, 0], [0, 0], n=2)
    cmp["per_field"]["o"]["gain"] = -4.5                                          # well past what the field may lose
    far = gate.decide(cmp, {"t": 0.0, "o": 0.0})
    assert far["lost_fields"] == ["o"] and far["collateral_only"] and not far["damage_borderline"]
    # A loss does not earn a second measurement for a proposal whose own claim failed.
    weak = _two_fields([0, 0], [1, 0], n=2)
    weak["target_gain"] = 0.5
    assert not gate.decide(weak, {"t": 0.0, "o": 0.0})["damage_borderline"]


def test_on_four_repeats_a_chance_dip_passes_and_a_real_loss_still_rejects():
    # The same two cells on four repeats. If they were flipping, the loss shrinks and the gain is kept.
    noise = gate.decide(_two_fields([0, 0, 1, 1], [1, 0, 1, 1]), {"t": 0.0, "o": 0.0})
    assert noise["accept"] and not noise["lost_fields"]
    # If they are wrong in every repeat, four repeats say so too and the rule stands.
    real = gate.decide(_two_fields([0, 0, 0, 0], [0, 0, 0, 0]), {"t": 0.0, "o": 0.0})
    assert not real["accept"] and real["lost_fields"] == ["o"] and "lost 2.0 cells" in real["reasons"][0]


def _prop(kind, targets, edits, held_out=()):
    return {"kind": kind, "targets": targets, "visible": [], "held_out": list(held_out), "diagnosis": "", "form": {},
            "prediction": {"fixed": 10, "broken": 0}, "edits": edits, "note": "", "kb_used": [], "kb_listed": [], "kb_opened": [],
            "tool_calls": [], "turns": 1, "call_ids": [], "cost": 0.0, "has_edits_tag": True, "kb_arm": "off"}


def test_the_loop_measures_a_borderline_loss_on_two_more_repeats_before_the_verdict(fresh, monkeypatch):
    ctx = fresh
    loop.round0(ctx)
    base = ctx.working()
    runs = ctx.runner.ensure(base, ctx.train.case_ids, 2)
    real_decide, seen = gate.decide, []

    def decide(cmp, *a, **k):
        dec = real_decide(cmp, *a, **k)
        seen.append((cmp["repeats"], list(dec["lost_fields"])))
        if cmp["repeats"] == 2 and dec["lost_fields"]:
            dec["damage_borderline"] = True          # stand in for a loss that is within one cell of the allowance
        return dec

    monkeypatch.setattr(gate, "decide", decide)
    edits = [{"op": "set_card", "field": "quote_date", "sections": {"how_to_get": "Apply {cap:format:date}.",
                                                                    "limits": "Copy as printed. {harm:supplier_name}"}}]
    rec, working, _ = loop.test_proposal(ctx, 1, _prop("fix", ["quote_date"], edits), base, runs, allow_repair=False)
    assert [r for r, _ in seen] == [2, 4] and rec["result"]["repeats"] == 4
    assert rec["more_repeats"] == ["the loss in supplier_name was within one cell of what is allowed"]
    # The simulated damage is real, so four repeats confirm it and the gate's rule decides as before.
    assert rec["verdict"] == "rejected" and "another field supplier_name lost" in rec["reasons"][0] and working.version == base.version


# ---- 1. tools that were offered and not used are no longer offered ---------------------------------------------

def test_the_presets_offer_no_further_tools_and_the_flow_file_can_name_them():
    full, _ = flowmod.parse(flowmod.preset_text("full"))
    dyn, _ = flowmod.parse(flowmod.preset_text("dynamic"))
    classic, _ = flowmod.parse(flowmod.preset_text("classic"))
    assert full["trainer"]["offers"] == [] and dyn["trainer"]["offers"] == []
    assert classic["trainer"]["offers"] == list(flowmod.OFFERS)        # what a flow file written before this setting gets
    assert full["trial"]["preflight"] and full["skills"]["trainer"] and full["graph"]["push"]     # what code does itself stays on
    text = flowmod.preset_text("full").replace("offers = []", 'offers = ["try", "telepathy"]')
    assert any("trainer.offers" in p for p in flowmod.parse(text)[1])
    flow, problems = flowmod.parse(flowmod.preset_text("full").replace("offers = []", 'offers = ["trace", "kb_search"]'))
    assert not problems and flow["trainer"]["offers"] == ["trace", "kb_search"]


def test_a_tool_is_offered_only_if_the_flow_names_it_and_its_feature_is_on(full, finished):
    runs = full.runner.ensure(full.working(), full.train.case_ids, 2)
    standing = {"case", "errors", "transcript", "doc_search", "label_profile", "crosstab", "card", "history", "kb_open"}
    assert offered(full) == [] and set(TrainerTools(full, runs, set(), "t").table()) == standing
    everything = offering(full, *flowmod.OFFERS)
    assert offered(everything) == list(flowmod.OFFERS)
    t = TrainerTools(everything, runs, set(), "t")
    assert set(t.table()) == standing | (set(flowmod.OFFERS) - {"try"})          # `try` needs a step that allows test runs
    t.trial_cfg = {"kind": "fix", "fields": [full.ds.fields[0]], "sample": 6, "max": 2, "used": 0}
    assert "try" in t.table()
    # The classic flow names every tool and has none of the features behind them, except the search of the knowledge base.
    assert offered(finished) == ["kb_search"]


def test_what_the_tools_gave_is_still_put_in_the_step_by_code(full):
    blobs = [b for b in full.ws.blobs().values() if "# This step: fix the field" in b]
    assert blobs
    assert any("## Generalise before you fix" in p for p in blobs)                  # the pattern rows
    assert any("## Code checks your answer before the full run" in p for p in blobs)  # the small test of the final edits
    assert any("## From the journey graph" in p or "The playbook for" in p for p in blobs)
    assert not any("## Testing before you propose" in p or "with the `playbook` tool" in p for p in blobs)
    assert full.ws.read("trials") and all(t["by"] == "code" for t in full.ws.read("trials"))


# ---- 2. a carried lesson is in front of the trainer, not behind a pointer --------------------------------------

def test_the_step_prints_each_matching_lesson_in_full(finished, problem, tmp_path):
    ctx = loop.init(str(problem), str(tmp_path / "b"), backend="sim", flow="classic", kb_from=str(finished.ws.root), kb_carry="general")
    it = ctx.kb.items()[0]
    long_rule = ("When the documents print a value in one form and the labels hold it in another, compare the shape of every label "
                 "of that field before writing a rule, and state the rule for the shape and not for the values seen. ") * 2
    it["general"], it["statement"] = long_rule.strip(), long_rule.strip()
    it["applies_when"] = ("a field whose labels all have one shape that differs from the printed form " * 3).strip()
    ctx.kb.save(it)
    loop.round0(ctx)
    runs = ctx.runner.ensure(ctx.working(), ctx.train.case_ids, 2)
    tools = TrainerTools(ctx, runs, set(), "t", kb_on=True)
    text = _hit_list(ctx, tools, "labels shape printed form rule", 5)
    assert it["id"] in tools.kb_listed and "the lessons that match this step" in text and "given in full" in text
    assert 170 < len(long_rule.strip()) <= 600 and long_rule.strip() in text and "general form: " in text    # the rule, not a 170-character pointer
    assert 110 < len(it["applies_when"]) <= 300 and it["applies_when"] in text and "unverified" in text
    assert "Open the ones that fit" not in text and ctx.kb.index_line(it) not in text
    assert len(ctx.kb.index_line(it)) < len(ctx.kb.rule_lines(it))


# ---- 4. no step is spent on notes that no fix could rest on ------------------------------------------------------

def _note(ctx, n, field, case, fix):
    return ctx.ws.append("notes", {"id": f"N-{n:04d}", "round": 1, "field": field, "case": case, "cause": f"cause {n}", "fix": fix,
                                   "text": "seen", "hint": "wrong_candidate", "label": ctx.train.labels(case).get(field, ""), "output": "x",
                                   "patterns": [], "bundle": "v000", "replaces": None, "calls": []})


@pytest.fixture()
def diagnosed(problem, tmp_path):
    """A full-flow workspace after Round 0 in which every open error of one field has a note."""
    ctx = loop.init(str(problem), str(tmp_path / "ws"), backend="sim", flow="full")
    loop.round0(ctx)
    runs = ctx.runner.ensure(ctx.working(), ctx.train.case_ids, 2)
    values = ctx.runner.values(runs)
    visible = [c for c in ctx.train.case_ids if c not in reserve(ctx)]
    field = max(ctx.ds.fields, key=lambda f: len(open_cells(ctx, f, values, visible)))
    cells = open_cells(ctx, field, values, visible)
    assert len(cells) >= 4
    return ctx, runs, values, visible, field, cells


def test_code_counts_whether_any_fix_could_rest_on_the_notes(diagnosed):
    ctx, runs, values, visible, field, cells = diagnosed
    none = [{"id": f"N-{i}", "field": field, "case": c, "cause": "label wrong", "fix": "none"} for i, c in enumerate(cells)]
    bare = nothing_to_rest_on(ctx, [field], none, values, visible)
    assert bare and bare["fixable"] == 0 and bare["settled"] == [field] and not bare["waiting"] and bare["cells"][field] == cells
    one = [dict(n, fix="rule") if i == 0 else n for i, n in enumerate(none)]
    assert nothing_to_rest_on(ctx, [field], one, values, visible)["fixable"] == 1        # one cell cannot carry a fix
    two = [dict(n, fix="rule") if i < 2 else n for i, n in enumerate(none)]
    assert nothing_to_rest_on(ctx, [field], two, values, visible) is None                # two can: the trainer decides
    # Errors that have no note yet: the notes are a sample, so the step goes on and the trainer judges, as before.
    assert nothing_to_rest_on(ctx, [field], none[:2], values, visible) is None


def test_a_step_with_nothing_to_rest_a_fix_on_ends_after_the_notes_and_closes_the_field(diagnosed):
    ctx, runs, values, visible, field, cells = diagnosed
    for i, c in enumerate(cells, 1):
        _note(ctx, i, field, c, "none")
    ctx.ws.save_state("note_status", {f"N-{i:04d}": "open" for i in range(1, len(cells) + 1)})
    calls = len(ctx.ws.read("llm_calls"))
    prop = trainer.fix_fields(ctx, 1, [field], runs, 0)
    assert len(ctx.ws.read("llm_calls")) == calls                       # no consolidation turn, no question to the senior
    assert prop["edits"] == [] and prop["consults"] == [] and prop["ended_by_code"]["settled"] == [field]
    assert "a fix needs 2" in prop["ended_by_code"]["reason"]
    rec, working, _ = loop.test_proposal(ctx, 1, prop, ctx.working(), runs)
    assert rec["verdict"] == "no_change" and rec["reasons"][0].startswith("code ended the step after the notes")
    assert loop._stable_errors(ctx, runs)[field] >= len(cells) and loop._open_errors(ctx, runs)[field] >= len(cells)
    loop._note_settled(ctx, 1, [field], rec)
    assert settled_fields(ctx, values) == {field} and loop._open_errors(ctx, runs)[field] == 0
    assert loop._stable_errors(ctx, runs)[field] >= len(cells)          # the errors are still counted; only the step is saved
    ev = [e for e in ctx.ws.read("events") if e["type"] == "field_settled"][-1]["data"]
    assert ev["fields"] == [field] and ev["consult"] is None and "closed by code" in ev["note"]
    text, facts = trainer.board(ctx, values, reserve(ctx))
    assert facts[field]["closed"] and "CLOSED by code" in text
    d = loop.check_move(ctx, {"move": "fix", "fields": [field], "reason": "", "parsed": True}, {"fix": ctx.flow["moves"]["fix"], "stop": {}},
                        loop._open_errors(ctx, runs), set(), False)
    assert d["overruled"] and "its open errors are diagnosed" in d["overruled"]
    # A new error in the field opens it again: the count that closed it no longer covers what is there.
    st = ctx.ws.state("settled")
    st[field]["cells"] = st[field]["cells"][1:]
    ctx.ws.save_state("settled", st)
    assert settled_fields(ctx, values) == set() and loop._open_errors(ctx, runs)[field] > 0
    # And a step for the field that code does not end clears the mark.
    loop._note_settled(ctx, 1, [field], {"id": "E-9999", "ended_by_code": None})
    assert field not in ctx.ws.state("settled")


def test_the_seniors_blind_check_reaches_the_notes_an_earlier_round_left(diagnosed):
    ctx, runs, values, visible, field, cells = diagnosed
    cells = cells[:11] if len(cells) > 11 else cells
    for i, c in enumerate(cells, 1):
        _note(ctx, i, field, c, "none")
    ctx.ws.save_state("note_status", {f"N-{i:04d}": "open" for i in range(1, len(cells) + 1)})
    cap = ctx.flow["audit"]["max_suspects_per_round"]
    first = senior.check_suspects(ctx, 1, runs)
    assert len(first) == min(cap, len(cells))
    second = senior.check_suspects(ctx, 2, runs)                         # no note is from round 2; the rest are not forgotten
    assert len(second) == len(cells) - len(first) and not {r["cell"] for r in first} & {r["cell"] for r in second}
    assert senior.check_suspects(ctx, 3, runs) == []


# ---- 5. each edit is counted on the cells it named ------------------------------------------------------------

def test_each_edit_is_credited_with_the_cells_of_its_own_notes(diagnosed):
    ctx, runs, values, visible, field, cells = diagnosed
    for i, c in enumerate(cells[:4], 1):
        _note(ctx, i, field, c, "rule")
    right = [dict(rep) for rep in values]
    for rep in right:                                    # the run turned the first two cells right and left the others wrong
        for c in cells[:2]:
            rep[c] = {**rep[c], field: ctx.train.labels(c)[field]}
    edits = [{"op": "set_card", "field": field, "note_ids": ["N-0001", "N-0002"]},
             {"op": "add_tool", "name": "t", "field": field, "note_ids": ["N-0003", "N-0004"]},
             {"op": "add_mapping", "field": field}]
    credit = loop.edit_credit(ctx, edits, right)
    assert credit["notes"] == {"N-0001": True, "N-0002": True, "N-0003": False, "N-0004": False}
    rule, tool = credit["edits"]
    assert (rule["kind"], rule["named"], rule["turned_right"], rule["shared"]) == ("rule", 2, 2, 0)
    assert (tool["kind"], tool["named"], tool["turned_right"]) == ("tool", 2, 0)       # accepted with the proposal, and did nothing
    shared = loop.edit_credit(ctx, [edits[0], {**edits[1], "note_ids": ["N-0002", "N-0003"]}], right)["edits"]
    assert shared[0]["shared"] == 1 and shared[1]["shared"] == 1 and shared[1]["turned_right"] == 1
    assert loop.edit_credit(ctx, [edits[2]], right) is None


@pytest.mark.skipif(not graph.available(), reason="the graph database package is not installed")
def test_the_graph_counts_a_kind_of_fix_on_its_own_cells(full):
    exps = [e for e in full.ws.read("experiments") if e.get("credit")]
    assert exps, "the simulated full run has fixes whose edits name notes"
    e = exps[0]
    assert set(e["credit"]["notes"]) == {i for c in e["credit"]["edits"] for i in c["notes"]}
    assert all(en["kind"] for en in e["edit_notes"])
    d = graph.collect(full)
    used = {k: v for k, v in d.rels["USED_FIX"].items() if k[1] == e["id"] and v.get("named")}
    assert used
    for (_, _, _, kind), props in used.items():
        ids = {i for c in e["credit"]["edits"] if c["kind"] == kind for i in c["notes"]}
        assert props["named"] == len(ids) and props["turned"] == sum(e["credit"]["notes"][i] for i in ids)
    rows = [r for r in graph.error_fix_matrix(full) if r["own_cells"]]
    assert rows and all(0 <= r["own_turned"] <= r["own_cells"] for r in rows)
    assert "own cells" in graph.playbook(full, error=rows[0]["error_type"])
