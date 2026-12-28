"""The registered test T8 (docs/prereg/T8.md): its scripts, run on the simulator, and the readings its analysis counts."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import t8_analysis as t8      # noqa: E402
import t8_setup               # noqa: E402
from amls import flow as flowmod      # noqa: E402

OLD_FLOW = ROOT / "runs" / "T4-111-haiku" / "flow.toml"      # the flow file of a run this test continues


def test_the_copy_differs_from_its_source_by_the_review_line_only():
    full = OLD_FLOW.read_text(encoding="utf-8")                                   # a flow file as the stopped runs have it
    assert "review" not in full.split("[moves.stop]")[1].split("\n[")[0]
    changed = t8_setup.switch_review_on(full)
    a, b = full.splitlines(), changed.splitlines()
    assert len(b) == len(a) + 1 and [x for x in b if x not in a] == ["review = true"]
    flow, problems = flowmod.parse(changed)
    assert not problems and flow["moves"]["stop"]["review"] is True and flow["moves"]["stop"]["enabled"] is True
    with pytest.raises(AssertionError):
        t8_setup.switch_review_on(changed)                                        # never switched on twice
    with pytest.raises(AssertionError):
        t8_setup.switch_review_on(full.replace("[moves.stop]\nenabled = true", "[moves.stop]\nenabled = false"))


def test_the_verdict_rule_is_the_one_of_t7():
    import t7_analysis as t7
    assert t8.verdict is t7.verdict
    assert t8.verdict([0.0, 0.0, 0.017, 0.081, 0.0])["verdict"] == "not shown at this sample size"


def _review(set_aside, step_verdict=None, later=0, verdict=None):
    return {"set_aside": set_aside, "verdict": verdict or ("go_on" if set_aside else "stop"), "accepted_at_or_after": later,
            "step_asked_for": {"experiment": "E-0009", "verdict": step_verdict, "target_gain": 0} if step_verdict else None}


def test_the_four_readings_are_counted_as_registered():
    caught = t8.readings(0.05, {"reviews": [_review(True, "accepted", later=2)]}, 0.08)
    assert caught == {"caught_an_early_stop": True, "false_alarms": 0, "agreed": 0, "missed_what_t7_found": False}
    # the step the senior asked for failed, and a later proposal of the continuation was accepted: caught, and one false alarm
    mixed = t8.readings(0.02, {"reviews": [_review(True, "rejected", later=1)]}, 0.017)
    assert mixed["caught_an_early_stop"] and mixed["false_alarms"] == 1
    # the senior agreed where going on had gained with the stop off
    missed = t8.readings(0.0, {"reviews": [_review(False)]}, 0.081)
    assert missed == {"caught_an_early_stop": False, "false_alarms": 0, "agreed": 1, "missed_what_t7_found": True}
    # nothing was left in T7 either: no review, nothing missed
    assert t8.readings(0.0, {"reviews": []}, 0.0) == {"caught_an_early_stop": False, "false_alarms": 0, "agreed": 0, "missed_what_t7_found": False}
    # a `go_on` code could not act on is neither an agreement nor a stop set aside
    odd = t8.readings(0.0, {"reviews": [_review(False, verdict="go_on")]}, 0.0)
    assert odd["agreed"] == 0 and odd["false_alarms"] == 0 and not odd["caught_an_early_stop"]


def test_a_finished_run_is_copied_and_continued_with_the_check_on(problem, tmp_path, monkeypatch):
    """The whole path of the test on the simulator: a finished run, the copy, the continuation, the second locked test,
    the 16 checks, and the analysis reading both."""
    from amls import cli, loop, sim, verify
    src, ws = str(tmp_path / "src"), str(tmp_path / "copy")
    stop = '<move name="stop">nothing is left that I can find a rule for</move>'
    monkeypatch.setattr(sim, "_plan", lambda meta: stop)         # the simulated trainer stops as soon as it may
    cli.main(["init", "--problem", str(problem), "--workspace", src, "--backend", "sim", "--flow", str(OLD_FLOW)])
    cli.main(["run", "--workspace", src, "--rounds", "3", "--test"])
    made = json.loads((Path(src) / "state" / "round.json").read_text())["n"]
    assert not (Path(src) / "log" / "reviews.jsonl").exists()
    before = {p.name: p.read_bytes() for p in (Path(src) / "log").iterdir()}

    import shutil
    shutil.copytree(src, ws)
    t8_setup.setup(Path(ws), 20.0, src)
    assert t8_setup.left(Path(ws), 10) == str(10 - made)
    cli.main(["run", "--workspace", ws, "--rounds", str(10 - made), "--test"])
    assert t8_setup.left(Path(ws), 10) == "done"
    assert {p.name: p.read_bytes() for p in (Path(src) / "log").iterdir()} == before      # the source is not touched

    ctx = loop.Context.open(ws)
    assert ctx.cfg["budget_usd"] == 20.0 and ctx.cfg["continued_from"]["rounds_made"] == made
    reviews = ctx.ws.read("reviews")
    assert reviews and all(r["round"] > made for r in reviews)
    assert len(ctx.ws.read("tests")) == 2
    assert all(ok for _, ok, _ in verify.run(ctx))
    added = t8.after_the_stop(ws, made, 10)
    assert len(added["reviews"]) == len(reviews) and added["stops_chosen_by_the_trainer"] >= len(reviews)
    assert added["ended"].startswith("the trainer stopped") or added["ended"].startswith("code found")
