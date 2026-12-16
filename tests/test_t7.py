"""The rules of the registered test T7 (docs/prereg/T7.md), as its analysis script applies them."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import t7_analysis as t7      # noqa: E402


def test_supported_needs_every_run_to_gain_and_a_point_on_average():
    assert t7.verdict([0.02, 0.03, 0.015, 0.02, 0.04])["verdict"] == "supported"
    assert t7.verdict([0.02, 0.03, 0.0, 0.02, 0.04])["verdict"] == "not shown at this sample size"          # one run did not move
    assert t7.verdict([0.002, 0.003, 0.001, 0.002, 0.004])["verdict"] == "not shown at this sample size"    # all gained, below one point


def test_no_gain_in_any_run_is_evidence_against():
    assert t7.verdict([0.0, 0.0, 0.0, 0.0, 0.0])["verdict"] == "evidence against"
    assert t7.verdict([0.0, -0.01, 0.0, 0.0, 0.0])["verdict"] == "evidence against"
    assert t7.verdict([0.0, 0.0, 0.03, 0.0, 0.0])["verdict"] == "not shown at this sample size"             # one run gained
