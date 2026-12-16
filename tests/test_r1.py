"""The rule of the registered replay R1 (docs/prereg/R1.md), as its script applies it."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import replay_pattern_fix as r1      # noqa: E402


def test_fisher_one_sided_on_two_counts_of_five():
    assert abs(r1.fisher_one_sided(5, 5, 0, 5) - 1 / 252) < 1e-9
    assert abs(r1.fisher_one_sided(4, 5, 0, 5) - 5 / 210) < 1e-9             # about 0.024
    assert r1.fisher_one_sided(4, 5, 1, 5) > 0.05
    assert r1.fisher_one_sided(3, 5, 3, 5) > 0.5


def test_the_verdict_rule():
    assert r1.verdict(5, 5, 1, 5)["verdict"] == "supported"
    assert r1.verdict(4, 5, 0, 5)["verdict"] == "supported"
    assert r1.verdict(4, 5, 1, 5)["verdict"] == "not shown at this sample size"
    assert r1.verdict(5, 5, 5, 5)["verdict"] == "evidence against"           # the trainer generalises with or without the step
    assert r1.verdict(0, 5, 0, 5)["verdict"] == "evidence against"
    assert r1.verdict(2, 5, 3, 5)["verdict"] == "evidence against"


def test_the_replay_flow_differs_between_the_arms_in_one_line():
    on, off = r1.flow_text(True).splitlines(), r1.flow_text(False).splitlines()
    assert [(a.split("#")[0].strip(), b.split("#")[0].strip()) for a, b in zip(on, off) if a != b] == [("generalise = true", "generalise = false")]
    assert "enabled = false" in "\n".join(on)
