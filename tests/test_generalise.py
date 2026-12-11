"""Generalising: a fix is written for the pattern, several instances count together, a one-off gets no fix."""
import pytest

from amls import audit, graph, report
from amls.trainer import SPECIFIC, TrainerTools, _generalise_section, evidence_bar, judged_alone, low_bar, one_offs, reserve, system_prompt
from conftest import offering


def note(i, case, label, output, cause="letter in place of digit", fix="tool", field="invoice_number"):
    return {"id": f"N-{i:04d}", "field": field, "case": case, "cause": cause, "fix": fix, "label": label, "output": output}


def test_code_names_the_general_form_of_a_difference_and_the_instance_seen():
    d = audit.diff_patterns
    assert d("INV-20968", "INV-2O968") == [("letter_for_digit", "O→0")] and d("INV-21968", "INV-2l968") == [("letter_for_digit", "l→1")]
    assert d("20968", "INV-20968") == [("extra_at_start", "INV-")] and d("INV-20968", "20968") == [("missing_at_start", "INV-")]
    assert d("20968", "INV-2O968") == [("extra_at_start", "INV-"), ("letter_for_digit", "O→0")]       # one cell, two patterns
    assert d("2025-04-03", "2025-03-04") == [("day_month_exchanged", "")] and d("2025-04-03", "2025-05-03")[0][0] == "date_differs"
    assert d("NET30", "net 30") == [("case_or_spacing", "")] and d("x", "") == [("empty_answer", "")] and d("", "x") == [("answer_not_expected", "")]
    assert d("1200.00", "12.00") == [("number_differs", "÷100")] and d("USD", "EUR") == [("another_value", "")]
    assert d("INV-21212", "INV-20353") == [("another_value", "")]                                     # a corrupted label is no pattern
    assert all(p in audit.PATTERNS for p, _ in d("Acme Corp", "Corp Acme")) and set(SPECIFIC) < set(audit.PATTERNS)


def test_instances_of_one_pattern_land_in_one_row_whatever_the_trainer_called_them():
    notes = [note(1, "c1", "INV-20968", "INV-2O968", cause="o printed for zero"), note(2, "c2", "INV-20859", "INV-20B59", cause="b printed for eight"),
             note(3, "c3", "INV-20411", "INV-2041l", cause="l printed for one"), note(4, "c4", "20177", "INV-20177", cause="prefix", fix="none")]
    rows = {(r["field"], r["pattern"]): r for r in audit.pattern_rows(notes)}
    r = rows[("invoice_number", "letter_for_digit")]
    assert len(r["cases"]) == 3 and len(r["fixable"]) == 3 and dict(r["instances"]) == {"O→0": 1, "B→8": 1, "l→1": 1} and len(r["causes"]) == 3
    assert len(rows[("invoice_number", "extra_at_start")]["fixable"]) == 0
    # Three causes of one case each are one cause of three cases: one edit that names all three notes passes the bar.
    edit = [{"op": "add_tool", "name": "digits", "field": "invoice_number", "notes": "N-0001,N-0002,N-0003"}]
    kept, dropped = evidence_bar([dict(e) for e in edit], notes, ["invoice_number"], 3)
    assert kept and not dropped
    # A patch for one instance does not.
    kept, dropped = evidence_bar([{**edit[0], "notes": "N-0003"}], notes, ["invoice_number"], 2)
    assert not kept and "1 case(s) named" in dropped[0]
    # A note written during a run carries its patterns; one written before that has them worked out from its values.
    assert audit.note_patterns({**notes[0], "patterns": [["characters_differ", "x→y"]]}) == [("characters_differ", "x→y")]


def test_a_cause_that_stands_alone_is_a_one_off_and_faces_of_one_pattern_are_not():
    alone = [note(1, "c1", "INV-20411", "INV-2041l"), note(2, "c2", "USD", "EUR", cause="wrong currency", field="currency"),
             note(3, "c3", "x", "y", cause="label not in documents", fix="none")]
    got = one_offs(alone, set(), 2)
    assert [(o["note"], o["pattern"], o["instance"]) for o in got] == [("N-0001", "letter_for_digit", "l→1"), ("N-0002", "another_value", "")]
    # Two causes worded differently that share a specific pattern are kin, so neither is a one-off.
    kin = [note(1, "c1", "INV-20411", "INV-2041l", cause="l for one"), note(2, "c2", "INV-20968", "INV-2O968", cause="o for zero")]
    assert one_offs(kin, set(), 2) == []
    # Sharing "a different value altogether" is not kinship, and a cited note is not left alone.
    apart = [note(1, "c1", "USD", "EUR", cause="a"), note(2, "c2", "GBP", "CHF", cause="b")]
    assert len(one_offs(apart, set(), 2)) == 2 and len(one_offs(apart, {"N-0001"}, 2)) == 1
    assert one_offs([note(1, "c1", "a1", "b2", cause="same"), note(2, "c2", "c3", "d4", cause="same")], set(), 2) == []


def test_the_full_flow_generalises_and_the_other_flows_do_not(full, finished, dyn):
    assert full.flow["method"]["generalise"] and not finished.flow["method"]["generalise"] and not dyn.flow["method"]["generalise"]
    assert low_bar(full) == 2
    runs = full.runner.ensure(full.working(), full.train.case_ids, 2)
    assert "patterns" not in TrainerTools(full, runs, set(), "t").table()      # the rows are put in the step; the tool is on offer only
    assert "patterns" in TrainerTools(offering(full, "patterns"), runs, set(), "t").table()
    assert "patterns" not in TrainerTools(dyn, dyn.runner.ensure(dyn.working(), dyn.train.case_ids, 2), set(), "t").table()
    assert "## Generalise before you fix" in system_prompt(full) and "Write the fix for the pattern" in system_prompt(full)
    # The fix step shows the rows counted by code, and the rule, between the notes and the fix.
    blobs = full.ws.blobs()
    packs = [blobs[c["prompt"]] for c in full.ws.read("llm_calls") if c["role"] == "trainer" and " fix " in c["purpose"]]
    shown = [p for p in packs if "The rows below are code's" in p]
    assert shown and all("Leave one-offs" in p and "a fix could turn right" in p for p in shown)
    t = TrainerTools(full, runs, set(), "t")
    listed = [o for o in (t.errors({"field": f}, "") for f in full.ds.fields) if "stable errors for" in o and "\n" in o]
    assert listed and all(" · differs: " in o for o in listed)                              # every error row names its pattern
    d = TrainerTools(dyn, dyn.runner.ensure(dyn.working(), dyn.train.case_ids, 2), set(), "t")
    assert not any(" · differs: " in d.errors({"field": f}, "") for f in dyn.ds.fields)
    notes = full.ws.read("notes")
    assert notes and all(n["patterns"] and all(p in audit.PATTERNS for p, _ in n["patterns"]) for n in notes)
    fixes = [e for e in full.ws.read("experiments") if e["kind"] == "fix"]
    assert fixes and all(isinstance(e["one_offs"], list) and isinstance(e["patterns"], list) for e in fixes)
    assert all(e.get("one_offs") is None for e in dyn.ws.read("experiments"))


def test_the_section_pools_instances_and_points_at_the_same_pattern_in_other_fields(full):
    ctx = full
    f = ctx.ds.fields[0]
    notes = [note(1, "c1", "INV-20968", "INV-2O968", field=f), note(2, "c2", "INV-20411", "INV-2041l", field=f)]
    lines = "\n".join(_generalise_section(ctx, notes, [f], set()))
    assert f"`{f}` · letter_for_digit" in lines and "2 case(s), 2 a fix could turn right" in lines and "O→0 ×1" in lines and "l→1 ×1" in lines
    assert "fewer than 2 cases" in lines and "not a question for the senior" in lines
    assert _generalise_section(ctx, [], [f], set()) == []                                  # no open note: no section
    assert "characters_differ" not in SPECIFIC                                             # two other digits is what a wrong label looks like
    t = TrainerTools(ctx, ctx.runner.ensure(ctx.working(), ctx.train.case_ids, 2), reserve(ctx), "t-pat")
    out = t.patterns({}, "")
    assert out.startswith("- `") or out.startswith("no open notes")
    with pytest.raises(ValueError):
        t.patterns({"field": "no_such_field"}, "")


def test_leaving_a_single_open_error_is_the_rule_and_is_not_sent_to_the_senior(full, dyn):
    ctx = full
    keep = ctx.ws.state("judged", {})
    ctx.ws.save_state("judged", {})
    f = ctx.ds.fields[0]
    no_edit = "<form>\nclaim: nothing to fix\ndoubt: none\n</form>\n<edits>\n</edits>"
    one = [note(1, ctx.train.case_ids[0], "INV-20411", "INV-2041l", field=f)]
    two = one + [note(2, ctx.train.case_ids[1], "USD", "EUR", cause="other", field=f)]
    assert judged_alone(ctx, no_edit, "fix", [f], one, False, 3) == []                    # a one-off: nobody is asked
    assert judged_alone(ctx, no_edit, "fix", [f], [], False, 3) == []                     # no open note at all
    said = judged_alone(ctx, no_edit, "fix", [f], two, False, 3)
    assert len(said) == 1 and f"makes no edit for `{f}`" in said[0]                       # two open errors: still a judgement
    ctx.ws.save_state("judged", keep)
    # A flow without the rule asks as before.
    kd = dyn.ws.state("judged", {})
    dyn.ws.save_state("judged", {})
    assert len(judged_alone(dyn, no_edit, "fix", [f], one, False, 3)) == 1
    dyn.ws.save_state("judged", kd)


def test_the_senior_is_told_to_direct_the_pattern_and_never_a_single_case(full):
    from amls.trainer import skill
    text = skill("senior_consult_role")
    assert "Direct the pattern, never the patch" in text and "One case is a one-off" in text and 'tool="patterns"' in text
    consults = full.ws.read("consults")
    blobs = full.ws.blobs()
    mine = [c for c in full.ws.read("llm_calls") if c["purpose"].startswith(f"senior consult {consults[0]['id']}")]
    assert mine and all("Direct the pattern, never the patch" in blobs[c["system"]] and 'tool="patterns"' in blobs[c["system"]] for c in mine)


def test_the_report_reads_what_is_open_as_one_off_open_or_labels_in_doubt(full):
    st = report._pattern_stats(full, full.ws.read("experiments"))
    assert st["rule_on"] and st["low_bar"] == 2 and st["rows"]
    for r in st["rows"]:
        assert r["turned_right"] + r["still_open"] <= r["cases"] + r["still_open"] and r["pattern"] in audit.PATTERNS
        if not r["still_open"]:
            assert r["reading"] == "all turned right"
        elif not r["open_fixable"]:
            assert r["reading"] == "left as labels in doubt"
        elif r["open_fixable"] < 2:
            assert r["reading"].startswith("one-off")
        else:
            assert r["reading"].startswith("open:")
    md = report.markdown(full, report.summary(full), None)
    assert "## Patterns behind the errors" in md and "Reading of what is open" in md


def test_the_instructions_name_no_pattern_that_a_test_problem_contains(full):
    """The first wording of this step used a pattern planted in the invoices problem as its example. A run on that
    problem then cannot show whether the trainer generalised or was told. The agents' pages describe the step without
    an example taken from a problem; the instances a trainer sees are the ones code counted in its own notes."""
    from amls.trainer import skill
    pages = [skill(n) for n in ("trainer_role", "trainer_consult", "trainer_graph", "senior_consult_role")]
    f = full.ds.fields[0]
    pages.append("\n".join(_generalise_section(full, [note(1, "c1", "ab", "ba", field=f), note(2, "c2", "cd", "dc", field=f)], [f], set())))
    for text in pages:
        for leak in ("printed for", "O→0", "l→1", "B→8", "letter that is commonly", "run of digits"):
            assert leak not in text, leak
    assert "Write the fix for the pattern" in pages[0] and "what the instances share" in pages[-1]


@pytest.mark.skipif(not graph.available(), reason="the graph database package is not installed")
def test_the_graph_joins_notes_and_causes_to_patterns(full):
    ctx = full
    notes = ctx.ws.read("notes")
    want = {(n["id"], p) for n in notes for p, _ in audit.note_patterns(n)}
    _, rows = graph.run(ctx, "MATCH (n:Note)-[:MATCHES]->(p:Pattern) RETURN n.id, p.id")
    assert {(a, b) for a, b in rows} == want
    _, pats = graph.run(ctx, "MATCH (p:Pattern) RETURN p.id")
    assert {p for p, in pats} == set(audit.PATTERNS)
    _, has = graph.run(ctx, "MATCH (c:Cause)-[h:HAS_PATTERN]->(p:Pattern) WHERE NOT c.id CONTAINS '/' RETURN sum(h.n)")
    assert has[0][0] == len(want)
    top = max(graph.error_fix_matrix(ctx), key=lambda r: r["tried"])
    assert "Patterns those causes share" in graph.playbook(ctx, error=top["error_type"]) or "pattern:" in graph.playbook(ctx, error=top["error_type"])
    assert "Pattern" in graph._TRANSFER_NODES and "HAS_PATTERN" in graph._TRANSFER_RELS and "MATCHES" not in graph._TRANSFER_RELS
