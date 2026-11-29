"""The code skeleton: the parts no agent can edit."""
import datetime as dt
import json

import pytest

from amls import audit, datagen, gate, sandbox, scoring
from amls.dataset import AccessError, Dataset
from amls.store import Workspace
from amls.util import read_jsonl


# ---- data ------------------------------------------------------------------

def test_generator_is_deterministic(tmp_path):
    a = datagen.generate("quotes", tmp_path / "a", seed=3, n_train=10, n_val=6, n_test=6)
    b = datagen.generate("quotes", tmp_path / "b", seed=3, n_train=10, n_val=6, n_test=6)
    assert a["planted"] == b["planted"]
    assert (tmp_path / "a" / "labels.jsonl").read_text() == (tmp_path / "b" / "labels.jsonl").read_text()


def test_rare_parties_never_appear_in_training(problem):
    truth = read_jsonl(problem / "sealed" / "truth.jsonl")
    train_parties = {r["party"] for r in truth if r["split"] == "train"}
    rare = {r["party"] for r in truth if any(c["planted"] == "unseen_key" for c in r["cells"].values())}
    assert rare and not (rare & train_parties)


def test_planted_label_problems_exist(problem):
    kinds = {c["planted"] for r in read_jsonl(problem / "sealed" / "truth.jsonl") for c in r["cells"].values()}
    assert {"corrupt", "unsupported", "unseen_key", "none"} <= kinds


def test_second_problem_has_a_reversed_convention(tmp_path):
    datagen.generate("shipments", tmp_path / "s", seed=7, n_train=20, n_val=6, n_test=6)
    rows = read_jsonl(tmp_path / "s" / "sealed" / "truth.jsonl")
    assert any("precedence:first" in r["cells"]["booked_weight_kg"]["needs"] for r in rows)
    assert all("/" in r["cells"]["ship_date"]["truth"] for r in rows)  # DD/MM/YYYY, not ISO


# ---- the split rule -----------------------------------------------------------

def test_training_view_refuses_validation_and_test_cases(problem):
    ds = Dataset(problem)
    train = ds.view("train")
    assert train.labels(ds.splits["train"][0])
    for split in ("val", "test"):
        with pytest.raises(AccessError):
            train.labels(ds.splits[split][0])
        with pytest.raises(AccessError):
            train.docs(ds.splits[split][0])


# ---- scoring -------------------------------------------------------------------

@pytest.mark.parametrize("out,label,ok", [
    ("NET30", "net30", True), ("  2026-03-12 ", "2026-03-12", True), ("12 March 2026", "2026-03-12", False),
    ("", "", True), ("not found", "", True), ("12,450.00", "12450.00", False), ("x", "", False)])
def test_scoring_is_exact_after_trimming(out, label, ok):
    assert scoring.is_correct(out, label) is ok


# ---- label audit and hints -------------------------------------------------------

def test_dates_are_recognised_in_every_printed_style():
    d = dt.date(2026, 3, 12)
    for text in ("12 March 2026", "March 12, 2026", "12-Mar-2026", "2026.03.12", "2026-03-12", "12/03/2026"):
        assert audit.parse_date(text) == d


def test_support_classes():
    text = audit.docs_text([{"name": "d", "text": "Issued: March 12, 2026\nGrand total  EUR 12,450.00\nDelivery within 7 weeks"}])
    assert audit.support_class("EUR", text) == "direct"
    assert audit.support_class("2026-03-12", text) == "normalised"
    assert audit.support_class("12450.00", text) == "normalised"
    assert audit.support_class("49", text) == "unexplained"      # 7 weeks -> 49 days is derived, not printed
    assert audit.support_class("SUP-1234", text) == "unexplained"
    assert audit.support_class("", text) == "empty"


def test_a_number_inside_a_longer_number_is_not_support():
    text = audit.docs_text([{"name": "d", "text": "Amount 1,049.50"}])
    assert audit.support_class("49", text) == "unexplained"


def test_error_hints_follow_the_blueprint_table():
    text = audit.docs_text([{"name": "d", "text": "Date: 30 January 2026\nRevision 2 issued 10 February 2026\nPO-17462"}])
    assert audit.hint("2026-02-10", "10 February 2026", text) == "format"
    assert audit.hint("2026-02-10", "2026-01-30", text) == "wrong_candidate"
    assert audit.hint("2026-02-10", "2026-02-11", text) == "reading"
    assert audit.hint("2026-02-10", "", text) == "empty_output"
    assert audit.hint("", "PO-17462", text) == "should_be_empty"
    assert audit.hint("SUP-1", "", text) == "label_not_in_docs"
    assert audit.hint("x", "x", text) == "ok"


def test_audit_finds_the_mapped_code_and_flags_planted_wrong_codes(problem):
    ds = Dataset(problem)
    ledger = audit.initial_ledger(ds)
    keys = audit.discover_keys(ds.view("train"), ledger)
    assert keys == ["supplier_name"]
    ledger = audit.apply_mappings(ds, ledger, keys)
    assert "supplier_code" in ledger["mapped_fields"]
    truth = {r["case_id"]: r["cells"] for r in read_jsonl(problem / "sealed" / "truth.jsonl")}
    flagged = [k for k, v in ledger["cells"].items() if v["status"] == "conflicting" and k.endswith("|supplier_code")]
    planted = [f"{c}|supplier_code" for c, cells in truth.items() if cells["supplier_code"]["planted"] == "corrupt"]
    assert set(flagged) <= set(planted) | {k for k in flagged if truth[k.split("|")[0]]["supplier_name"]["planted"] == "corrupt"}


# ---- the tool sandbox --------------------------------------------------------------

def test_sandbox_rejects_unsafe_code_statically():
    assert sandbox.check_code("import os\ndef run(v):\n    return v\n")
    assert sandbox.check_code("def run(v):\n    return open('/etc/passwd').read()\n")
    assert sandbox.check_code("def run(v):\n    return ().__class__\n")
    assert sandbox.check_code("def helper(v):\n    return v\n")           # no run()
    assert not sandbox.check_code("import re\ndef run(v):\n    return re.sub(',', '', v)\n")


def test_sandbox_blocks_imports_at_run_time_and_survives_errors():
    code = "def run(v):\n    import socket\n    return 1\n"
    r = sandbox.run_tools({"t": code}, [{"tool": "t", "args": ["x"]}])[0]
    assert not r["ok"] and "not allowed" in r["error"]
    good = "def run(v):\n    return v.replace(',', '')\n"
    r = sandbox.run_tools({"t": good}, [{"tool": "t", "args": ["1,200"]}, {"tool": "t", "args": [None]}])
    assert r[0] == {"ok": True, "value": "1200"} and not r[1]["ok"]


# ---- the gate ----------------------------------------------------------------------------

def _m(pattern):
    """pattern: field -> list of per-case [rep0, rep1]."""
    return {(f"c{i:04d}", f): reps for f, rows in pattern.items() for i, reps in enumerate(rows)}


def _cmp(old, new, targets, unseen=()):
    fields = sorted(old)
    return gate.compare(_m(old), _m(new), fields, list(_m(old)), targets, set(unseen))


def test_gate_accepts_a_clear_gain():
    old = {"a": [[0, 0]] * 6 + [[1, 1]] * 4, "b": [[1, 1]] * 10}
    new = {"a": [[1, 1]] * 10, "b": [[1, 1]] * 10}
    d = gate.decide(_cmp(old, new, ["a"], unseen=["c0000", "c0001"]), {"a": 0, "b": 0})
    assert d["accept"] and not d["reasons"]


def test_gate_rejects_a_gain_no_larger_than_noise():
    old = {"a": [[0, 1], [1, 0], [0, 0], [1, 1]], "b": [[1, 1]] * 4}
    new = {"a": [[1, 1], [1, 0], [0, 1], [1, 1]], "b": [[1, 1]] * 4}
    d = gate.decide(_cmp(old, new, ["a"]), {"a": 2, "b": 0})
    assert not d["accept"] and "below the threshold" in d["reasons"][0]


def test_gate_rejects_the_five_gained_six_lost_pattern():
    old = {"a": [[0, 0]] * 5 + [[1, 1]] * 6, "b": [[1, 1]] * 11}
    new = {"a": [[1, 1]] * 5 + [[0, 0]] * 6, "b": [[1, 1]] * 11}
    assert not gate.decide(_cmp(old, new, ["a"]), {"a": 0, "b": 0})["accept"]


def test_gate_rejects_a_fix_that_breaks_another_field():
    old = {"a": [[0, 0]] * 6 + [[1, 1]] * 4, "b": [[1, 1]] * 10}
    new = {"a": [[1, 1]] * 10, "b": [[0, 0]] * 3 + [[1, 1]] * 7}
    d = gate.decide(_cmp(old, new, ["a"]), {"a": 0, "b": 0})
    assert not d["accept"] and any("another field b lost" in r for r in d["reasons"])


def test_gate_rejects_a_fix_that_only_works_on_the_cases_the_trainer_saw():
    old = {"a": [[0, 0]] * 8 + [[1, 1]] * 2, "b": [[1, 1]] * 10}
    new = {"a": [[1, 1]] * 4 + [[0, 0]] * 4 + [[1, 1]] * 2, "b": [[1, 1]] * 10}
    d = gate.decide(_cmp(old, new, ["a"], unseen=["c0004", "c0005", "c0006", "c0007"]), {"a": 0, "b": 0})
    assert not d["accept"] and any("not shown" in r for r in d["reasons"])


def test_noise_is_the_spread_between_identical_runs():
    m = _m({"a": [[0, 1], [1, 1], [1, 0], [0, 1]]})
    assert gate.totals(m, m) == [2, 3] and gate.spread(m, m) == 1 and gate.flips(m, m) == 3
    assert gate.stable_errors(_m({"a": [[0, 0], [0, 1]]}), [("c0000", "a"), ("c0001", "a")]) == [("c0000", "a")]


# ---- records -----------------------------------------------------------------------------------

def test_event_log_detects_tampering(tmp_path):
    ws = Workspace(tmp_path / "w", create=True)
    ws.save_config({})
    for i in range(5):
        ws.event("tick", i=i)
    assert ws.verify_chain()[0]
    path = ws.log_path("events")
    lines = path.read_text().splitlines()
    rec = json.loads(lines[2])
    rec["data"]["i"] = 99
    lines[2] = json.dumps(rec, sort_keys=True)
    path.write_text("\n".join(lines) + "\n")
    assert not Workspace(tmp_path / "w").verify_chain()[0]


def test_event_log_detects_a_removed_line(tmp_path):
    ws = Workspace(tmp_path / "w", create=True)
    ws.save_config({})
    for i in range(4):
        ws.event("tick", i=i)
    path = ws.log_path("events")
    lines = path.read_text().splitlines()
    path.write_text("\n".join(lines[:1] + lines[2:]) + "\n")
    assert not Workspace(tmp_path / "w").verify_chain()[0]


def test_blobs_are_stored_once(tmp_path):
    ws = Workspace(tmp_path / "w", create=True)
    a, b = ws.put_blob("same text"), ws.put_blob("same text")
    assert a == b and len(ws.blobs()) == 1 and ws.blobs()[a] == "same text"


def test_noise_counts_unstable_cells_even_when_their_flips_cancel():
    # 8 cells flip between two runs, 4 each way: the net difference is zero, the noise is not.
    old = _m({"a": [[0, 1]] * 4 + [[1, 0]] * 4 + [[1, 1]] * 12})
    assert gate.spread(old, old) == 0 and gate.flips(old, old) == 8
    se = gate.std_error(old, old, old)
    assert 1.9 < se < 2.1                      # sqrt(8 flips / 2), both sides equally unstable
    assert gate.floor_from_flips(8) == 2.0


def test_gate_does_not_reject_a_real_gain_over_a_noisy_neighbour():
    # The first real run rejected a +23 gain because a neighbour with 19 flipping cells dipped by 2.5.
    noisy_old = [[0, 1]] * 10 + [[1, 0]] * 9 + [[1, 1]] * 21
    noisy_new = [[1, 0]] * 8 + [[0, 1]] * 6 + [[0, 0]] * 5 + [[1, 1]] * 21   # about 2.5 cells lower, all of it churn
    old = {"a": [[0, 0]] * 23 + [[1, 1]] * 17, "b": noisy_old}
    new = {"a": [[1, 1]] * 40, "b": noisy_new}
    cmp = _cmp(old, new, ["a"])
    assert cmp["per_field"]["b"]["gain"] == -2.5 and cmp["per_field"]["b"]["noise"] > 2
    assert gate.decide(cmp, {"a": 0, "b": 0})["accept"]


def test_gate_still_rejects_a_stable_neighbour_that_breaks():
    old = {"a": [[0, 0]] * 23 + [[1, 1]] * 17, "b": [[1, 1]] * 40}
    new = {"a": [[1, 1]] * 40, "b": [[0, 0]] * 3 + [[1, 1]] * 37}
    d = gate.decide(_cmp(old, new, ["a"]), {"a": 0, "b": 0})
    assert not d["accept"] and d["lost_fields"] == ["b"]


def test_status_rules_never_exclude_a_label_that_is_printed_in_the_documents(problem):
    """A wrong-candidate error is an extraction error, however sure the extractor is."""
    ds = Dataset(problem)
    ledger = audit.apply_mappings(ds, audit.initial_ledger(ds), ["supplier_name"])
    train = ds.splits["train"]
    truth = {r["case_id"]: r["cells"] for r in read_jsonl(problem / "sealed" / "truth.jsonl")}
    multi = [c for c in train if "precedence:latest" in truth[c]["quote_date"]["needs"] and truth[c]["quote_date"]["planted"] == "none"][:3]
    assert multi
    run = {c: dict(ds.labels(c)) for c in train}                       # an extractor that is right everywhere...
    for c in multi:                                                    # ...except it picks the superseded date
        run[c]["quote_date"] = truth[c]["quote_date"]["naive"]
    ledger, changes = audit.update_statuses(ds, ledger, {"train": [run, run]})
    assert all(ledger["cells"][f"{c}|quote_date"]["status"] == "ok" for c in multi)


def test_status_rules_exclude_nothing_when_exceptions_are_many(problem):
    ds = Dataset(problem)
    ledger = audit.apply_mappings(ds, audit.initial_ledger(ds), ["supplier_name"])
    train = ds.splits["train"]
    run = {c: dict(ds.labels(c)) for c in train}
    unexplained = [c for c in train if ledger["cells"][f"{c}|lead_time_days"]["support"] == "unexplained"]
    few, many = unexplained[:2], unexplained[:8]
    for wrong, expect in ((few, "unsupported"), (many, "ok")):
        led = audit.apply_mappings(ds, audit.initial_ledger(ds), ["supplier_name"])
        r = {c: dict(v) for c, v in run.items()}
        for c in wrong:
            r[c]["lead_time_days"] = ""
        if len(wrong) / len(train) > 0.1:
            # keep the field above 90% so that only the cap can stop the exclusion
            assert len(train) - len(wrong) >= 0.8 * len(train)
        led, _ = audit.update_statuses(ds, led, {"train": [r, r]}, min_field_acc=0.75)
        assert {led["cells"][f"{c}|lead_time_days"]["status"] for c in wrong} == {expect}
