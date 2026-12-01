"""The problem kept apart for the pre-registered test: maintenance work orders."""
import json

from amls import datagen, datagen_workorders as wo, loop, verify
from amls.scoring import is_correct
from amls.trainer import skill


def _truth(root):
    return {r["case_id"]: r for r in (json.loads(x) for x in (root / "sealed" / "truth.jsonl").read_text().splitlines())}


def test_each_seed_is_its_own_instance_of_the_problem(tmp_path):
    a = datagen.generate("workorders", tmp_path / "a", seed=1)
    datagen.generate("workorders", tmp_path / "b", seed=2)
    datagen.generate("workorders", tmp_path / "a2", seed=1)
    assert a["fields"] == 18 and a["splits"] == {"train": 60, "val": 30, "test": 30}
    ta, tb, ta2 = _truth(tmp_path / "a"), _truth(tmp_path / "b"), _truth(tmp_path / "a2")
    assert ta == ta2                                                              # the same seed gives the same data
    codes = lambda t: {(r["party"], r["cells"]["site_code"]["truth"]) for r in t.values()}
    assert not codes(ta) & codes(tb)                                              # another seed: other sites or other codes
    assert (tmp_path / "a" / "cases" / "c0001" / "doc1.txt").read_text() != (tmp_path / "b" / "cases" / "c0001" / "doc1.txt").read_text()


def test_the_truth_is_consistent_and_a_share_of_the_labels_is_wrong(tmp_path):
    datagen.generate("workorders", tmp_path / "p", seed=3)
    truth = _truth(tmp_path / "p")
    cells = [c for r in truth.values() for c in r["cells"].values()]
    wrong = [c for c in cells if c["label"] != c["truth"]]
    assert 0.03 < len(wrong) / len(cells) < 0.10 and all(c["planted"] == "corrupt" for c in wrong)
    assert {c["planted"] for c in cells} >= {"none", "corrupt", "unseen_key"}
    # Each mapped code follows its key within the instance: one code per site, per technician, per fault class.
    for key, code in (("site_name", "site_code"), ("technician_name", "technician_id"), ("fault_class", "fault_code")):
        seen = {}
        for r in truth.values():
            seen.setdefault(r["cells"][key]["truth"], set()).add(r["cells"][code]["truth"])
        assert all(len(v) == 1 for v in seen.values()) and len(seen) >= 6
    # The total is hours times the contractor's rate plus parts, to the cent, and decimal hours have two places.
    for r in truth.values():
        c = r["cells"]
        assert len(c["labour_hours"]["truth"].split(".")[1]) == 2 and float(c["total_cost"]["truth"]) >= float(c["parts_cost"]["truth"])
    # Sites that appear only in validation and test cannot have their code learned.
    train_sites = {r["party"] for r in truth.values() if r["split"] == "train"}
    assert all(r["party"] not in train_sites for r in truth.values() if r["cells"]["site_code"]["planted"] == "unseen_key")


def test_the_documents_print_what_the_conventions_need(tmp_path):
    datagen.generate("workorders", tmp_path / "p", seed=4)
    truth = _truth(tmp_path / "p")
    styles = set()
    for cid, r in truth.items():
        docs = "\n".join(p.read_text() for p in sorted((tmp_path / "p" / "cases" / cid).iterdir()))
        c = r["cells"]
        assert c["work_order_number"]["truth"] in docs and c["site_name"]["truth"] in docs
        assert c["site_code"]["truth"] not in docs and c["technician_id"]["truth"] not in docs and c["fault_code"]["truth"] not in docs
        if "report missing" not in c["labour_hours"]["scenario"]:
            assert "Time on site:" in docs and "Rate:" in docs
            styles |= {s for s in c["labour_hours"]["scenario"] if s.startswith("hours as")}
    assert styles == {"hours as h_min", "hours as colon", "hours as decimal"}
    assert wo.show_hours(2.5, "h_min") == "2 h 30 min" and wo.show_hours(2.5, "colon") == "2:30" and wo.show_hours(2.5, "decimal") == "2.5 h"


def test_the_agents_instructions_describe_none_of_its_conventions():
    pages = " ".join(skill(n) for n in ("trainer_role", "trainer_consult", "trainer_graph", "trainer_planner", "senior_role",
                                        "senior_consult_role", "critical_thinking", "scientific_method")).lower()
    import re
    for word in ("work order", "technician", "downtime", "warranty", "asset tag", "leading zero", "fault", "follow-up", "labour"):
        assert not re.search(rf"\b{word}", pages), word                           # "default" is not "fault"


def test_the_loop_runs_on_it_and_passes_every_check(tmp_path):
    datagen.generate("workorders", tmp_path / "p", seed=5, n_train=24, n_val=12, n_test=12)
    ctx = loop.init(str(tmp_path / "p"), str(tmp_path / "ws"), backend="sim", flow="full")
    loop.round0(ctx)
    loop.run_round(ctx)
    loop.final_test(ctx)
    assert all(ok for _, ok, _ in verify.run(ctx))
    t = ctx.ws.read("tests")[-1]
    assert t["test_raw"] > t["test_raw_v000"] and is_correct("yes", "YES")


def test_what_is_carried_to_another_problem_names_no_case_of_the_one_it_came_from(full, tmp_path):
    """Found by the pilot of the registered test: text carried over from the earlier run named four of its cases, and
    one of those identifiers names a validation case in the new problem."""
    import re

    from amls import graph
    from amls.util import without_case_ids
    assert without_case_ids("Opened c0042 and C0060, not c9999 or abc0042.", {"c0042", "c0060"}) == \
        "Opened a case of that problem and a case of that problem, not c9999 or abc0042."
    src = full
    some = src.ds.splits["train"][0]
    kept = (src.ws.root / "log" / "journey.jsonl").read_text()
    j = src.ws.read("journey")[0]
    src.ws.append("journey", {**j, "rivals": [{"for": j["causes"][0]["name"] if j.get("causes") else "x", "text": f"Seen in {some}.",
                                              "ruled_out": f"Opened {some}: not so."}]})
    item = next(iter(src.kb.items()))
    saved = dict(item)
    src.kb.save({**item, "scope": "universal", "status": "candidate", "general": f"Check a case like {some} first.", "applies_when": f"as in {some}"})
    try:
        datagen.generate("workorders", tmp_path / "p", seed=6, n_train=24, n_val=12, n_test=12)
        ctx = loop.init(str(tmp_path / "p"), str(tmp_path / "ws"), backend="sim", flow="full", kb_from=str(src.ws.root))
        carried = (ctx.ws.root / "kb" / graph.PRIOR).read_text() + " ".join(p.read_text() for p in (ctx.ws.root / "kb" / "items").glob("K-*.md"))
        assert "a case of that problem" in carried and not re.search(r"\bc\d{4}\b", carried)
    finally:
        (src.ws.root / "log" / "journey.jsonl").write_text(kept)
        src.kb.save(saved)


# ---- three defects the registered test T1 exposed -----------------------------------------------------------------

def test_an_agent_cannot_put_the_name_of_a_case_it_was_not_shown_into_the_record(fresh):
    """In T1 a trainer cited a test case in its reasoning. It had never been shown the case, and the senior's digest
    then quoted the citation. The name is now taken out of every reply before any code reads it."""
    from amls.protocol import NOT_SHOWN, case_guard, run_agent
    ctx = fresh
    train, val, test = ctx.ds.splits["train"], ctx.ds.splits["val"], ctx.ds.splits["test"]
    held = {train[0]}
    guard = case_guard(ctx, held, where="unit")
    text, named = guard(f"Only {train[1]} shows it; {test[0]} and {val[0]} do not, nor does {train[0]}. x{test[0]}y stays.")
    assert named == sorted({test[0], val[0], train[0]}) and train[1] in text and f"x{test[0]}y" in text
    assert not any(f" {c} " in text or f" {c}." in text or f"; {c}" in text for c in (val[0], train[0])) and text.count(NOT_SHOWN) == 3
    assert guard(f"Only {train[1]} shows it.") == (f"Only {train[1]} shows it.", [])
    ev = [e for e in ctx.ws.read("events") if e["type"] == "case_not_shown_named"]
    assert len(ev) == 1 and ev[0]["data"] == {"where": "unit", "cases": 3}           # how many, never which

    class LLM:                                    # names a test case in its final answer, then answers again without it
        n = 0

        def complete(self, role, system, prompt, purpose, sim_meta=None):
            self.n += 1
            self.last = prompt
            body = f"alternative: {test[0]} has label NO" if self.n == 1 else f"alternative: {train[1]} has label NO"
            return type("R", (), {"text": f"<form>{body}</form><edits></edits>", "cost": 0.0, "call_id": f"L{self.n}"})()

    llm = LLM()
    out = run_agent(llm, "trainer", "s", "p", {}, "edits", "t", max_turns=5, guard=case_guard(ctx, held, where="t"))
    assert out["turns"] == 2 and out["cases_not_shown_named"] == 1 and train[1] in out["text"]
    assert test[0] not in llm.last and NOT_SHOWN in llm.last and "name that case" in llm.last   # the next prompt never holds the name

    class Stubborn(LLM):                          # keeps naming it: told once, and the name still never gets through
        def complete(self, role, system, prompt, purpose, sim_meta=None):
            self.n += 1
            self.last = prompt
            return type("R", (), {"text": f"<edits>see {test[0]}</edits>", "cost": 0.0, "call_id": f"L{self.n}"})()

    out = run_agent(Stubborn(), "trainer", "s", "p", {}, "edits", "t", max_turns=5, guard=case_guard(ctx, held, where="t"))
    assert out["turns"] == 2 and test[0] not in out["text"] and NOT_SHOWN in out["text"] and out["cases_not_shown_named"] == 2
    out = run_agent(LLM(), "trainer", "s", "p", {}, "edits", "t", max_turns=5)       # no guard given: nothing changes
    assert out["turns"] == 1 and test[0] in out["text"]


def test_a_locked_test_cut_short_and_started_again_is_one_use(fresh):
    """In T1 a usage limit stopped a run in the middle of its locked test. The resumed run started the test again and
    the counter read two uses for one record."""
    ctx = fresh
    loop.round0(ctx)
    loop.run_round(ctx)
    version = ctx.champion().version
    ctx.ws.save_state("test_uses", {"n": 1, "open": version})          # the state an interrupted test leaves behind
    t = loop.final_test(ctx)
    assert t["use"] == 1 and len(ctx.ws.read("tests")) == 1 and ctx.ws.state("test_uses") == {"n": 1}
    assert "locked_test_resumed" in [e["type"] for e in ctx.ws.read("events")]
    checks = {name: ok for name, ok, _ in verify.run(ctx)}
    assert checks["The locked test split was used only through `amls test`, and each use is counted"]
    t = loop.final_test(ctx)                                               # a second, deliberate use is a second use
    assert t["use"] == 2 and len(ctx.ws.read("tests")) == 2 and ctx.ws.state("test_uses") == {"n": 2}
    ctx.ws.save_state("test_uses", {"n": 3, "open": "v999"})               # cut short on another bundle: this one is new
    assert loop.final_test(ctx)["use"] == 4


def test_label_fitting_is_not_judged_by_a_count_on_a_field_with_two_values(tmp_path):
    """In T1 every wrong label a bundle 'reproduced' was in a yes-or-no field, where any mistake on a wrongly labelled
    cell is the wrong label. Such fields are judged by comparing two error rates instead."""
    from amls import report
    datagen.generate("workorders", tmp_path / "p", seed=8, n_train=24, n_val=12, n_test=12)
    ctx = loop.init(str(tmp_path / "p"), str(tmp_path / "ws"), backend="sim", flow="full")
    loop.round0(ctx)
    assert report.label_fitting(ctx, "v000", "test") is None               # the test split has not been run
    loop.run_round(ctx)
    loop.final_test(ctx)
    lf = report.label_fitting(ctx, ctx.champion().version, "test")
    assert lf["two_valued_fields"] == ["follow_up", "warranty"]
    truth = _truth(tmp_path / "p")
    test = [r for r in truth.values() if r["split"] == "test"]
    wrong = lambda fields: sum(1 for r in test for f in fields if r["cells"][f]["planted"] == "corrupt")
    many = [f for f in wo.FIELDS if f not in ("follow_up", "warranty")]
    assert lf["many_valued"]["wrong_labels"] == wrong(many) and lf["many_valued"]["reproduced"] <= lf["many_valued"]["wrong_labels"]
    t = lf["two_valued"]
    assert t["wrong_label_cells"] == wrong(["follow_up", "warranty"]) and t["right_label_cells"] > 0
    assert 0 <= t["error_rate_right_labels"] <= 1

