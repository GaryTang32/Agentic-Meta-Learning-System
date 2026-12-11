"""The merged design: the blueprint's learning method inside the editable loop, and the noisy problem."""
import json

import pytest

from amls import audit, datagen, flow as flowmod, loop, verify
from amls.bundle import Bundle, apply_edits, lint
from amls.consult import Consult
from amls.context import Context
from amls.extractor import build_prompts
from amls.trainer import TrainerTools, evidence_bar, in_scope, reserve, system_prompt
from amls.util import read_jsonl
from conftest import offering


# ---- the noisy problem ------------------------------------------------------------------------------------

@pytest.fixture(scope="session")
def invoices(tmp_path_factory):
    root = tmp_path_factory.mktemp("inv")
    return {lvl: (root / lvl, datagen.generate("invoices", root / lvl, seed=7, n_train=40, n_val=20, n_test=20, noise=lvl))
            for lvl in ("low", "medium", "high")}


def test_noise_rises_by_level_while_the_cases_stay_the_same(invoices):
    wrong = {}
    for lvl, (root, summary) in invoices.items():
        rows = read_jsonl(root / "sealed" / "truth.jsonl")
        wrong[lvl] = sum(1 for r in rows for c in r["cells"].values() if c["label"] != c["truth"])
        assert summary["fields"] == 12
    assert wrong["low"] < wrong["medium"] < wrong["high"]
    low = {r["case_id"]: r for r in read_jsonl(invoices["low"][0] / "sealed" / "truth.jsonl")}
    high = {r["case_id"]: r for r in read_jsonl(invoices["high"][0] / "sealed" / "truth.jsonl")}
    assert all(low[c]["cells"]["net_amount"]["truth"] == high[c]["cells"]["net_amount"]["truth"] for c in low)   # same invoices
    assert all(low[c]["party"] == high[c]["party"] for c in low)


def test_the_noisy_problem_plants_every_scenario_and_keeps_the_truth(invoices):
    root, summary = invoices["high"]
    rows = read_jsonl(root / "sealed" / "truth.jsonl")
    kinds = {c["planted"] for r in rows for c in r["cells"].values()}
    assert {"corrupt", "systematic", "unseen_key", "missing_doc"} <= kinds
    tags = {t for r in rows for c in r["cells"].values() for t in c["scenario"]}
    assert {"alias", "ocr", "locale", "conflict", "keyed", "corrected", "void", "missing_doc"} <= tags
    same_case = [c for r in rows for c in r["cells"].values() if c.get("corrupt_kind") == "another candidate from the same case"]
    assert same_case, "half of the wrong labels are another value from the same case, which string search cannot flag"
    swapped = [c for r in rows for c in r["cells"].values() if c["planted"] == "systematic"]
    assert all(c["label"][5:7] == c["truth"][8:10] and c["label"][8:10] == c["truth"][5:7] for c in swapped)


def test_the_operator_can_approve_a_key_that_documents_print_in_several_forms(invoices, tmp_path):
    root = invoices["high"][0]
    assert "vendor_name" not in loop.init(str(root), str(tmp_path / "a"), backend="sim").approved_keys
    ctx = loop.init(str(root), str(tmp_path / "b"), backend="sim", approve_keys=["vendor_name"])
    assert ctx.approved_keys == ["vendor_name"]
    low = loop.init(str(invoices["low"][0]), str(tmp_path / "c"), backend="sim", approve_keys=["vendor_name"])
    assert "vendor_code" in low.ledger["mapped_fields"]          # with few wrong labels the audit finds the mapping itself
    ev = next(e for e in ctx.ws.read("events") if e["type"] == "memory_keys_approved")
    assert ev["data"]["added_by_the_operator"] == ["vendor_name"]


# ---- extraction groups --------------------------------------------------------------------------------------

def test_a_one_call_plan_adds_nothing_to_a_bundle_so_old_runs_keep_their_identity(fresh):
    b = fresh.working()
    assert b.groups == [list(fresh.ds.fields)] and "plan" not in b.content()
    old = Bundle({k: v for k, v in b.d.items() if k != "plan"})
    assert old.content_hash() == b.content_hash() and old.groups == b.groups


def test_fields_in_their_own_group_are_filled_by_a_call_that_sees_only_their_cards(fresh):
    ctx = fresh
    loop.round0(ctx)
    b, applied, problems = apply_edits(ctx.working(), [{"op": "split_group", "fields": "quote_date, valid_until"}], "E-x", ctx.train, ctx.ledger)
    assert not problems and b.groups[1] == ["quote_date", "valid_until"] and "plan" in b.content()
    system, _, _, _ = build_prompts(b, ctx.train.docs(ctx.train.case_ids[0]), b.groups[1])
    assert "## quote_date" in system and "## total_amount" not in system
    before = len(ctx.ws.read("llm_calls"))
    b.d["version"] = "t1"
    rec = ctx.runner.ensure(b, ctx.train.case_ids[:3], 1)[0]
    assert len(ctx.ws.read("llm_calls")) - before == 6                     # two calls per case
    assert all(len(r["call_ids"]) == 2 and set(r["values"]) == set(ctx.ds.fields) for r in rec.values())
    joined, _, _ = apply_edits(b, [{"op": "join_group", "fields": "quote_date,valid_until", "with": "total_amount"}], "E-y", ctx.train, ctx.ledger)
    assert len(joined.groups) == 1


def test_the_flow_limits_how_many_groups_a_plan_may_have(fresh):
    ctx = fresh
    b = ctx.working()
    for f in ("quote_date", "valid_until", "currency"):
        b, _, _ = apply_edits(b, [{"op": "split_group", "fields": f}], "E-x", ctx.train, ctx.ledger)
    assert len(b.groups) == 4
    assert any("extraction groups; the flow allows 3" in v for v in lint(b, ctx.train, ctx.ledger, ctx.approved_keys, max_groups=3))
    assert not [v for v in lint(b, ctx.train, ctx.ledger, ctx.approved_keys, max_groups=4) if v.startswith("plan")]
    assert in_scope({"op": "split_group", "fields": "quote_date"}, "fix", {"quote_date"}, groups=True)
    assert not in_scope({"op": "split_group", "fields": "currency"}, "fix", {"quote_date"}, groups=True)       # only its own fields
    assert not in_scope({"op": "split_group", "fields": "quote_date"}, "fix", {"quote_date"})                 # only when the step offers it


def test_wording_in_one_group_cannot_disturb_a_field_in_another(fresh):
    """The simulated extractor is disturbed by a harmful sentence only when it is in the same model call."""
    ctx = fresh
    loop.round0(ctx)
    train = ctx.train.case_ids
    base = ctx.working()
    harmful, _, _ = apply_edits(base, [{"op": "set_card", "field": "quote_date", "sections": {"limits": "Copy as printed. {harm:supplier_name}"}}],
                                "E-x", ctx.train, ctx.ledger)
    harmful.d["version"] = "h1"
    split, _, _ = apply_edits(harmful, [{"op": "split_group", "fields": "quote_date"}], "E-x", ctx.train, ctx.ledger)
    split.d["version"] = "h2"

    def right(b):
        vals = ctx.runner.values(ctx.runner.ensure(b, train, 1))[0]
        return sum(vals[c]["supplier_name"] == ctx.train.labels(c)["supplier_name"] for c in train)

    assert right(harmful) < right(base) - 8 and right(split) >= right(base) - 2


def test_a_memory_key_written_out_by_a_tool_counts_as_visible(fresh):
    ctx = fresh
    b = ctx.working().copy()
    b.d["memory"] = [{"key_field": "supplier_name", "key": "Acme Standard Name Ltd", "field": "supplier_code", "value": "SUP-1", "when": "always", "note": ""}]
    docs = [{"name": "doc1.txt", "text": "ACME STD. NAME\nQuote 1"}]
    assert build_prompts(b, docs)[2] == []
    b.d["tools"]["canon"] = {"kind": "pre", "field": None, "tests": [], "code": "def run(docs):\n    return 'supplier_name: Acme Standard Name Ltd'\n"}
    assert [m["value"] for m in build_prompts(b, docs)[2]] == ["SUP-1"]


# ---- the learning method: notes, consolidation, the evidence bar ----------------------------------------------

def test_the_full_flow_writes_a_note_per_error_cell_before_any_rule(full):
    notes = full.ws.read("notes")
    exps = full.ws.read("experiments")
    fixes = [e for e in exps if e["kind"] == "fix"]
    assert notes and all(e["notes_written"] or e["notes_cited"] or e["verdict"] == "no_change" for e in fixes)
    assert all(n["case"] not in reserve(full) for n in notes)                         # never a held-back case
    assert {n["fix"] for n in notes} <= {"rule", "tool", "memory", "mapping", "none"}
    first = next(e for e in fixes if e["notes_written"])
    calls = [c["purpose"] for c in full.ws.read("llm_calls") if c["role"] == "trainer"]
    i_notes = next(i for i, p in enumerate(calls) if p.startswith(f"trainer notes {first['targets'][0]}"))
    i_fix = next(i for i, p in enumerate(calls) if p.startswith(f"trainer fix {first['targets'][0]}"))
    assert i_notes < i_fix                                                              # diagnosis first, rules after
    assert not any(e["notes_written"] for e in exps if e["kind"] == "bootstrap")


def test_an_edit_resting_on_too_few_cases_is_dropped_by_code():
    notes = [{"id": f"N-000{i}", "field": "f", "case": f"c000{i}", "cause": "x", "fix": "rule"} for i in range(1, 5)]
    notes += [{"id": f"N-001{i}", "field": "f", "case": f"c001{i}", "cause": "x, label also differs", "fix": "none"} for i in range(1, 4)]
    edits = [{"op": "set_card", "field": "f", "notes": "N-0001, N-0002,N-0003"},
             {"op": "set_card", "field": "f", "notes": "N-0001,N-0002"},                               # two cases
             {"op": "add_tool", "name": "t", "field": "f", "notes": "N-0001,N-7777,N-8888"},           # invented notes do not count
             {"op": "learn_mapping", "field": "f"}, {"op": "split_group", "fields": "f"}]
    kept, dropped = evidence_bar(edits, notes, ["f"], 3)
    assert [e["op"] for e in kept] == ["set_card", "learn_mapping", "split_group"] and kept[0]["note_ids"] == ["N-0001", "N-0002", "N-0003"]
    assert len(dropped) == 2 and "below the evidence bar (2 case(s)" in dropped[0] and "(1 case(s)" in dropped[1]


def test_a_memory_value_has_its_own_bar_and_a_seniors_direction_lowers_the_bar_by_one(full):
    from amls.trainer import bar_for
    notes = [{"id": f"N-000{i}", "field": "f", "case": f"c000{i}", "cause": "vendor default", "fix": "memory"} for i in range(1, 3)]
    value = {"op": "add_memory", "field": "f", "key_field": "k", "key": "x", "value": "NET60", "notes": "N-0001,N-0002"}
    rule = {"op": "add_memory", "field": "f", "key_field": "k", "key": "x", "rule": "write it without the prefix", "notes": "N-0001,N-0002"}
    card = {"op": "set_card", "field": "f", "notes": "N-0001,N-0002"}
    kept, dropped = evidence_bar([dict(value), dict(rule), dict(card)], notes, ["f"], 3)
    assert [e["op"] for e in kept] == ["add_memory"] and "value" in kept[0] and len(dropped) == 2     # the lint counts a value's agreement itself
    kept, dropped = evidence_bar([dict(rule), dict(card)], notes, ["f"], 2)
    assert len(kept) == 2 and not dropped                                                            # two cases are enough at a bar of two
    ctx = full
    assert ctx.flow["method"]["evidence_min_cases"] == 3 and ctx.flow["method"]["evidence_min_cases_after_direction"] == 2

    class Asked:
        def __init__(self, yes):
            self.yes = yes

        def directed(self):
            return self.yes

    t = TrainerTools(ctx, ctx.runner.ensure(ctx.working(), ctx.train.case_ids, 2), reserve(ctx), "t-bar")
    assert bar_for(ctx, t) == 3
    t.consult = Asked(False)
    assert bar_for(ctx, t) == 3
    t.consult = Asked(True)
    assert bar_for(ctx, t) == 2                                    # the senior's own diagnosis counts as one confirmation


def test_a_suspect_label_can_show_a_cause_but_cannot_be_most_of_the_evidence():
    notes = [{"id": f"N-000{i}", "field": "f", "case": f"c000{i}", "cause": "x", "fix": "tool"} for i in range(1, 3)]
    notes += [{"id": f"N-001{i}", "field": "f", "case": f"c001{i}", "cause": "x, label also differs", "fix": "none"} for i in range(1, 4)]
    two_and_two = {"op": "add_tool", "name": "t", "field": "f", "notes": "N-0001,N-0002,N-0011,N-0012"}
    one_and_two = {"op": "add_tool", "name": "t", "field": "f", "notes": "N-0001,N-0011,N-0012"}
    all_suspect = {"op": "set_card", "field": "f", "notes": "N-0011,N-0012,N-0013"}
    kept, dropped = evidence_bar([two_and_two, one_and_two, all_suspect], notes, ["f"], 3)
    assert kept == [two_and_two] and kept[0]["note_ids"] == ["N-0001", "N-0002", "N-0011", "N-0012"]
    assert "1 of them cells the fix would turn right" in dropped[0] and "0 of them" in dropped[1]


def test_code_checks_a_proposal_before_the_full_run_and_the_trainer_gets_one_turn_to_revise(full):
    from amls.trainer import proposal_check
    ctx = full
    assert ctx.flow["trial"]["preflight"]
    runs = ctx.runner.ensure(ctx.working(), ctx.train.case_ids, 2)

    def tools():
        t = TrainerTools(ctx, runs, reserve(ctx), "t-check")
        t.trial_cfg = {"kind": "fix", "fields": ["quote_number"], "sample": 6, "max": 2, "used": 0}
        return t

    before = len(ctx.ws.read("trials"))
    cases = ctx.train.case_ids
    notes = [{"id": f"N-000{i}", "field": "quote_number", "case": cases[i], "cause": "x", "fix": "rule"} for i in range(1, 4)]
    t = tools()
    harm = ('<edits><edit op="set_card" field="quote_number" notes="N-0001,N-0002,N-0003"><limits>Copy the number. '
            '{harm:supplier_name}</limits></edit></edits>')
    note = proposal_check(ctx, t, "fix", ["quote_number"], notes, False)(harm)
    assert "Code checked your proposal" in note and "BROKEN" in note and "supplier_name" in note and "one more turn" in note
    assert t.checked["ran"] and t.checked["broke"]["supplier_name"] > 0 and ctx.ws.read("trials")[-1]["by"] == "code"
    t = tools()
    clean = harm.replace("{harm:supplier_name}", "Keep the prefix.")
    assert proposal_check(ctx, t, "fix", ["quote_number"], notes, False)(clean) is None and t.checked["ran"]   # a clean check costs no turn
    t = tools()
    t.trial({}, clean)                                                                                        # the trainer tried these edits itself
    n = len(ctx.ws.read("trials"))
    assert proposal_check(ctx, t, "fix", ["quote_number"], notes, False)(clean) is None and len(ctx.ws.read("trials")) == n
    t = tools()
    case = ctx.train.case_ids[0]
    bad = harm.replace("{harm:supplier_name}", f"As in {case}.")
    note = proposal_check(ctx, t, "fix", ["quote_number"], notes, False)(bad)
    assert "fail the lint" in note and "case identifier" in note and not t.checked["ran"]                      # refused before any run
    t = tools()
    thin = clean.replace('notes="N-0001,N-0002,N-0003"', 'notes="N-0001"')
    note = proposal_check(ctx, t, "fix", ["quote_number"], notes, False)(thin)
    assert "below the evidence bar" in note and not t.checked["ran"]
    assert len(ctx.ws.read("trials")) > before and ctx.ws.state("pointers")["working"] == ctx.working().version   # nothing was installed


def test_the_classic_and_dynamic_flows_have_no_proposal_check(finished, dyn):
    from amls.trainer import proposal_check
    for ctx in (finished, dyn):
        runs = ctx.runner.ensure(ctx.working(), ctx.train.case_ids, 2)
        assert proposal_check(ctx, TrainerTools(ctx, runs, set(), "t"), "fix", ["quote_number"], [], False) is None


def test_a_note_from_code_on_the_final_answer_gives_the_agent_another_turn():
    from amls.protocol import run_agent

    class LLM:
        n = 0

        def complete(self, role, system, prompt, purpose, sim_meta=None):
            self.n += 1
            self.last = prompt
            return type("R", (), {"text": f"<edits>v{self.n}</edits>", "cost": 0.0, "call_id": f"L{self.n}"})()

    seen = []
    llm = LLM()
    out = run_agent(llm, "trainer", "s", "p", {}, "edits", "t", max_turns=6, on_final=lambda text: seen.append(text) or "this broke a field")
    assert out["turns"] == 3 and out["text"] == "<edits>v3</edits>" and len(seen) == 2      # at most two notes: a doubt, then the edits
    assert "this broke a field" in llm.last
    once = iter(["ask the senior", None])
    out = run_agent(LLM(), "trainer", "s", "p", {}, "edits", "t", max_turns=6, on_final=lambda text: next(once))
    assert out["turns"] == 2 and out["text"] == "<edits>v2</edits>"                        # a second answer with nothing to say stands
    out = run_agent(LLM(), "trainer", "s", "p", {}, "edits", "t", max_turns=4, on_final=lambda text: None)
    assert out["turns"] == 1                                             # nothing to say: the first answer stands
    out = run_agent(LLM(), "trainer", "s", "p", {}, "edits", "t", max_turns=1, on_final=lambda text: "x")
    assert out["turns"] == 1                                             # no turn left: no check


def test_a_stated_doubt_that_was_not_taken_to_the_senior_is_sent_back_once(full):
    from amls.trainer import proposal_check, stated_doubt, _doubt_record
    assert stated_doubt({"doubt": "none"}) == "" and stated_doubt({"doubt": " None. "}) == "" and stated_doubt({}) == ""
    assert stated_doubt({"doubt": "whether the swap is a rule"}) == "whether the swap is a rule"
    ctx = full
    assert ctx.flow["consult"]["ask_when_in_doubt"] and ctx.flow["consult"]["max_rounds"] == 3
    runs = ctx.runner.ensure(ctx.working(), ctx.train.case_ids, 2)

    class FakeConsult:
        def __init__(self, left, ids=()):
            self._left, self.ids = left, list(ids)

        def left(self):
            return self._left

    def tools(consult):
        t = TrainerTools(ctx, runs, reserve(ctx), "t-doubt")
        t.consult = consult
        return t

    edit = '<edits><edit op="set_card" field="quote_number"><limits>Keep the prefix.</limits></edit></edits>'
    unsure = "<form>\nclaim: x\ndoubt: I cannot tell whether the swap is a rule or label noise\n</form>\n" + edit
    sure = unsure.replace("I cannot tell whether the swap is a rule or label noise", "none")
    keep = ctx.ws.state("judged", {})
    ctx.ws.save_state("judged", {})
    t = tools(FakeConsult(left=2))
    check = proposal_check(ctx, t, "fix", ["quote_number"], [], False)
    note = check(unsure)
    assert "You state a doubt" in note and "Do not settle this by yourself" in note and "ask_senior" in note
    assert "at most 3 rounds" in note and "1500 characters" in note
    assert t.doubt["sent_back"] and "doubt" not in (check(unsure) or "")     # sent back once only; the next answer goes on to the edits
    rec = _doubt_record(t, {"doubt": "none"}, ["C-0009"])
    assert rec["sent_back_by_code"] and rec["asked_senior"] and rec["still_open"] == ""
    t = tools(FakeConsult(left=2))
    check = proposal_check(ctx, t, "fix", ["quote_number"], [], False)
    assert "doubt" not in (check(sure) or "") and t.doubt["text"] == "" and not t.doubt["sent_back"]             # no doubt, an edit: nothing to ask
    t = tools(FakeConsult(left=2, ids=["C-0001"]))
    check = proposal_check(ctx, t, "fix", ["quote_number"], [], False)
    assert "doubt" not in (check(unsure) or "") and t.doubt["asked"] and not t.doubt["sent_back"]                # it already asked in this step
    t = tools(FakeConsult(left=0))
    check = proposal_check(ctx, t, "fix", ["quote_number"], [], False)
    assert "doubt" not in (check(unsure) or "") and t.doubt["no_allowance"]
    assert _doubt_record(t, {"doubt": "still unsure"}, [])["no_consultation_left"]
    ctx.ws.save_state("judged", keep)


def test_leaving_errors_unfixed_goes_to_the_senior_whatever_the_trainer_says_about_its_doubt(full):
    from amls.trainer import judged_alone, proposal_check
    ctx = full
    runs = ctx.runner.ensure(ctx.working(), ctx.train.case_ids, 2)
    keep = (ctx.ws.state("judged", {}), ctx.ws.state("stall", {}), ctx.ws.state("escalated", {}))
    ctx.ws.save_state("judged", {})
    cases = ctx.train.case_ids
    noise = [{"id": f"N-090{i}", "field": "quote_date", "case": cases[i], "cause": "day and month swapped in label", "fix": "none"} for i in range(4)]
    few = [{"id": f"N-091{i}", "field": "quote_date", "case": cases[i], "cause": "label not in documents", "fix": "none"} for i in range(2)]
    sure_no_edit = "<form>\nclaim: label noise\ndoubt: none\n</form>\n<edits>\n</edits>"
    said = judged_alone(ctx, sure_no_edit, "fix", ["quote_date"], noise + few, False, 3)
    assert len(said) == 2 and "makes no edit for `quote_date`" in said[0]
    assert "day and month swapped in label" in said[1] and "4 cases" in said[1]              # the cause two cases show is not listed
    with_edit = sure_no_edit.replace("<edits>\n</edits>", '<edits><edit op="set_card" field="quote_date"><limits>x</limits></edit></edits>')
    assert judged_alone(ctx, with_edit, "fix", ["quote_date"], few, False, 3) == []           # an edit, and nothing dismissed that enough cases show
    assert len(judged_alone(ctx, with_edit, "fix", ["quote_date"], noise, False, 3)) == 1    # an edit, but a real pattern is dismissed as noise
    assert judged_alone(ctx, sure_no_edit, "bootstrap", ["quote_date"], noise, False, 3) == []

    class FakeConsult:
        ids: list = []

        def left(self):
            return 2

    t = TrainerTools(ctx, runs, reserve(ctx), "t-alone")
    t.consult = FakeConsult()
    note = proposal_check(ctx, t, "fix", ["quote_date"], noise, False)(sure_no_edit)       # "doubt: none" does not excuse it
    assert "you do not decide alone" in note and "makes no edit" in note and "Ask the senior" in note and t.doubt["sent_back"]
    assert t.doubt["text"] == "" and len(t.doubt["judged_alone"]) == 2

    # Once the senior has been asked about a field, the same judgement is not taken to it again, and a step that still
    # ends with no edit closes the field.
    rec = {"id": "E-9001", "consults": ["C-0042"], "verdict": "no_change"}
    loop._note_judged(ctx, 5, ["quote_date"], rec)
    assert ctx.ws.state("judged")["quote_date"] == "C-0042" and ctx.ws.state("stall")["quote_date"] >= ctx.flow["round"]["stall_after"]
    assert ctx.ws.state("escalated")["quote_date"] == 5 and ctx.ws.read("events")[-1]["type"] == "field_settled"
    assert judged_alone(ctx, sure_no_edit, "fix", ["quote_date"], noise, False, 3) == []
    loop._note_judged(ctx, 5, ["currency"], {"id": "E-9002", "consults": [], "verdict": "no_change"})
    assert "currency" not in ctx.ws.state("judged")                                         # nobody was asked: nothing is settled
    ctx.ws.save_state("judged", keep[0])
    ctx.ws.save_state("stall", keep[1])
    ctx.ws.save_state("escalated", keep[2])


def test_a_consultation_is_kept_short_by_a_round_limit_and_a_cap_on_each_message(full):
    ctx = full
    cfg = ctx.flow["consult"]
    assert cfg["max_rounds"] == 3 and cfg["max_question_chars"] == 1500 and cfg["max_answer_chars"] == 2000
    runs = ctx.runner.ensure(ctx.working(), ctx.train.case_ids, 2)
    c = Consult(ctx, TrainerTools(ctx, runs, reserve(ctx), "t-short"), ctx.flow, 77, "fixing total_amount (round 77)", ["total_amount"], "")
    said = c.ask({"topic": "a doubt"}, "I am unsure. " + "x" * 5000)
    assert "cut by code at 1500 characters" in c.session["messages"][0]["text"] and len(c.session["messages"][0]["text"]) < 1600
    for _ in range(4):                                                   # keep answering: the round limit ends it
        if c.session is None:
            break
        said = c.ask({}, "my answer")
    assert c.session is None and "round limit" in said or "closed" in said.lower() or c.session is None
    rec = ctx.ws.read("consults")[-1]
    assert rec["rounds"] <= 3 and all(len(m["text"]) <= 2100 for m in rec["messages"] if m["who"] == "senior")
    with pytest.raises(ValueError):
        Consult(ctx, TrainerTools(ctx, runs, reserve(ctx), "t"), ctx.flow, 77, "s", ["total_amount"], "").ask({}, "  ")


def test_code_takes_a_stuck_field_to_the_senior_without_waiting_to_be_asked(full, dyn):
    ctx = full
    open_moves = {"fix": ctx.flow["moves"]["fix"]}
    errors = {f: 0 for f in ctx.ds.fields} | {"total_amount": 7, "currency": 9}
    keep = (ctx.ws.state("stall", {}), ctx.ws.state("escalated", {}))
    ctx.ws.save_state("escalated", {})
    ctx.ws.save_state("stall", {"total_amount": 2, "currency": 1})
    assert loop.forced_escalation(ctx, 99, errors, 3, open_moves) == "total_amount"       # two failures in a row; currency has one
    assert loop.forced_escalation(ctx, 99, errors | {"total_amount": 2}, 3, open_moves) is None   # too few errors to judge a proposal on
    assert loop.forced_escalation(ctx, 99, errors, 3, {"stop": {}}) is None
    ctx.ws.save_state("escalated", {"total_amount": 99})
    assert loop.forced_escalation(ctx, 99, errors, 3, open_moves) is None                  # once per run of failures
    loop._note_stall(ctx, ["total_amount"], accepted=True)
    assert "total_amount" not in ctx.ws.state("escalated", {})                             # an accepted change starts a new count
    ctx.ws.save_state("stall", {"total_amount": 2})
    assert loop.forced_escalation(dyn, 99, errors, 3, open_moves) is None                  # the dynamic flow never escalates by itself
    ctx.ws.save_state("stall", keep[0])
    ctx.ws.save_state("escalated", keep[1])


def test_notes_are_settled_by_the_run_and_a_failed_fix_sends_the_cell_back_for_diagnosis(full):
    status = full.ws.state("note_status")
    notes = {n["id"]: n for n in full.ws.read("notes")}
    assert set(status.values()) <= {"open", "resolved", "failed"} and "resolved" in status.values()
    redone = [n for n in notes.values() if n.get("replaces")]
    assert redone and all(status[n["replaces"]] in ("failed", "resolved") for n in redone)
    for e in full.ws.read("experiments"):
        if e["verdict"] == "accepted" and e["notes_cited"]:
            assert all(status[i] in ("resolved", "failed") for i in e["notes_cited"])


def test_the_trainer_writes_a_lesson_with_each_proposal_and_a_failed_one_is_kept(full, problem, tmp_path):
    items = full.kb.items(include_retired=True)
    mine = [i for i in items if i.get("author") == "trainer"]
    assert {i["status"] for i in mine} >= {"candidate", "failed"} and all(i["evidence"] for i in mine)
    exps = {e["id"]: e for e in full.ws.read("experiments")}
    for i in mine:
        e = exps[i["evidence"][0]]
        assert (i["status"] == "failed") == (e["verdict"] == "rejected") and e["heuristic_id"] == i["id"]
    assert "FAILED when tried" in full.kb.index_line(next(i for i in mine if i["status"] == "failed"))
    other = loop.init(str(problem), str(tmp_path / "t"), backend="sim", kb_from=str(full.ws.root))
    carried = {i["origin"]["id"] for i in other.kb.items()}
    assert not carried & {i["id"] for i in mine if i["status"] == "failed"}             # a failed lesson does not travel


# ---- small-sample tests --------------------------------------------------------------------------------------

def test_the_trainer_can_test_edits_on_a_small_sample_within_its_allowance(full):
    runs = full.runner.ensure(full.working(), full.train.case_ids, 2)
    hidden = reserve(full)
    cfg = {"kind": "fix", "fields": ["quote_number"], "sample": 6, "max": 2, "used": 0}
    plain = TrainerTools(full, runs, hidden, "t-trial")
    plain.trial_cfg = dict(cfg)
    assert "try" not in plain.table()      # by default code runs the small test, on the final edits; the trainer is not offered it
    ctx = offering(full, "try")
    tools = TrainerTools(ctx, runs, hidden, "t-trial")
    tools.trial_cfg = dict(cfg)
    body = '<edit op="set_card" field="quote_number"><limits>Copy the number. {harm:supplier_name}</limits></edit>'
    out = tools.table()["try"]({}, body)
    assert "Test run 1 of 2 on 6 training cases" in out and "BROKEN" in out and "supplier_name" in out
    trial = ctx.ws.read("trials")[-1]
    assert trial["context"] == "t-trial" and not set(trial["cases"]) & hidden and trial["moved"]["supplier_name"] < 0
    with pytest.raises(ValueError):
        tools.trial({}, '<edit op="set_card" field="currency"><limits>x</limits></edit>')      # not this step's field: nothing is run
    assert "error" not in tools.trial({}, body.replace("{harm:supplier_name}", "ok"))[:5]
    with pytest.raises(PermissionError):
        tools.trial({}, body)                                                           # the allowance is used up
    assert ctx.ws.state("pointers")["working"] == ctx.working().version                # a test run installs nothing


def test_classic_and_dynamic_flows_offer_no_test_runs_notes_or_groups(finished, dyn):
    for ctx in (finished, dyn):
        runs = ctx.runner.ensure(ctx.working(), ctx.train.case_ids, 2)
        assert "try" not in TrainerTools(ctx, runs, set(), "t").table()
        assert not ctx.ws.read("notes") and not ctx.ws.read("trials")
        assert all(len(Bundle.load(d).groups) == 1 for d in (ctx.ws.root / "bundles").glob("v*"))
        assert ctx.flow["plan"]["max_groups"] == 1 and not ctx.flow["method"]["notes"]


# ---- the senior: its own diagnosis first, direction, escalation, coaching, suspects ---------------------------------

def test_the_senior_forms_its_own_diagnosis_before_it_reads_the_trainers(full):
    consults = full.ws.read("consults")
    assert consults and all(c["blind_opinion"] for c in consults if len(c["targets"]) <= 3)
    calls = full.ws.read("llm_calls")
    blobs = full.ws.blobs()
    c = consults[0]
    mine = [x for x in calls if x["purpose"].startswith(f"senior consult {c['id']}")]
    assert "blind opinion" in mine[0]["purpose"] and "round 1" in mine[1]["purpose"]
    first_words = c["messages"][0]["text"][:60]
    assert first_words not in blobs[mine[0]["prompt"]] and first_words in blobs[mine[1]["prompt"]]
    assert "Your own diagnosis, formed before you read the trainer's" in blobs[mine[1]["prompt"]]


def test_a_direction_carries_the_seniors_prediction_and_never_an_edit(full):
    consults = [c for c in full.ws.read("consults") if c["direction"]]
    assert consults and all(c["prediction"] and "<edit" not in c["direction"] for c in consults)
    assert all("Directions are allowed" in full.ws.blobs()[x["prompt"]] for x in full.ws.read("llm_calls")
               if x["purpose"].startswith("senior consult") and "round" in x["purpose"])


def test_code_escalates_a_field_to_the_senior_after_repeated_failures(full):
    ctx = full
    flow = ctx.flow
    open_moves = {"fix": flow["moves"]["fix"]}
    errors = {f: 0 for f in ctx.ds.fields} | {"total_amount": 7}
    base = {"move": "fix", "fields": ["total_amount"], "reason": "r", "parsed": True, "consults": []}
    ctx.ws.save_state("stall", {"total_amount": 2})
    ctx.ws.save_state("escalated", {})
    d = loop.check_move(ctx, base, open_moves, errors, set(), False, round_no=9, consults_left=1)
    assert d["overruled"] is None and d["escalate"] == ["total_amount"] and d["reopened"] == ["total_amount"]
    assert loop.check_move(ctx, base, open_moves, errors, set(), False, round_no=9, consults_left=0)["overruled"]   # nobody left to ask
    ctx.ws.save_state("escalated", {"total_amount": 9})
    assert loop.check_move(ctx, base, open_moves, errors, set(), False, round_no=9, consults_left=1)["overruled"]   # once per round
    runs = ctx.runner.ensure(ctx.working(), ctx.train.case_ids, 2)
    c = Consult(ctx, TrainerTools(ctx, runs, reserve(ctx), "t"), flow, 9, "fixing total_amount (round 9)", ["total_amount"], "")
    said = c.escalate("Proposals for total_amount have failed 2 time(s) in a row.")
    assert c.session["opened_by"] == "code" and c.session["blind_opinion"] and "smallest next experiment" in said
    c.finish()
    rec = ctx.ws.read("consults")[-1]
    assert rec["opened_by"] == "code" and rec["messages"][0]["who"] == "code" and rec["direction"]
    ctx.ws.save_state("stall", {})
    ctx.ws.save_state("escalated", {})


def test_the_seniors_coaching_reaches_the_trainers_next_brief(full):
    from amls import brief
    assert full.ws.state("coaching")["lines"]
    assert "Coaching from the senior" in brief.build(full)
    assert any(e["type"] == "coaching" for e in full.ws.read("events"))


def test_a_label_is_marked_suspect_only_when_trainer_and_senior_agree_and_no_score_changes(full):
    ctx = full
    checks = [c for c in ctx.ws.read("ledger_changes") if c.get("kind") == "suspect_check"]
    assert checks and all(c["from"] == c["to"] for c in checks)
    notes = {n["id"]: n for n in ctx.ws.read("notes")}
    assert all(notes[c["note"]]["fix"] == "none" for c in checks)
    marked = {k for k, v in ctx.ledger["cells"].items() if v.get("suspect")}
    assert marked == {c["cell"] for c in checks if c["marked"]}
    truth = {r["case_id"]: r["cells"] for r in read_jsonl(ctx.ds.root / "sealed" / "truth.jsonl")}
    assert marked and all(truth[k.split("|")[0]][k.split("|")[1]]["planted"] == "corrupt" for k in marked)
    blobs = ctx.ws.blobs()
    seen = next(x for x in ctx.ws.read("llm_calls") if x["purpose"].startswith("senior suspects"))
    assert "You are not told why the cell was picked" in blobs[seen["prompt"]]
    assert not any(notes[c["note"]]["text"] in blobs[seen["prompt"]] for c in checks)       # the trainer's reasons are withheld


def test_what_the_bundles_tools_and_memory_reproduce_counts_as_an_explanation():
    cell = {"support": "unexplained", "status": "ok", "reason": ""}
    rec = {"memory": ["code=SUP-7"], "values": {"code": "SUP-7"}, "raw": {}, "tool_trace": {}, "tool_notes": ""}
    audit.explain_with_bundle(cell, "SUP-7", rec, "code", "some text", "")
    assert cell["support"] == "mapped" and cell["support0"] == "unexplained"
    cell = {"support": "unexplained"}
    audit.explain_with_bundle(cell, "14/03/2026", {"memory": [], "values": {}, "raw": {}, "tool_trace": {}}, "eta", "text", "eta: use 14/03/2026")
    assert cell["support"] == "derived"
    cell = {"support": "unexplained"}
    rec = {"memory": [], "values": {"d": "20260314"}, "raw": {"d": {"value": "14 March 2026"}}, "tool_trace": {"d": [{"tool": "t"}]}}
    audit.explain_with_bundle(cell, "20260314", rec, "d", "issued 14 march 2026", "")
    assert cell["support"] == "pattern"
    audit.explain_with_bundle(cell, "20260314", {"memory": [], "values": {}, "raw": {}, "tool_trace": {}}, "d", "x", "")
    assert cell["support"] == "unexplained"                                              # no longer reproduced: no longer explained
    cell = {"support": "direct"}
    audit.explain_with_bundle(cell, "x", rec, "d", "x", "")
    assert cell["support"] == "direct"                                                   # what code found itself is never downgraded


def test_a_planted_false_lesson_enters_as_a_transfer_and_the_log_says_it_was_planted(problem, tmp_path, capsys):
    from amls import cli
    ws = str(tmp_path / "w")
    loop.init(str(problem), ws, backend="sim")
    cli.main(["kb", "plant", "Every field follows the latest version.", "--workspace", ws])
    ctx = Context.open(ws)
    it = ctx.kb.items()[0]
    assert it["status"] == "unverified" and it["origin"]["worked"] == 6 and "planted" not in json.dumps(it).lower()
    assert "PLANTED" in next(e for e in ctx.ws.read("events") if e["type"] == "knowledge_imported")["data"]["source"]
    assert all(ok for _, ok, _ in verify.run(ctx))


def test_the_full_flow_prompt_tells_the_trainer_what_it_has(full):
    p = system_prompt(full, consult=True)
    assert "Notes first, rules after" in p and "split_group" in p and "kb_contradicted" in p
    assert "code checks your final answer before the full run" in p and "printed in the step in full" in p
    for gone in ('tool="try"', 'tool="use_skill"', 'tool="kb_search"', 'tool="playbook"', 'tool="patterns"', "Skills you can load",
                 "Further tools in this flow\n"):
        assert gone not in p                # offered in 24 real runs, called 3 times in 171 steps: not in the default prompt
    q = system_prompt(offering(full, "try", "use_skill", "kb_search", "patterns", "playbook", "trace", "graph"), consult=True)
    assert all(f'tool="{n}"' in q for n in ("try", "use_skill", "kb_search", "patterns", "playbook", "trace", "graph"))
    assert "## Further tools in this flow" in q and "Skills you can load" in q and "TrainCase" in q
    assert len(q) > len(p) + 1500
    assert flowmod.parse(flowmod.preset_text("full"))[0]["consult"]["escalate_after_rejections"] == 2


def test_a_full_run_learns_and_passes_every_verification_check(full):
    seals = full.ws.read("seals")
    assert seals[-1]["val_raw"] > seals[0]["val_raw"] + 0.25
    results = verify.run(full)
    assert len(results) == 16 and all(ok for _, ok, _ in results), [n for n, ok, _ in results if not ok]
