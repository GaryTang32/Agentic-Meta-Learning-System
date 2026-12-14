"""Knowledge carried from another instance of the same problem: same fields, other names, codes and tables."""
import re
import shutil

import pytest

from amls import datagen, loop, verify
from amls.kb import KB, item_to_md, run_check, same_family
from amls.trainer import TrainerTools, _hit_list
from amls.util import without_instance_values


def test_values_of_the_earlier_instance_are_taken_out_and_shared_ones_stay():
    there = {"S-5433", "Kirkstead Sawmill", "YES", "P1", "60", "14", "2024-03-14", "AT-699"}
    here = {"S-1001", "YES", "P1", "60"}
    text = "Kirkstead Sawmill maps to S-5433 in 14 of 60 labels (P1, YES). AT-699 is stripped; XS-54330 and AT-6990 are other strings. Seen 2024-03-14."
    out = without_instance_values(text, there, here)
    assert out == ("(a value of that instance) maps to (a value of that instance) in 14 of 60 labels (P1, YES). (a value of that instance) "
                   "is stripped; XS-54330 and AT-6990 are other strings. Seen (a value of that instance).")


def test_record_numbers_of_the_earlier_run_are_taken_out_and_lists_of_them_shortened():
    from amls.util import without_record_ids
    text = ("Fixed in E-0004 and E-0006, see K-0006. Wrong on a case of that problem, a case of that problem and a case of that problem and others; "
            "labelled (a value of that instance), (a value of that instance). One a case of that problem alone. E-00045 is no record.")
    assert without_record_ids(text) == ("Fixed in experiments there, see another lesson there. Wrong on several cases of that problem; "
                                        "labelled (values of that instance). One a case of that problem alone. E-00045 is no record.")


@pytest.fixture(scope="module")
def other_instance(tmp_path_factory):
    root = tmp_path_factory.mktemp("data2") / "quotes"
    datagen.generate("quotes", root, seed=8, n_train=40, n_val=20, n_test=20)
    return root


@pytest.fixture()
def source(finished, other_instance, tmp_path):
    """A copy of a finished run with one field-level lesson of the kind a real senior writes: it names fields, a case and
    values of its own instance, has no general form, and carries a check that reads only the data."""
    root = tmp_path / "source"
    shutil.copytree(finished.ws.root, root, ignore=shutil.ignore_patterns("graph.lbug*", "index.sqlite*"))
    train = finished.train
    key, code = "supplier_name", "supplier_code"
    from amls.dataset import Dataset
    there = {v for c in train.case_ids for v in train.labels(c).values()}
    new = Dataset(str(other_instance)).view("train")
    here = {v for c in new.case_ids for v in new.labels(c).values()}
    case = train.case_ids[0]
    value = sorted(v for v in there - here if re.fullmatch(r"[A-Z]+-\d+", v))[0]          # a code only the earlier instance has
    name = sorted(v for v in there & here if re.fullmatch(r"[A-Za-z .&]{6,}", v))[0]      # a name both instances use
    it = {"id": "K-0900", "kind": "data", "scope": "problem", "status": "candidate", "author": "senior", "tried": 2, "worked": 2,
          "created_round": 1, "evidence": ["E-0001"],
          "check": {"type": "mapping", "key_field": key, "field": code, "min_consistency": "0.5"},
          "check_result": {"passed": True, "detail": "measured on the earlier instance"},
          "applies_when": f"{code} is empty although {key} is printed, as in {case}",
          "statement": f"{key} predicts {code} in 38 of 40 labels: {name} gives {value}. Load the mapping into memory (E-0001); {case} stays wrong."}
    (root / "kb" / "items" / "K-0900.md").write_text(item_to_md(it), encoding="utf-8")
    return root, it, name, value, case


def carried(ctx, source_id):
    return next(i for i in ctx.kb.items() if i["origin"]["id"] == source_id)


def test_a_lesson_from_another_instance_arrives_with_its_fields_and_without_that_instances_cases_and_values(source, other_instance, tmp_path):
    root, src, name, value, case = source
    ctx = loop.init(str(other_instance), str(tmp_path / "b"), backend="sim", flow="classic", kb_from=str(root))
    it = carried(ctx, "K-0900")
    assert same_family(it) and it["status"] == "unverified" and it["tried"] == 0 and it["scope"] == "problem"
    assert "supplier_name predicts supplier_code in 38 of 40 labels" in it["statement"]              # the fields and the counts stay
    assert value not in it["statement"] and f"{name} gives (a value of that instance)" in it["statement"]   # a shared name stays
    assert not re.search(r"\bc\d{4}\b", it["statement"] + it["applies_when"]) and "a case of that problem" in it["applies_when"]
    assert "E-0001" not in it["statement"] and "(an experiment there)" in it["statement"]
    # every live lesson of the earlier instance came, each as a hypothesis, and none of them retired or failed
    assert all(same_family(i) and i["status"] == "unverified" for i in ctx.kb.items())
    live = {i["id"] for i in KB(type("W", (), {"root": root})()).items() if i["status"] not in ("note", "failed")}
    assert {i["origin"]["id"] for i in ctx.kb.items()} == live


def test_a_data_check_is_run_again_on_this_instance_and_its_result_here_is_what_the_trainer_reads(source, other_instance, tmp_path):
    root, src, *_ = source
    ctx = loop.init(str(other_instance), str(tmp_path / "b"), backend="sim", flow="classic", kb_from=str(root))
    it = carried(ctx, "K-0900")
    here = run_check(src["check"], ctx.train, ctx.ledger, [])
    assert it["check"] == src["check"] and it["check_result"] == here and "measured on the earlier instance" not in str(it["check_result"])
    lines = ctx.kb.rule_lines(it)
    assert "from another instance of this problem" in lines and "lesson from that instance: " in lines and "general form: " not in lines
    assert f"code's check of it on this instance: {'holds' if here['passed'] else 'does not hold'} ({here['detail']})" in lines
    loop.round0(ctx)
    tools = TrainerTools(ctx, ctx.runner.ensure(ctx.working(), ctx.train.case_ids, 2), set(), "t", kb_on=True)
    text = _hit_list(ctx, tools, "supplier_code empty mapping supplier_name memory", 5)
    assert it["id"] in tools.kb_listed and "was learned on these same fields with other names, codes and tables" in text


def test_general_carries_only_general_forms_even_from_the_same_problem(source, other_instance, tmp_path):
    root, *_ = source
    ctx = loop.init(str(other_instance), str(tmp_path / "b"), backend="sim", flow="classic", kb_from=str(root), kb_carry="general")
    items = ctx.kb.items()
    assert items and not any(same_family(i) for i in items) and "K-0900" not in {i["origin"]["id"] for i in items}
    assert all(not any(f in i["statement"] for f in ctx.ds.fields) for i in items)
    loop.round0(ctx)
    tools = TrainerTools(ctx, ctx.runner.ensure(ctx.working(), ctx.train.case_ids, 2), set(), "t", kb_on=True)
    text = _hit_list(ctx, tools, items[0]["general"], 5)
    assert "general form: " in text and "another instance of this problem" not in text


def test_a_run_that_starts_with_lessons_from_another_instance_passes_every_check(source, other_instance, tmp_path):
    root, *_ = source
    ctx = loop.init(str(other_instance), str(tmp_path / "b"), backend="sim", flow="full", steps_per_round=2, kb_from=str(root))
    loop.round0(ctx)
    for _ in range(2):
        loop.run_round(ctx)
    loop.final_test(ctx)
    results = verify.run(ctx)
    assert all(ok for _, ok, _ in results), [n for n, ok, _ in results if not ok]
    assert [e for e in ctx.ws.read("events") if e["type"] == "knowledge_imported"][0]["data"]["items"]
