"""The hard rules, tested where they are enforced: lint, tools, the senior's operations."""
import pytest

from amls import kb as kbmod, loop, senior, verify
from amls.bundle import Bundle, apply_edits, lint
from amls.context import Context
from amls.dataset import AccessError
from amls.protocol import parse_calls, parse_edits, parse_form, parse_ops
from amls.trainer import TrainerTools


def _cand(ctx, edits):
    return apply_edits(ctx.working(), edits, "E-TEST", ctx.train, ctx.ledger)


def _lint(ctx, b):
    return lint(b, ctx.train, ctx.ledger, ctx.approved_keys)


# ---- the trainer never extracts: lint -------------------------------------------------

def test_lint_rejects_a_case_identifier(fresh):
    case = fresh.train.case_ids[0]
    b, _, _ = _cand(fresh, [{"op": "set_card", "field": "total_amount", "sections": {"known_cases": f"For {case} the total is 5000."}}])
    assert any("case identifier" in v for v in _lint(fresh, b))


@pytest.mark.parametrize("text, what", [("Carried over unchanged from E-0003.", "an experiment identifier"),
                                        ("As lesson K-0012 says, copy the total as printed.", "a knowledge-base identifier")])
def test_lint_rejects_an_identifier_of_the_record(fresh, text, what):
    """An experiment number in a card note reached 73 extractor prompts in one real run: the lint looked for case
    identifiers only, while verify looks for all three."""
    b, _, _ = _cand(fresh, [{"op": "set_card", "field": "total_amount", "sections": {"limits": text}}])
    found = _lint(fresh, b)
    assert any(what in v and "card total_amount" in v for v in found)
    assert not any("case identifier" in v for v in found)


def test_lint_and_verify_look_for_the_same_identifiers():
    from amls.bundle import ANY_IDENTIFIER, IDENTIFIERS
    for sample in ("c0042", "E-0003", "K-0012"):
        assert ANY_IDENTIFIER.search(f"see {sample} here") and sum(bool(rx.search(sample)) for _, rx, _ in IDENTIFIERS) == 1
    assert not ANY_IDENTIFIER.search("order E-12, part K-5 and code c12 are ordinary text")


def test_lint_rejects_a_list_of_answers(fresh):
    answers = [fresh.train.labels(c)["quote_number"] for c in fresh.train.case_ids[:6]]
    b, _, _ = _cand(fresh, [{"op": "set_card", "field": "quote_number", "sections": {"known_cases": "One of: " + ", ".join(answers)}}])
    assert any("list of answers" in v for v in _lint(fresh, b))


def test_lint_allows_a_worked_example(fresh):
    one = fresh.train.labels(fresh.train.case_ids[0])["quote_number"]
    b, _, _ = _cand(fresh, [{"op": "set_card", "field": "quote_number", "sections": {"definition": f"The quote number, e.g. {one}."}}])
    assert _lint(fresh, b) == []


def test_lint_rejects_memory_keyed_on_a_case_unique_value(fresh):
    lab = fresh.train.labels(fresh.train.case_ids[0])
    b, _, _ = _cand(fresh, [{"op": "add_memory", "key_field": "quote_number", "key": lab["quote_number"],
                             "field": "total_amount", "value": lab["total_amount"], "when": "always"}])
    assert any("not on the approved list" in v for v in _lint(fresh, b))


def test_lint_rejects_memory_without_two_agreeing_cases(fresh):
    lab = fresh.train.labels(fresh.train.case_ids[0])
    b, _, _ = _cand(fresh, [{"op": "add_memory", "key_field": "supplier_name", "key": lab["supplier_name"],
                             "field": "total_amount", "value": lab["total_amount"], "when": "always"}])
    assert any("evidence bar" in v for v in _lint(fresh, b))


def _common_key(ctx, field="supplier_name"):
    from collections import Counter
    return Counter(ctx.train.labels(c)[field] for c in ctx.train.case_ids).most_common(1)[0]


def test_memory_can_hold_a_keyed_rule_and_the_extractor_is_shown_it(fresh):
    from amls.extractor import build_prompts
    key, n = _common_key(fresh)
    assert n >= 3
    b, applied, problems = _cand(fresh, [{"op": "add_memory", "key_field": "supplier_name", "key": key, "field": "quote_number",
                                          "rule": "Write the number without its prefix."}])
    assert not problems and _lint(fresh, b) == []
    case = next(c for c in fresh.train.case_ids if fresh.train.labels(c)["supplier_name"] == key)
    _, user, loaded, _ = build_prompts(b, fresh.train.docs(case))
    if loaded:        # the key is printed in this case's documents
        assert "Write the number without its prefix." in user and "overrides the general rule" in user


def test_a_keyed_rule_needs_a_recurring_key_and_may_not_hold_an_answer(fresh):
    from collections import Counter
    counts = Counter(fresh.train.labels(c)["supplier_name"] for c in fresh.train.case_ids)
    rare = [k for k, n in counts.items() if n < 3]
    key, _ = _common_key(fresh)
    lab = next(fresh.train.labels(c) for c in fresh.train.case_ids if fresh.train.labels(c)["supplier_name"] == key)
    if rare:
        b, _, _ = _cand(fresh, [{"op": "add_memory", "key_field": "supplier_name", "key": rare[0], "field": "quote_number", "rule": "Drop the prefix."}])
        assert any("keyed rule needs its key" in v for v in _lint(fresh, b))
    b, _, _ = _cand(fresh, [{"op": "add_memory", "key_field": "supplier_name", "key": key, "field": "quote_number",
                             "rule": f"The answer is {lab['quote_number']}."}])
    assert any("answer to a single training case" in v for v in _lint(fresh, b))
    b, _, problems = _cand(fresh, [{"op": "add_memory", "key_field": "supplier_name", "key": key, "field": "quote_number",
                                    "value": "x", "rule": "Drop the prefix."}])
    assert any("not both" in p for p in problems)


def test_a_bundle_without_keyed_rules_keeps_its_identity(fresh):
    b, _, _ = _cand(fresh, [{"op": "learn_mapping", "key_field": "supplier_name", "field": "supplier_code", "when": "always"}])
    assert all("rule" not in m for m in b.d["memory"])


def test_learn_mapping_builds_entries_from_training_labels_only(fresh):
    b, applied, problems = _cand(fresh, [{"op": "learn_mapping", "key_field": "supplier_name", "field": "supplier_code", "when": "always"}])
    assert b.d["memory"] and not problems and _lint(fresh, b) == []
    train_codes = {fresh.train.labels(c)["supplier_code"] for c in fresh.train.case_ids}
    assert {m["value"] for m in b.d["memory"]} <= train_codes
    held = {fresh.ds.labels(c)["supplier_name"] for c in fresh.ds.splits["val"] + fresh.ds.splits["test"]}
    seen = {fresh.train.labels(c)["supplier_name"] for c in fresh.train.case_ids}
    assert not ({m["key"] for m in b.d["memory"]} & (held - seen))     # nothing learned from validation or test


def test_lint_rejects_a_tool_whose_own_test_fails(fresh):
    tool = {"op": "add_tool", "name": "strip", "kind": "post", "field": "total_amount",
            "code": "def run(value):\n    return value.replace(',', '')\n", "tests": [["1,200.00", "1200"]]}
    b, _, _ = _cand(fresh, [tool])
    assert any("test failed" in v for v in _lint(fresh, b))
    tool["tests"] = [["1,200.00", "1200.00"]]
    b, _, _ = _cand(fresh, [tool])
    assert _lint(fresh, b) == []


def test_lint_rejects_an_unsafe_tool_and_a_tool_without_tests(fresh):
    b, _, _ = _cand(fresh, [{"op": "add_tool", "name": "t", "kind": "post", "field": "currency",
                             "code": "import os\ndef run(value):\n    return os.getcwd()\n", "tests": []}])
    v = _lint(fresh, b)
    assert any("not allowed" in x for x in v) and any("no tests" in x for x in v)


def test_lint_enforces_the_length_budget(fresh):
    b, _, _ = _cand(fresh, [{"op": "set_card", "field": "currency", "sections": {"how_to_get": "step. " * 400}}])
    assert any("over the budget" in v for v in _lint(fresh, b))


def test_the_empty_bundle_holds_no_task_knowledge(fresh):
    b = fresh.working()
    assert b.version == "v000" and not b.d["tools"] and not b.d["memory"]
    assert "(no description yet)" in b.render_system()


def test_the_extractor_prompt_never_contains_labels_it_was_not_given(fresh):
    from amls.extractor import build_prompts
    case = fresh.train.case_ids[0]
    system, user, memory, _ = build_prompts(fresh.working(), fresh.ds.docs(case))
    code = fresh.train.labels(case)["supplier_code"]       # appears in no document
    assert code not in system + user and not memory


# ---- the trainer's tools ------------------------------------------------------------------

def _tools(ctx, held=()):
    loop.round0(ctx)
    runs = ctx.runner.ensure(ctx.working(), ctx.train.case_ids, 2)
    return TrainerTools(ctx, runs, set(held), "test")


def test_trainer_tools_refuse_validation_test_and_held_back_cases(fresh):
    held = fresh.train.case_ids[0]
    t = _tools(fresh, [held])
    with pytest.raises(AccessError):
        t.case({"id": fresh.ds.splits["val"][0]}, "")
    with pytest.raises(AccessError):
        t.transcript({"case": fresh.ds.splits["test"][0], "field": "currency"}, "")
    with pytest.raises(PermissionError):
        t.case({"id": held}, "")
    assert held not in t.errors({"field": "quote_date"}, "")
    assert "label" in t.case({"id": fresh.train.case_ids[1]}, "")


def test_knowledge_base_tools_are_silent_when_the_base_is_off(problem, tmp_path):
    ctx = loop.init(str(problem), str(tmp_path / "off"), backend="sim", flow="classic", kb="off")
    t = _tools(ctx)
    assert "off" in t.kb_search({"text": "date format"}, "")
    assert not t.kb_listed


# ---- the protocol ---------------------------------------------------------------------------

def test_protocol_parses_calls_edits_and_form():
    text = '''<call tool="case" id="c0012"/> <call tool="crosstab" key="a" field="b"/>
<form>
claim: dates need a normaliser
prediction_fixed: 12
kb_used: K-0003, K-0007
</form>
<edits>
<edit op="set_card" field="quote_date"><definition>The date.</definition><format>YYYY-MM-DD</format></edit>
<edit op="add_tool" name="iso" kind="post" field="quote_date">
<code>
def run(value):
    return value if "<" not in value else value
</code>
<tests>[["a", "a"]]</tests>
</edit>
<edit op="learn_mapping" key_field="supplier_name" field="supplier_code" when="always"/>
</edits>'''
    assert [c["tool"] for c in parse_calls(text)] == ["case", "crosstab"]
    assert parse_form(text)["prediction_fixed"] == "12"
    e = parse_edits(text)
    assert [x["op"] for x in e] == ["set_card", "add_tool", "learn_mapping"]
    assert e[0]["sections"] == {"definition": "The date.", "format": "YYYY-MM-DD"}
    assert e[1]["tests"] == [["a", "a"]] and "def run" in e[1]["code"]


def test_protocol_parses_knowledge_operations():
    ops = parse_ops('''<kb_ops><op type="add" kind="data" scope="domain"><applies_when>x</applies_when>
<statement>s</statement><general>g</general><evidence>E-0001</evidence>
<check type="label_regex" field="quote_date" regex="^\\d{4}-\\d{2}-\\d{2}$" min_rate="0.9"/></op>
<op type="retire" id="K-0002"><reason>superseded</reason></op></kb_ops>''')
    assert ops[0]["check"]["type"] == "label_regex" and ops[0]["evidence"] == "E-0001" and ops[1]["reason"] == "superseded"


# ---- the knowledge base ------------------------------------------------------------------------

def test_knowledge_item_survives_a_round_trip_through_markdown():
    it = {"id": "K-0001", "kind": "data", "scope": "domain", "status": "candidate", "tried": 2, "worked": 1,
          "worked_fields": ["a"], "created_round": 1, "evidence": ["E-0001", "E-0002"], "supersedes": [],
          "check": {"type": "label_regex", "field": "quote_date", "regex": "^x: y$"},
          "check_result": {"passed": True, "detail": "3 of 3"}, "applies_when": "a: b", "statement": "line one\nline two",
          "general": "the general form"}
    back = kbmod.md_to_item(kbmod.item_to_md(it))
    for k, v in it.items():
        assert back[k] == v, k


def test_checks_are_run_by_code(fresh):
    ok = kbmod.run_check({"type": "label_regex", "field": "quote_date", "regex": r"\d{4}-\d{2}-\d{2}", "min_rate": "0.9"}, fresh.train, fresh.ledger, [])
    bad = kbmod.run_check({"type": "label_regex", "field": "quote_date", "regex": r"\d{2}/\d{2}/\d{4}", "min_rate": "0.9"}, fresh.train, fresh.ledger, [])
    mapping = kbmod.run_check({"type": "mapping", "key_field": "supplier_name", "field": "supplier_code", "min_consistency": "0.8"}, fresh.train, fresh.ledger, [])
    unknown = kbmod.run_check({"type": "vibes"}, fresh.train, fresh.ledger, [])
    assert ok["passed"] and not bad["passed"] and mapping["passed"] and not unknown["passed"]


def test_senior_operations_are_validated_by_code(finished):
    ctx = finished
    exp = ctx.ws.read("experiments")[0]["id"]
    base = {"type": "add", "kind": "data", "scope": "problem", "applies_when": "a", "statement": "s"}
    res = senior.apply_ops(ctx, [
        {**base, "evidence": "E-9999"},                                                   # evidence does not exist
        {**base, "evidence": exp, "check": {"type": "label_regex", "field": "quote_date", "regex": "nope", "min_rate": "0.9"}},   # check fails
        {**base, "evidence": exp, "scope": "universal", "general": "Always check quote_date first."},                          # problem words
        {**base, "evidence": exp, "kind": "vibes"},                                        # unknown kind
        {**base, "evidence": exp, "check": {"type": "label_regex", "field": "quote_date", "regex": r"\d{4}-\d{2}-\d{2}", "min_rate": "0.9"}},
    ], round_no=99)
    assert [r["ok"] for r in res] == [False, False, False, False, True]
    assert "do not exist" in res[0]["reason"] and "check failed" in res[1]["reason"] and "own words" in res[2]["reason"]


def test_transferred_lessons_arrive_as_unverified_hypotheses(finished, problem, tmp_path):
    # "general": what comes from another problem. The source here is the same problem, used as a stand-in for one.
    ctx = loop.init(str(problem), str(tmp_path / "b"), backend="sim", flow="classic", kb_from=str(finished.ws.root), kb_carry="general")
    items = ctx.kb.items()
    assert items and all(i["status"] == "unverified" and i["tried"] == 0 and i["origin"]["problem"] == "quotes" for i in items)
    assert not [i for i in items if i["scope"] == "problem"]
    # only the general form crosses over, and it carries none of the source problem's field names
    assert all(not any(f in i["statement"] for f in finished.ds.fields) for i in items)


# ---- the whole loop ---------------------------------------------------------------------------------

def test_a_finished_run_passes_every_verification_check(finished):
    results = verify.run(finished)
    assert all(ok for _, ok, _ in results), [n for n, ok, _ in results if not ok]


def test_a_finished_run_contains_a_repair_and_its_record(finished):
    repaired = [e for e in finished.ws.read("experiments") if e.get("repair")]
    assert repaired, "the simulated trainer words one fix loosely enough to damage another field"
    e = repaired[0]
    assert e["first_attempt"]["lost_fields"] and e["repair"]["outcome"] == "accepted after repair" and e["verdict"] == "accepted"
    assert any(a.startswith("repair: ") for a in e["applied"])


def test_accuracy_rises_and_the_gate_rejects_harmful_changes(finished):
    seals = finished.ws.read("seals")
    assert seals[-1]["val_raw"] > seals[0]["val_raw"] + 0.3
    exps = finished.ws.read("experiments")
    rejected = [e for e in exps if e["verdict"] == "rejected"]
    assert rejected and all(e["new_version"] is None for e in rejected)
    assert all(e["result"]["target_gain"] >= e["result"]["threshold"] for e in exps if e["verdict"] == "accepted")


def test_the_shipped_bundle_only_changes_when_beaten(finished):
    events = [e for e in finished.ws.read("events") if e["type"] == "sealed"]
    for e in events:
        if e["data"]["champion_decision"] == "promoted":
            assert e["data"]["val_cells_vs_champion"] > e["data"]["val_noise_cells"]


def test_planted_wrong_labels_are_flagged_and_not_fitted(finished):
    from amls.report import truth_audit
    t = truth_audit(finished)
    assert t["flag_precision"] >= 0.8                       # what code flags is mostly a planted problem
    assert t["corrupt_reproduced"] <= 0.1 * max(1, t["corrupt_cells"])   # the bundle does not reproduce wrong labels


def test_a_run_resumes_from_its_records(problem, tmp_path):
    ctx = loop.init(str(problem), str(tmp_path / "r"), backend="sim", flow="classic", steps_per_round=2)
    loop.run_round(ctx)
    calls_before = len(ctx.ws.read("llm_calls"))
    again = Context.open(tmp_path / "r")                    # a new process: nothing in memory
    assert again.working().version == ctx.working().version
    again.runner.ensure(again.working(), again.ds.splits["train"], 2)
    assert len(again.ws.read("llm_calls")) == calls_before  # stored runs are reused, not repeated
    loop.run_round(again)
    assert again.ws.state("round")["n"] == 2 and again.ws.verify_chain()[0]


def test_budget_cap_stops_spending(problem, tmp_path):
    from amls.llm import BudgetExceeded
    ctx = loop.init(str(problem), str(tmp_path / "c"), backend="sim", flow="classic", budget_usd=0.0)
    with pytest.raises(BudgetExceeded):
        loop.round0(ctx)


def test_planted_errors_are_caught_and_never_applied(finished):
    before = finished.ws.state("pointers")
    for kind in ("leak", "answers", "caseid", "unsafe_tool"):
        r = loop.probe(finished, kind, "total_amount")
        assert r["caught_by"].startswith("lint") and r["result"] is None
    r = loop.probe(finished, "harm", "quote_date", "Guess. {harm:quote_date}")
    assert r["caught_by"].startswith("the gate") and r["result"]["target_gain"] < 0
    assert finished.ws.state("pointers") == before


def _prop(kind, targets, edits, held_out=()):
    return {"kind": kind, "targets": targets, "visible": [], "held_out": list(held_out), "diagnosis": "", "form": {},
            "prediction": {"fixed": 10, "broken": 0}, "edits": edits, "note": "", "kb_used": [], "kb_listed": [], "kb_opened": [],
            "tool_calls": [], "turns": 1, "call_ids": [], "cost": 0.0, "has_edits_tag": True, "kb_arm": "off"}


def test_a_whole_bundle_proposal_that_damages_one_field_is_repaired_not_thrown_away(fresh):
    """The first step helps most fields and hurts one. The trainer is shown the damage and repairs it; the gate is unchanged."""
    ctx = fresh
    loop.round0(ctx)
    base = ctx.working()
    runs = ctx.runner.ensure(base, ctx.train.case_ids, 2)
    good = [{"op": "set_card", "field": f, "sections": {"how_to_get": "Apply {cap:format:date}."}} for f in ("quote_date", "valid_until")]
    bad = [{"op": "set_card", "field": "quote_date", "sections": {"limits": "Copy as printed. {harm:supplier_name}"}}]
    rec, working, _ = loop.test_proposal(ctx, 1, _prop("bootstrap", list(ctx.ds.fields), good + bad), base, runs)
    assert "supplier_name lost" in rec["first_attempt"]["reasons"][0] and rec["first_attempt"]["lost_fields"] == ["supplier_name"]
    assert rec["repair"]["outcome"] == "accepted after repair" and rec["verdict"] == "accepted"
    assert "harm" not in working.d["cards"]["quote_date"]["limits"] and "cap:format:date" in working.d["cards"]["quote_date"]["how_to_get"]
    assert rec["result"]["per_field"]["supplier_name"]["gain"] > -2


def test_a_field_fix_that_damages_another_field_may_repair_that_field_too(fresh):
    """A single-field step may not touch other fields, until the gate measures damage there: then the repair may."""
    ctx = fresh
    loop.round0(ctx)
    base = ctx.working()
    runs = ctx.runner.ensure(base, ctx.train.case_ids, 2)
    edits = [{"op": "set_card", "field": "quote_date", "sections": {"how_to_get": "Apply {cap:format:date}."}},
             {"op": "set_card", "field": "supplier_name", "sections": {"limits": "As printed. {harm:supplier_name}"}}]
    # The damaging sentence sits in the damaged field's own card, where a plain fix of quote_date could never reach it.
    rec, working, _ = loop.test_proposal(ctx, 1, _prop("fix", ["quote_date"], edits), base, runs)
    assert rec["repair"]["scope"] == ["quote_date", "supplier_name"] and sorted(rec["targets_tested"]) == ["quote_date", "supplier_name"]
    assert rec["verdict"] == "accepted" and any(a.startswith("repair: card supplier_name") for a in rec["applied"])
    assert "harm" not in working.d["cards"]["supplier_name"]["limits"]


def test_without_repair_the_same_proposal_is_rejected_and_the_gate_rule_is_the_same(fresh):
    ctx = fresh
    loop.round0(ctx)
    base = ctx.working()
    runs = ctx.runner.ensure(base, ctx.train.case_ids, 2)
    edits = [{"op": "set_card", "field": "quote_date", "sections": {"how_to_get": "Apply {cap:format:date}.",
                                                                    "limits": "Copy as printed. {harm:supplier_name}"}}]
    rec, working, _ = loop.test_proposal(ctx, 1, _prop("fix", ["quote_date"], edits), base, runs, allow_repair=False)
    assert rec["verdict"] == "rejected" and "another field supplier_name lost" in rec["reasons"][0]
    assert working.version == base.version and "repair" not in rec


def test_tools_may_parse_dates_with_strptime():
    from amls.sandbox import check_code, run_tools
    code = "from datetime import datetime\ndef run(value):\n    return datetime.strptime(value, '%d %B %Y').strftime('%d/%m/%Y')\n"
    assert check_code(code) == []
    assert run_tools({"t": code}, [{"tool": "t", "args": ["7 September 2026"]}]) == [{"ok": True, "value": "07/09/2026"}]
    assert check_code("import time\ndef run(value):\n    return value\n")   # the tool's own source still may not import it


def test_cited_knowledge_items_are_read_even_with_prose_around_them():
    from amls.trainer import _finish

    class T:
        opened_cases, kb_listed, kb_opened, consult, skills_used = set(), [], [], None, []

    text = "<form>\nclaim: x\nprediction_fixed: 3\nkb_used: K-0001 (by analogy), and K-0012\n</form><edits></edits>"
    out = _finish(None, {"text": text, "tool_log": [], "turns": 1, "call_ids": [], "cost": 0}, T(), "fix", ["a"], [], set())
    assert out["kb_used"] == ["K-0001", "K-0012"] and out["prediction"]["fixed"] == 3


def test_protocol_reads_attributes_that_contain_a_greater_than_sign():
    text = '<call tool="check" type="experiments" op=">=" min_accept_rate="0.6" min_n="2"/><call tool="card" field="a"/>'
    calls = parse_calls(text)
    assert [c["tool"] for c in calls] == ["check", "card"] and calls[0]["attrs"]["op"] == ">=" and calls[0]["attrs"]["min_n"] == "2"
    ops = parse_ops('<kb_ops><op type="add" kind="fixing" scope="problem"><statement>s</statement>'
                    '<check type="experiments" fix_type="tool" op="<=" min_accept_rate="0.2" min_n="3"/></op></kb_ops>')
    assert ops[0]["check"] == {"type": "experiments", "fix_type": "tool", "op": "<=", "min_accept_rate": "0.2", "min_n": "3"}


def test_protocol_accepts_the_invoke_spelling_of_a_tool_call():
    calls = parse_calls('<invoke name="label_profile" field="payment_terms"/>\n<invoke name="errors" field="currency"/>')
    assert [(c["tool"], c["attrs"]) for c in calls] == [("label_profile", {"field": "payment_terms"}), ("errors", {"field": "currency"})]


def test_an_unparseable_reply_gets_one_more_turn_instead_of_ending_the_step():
    from amls.protocol import run_agent

    class FakeLLM:
        replies = ["I will think about it.", '<call tool="echo" text="hi"/>', "<edits></edits>"]
        prompts = []

        def complete(self, role, system, prompt, purpose, sim_meta=None):
            self.prompts.append(prompt)
            return type("R", (), {"text": self.replies[len(self.prompts) - 1], "call_id": "L", "cost": 0.0})()

    llm = FakeLLM()
    out = run_agent(llm, "trainer", "sys", "start", {"echo": lambda a, b: a["text"]}, "edits", "test", max_turns=5)
    assert out["turns"] == 3 and "<edits>" in out["text"]
    assert "nothing was done" in llm.prompts[1] and "hi" in llm.prompts[2]


def test_the_verifier_catches_a_real_leak_of_validation_content(problem, tmp_path):
    """Plant a validation document in a trainer prompt after the fact: the audit must notice."""
    ctx = loop.init(str(problem), str(tmp_path / "leak"), backend="sim", flow="classic", steps_per_round=1)
    loop.run_round(ctx)
    assert all(ok for _, ok, _ in verify.run(ctx))
    val_case = ctx.ds.splits["val"][0]
    leaked = ctx.ds.docs(val_case)[0]["text"]
    ctx.ws.append("llm_calls", {"id": "L-9999", "role": "trainer", "model": "x", "purpose": "planted", "backend": "sim",
                                "system": ctx.ws.put_blob("sys"), "prompt": ctx.ws.put_blob("look at this:\n" + leaked),
                                "reply": ctx.ws.put_blob("ok"), "cost": 0.0, "input_tokens": 0, "output_tokens": 0, "seconds": 0})
    failed = [n for n, ok, _ in verify.run(Context.open(tmp_path / "leak")) if not ok]
    assert failed == ["No trainer or senior prompt contains validation or test content"]


def test_a_usage_limit_is_recognised_and_not_retried():
    from amls.llm import _is_usage_limit
    assert _is_usage_limit("You've hit your 5-hour limit · resets 8:10pm (UTC)")
    assert _is_usage_limit("usage limit reached") and _is_usage_limit("quota exceeded")
    assert not _is_usage_limit("JSONDecodeError: Expecting value") and not _is_usage_limit("the card is over its length limit")


def test_an_interrupted_experiment_leaves_a_record_and_the_run_resumes(fresh):
    from amls.llm import BudgetExceeded
    ctx = fresh
    loop.round0(ctx)
    base = ctx.working()
    runs = ctx.runner.ensure(base, ctx.train.case_ids, 2)
    edits = [{"op": "set_card", "field": "quote_date", "sections": {"how_to_get": "Apply {cap:format:date}."}}]
    cap, ctx.llm.budget = ctx.llm.budget, ctx.llm.spent      # the next model call hits the cap
    with pytest.raises(BudgetExceeded):
        loop.test_proposal(ctx, 1, _prop("fix", ["quote_date"], edits), base, runs)
    last = ctx.ws.read("experiments")[-1]
    assert last["verdict"] == "interrupted" and last["result"] is None and "BudgetExceeded" in last["reasons"][0]
    assert ctx.ws.state("pointers")["working"] == base.version
    ctx.llm.budget = cap
    rec, working, _ = loop.test_proposal(ctx, 1, _prop("fix", ["quote_date"], edits), base, runs)
    assert rec["verdict"] == "accepted" and rec["id"] != last["id"]


def test_the_command_line_stops_cleanly_when_usage_runs_out(problem, tmp_path, capsys):
    from amls import cli
    ws = str(tmp_path / "w")
    loop.init(str(problem), ws, backend="sim", flow="classic", budget_usd=0.0)
    with pytest.raises(SystemExit) as stop:
        cli.main(["run", "--workspace", ws, "--rounds", "1"])
    assert stop.value.code == 3 and "STOPPED" in capsys.readouterr().out
    from amls.context import Context
    assert Context.open(ws).ws.read("events")[-1]["type"] == "run_stopped"


def test_a_run_cut_off_before_its_locked_test_takes_the_test_and_no_new_round(problem, tmp_path, capsys, monkeypatch):
    """One real run had ended its rounds and was cut off during its locked test. Started again, it began a new round:
    only the round counter was read. The run now remembers that it owes a test."""
    from amls import cli
    from amls.context import Context
    ws = str(tmp_path / "w")
    loop.init(str(problem), ws, backend="sim", flow="classic", steps_per_round=4)
    real = loop.final_test

    def cut(ctx):
        raise RuntimeError("the machine stopped")
    monkeypatch.setattr(loop, "final_test", cut)
    with pytest.raises(RuntimeError):
        cli.main(["run", "--workspace", ws, "--rounds", "10", "--test"])
    before = Context.open(ws)
    made = before.ws.state("round")["n"]
    owed = before.ws.state("pending_test")
    assert 0 < made < 10 and owed["round"] == made and not before.ws.read("tests")

    monkeypatch.setattr(loop, "final_test", real)
    capsys.readouterr()
    cli.main(["run", "--workspace", ws, "--rounds", str(10 - made), "--test"])     # what a restart script would ask for
    out = capsys.readouterr().out
    after = Context.open(ws)
    assert "no new round" in out and "locked test (use 1)" in out
    assert after.ws.state("round")["n"] == made and len(after.ws.read("tests")) == 1
    assert sum(1 for e in after.ws.read("events") if e["type"] == "round_started") == made
    assert any(e["type"] == "rounds_not_resumed" for e in after.ws.read("events")) and after.ws.state("pending_test") == {}

    cli.main(["run", "--workspace", ws, "--rounds", "1"])       # asked for after the test, a further round is a choice
    assert Context.open(ws).ws.state("round")["n"] == made + 1


def test_the_third_problem_generates_and_runs_end_to_end(tmp_path):
    """The claims problem has its own generator. The machinery must run on it unchanged."""
    from amls import datagen, verify
    s = datagen.generate("claims", tmp_path / "claims", n_train=40, n_val=20, n_test=20)
    assert s["fields"] == 11 and s["planted"]["corrupt"] > 0 and s["planted"]["unseen_key"] > 0
    ctx = loop.init(str(tmp_path / "claims"), str(tmp_path / "w"), backend="sim", flow="classic", steps_per_round=4)
    assert ctx.approved_keys == ["adjuster_name"] and "adjuster_code" in ctx.ledger["mapped_fields"]
    loop.round0(ctx)
    for _ in range(2):
        loop.run_round(ctx)
    seals = ctx.ws.read("seals")
    assert seals[-1]["val_raw"] > seals[0]["val_raw"] + 0.1
    assert all(ok for _, ok, _ in verify.run(ctx))
