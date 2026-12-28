"""Helper of scripts/t8_continue.sh (the registered test T8). No model is called.

    t8_setup.py WORKSPACE BUDGET SOURCE     turn a fresh copy of a finished run into the run that is continued
    t8_setup.py --left WORKSPACE ROUNDS     how many rounds are left to ask for, or "done"
"""
import json
import pathlib
import sys


def switch_review_on(text: str) -> str:
    """Add `review = true` to `[moves.stop]`. The section must have the stop switched on and no review setting."""
    at = text.index("[moves.stop]")
    end = text.find("\n[", at)
    end = len(text) if end < 0 else end
    section = text[at:end]
    assert "enabled = true" in section, "the stop move is not switched on in this flow file"
    assert "review" not in section, "this flow file already has a review setting"
    line_end = text.index("\n", text.index("enabled = true", at))
    return text[:line_end] + "\nreview = true" + text[line_end:]


def setup(ws: pathlib.Path, budget: float, src: str) -> None:
    flow = ws / "flow.toml"
    flow.write_text(switch_review_on(flow.read_text(encoding="utf-8")), encoding="utf-8")
    cfg = json.loads((ws / "config.json").read_text(encoding="utf-8"))
    st = json.loads((ws / "state" / "round.json").read_text(encoding="utf-8"))
    cfg["continued_from"] = {"run": src, "rounds_made": st["n"], "budget_usd": cfg["budget_usd"],
                             "tests_taken": sum(1 for line in (ws / "log" / "tests.jsonl").open(encoding="utf-8") if line.strip())}
    cfg["budget_usd"] = budget
    (ws / "config.json").write_text(json.dumps(cfg, indent=1) + "\n", encoding="utf-8")


def left(ws: pathlib.Path, rounds: int) -> str:
    cfg = json.loads((ws / "config.json").read_text(encoding="utf-8"))
    tests = sum(1 for line in (ws / "log" / "tests.jsonl").open(encoding="utf-8") if line.strip())
    if tests > cfg["continued_from"]["tests_taken"]:
        return "done"
    st = json.loads((ws / "state" / "round.json").read_text(encoding="utf-8"))
    return str(rounds - st["n"] + (1 if st.get("open") else 0))


if __name__ == "__main__":
    if sys.argv[1] == "--left":
        print(left(pathlib.Path(sys.argv[2]), int(sys.argv[3])))
    else:
        setup(pathlib.Path(sys.argv[1]), float(sys.argv[2]), sys.argv[3])
