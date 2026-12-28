"""The rules of the registered test T6 (docs/prereg/T6.md), as its analysis script applies them."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import t6_analysis as t6      # noqa: E402


def test_supported_needs_every_pair_positive_and_a_point_on_average():
    assert t6.verdict([0.02, 0.03, 0.015, 0.02, 0.04])["verdict"] == "supported"
    assert t6.verdict([0.02, 0.03, -0.001, 0.02, 0.04])["verdict"] == "not shown at this sample size"       # one pair the other way
    assert t6.verdict([0.002, 0.003, 0.001, 0.002, 0.004])["verdict"] == "not shown at this sample size"    # all positive, below one point


def test_evidence_against_needs_no_gain_on_average_and_at_most_one_pair_in_favour():
    assert t6.verdict([-0.02, -0.01, 0.0, -0.03, -0.01])["verdict"] == "evidence against"
    assert t6.verdict([-0.02, -0.01, 0.005, -0.03, -0.01])["verdict"] == "evidence against"
    assert t6.verdict([-0.02, 0.01, 0.005, -0.03, -0.01])["verdict"] == "not shown at this sample size"


def test_the_difference_is_with_the_senior_minus_without():
    v = t6.verdict([0.05, 0.04, 0.03, 0.02, 0.01])
    assert v["positive"] == 5 and v["mean_difference"] == 0.03 and v["p_one_sided_sign_flip"] == 0.0312


def test_the_flow_without_the_senior_differs_from_the_full_flow_in_three_settings_only():
    """The file is kept as the registered runs used it, so it is compared by what it means and not line by line: a
    setting added to the `full` flow since then takes its default in both."""
    from amls import flow as flowmod
    root = Path(__file__).resolve().parents[1]
    full, p1 = flowmod.parse((root / "amls" / "flows" / "full.toml").read_text(encoding="utf-8"))
    without, p2 = flowmod.parse((root / "scripts" / "flows" / "full-no-senior.toml").read_text(encoding="utf-8"))
    assert not p1 and not p2

    def flat(d, at=""):
        out = {}
        for key, val in d.items():
            if isinstance(val, dict):
                out.update(flat(val, f"{at}{key}."))
            elif not key.startswith("_"):
                out[f"{at}{key}"] = val
        return out
    a, b = flat(full), flat(without)
    assert set(a) == set(b)
    assert {k: b[k] for k in a if a[k] != b[k]} == {"consult.enabled": False, "consult.ask_when_in_doubt": False,
                                                   "consult.escalate_after_rejections": 0}
