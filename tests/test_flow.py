"""The editable flow, the trainer choosing its moves, and asking the senior."""
import pytest

from amls import flow as flowmod
from amls import loop, verify
from amls.consult import Consult, strip_edits
from amls.context import Context
from amls.protocol import run_agent
from amls.trainer import TrainerTools, reserve, system_prompt
from conftest import offering


# ---- the flow file ---------------------------------------------------------------------------------------

def test_both_presets_are_valid_and_differ_where_it_matters():
    dyn, p1 = flowmod.parse(flowmod.preset_text("dynamic"))
    cla, p2 = flowmod.parse(flowmod.preset_text("classic"))
    assert not p1 and not p2
    assert dyn["round"]["planner"] == "trainer" and dyn["consult"]["enabled"] and dyn["moves"]["survey"]["enabled"]
    assert cla["round"]["planner"] == "code" and not cla["consult"]["enabled"] and cla["moves"]["fix"]["max_fields"] == 1


def test_a_typo_or_a_bad_value_in_the_flow_file_is_named():
    text = flowmod.preset_text("dynamic").replace('planner = "trainer"', 'planer = "trainer"')
    problems = flowmod.parse(text)[1]
    assert any("round.planer" in p and "round.planner" in p for p in problems)
    problems = flowmod.parse(flowmod.preset_text("dynamic").replace("max_steps = 5", "max_steps = 500"))[1]
    assert any("round.max_steps" in p and "between 1 and 12" in p for p in problems)
    assert flowmod.parse("this is not toml = = =")[1][0].startswith("not valid TOML")


def test_an_invalid_flow_file_stops_the_run_before_any_model_call(problem, tmp_path):
    ctx = loop.init(str(problem), str(tmp_path / "w"), backend="sim", flow="dynamic")
    loop.round0(ctx)
    calls = len(ctx.ws.read("llm_calls"))
    f = ctx.ws.root / "flow.toml"
    f.write_text(f.read_text().replace("max_rounds = 3", "max_rounds = 0"))
    with pytest.raises(flowmod.FlowError) as e:
        loop.run_round(ctx)
    assert "consult.max_rounds" in str(e.value) and len(ctx.ws.read("llm_calls")) == calls


def test_an_edit_to_the_flow_takes_effect_next_round_and_both_versions_are_kept(problem, tmp_path):
    ctx = loop.init(str(problem), str(tmp_path / "w"), backend="sim", flow="dynamic", steps_per_round=2)
    assert ctx.flow["round"]["max_steps"] == 2                       # the init option was written into the file
    loop.round0(ctx)
    r1 = loop.run_round(ctx)
    assert len(r1["experiments"]) <= 2
    f = ctx.ws.root / "flow.toml"
    f.write_text(f.read_text().replace("max_steps = 2", "max_steps = 4").replace("[consult]\nenabled = true", "[consult]\nenabled = false"))
    r2 = loop.run_round(ctx)
    assert len(r2["experiments"]) > 2 and not r2["consults"]
    loaded = [e["data"] for e in ctx.ws.read("events") if e["type"] == "flow_loaded"]
    assert len(loaded) == 2 and loaded[1]["previous"] == loaded[0]["hash"] and loaded[1]["consult"] is False
    assert all((ctx.ws.root / "flow_history" / f"{d['hash']}.toml").exists() for d in loaded)
    assert all(ok for _, ok, _ in verify.run(ctx))


def test_a_workspace_skill_replaces_the_built_in_one(problem, tmp_path):
    ctx = loop.init(str(problem), str(tmp_path / "w"), backend="sim", flow="dynamic")
    assert "You are the trainer" in system_prompt(ctx)
    (ctx.ws.root / "skills").mkdir()
    (ctx.ws.root / "skills" / "trainer_role.md").write_text("# My own trainer role\nWork carefully.\n")
    assert system_prompt(ctx).startswith("# My own trainer role") and "You are the trainer" not in system_prompt(ctx)
    assert "Scientific" in system_prompt(ctx) or "scientific" in system_prompt(ctx)     # the other skill is still the built-in one


def test_the_consult_prompts_carry_both_published_skills(problem, tmp_path):
    ctx = loop.init(str(problem), str(tmp_path / "w"), backend="sim", flow="dynamic")
    senior = flowmod.prompt(ctx.flow, "senior_consult", ctx.ws.root)
    assert "# Socratic Tutor" in senior and "design tree" in senior and "You never write the bundle" in senior
    trainer = system_prompt(ctx, consult=True)
    assert "ask_senior" in trainer and "It's a conversation, not an interview" in trainer and "Commands the user can use anytime" in trainer
    assert "ask_senior" not in system_prompt(ctx)                       # only when a consultation is possible


def test_a_workspace_from_before_flow_files_runs_the_fixed_order(finished):
    (finished.ws.root / "flow.toml").rename(finished.ws.root / "flow.toml.bak")
    try:
        flow, h, _ = flowmod.load(finished.ws)
        assert h == "none" and flow["round"]["planner"] == "code" and flow["round"]["max_steps"] == finished.cfg["steps_per_round"]
    finally:
        (finished.ws.root / "flow.toml.bak").rename(finished.ws.root / "flow.toml")


# ---- the trainer chooses its moves ---------------------------------------------------------------------------

def test_in_the_dynamic_flow_the_trainer_chooses_and_every_move_is_recorded(dyn):
    moves = dyn.ws.read("moves")
    exps = dyn.ws.read("experiments")
    assert moves[0]["move"] == "bootstrap" and moves[0]["chosen_by"] == "code"        # an empty bundle needs no choosing
    chosen = [m for m in moves if m["chosen_by"] == "trainer"]
    assert len(chosen) >= 6 and {m["move"] for m in chosen} >= {"fix", "survey"}
    assert all(m["reason"] for m in chosen)
    assert all(e["move"] is not None for e in exps)
    seals = dyn.ws.read("seals")
    assert seals[-1]["val_raw"] > seals[0]["val_raw"] + 0.25
    assert (dyn.ws.root / "notes" / "_plan.md").exists()                              # the survey left a plan


def test_in_the_classic_flow_the_trainer_never_plans_and_cannot_ask(finished):
    purposes = [c["purpose"] for c in finished.ws.read("llm_calls")]
    assert not any(p.startswith(("trainer plan", "trainer survey", "senior consult")) for p in purposes)
    assert all(m["chosen_by"] == "code" for m in finished.ws.read("moves")) and not finished.ws.read("consults")
    runs = finished.runner.ensure(finished.working(), finished.train.case_ids, 2)
    assert "ask_senior" not in TrainerTools(finished, runs, set(), "t").table()


def test_code_overrules_a_move_the_flow_does_not_allow(dyn):
    ctx = dyn
    open_moves = {"fix": ctx.flow["moves"]["fix"], "stop": ctx.flow["moves"]["stop"]}
    errors = {f: 0 for f in ctx.ds.fields} | {"quote_date": 9, "total_amount": 6, "currency": 4}
    ctx.ws.save_state("stall", {"total_amount": 2})
    base = {"reason": "r", "consults": [], "parsed": True}
    ok = loop.check_move(ctx, {**base, "move": "fix", "fields": ["quote_date", "currency"]}, open_moves, errors, set(), False)
    assert ok["overruled"] is None and ok["fields"] == ["quote_date", "currency"]
    d = loop.check_move(ctx, {**base, "move": "bootstrap", "fields": []}, open_moves, errors, set(), False)
    assert d["overruled"].startswith("`bootstrap` is not open") and d["move"] == "fix" and d["fields"] == ["quote_date"]
    d = loop.check_move(ctx, {**base, "move": "fix", "fields": ["nonsense"]}, open_moves, errors, set(), False)
    assert "unknown field" in d["overruled"]
    d = loop.check_move(ctx, {**base, "move": "fix", "fields": ["quote_date", "currency", "total_amount", "valid_until"]}, open_moves, errors, set(), False)
    assert "the flow allows 3" in d["overruled"]
    d = loop.check_move(ctx, {**base, "move": "fix", "fields": ["total_amount"]}, open_moves, errors, set(), False)
    assert "closed after 2 failed proposals" in d["overruled"] and d["fields"] == ["quote_date"]
    d = loop.check_move(ctx, {**base, "move": "", "parsed": False}, open_moves, errors, set(), False)
    assert d["overruled"] == "the reply named no move"
    ctx.ws.save_state("stall", {})


def test_a_closed_field_reopens_only_after_the_trainer_asked_the_senior(dyn):
    ctx = dyn
    open_moves = {"fix": ctx.flow["moves"]["fix"]}
    errors = {f: 0 for f in ctx.ds.fields} | {"total_amount": 6}
    ctx.ws.save_state("stall", {"total_amount": 2})
    base = {"move": "fix", "fields": ["total_amount"], "reason": "r", "parsed": True}
    assert loop.check_move(ctx, {**base, "consults": []}, open_moves, errors, set(), False)["overruled"]
    d = loop.check_move(ctx, {**base, "consults": ["C-0001"]}, open_moves, errors, set(), False)
    assert d["overruled"] is None and d["reopened"] == ["total_amount"]
    ctx.ws.save_state("stall", {})


def test_with_a_fixed_holdout_the_trainer_never_sees_the_reserved_cases(dyn):
    ctx = dyn
    hidden = reserve(ctx)
    assert 0.25 < len(hidden) / len(ctx.train.case_ids) < 0.45 and hidden == reserve(ctx)
    for e in ctx.ws.read("experiments"):
        assert set(e["held_out"]) == hidden and not (set(e["visible"]) & hidden)
    runs = ctx.runner.ensure(ctx.working(), ctx.train.case_ids, 2)
    tools = TrainerTools(ctx, runs, hidden, "t")
    with pytest.raises(PermissionError):
        tools.case({"id": sorted(hidden)[0]}, "")
    assert reserve(Context.open(ctx.ws.root)) == hidden                                # the same cases after a restart


# ---- asking the senior ---------------------------------------------------------------------------------------

def test_the_trainer_asks_after_a_failure_and_the_conversation_is_on_record(dyn):
    consults = dyn.ws.read("consults")
    exps = {e["id"]: e for e in dyn.ws.read("experiments")}
    assert consults, "the simulated trainer asks when a field has failed before"
    for c in consults:
        assert c["rounds"] <= c["limits"]["max_rounds"] and c["closed_by"] == "the senior"
        assert [m["who"] for m in c["messages"]] == ["trainer", "senior", "trainer", "senior"]
        assert "❓" in c["messages"][1]["text"] and c["settled"] and "/5" in c["state"]
        follow = [e for e in exps.values() if c["id"] in e["consults"]]
        assert len(follow) == 1 and follow[0]["targets"] == c["targets"]
    per_round = {}
    for c in consults:
        per_round[c["round"]] = per_round.get(c["round"], 0) + 1
    assert max(per_round.values()) <= dyn.flow["consult"]["max_per_round"]


def test_the_senior_cannot_write_edits_through_a_consultation(dyn):
    consults = dyn.ws.read("consults")
    assert all(c["edits_removed"] == 1 for c in consults)                     # the simulated senior tries once per consultation
    assert not any("<edit" in m["text"] for c in consults for m in c["messages"] if m["who"] == "senior")
    assert all("removed by code" in c["messages"][1]["text"] for c in consults)
    text, n = strip_edits('ask <edits><edit op="set_card" field="a"><format>x</format></edit></edits> and <edit op="remove_tool" name="t"/> end')
    assert n == 2 and "<edit" not in text and text.startswith("ask ") and text.endswith(" end")


def test_the_skill_map_is_saved_and_handed_back_at_the_next_consultation(dyn):
    consults = dyn.ws.read("consults")
    assert len(consults) >= 2 and consults[0]["state_before"] == "" and consults[1]["state_before"] == consults[0]["state"]
    blobs = dyn.ws.blobs()
    second = next(c for c in dyn.ws.read("llm_calls") if c["purpose"].startswith(f"senior consult {consults[1]['id']} round 1"))
    assert "resume from:" in blobs[second["prompt"]] and consults[0]["state"].splitlines()[0] in blobs[second["prompt"]]
    assert dyn.ws.state("tutor")["consult"] == consults[-1]["id"]


def test_in_a_consultation_the_senior_sees_only_what_the_trainer_may_see(dyn):
    ctx = dyn
    hidden = reserve(ctx)
    runs = ctx.runner.ensure(ctx.working(), ctx.train.case_ids, 2)
    tools = TrainerTools(ctx, runs, hidden, "t")
    senior_tools = Consult(ctx, tools, ctx.flow, 9, "a step", ["quote_date"], "")._senior_tools()
    with pytest.raises(PermissionError):
        senior_tools["case"]({"id": sorted(hidden)[0]}, "")
    with pytest.raises(Exception):
        senior_tools["case"]({"id": ctx.ds.splits["val"][0]}, "")
    assert "edit" not in " ".join(senior_tools) and "E-0001" in senior_tools["experiment"]({"id": "E-0001"}, "")


def test_no_consultation_is_possible_once_the_round_has_used_its_allowance(dyn):
    ctx = dyn
    runs = ctx.runner.ensure(ctx.working(), ctx.train.case_ids, 2)
    last = max(c["round"] for c in ctx.ws.read("consults"))
    used = sum(1 for c in ctx.ws.read("consults") if c["round"] == last)
    c = Consult(ctx, TrainerTools(ctx, runs, set(), "t"), ctx.flow, last, "a step", ["quote_date"], "")
    assert c.left() == ctx.flow["consult"]["max_per_round"] - used
    if c.left() == 0:
        with pytest.raises(PermissionError):
            c.ask({"topic": "x"}, "I am stuck")


def test_turns_spent_talking_to_the_senior_do_not_use_up_the_trainers_turns():
    class LLM:
        n = 0

        def complete(self, role, system, prompt, purpose, sim_meta=None):
            self.n += 1
            text = '<call tool="ask_senior">hello</call>' if self.n <= 3 else ('<call tool="errors" field="x"/>' if self.n == 4 else "<edits></edits>")
            return type("R", (), {"text": text, "cost": 0.0, "call_id": f"L{self.n}"})()

    tools = {"ask_senior": lambda a, b: "the senior asks", "errors": lambda a, b: "rows"}
    out = run_agent(LLM(), "trainer", "s", "p", tools, "edits", "t", max_turns=2, free_tools=("ask_senior",), max_free_turns=3)
    assert out["turns"] == 5 and out["text"] == "<edits></edits>"            # three free turns, one tool turn, one final
    out = run_agent(LLM(), "trainer", "s", "p", tools, "edits", "t", max_turns=2, free_tools=("ask_senior",), max_free_turns=1)
    assert out["turns"] == 3                                                  # one free turn, then the talk uses up both counted turns


def test_a_dynamic_run_passes_every_verification_check(dyn):
    results = verify.run(dyn)
    assert len(results) == 16 and all(ok for _, ok, _ in results), [n for n, ok, _ in results if not ok]


# ---- skills the trainer uses itself, and the rethink ---------------------------------------------------------

def test_a_flow_file_that_leaves_settings_out_takes_the_classic_values_for_them():
    flow, problems = flowmod.parse('name = "mine"\n[round]\nmax_steps = 7\n')
    assert not problems and flow["round"]["max_steps"] == 7 and flow["round"]["planner"] == "code" and flow["skills"]["trainer"] == []


def test_the_trainer_sees_a_catalogue_of_skills_and_can_load_only_those(dyn):
    runs = dyn.runner.ensure(dyn.working(), dyn.train.case_ids, 2)
    # Offered in 24 real runs and never loaded, so the presets no longer offer it. The flow file can.
    assert "Skills you can load" not in system_prompt(dyn) and "use_skill" not in TrainerTools(dyn, runs, set(), "t").table()
    ctx = offering(dyn, "use_skill")
    prompt = system_prompt(ctx)
    assert "## Skills you can load" in prompt and "`critical_thinking`: Rethink a problem" in prompt and "`vendor/grilling`" in prompt
    runs = ctx.runner.ensure(ctx.working(), ctx.train.case_ids, 2)
    tools = TrainerTools(ctx, runs, set(), "t")
    text = tools.table()["use_skill"]({"name": "critical_thinking"}, "")
    assert "Observed or assumed" in text and "rival explanations" in text and not text.startswith("---")
    assert tools.skills_used == ["critical_thinking"]
    with pytest.raises(KeyError):
        tools.use_skill({"name": "senior_role"}, "")                # a skill the flow does not list cannot be loaded


def test_a_skill_of_your_own_becomes_available_by_naming_it_in_the_flow(problem, tmp_path):
    ctx = loop.init(str(problem), str(tmp_path / "w"), backend="sim", flow="dynamic")
    (ctx.ws.root / "skills").mkdir()
    (ctx.ws.root / "skills" / "five_whys.md").write_text("---\nname: five_whys\ndescription: Ask why five times.\n---\n# Five whys\nAsk why.\n")
    f = ctx.ws.root / "flow.toml"
    f.write_text(f.read_text().replace('trainer = ["critical_thinking",', 'trainer = ["five_whys", "critical_thinking",')
                 .replace("offers = []", 'offers = ["use_skill"]'))
    ctx = Context.open(ctx.ws.root)
    assert "`five_whys`: Ask why five times." in system_prompt(ctx)
    loop.round0(ctx)
    runs = ctx.runner.ensure(ctx.working(), ctx.train.case_ids, 2)
    assert TrainerTools(ctx, runs, set(), "t").use_skill({"name": "five_whys"}, "").endswith("# Five whys\nAsk why.")


def test_after_a_failed_proposal_the_next_one_carries_a_written_rethink(dyn):
    exps = dyn.ws.read("experiments")
    required = [e for e in exps if e["rethink_required"]]
    assert required, "the simulated trainer's first idea for some field fails"
    for e in required:
        earlier = [x for x in exps if x["id"] < e["id"] and set(x["targets"]) & set(e["targets"]) and x["kind"] == "fix"]
        assert earlier and earlier[-1]["verdict"] != "accepted"            # required only after a failure on that field
        assert all(k in e["rethink"] for k in ("believed:", "observed:", "wrong_assumption:", "rivals:", "checked:", "decision:"))
        assert e["skills_used"] == []          # the procedure is put in the step by code; no skill has to be loaded for it
    assert not any(e["rethink_required"] for e in exps if e["kind"] == "bootstrap")
    first_tries = [e for e in exps if e["kind"] == "fix" and not e["rethink_required"]]
    assert first_tries and all(e["rethink"] == "" for e in first_tries)


def test_an_answer_without_the_required_block_is_sent_back_once():
    class LLM:
        n = 0

        def complete(self, role, system, prompt, purpose, sim_meta=None):
            self.n += 1
            text = "<edits></edits>" if self.n == 1 else "<rethink>believed: x</rethink><edits></edits>"
            self.last = prompt
            return type("R", (), {"text": text, "cost": 0.0, "call_id": f"L{self.n}"})()

    llm = LLM()
    out = run_agent(llm, "trainer", "s", "p", {}, "edits", "t", max_turns=4, require=("rethink",))
    assert out["turns"] == 2 and "<rethink>" in out["text"] and "has no <rethink> block" in llm.last
    out = run_agent(LLM(), "trainer", "s", "p", {}, "edits", "t", max_turns=4)
    assert out["turns"] == 1                                             # nothing is required unless the step says so


def test_the_classic_flow_offers_no_skills_and_requires_no_rethink(finished):
    runs = finished.runner.ensure(finished.working(), finished.train.case_ids, 2)
    assert "use_skill" not in TrainerTools(finished, runs, set(), "t").table()
    assert "Skills you can load" not in system_prompt(finished)
    assert not any(e.get("rethink_required") or e.get("skills_used") for e in finished.ws.read("experiments"))


# ---- a lesson must not gain credit from a proposal that argued against it ------------------------------------

def test_naming_a_lesson_is_not_relying_on_it():
    from amls.kb import citations
    # The trainer's own words in the run with two planted false lessons.
    assert citations({"kb_used": "none (K-0006 considered; the weight exception contradicts it)"}) == ([], ["K-0006"])
    assert citations({"kb_used": "K-0003 (labels use one canonical format that differs from print), as a hypothesis only"}) == (["K-0003"], [])
    assert citations({"kb_used": "K-0001, K-0004"}) == (["K-0001", "K-0004"], [])
    assert citations({"kb_used": "K-0001 and K-0004; K-0007 does not hold here (c0012 is the amount due)"}) == (["K-0001", "K-0004"], ["K-0007"])
    assert citations({"kb_used": "K-0004", "kb_contradicted": "K-0006: c0054 follows the original, not the latest"}) == (["K-0004"], ["K-0006"])
    assert citations({"kb_used": "none (K-0002 considered, not needed)"}) == ([], [])
    assert citations({"kb_used": "none"}) == ([], [])
    assert citations({"kb_used": "K-0005", "kb_contradicted": "K-0005 fails here"}) == ([], ["K-0005"])      # both said: the contradiction wins


def test_a_contradicted_lesson_is_marked_disputed_and_cannot_become_proven(dyn):
    ctx = dyn
    item = {"id": "K-9999", "kind": "fixing", "scope": "universal", "status": "unverified", "tried": 0, "worked": 0, "worked_fields": [],
            "created_round": 0, "origin": {"problem": "elsewhere", "id": "K-1", "tried": 6, "worked": 6, "scope_there": "universal"},
            "evidence": [], "supersedes": [], "applies_when": "several versions", "statement": "always the latest", "general": "always the latest"}
    ctx.kb.save(item)
    path = ctx.ws.log_path("experiments")
    keep = path.read_text()
    try:
        base = dict(ctx.ws.read("experiments")[0])
        for n, (used, contra, verdict) in enumerate([([], ["K-9999"], "accepted")], 1):
            ctx.ws.append("experiments", {**base, "id": f"E-90{n:02d}", "kb_used": used, "kb_contradicted": contra, "verdict": verdict})
        ctx.kb.refresh_counts()
        it = ctx.kb.get("K-9999")
        assert it["status"] == "disputed" and it["contradicted"] == 1 and it["worked"] == 0 and it["contradicted_in"] == ["E-9001"]
        assert "found false here 1 time(s)" in ctx.kb.index_line(it)
        for n in range(2, 6):          # even after four accepted uses elsewhere, one contradiction keeps it from "proven"
            ctx.ws.append("experiments", {**base, "id": f"E-90{n:02d}", "targets": [ctx.ds.fields[n]], "kb_used": ["K-9999"],
                                          "kb_contradicted": [], "verdict": "accepted"})
        ctx.kb.refresh_counts()
        it = ctx.kb.get("K-9999")
        assert it["worked"] == 4 and it["contradicted"] == 1 and it["status"] == "candidate"
    finally:
        path.write_text(keep)
        (ctx.kb.dir / "K-9999.md").unlink()
        ctx.kb.refresh_counts()
