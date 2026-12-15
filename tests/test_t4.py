"""The rules of the registered test T4 (docs/prereg/T4.md), as its analysis script applies them."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import t4_analysis as t4      # noqa: E402


def test_late_gain_is_the_last_round_minus_round_five():
    curve = [0.80, 0.85, 0.88, 0.90, 0.90, 0.90, 0.91, 0.92, 0.92, 0.93]
    assert abs(t4.late_gain(curve) - 0.03) < 1e-9
    assert t4.late_gain([0.9] * 10) == 0


def test_a_late_jump_needs_a_flat_stretch_first():
    flat_then_up = [0.80, 0.85, 0.85, 0.85, 0.85, 0.85, 0.89, 0.89, 0.89, 0.89]
    assert t4.late_jumps(flat_then_up) == [7]
    steady = [0.80, 0.82, 0.84, 0.86, 0.88, 0.90, 0.92, 0.94, 0.96, 0.98]            # rises every round: learning, not a jump
    assert t4.late_jumps(steady) == []
    early = [0.50, 0.90, 0.90, 0.90, 0.90, 0.90, 0.90, 0.90, 0.90, 0.90]             # the first bundle is not a late jump
    assert t4.late_jumps(early) == []
    small = [0.80, 0.85, 0.85, 0.85, 0.87, 0.87, 0.87, 0.87, 0.87, 0.87]             # two points is below the mark
    assert t4.late_jumps(small) == []


def test_last_rise():
    assert t4.last_rise([0.8, 0.85, 0.85, 0.9, 0.9, 0.9, 0.9, 0.9, 0.9, 0.9]) == 4
    assert t4.last_rise([0.8] * 10) == 1


def test_the_verdict_rule():
    assert t4.verdict([0.02, 0.03, 0.015, 0.02, 0.04])["verdict"] == "supported"
    assert t4.verdict([0.0, 0.0, 0.0, 0.0, 0.0])["verdict"] == "evidence against"                  # every run had stopped improving
    assert t4.verdict([0.0, 0.0, -0.01, 0.0, 0.0])["verdict"] == "evidence against"
    assert t4.verdict([0.0, 0.0, 0.03, 0.0, 0.0])["verdict"] == "not shown at this sample size"
    assert t4.verdict([0.002, 0.003, 0.001, 0.002, 0.004])["verdict"] == "not shown at this sample size"   # all positive, below one point
