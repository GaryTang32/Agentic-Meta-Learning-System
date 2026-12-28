"""The stop check: the senior reviews the trainer's decision to stop before code honours it (amls/stopcheck.py)."""
import re
from pathlib import Path

import pytest

from amls import flow as flowmod, loop, sim, stopcheck, verify

ROOT = Path(__file__).resolve().parents[1]
STOP = '<move name="stop">nothing is left that I can find a rule for</move>'


def _flow_with_review(tmp_path, **more) -> str:
    text = flowmod.preset_text("full")
    assert text.count("review = false") == 1
    text = text.replace("review = false", "review = true")
    for key, val in more.items():
        text, n = re.subn(rf"(?m)^{key}\s*=\s*\S+", f"{key} = {val}", text, count=1)
        assert n == 1
    path = tmp_path / "flow-review.toml"
    path.write_text(text, encoding="utf-8")
    return str(path)


def _run(problem, tmp_path, monkeypatch, rounds=1, flow=None, plan=STOP, **more):
    """A simulated run whose trainer chooses `stop` at every planning turn. The simulated trainer never stops early
    by itself, so the test makes it."""
    ctx = loop.init(str(problem), str(tmp_path / "ws"), backend="sim", flow=flow or _flow_with_review(tmp_path, **more))
    monkeypatch.setattr(sim, "_plan", lambda meta: plan)
    loop.round0(ctx)
    out = [loop.run_round(ctx) for _ in range(rounds)]
    return ctx, out


def test_the_review_is_off_unless_the_flow_turns_it_on(problem, tmp_path, monkeypatch):
    for name in flowmod.PRESETS:
        f, problems = flowmod.parse(flowmod.preset_text(name))
        assert not problems and f["moves"]["stop"]["review"] is False
    ctx, (r,) = _run(problem, tmp_path, monkeypatch, flow="full")
    assert not ctx.ws.read("reviews") and r["reviews"] == []
    assert [m["move"] for m in r["moves"]][-1] == "stop" and r["moves"][-1]["chosen_by"] == "trainer"
    assert not any("stop review" in c["purpose"] for c in ctx.ws.read("llm_calls"))


def test_a_flow_cannot_review_a_stop_that_cannot_happen():
    text = flowmod.preset_text("full").replace("review = false", "review = true")
    off = re.sub(r'(\[moves\.stop\]\nenabled = )true', r"\1false", text)
    assert any("no stop to review" in p for p in flowmod.parse(off)[1])
    fixed = flowmod.preset_text("classic").replace("review = false", "review = true")
    assert any("round.planner" in p for p in flowmod.parse(fixed)[1])
    assert not flowmod.parse(text)[1]


def test_the_shipped_flow_with_the_review_differs_from_full_in_one_line():
    a = flowmod.preset_text("full").splitlines()
    b = (ROOT / "scripts" / "flows" / "full-stop-check.toml").read_text(encoding="utf-8").splitlines()
    changed = [(x, y) for x, y in zip(a, b) if x != y]
    assert len(a) == len(b) and len(changed) == 1
    assert changed[0][0].startswith("review = false") and changed[0][1].startswith("review = true")


def test_the_senior_sets_an_early_stop_aside_and_a_fix_step_follows(problem, tmp_path, monkeypatch):
    ctx, (r,) = _run(problem, tmp_path, monkeypatch)
    (rev,) = ctx.ws.read("reviews")
    assert rev["verdict"] == "go_on" and rev["set_aside"] and rev["field"] in rev["candidates"] and rev["trainer_reason"]
    # The senior wrote an edit block into its direction. Code removed it before anything read it.
    assert rev["edits_removed"] >= 1 and "<edit" not in rev["direction"] and "removed by code" in rev["direction"]
    moves = r["moves"]
    asked = next(m for m in moves if m.get("review") == rev["id"])
    assert asked["move"] == "fix" and asked["fields"] == [rev["field"]] and asked["chosen_by"] == "senior"
    assert asked["asked_for"] == {"move": "stop", "fields": []} and "reviewed the stop" in asked["set_aside"]
    assert asked["overruled"] is None        # code overruled nothing: the count of moves overruled by code is unchanged
    # The step was made and judged by the gate like any other, with the senior's direction in front of the trainer.
    exp = next(e for e in r["experiments"] if e["kind"] == "fix" and e["targets"] == [rev["field"]])
    assert exp["move"]["chosen_by"] == "senior" and exp["verdict"] in ("accepted", "rejected", "no_change", "lint_failed")
    blobs = ctx.ws.blobs()
    shown = [blobs[c["prompt"]] for c in ctx.ws.read("llm_calls") if c["role"] == "trainer"
             and "the senior reviewed your stop" in blobs[c["prompt"]]]
    assert shown and rev["direction"][:60] in shown[0] and "<edit" not in shown[0].split("the senior reviewed your stop")[1][:1500]
    # The second stop of the round is honoured without a second review.
    assert moves[-1]["move"] == "stop" and moves[-1]["chosen_by"] == "trainer" and "review" not in moves[-1]
    assert any(e["type"] == "stop_not_reviewed" and "already reviewed in this round" in e["data"]["why"] for e in ctx.ws.read("events"))
    checks = verify.run(ctx)
    assert all(ok for _, ok, _ in checks), [c for c in checks if not c[1]]
    assert any("1 stop reviews of which 1 set the stop aside" in detail for _, _, detail in checks)


def test_the_review_cannot_keep_a_run_alive(problem, tmp_path, monkeypatch):
    """One review in a round, at most `review_max` in a run, and none while nothing was accepted since the last stop
    the senior set aside."""
    ctx, rounds = _run(problem, tmp_path, monkeypatch, rounds=5, review_max=2)
    reviews, exps = ctx.ws.read("reviews"), ctx.ws.read("experiments")
    assert 1 <= len(reviews) <= 2 and len({r["round"] for r in reviews}) == len(reviews)
    for earlier, later in zip(reviews, reviews[1:]):
        if earlier["set_aside"]:
            assert later["accepted_before"] > earlier["accepted_before"]
    last = reviews[-1]
    after = [r for r in rounds if r["round"] > last["round"]]
    assert after and all(not r["reviews"] for r in after)
    whys = [e["data"]["why"] for e in ctx.ws.read("events") if e["type"] == "stop_not_reviewed"]
    assert any("has had its 2 stop reviews" in w or "nothing has been accepted since" in w for w in whys)
    # A round in which the stop stood made no proposal, which is what ends a run.
    assert not rounds[-1]["experiments"] and rounds[-1]["moves"][-1]["move"] == "stop"
    assert len(exps) < 12 and all(ok for _, ok, _ in verify.run(ctx))


def test_a_stop_the_senior_agrees_with_is_honoured(problem, tmp_path, monkeypatch):
    monkeypatch.setattr(sim, "_stop_review", lambda meta: "<review>\n<verdict>stop</verdict>\n<reason>What is left is label noise.</reason>\n</review>")
    ctx, (r,) = _run(problem, tmp_path, monkeypatch)
    (rev,) = ctx.ws.read("reviews")
    assert rev["verdict"] == "stop" and not rev["set_aside"] and rev["field"] == "" and rev["direction"] == ""
    last = r["moves"][-1]
    assert last["move"] == "stop" and last["chosen_by"] == "trainer" and last["review"] == rev["id"] and last["review_verdict"] == "stop"
    assert [e["kind"] for e in r["experiments"]] == ["bootstrap"]


@pytest.mark.parametrize("answer, why", [
    ("<review><verdict>go_on</verdict><field>no_such_field</field><direction>Look again.</direction><reason>r</reason></review>", "not a field"),
    ("<review><verdict>go_on</verdict><field></field><direction>Look again.</direction><reason>r</reason></review>", "named no field"),
    ("<review><verdict>go_on</verdict><field>FIELD</field><direction></direction><reason>r</reason></review>", "gave no direction"),
    ("I think it should carry on.", "")])
def test_a_review_that_code_cannot_act_on_leaves_the_stop_standing(problem, tmp_path, monkeypatch, answer, why):
    def senior(meta):
        return answer.replace("FIELD", max(meta["candidates"], key=meta["candidates"].get))
    monkeypatch.setattr(sim, "_stop_review", senior)
    ctx, (r,) = _run(problem, tmp_path, monkeypatch)
    (rev,) = ctx.ws.read("reviews")
    assert not rev["set_aside"] and why in rev["why_not"]
    assert r["moves"][-1]["move"] == "stop" and [e["kind"] for e in r["experiments"]] == ["bootstrap"]


def test_the_senior_may_only_name_a_field_code_can_still_judge(problem, tmp_path, monkeypatch):
    ctx, _ = _run(problem, tmp_path, monkeypatch)
    (rev,) = ctx.ws.read("reviews")
    need = loop.min_errors(ctx)
    assert rev["candidates"] and all(n >= need for n in rev["candidates"].values())
    assert stopcheck.due(ctx, 99, {})[1].startswith("no field has enough stable errors")


def test_a_run_without_the_senior_reviews_no_stop(problem, tmp_path, monkeypatch):
    ctx = loop.init(str(problem), str(tmp_path / "ws"), backend="sim", flow=_flow_with_review(tmp_path), senior=False)
    monkeypatch.setattr(sim, "_plan", lambda meta: STOP)
    loop.round0(ctx)
    r = loop.run_round(ctx)
    assert not ctx.ws.read("reviews") and r["moves"][-1]["move"] == "stop"
    assert any(e["type"] == "stop_not_reviewed" and e["data"]["why"] == "the run has no senior" for e in ctx.ws.read("events"))


def test_the_command_line_reports_a_review(problem, tmp_path, monkeypatch, capsys):
    from amls import cli
    ws = str(tmp_path / "w")
    loop.init(str(problem), ws, backend="sim", flow=_flow_with_review(tmp_path))
    monkeypatch.setattr(sim, "_plan", lambda meta: STOP)
    cli.main(["run", "--workspace", ws, "--rounds", "1"])
    out = capsys.readouterr().out
    assert "stop review R-0001" in out and "asked for one more step on" in out and "the senior, after reviewing the trainer's stop" in out
    cli.main(["log", "reviews", "--workspace", ws])
    assert "R-0001" in capsys.readouterr().out


def test_a_run_cut_off_after_the_review_does_not_ask_the_senior_twice(problem, tmp_path, monkeypatch):
    from amls import trainer
    ctx = loop.init(str(problem), str(tmp_path / "ws"), backend="sim", flow=_flow_with_review(tmp_path))
    monkeypatch.setattr(sim, "_plan", lambda meta: STOP)
    loop.round0(ctx)
    real = trainer.fix_fields

    def cut(*a, **k):
        raise KeyboardInterrupt
    monkeypatch.setattr(trainer, "fix_fields", cut)
    with pytest.raises(KeyboardInterrupt):
        loop.run_round(ctx)
    (rev,) = ctx.ws.read("reviews")
    assert rev["set_aside"] and stopcheck.unused(ctx, 1, rev["candidates"])["id"] == rev["id"]
    monkeypatch.setattr(trainer, "fix_fields", real)
    ctx = loop.Context.open(str(tmp_path / "ws"))     # the run is started again, as after an interruption
    r = loop.run_round(ctx)
    assert r["round"] == 1 and len(ctx.ws.read("reviews")) == 1
    assert sum(1 for c in ctx.ws.read("llm_calls") if c["purpose"].startswith("senior stop review")) == 1
    exp = next(e for e in r["experiments"] if e["kind"] == "fix")
    assert exp["move"]["review"] == rev["id"] and exp["targets"] == [rev["field"]]
    assert stopcheck.unused(ctx, 1, rev["candidates"]) is None
    assert all(ok for _, ok, _ in verify.run(ctx))
