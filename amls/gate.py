"""The gate: code that decides whether a change is kept.

Old and new bundles are compared cell by cell on the same cases with the
same number of repeats. A change is accepted only if

  1. the target field gains more cells than the measurement noise,
  2. the gain also shows on cases the trainer was not shown,
  3. no other field loses more than its noise, and
  4. the total over all fields goes up.

Noise is measured, not assumed. A cell that gives different results in
repeats of the same bundle is unstable, and unstable cells are what make
a gain uncertain. The noise of a comparison is the standard error of the
difference between the two bundles, taken from the spread of each case's
own repeats. The unit is the case and not the cell: the fields of one case
come from one model call or a few, so they can go wrong together, and adding their
cells up as if they were independent understates the noise of a target of
several fields. For one field the two counts are the same number.
(The net difference in totals between two runs
is NOT used: flips in opposite directions cancel in it, which hides most
of the noise. The first real run showed a field with 19 flipping cells
and a net difference of 1.)
"""
from __future__ import annotations

import math

from .scoring import is_correct


def matrix(values_by_repeat: list[dict], labels, case_ids: list[str], fields: list[str]) -> dict:
    """(case, field) -> [1/0 for each repeat]."""
    return {(c, f): [int(is_correct(rep[c].get(f, ""), labels(c).get(f, ""))) for rep in values_by_repeat]
            for c in case_ids for f in fields}


def totals(m: dict, cells) -> list[int]:
    """Correct cells per repeat over a set of cells."""
    cells = [k for k in cells if k in m]
    n = len(next(iter(m.values()))) if m else 0
    return [sum(m[k][r] for k in cells) for r in range(n)]


def spread(m: dict, cells) -> int:
    t = totals(m, cells)
    return max(t) - min(t) if t else 0


def flips(m: dict, cells) -> int:
    """Cells whose correctness differs between repeats of the same bundle."""
    return sum(1 for k in cells if k in m and len(set(m[k])) > 1)


def mean(xs: list[int]) -> float:
    return sum(xs) / len(xs) if xs else 0.0


def _var_of_mean(xs: list[int]) -> float:
    """Variance of the mean of a cell's repeats (sample variance / n)."""
    n = len(xs)
    if n < 2:
        return 0.0
    m = sum(xs) / n
    return sum((x - m) ** 2 for x in xs) / (n - 1) / n


def _by_case(cells) -> dict:
    out: dict = {}
    for k in cells:
        out.setdefault(k[0], []).append(k)
    return out


def std_error(old: dict, new: dict, cells) -> float:
    """Standard error, in cells, of the gain of `new` over `old` on a set of cells.

    Summed by case: for each case, the number of its cells that are right is counted per repeat, and the variance of the
    mean of that count is what adds up. Cells of one case that flip together count as the one event they are."""
    var = 0.0
    for ks in _by_case(k for k in cells if k in old).values():
        for m in (old, new):
            var += _var_of_mean([sum(m[k][r] for k in ks) for r in range(len(m[ks[0]]))])
    return math.sqrt(var)


def std_error_by_cell(old: dict, new: dict, cells) -> float:
    """The same with every cell taken as independent. Kept for comparison only: the gate used this until the audit of the
    records showed it too small for a target of several fields."""
    return math.sqrt(sum(_var_of_mean(old[k]) + _var_of_mean(new[k]) for k in cells if k in old))


def floor_from_flips(n_flips: int) -> float:
    """The standard error a comparison would have if both bundles were as
    unstable as a bundle with `n_flips` flipping cells between two runs."""
    return math.sqrt(n_flips / 2)


def floor_by_case(m: dict, fields: list[str]) -> float:
    """`floor_from_flips` for a set of fields, with the case as the unit. For each case: how far its count of right cells
    in these fields moves between repeats of the same bundle. One field gives exactly `floor_from_flips(flips)`. Several
    fields whose cells flip together in a case give more than the per-field floors added in quadrature, and that is the point."""
    want = set(fields)
    total = 0
    for ks in _by_case(k for k in m if k[1] in want).values():
        per_rep = [sum(m[k][r] for k in ks) for r in range(len(m[ks[0]]))]
        total += (max(per_rep) - min(per_rep)) ** 2
    return math.sqrt(total / 2)


def stable_errors(m: dict, cells) -> list[tuple]:
    return [k for k in cells if k in m and not any(m[k])]


def compare(old: dict, new: dict, fields: list[str], clean: list[tuple], targets: list[str], unseen_cases: set[str]) -> dict:
    """Cell-by-cell comparison of two bundles on the same cases."""
    clean_set = set(clean)
    per_field = {}
    for f in fields:
        cells = [k for k in old if k[1] == f and k in clean_set]
        gain = sum(mean(new[k]) - mean(old[k]) for k in cells)
        per_field[f] = {
            "gain": round(gain, 2),
            "fixed": sorted(k[0] for k in cells if not any(old[k]) and all(new[k])),
            "broken": sorted(k[0] for k in cells if all(old[k]) and not any(new[k])),
            "noise": round(std_error(old, new, cells), 2), "flips": max(flips(old, cells), flips(new, cells)),
            "old": round(sum(mean(old[k]) for k in cells), 2), "new": round(sum(mean(new[k]) for k in cells), 2),
            "cells": len(cells)}
    tcells = [k for k in old if k[1] in targets and k in clean_set]
    unseen = [k for k in tcells if k[0] in unseen_cases]
    return {
        "per_field": per_field, "targets": targets,
        "target_gain": round(sum(per_field[f]["gain"] for f in targets), 2),
        "target_noise": round(std_error(old, new, tcells), 2),
        "total_gain": round(sum(p["gain"] for p in per_field.values()), 2),
        "unseen_gain": round(sum(mean(new[k]) - mean(old[k]) for k in unseen), 2),
        "unseen_error_cells": len([k for k in unseen if mean(old[k]) < 1]),
        "fixed": sum(len(per_field[f]["fixed"]) for f in targets),
        "broken": sum(len(p["broken"]) for p in per_field.values()),
        "repeats": len(next(iter(old.values()))) if old else 0}


def decide(cmp: dict, floor: dict, min_gain: float = 2.0, noise_mult: float = 2.0, min_break: float = 1.0,
           break_mult: float = 2.5, target_floor: float | None = None) -> dict:
    """floor: field -> standard error in cells implied by Round 0's flips.
    target_floor: the same for the whole target, counted by case (`floor_by_case` on Round 0's runs). Without it the
    per-field floors are added in quadrature, which is right for one field and too small for several.

    The target must gain at least `noise_mult` standard errors (and at least
    `min_gain` cells). Another field counts as broken only if it loses more
    than `break_mult` standard errors: the bar is higher there because every
    other field is checked, and one of many will dip by chance."""
    reasons = []
    targets = cmp["targets"]
    if target_floor is None:
        target_floor = math.sqrt(sum(floor.get(f, 0) ** 2 for f in targets))
    target_noise = round(max(cmp["target_noise"], target_floor), 2)
    threshold = round(max(min_gain, noise_mult * target_noise), 2)
    target_ok = cmp["target_gain"] >= threshold
    unseen_ok = not (cmp["unseen_error_cells"] > 0 and cmp["unseen_gain"] <= 0)
    if not target_ok:
        reasons.append(f"target gain {cmp['target_gain']:+.1f} cells is below the threshold {threshold:.1f} "
                       f"(noise ±{target_noise:.1f} cells)")
    if not unseen_ok:
        reasons.append(f"no gain on cases the trainer was not shown ({cmp['unseen_gain']:+.1f} over "
                       f"{cmp['unseen_error_cells']} error cells)")
    lost, over = [], []
    for f, p in cmp["per_field"].items():
        allow = max(min_break, break_mult * max(p["noise"], 0.5))
        if p["gain"] < -allow:
            where = "target field" if f in targets else "another field"
            reasons.append(f"{where} {f} lost {-p['gain']:.1f} cells (allowed {allow:.1f}, noise ±{p['noise']:.1f})")
            lost.append(f)
            over.append(-p["gain"] - allow)
    total_ok = cmp["total_gain"] > 0
    if not total_ok:
        reasons.append(f"total over all fields did not rise ({cmp['total_gain']:+.1f})")
    return {"accept": not reasons, "reasons": reasons, "threshold": threshold, "target_noise": target_noise, "lost_fields": lost,
            # The claim held and only the collateral rule failed: the case a repair turn exists for.
            "collateral_only": bool(lost) and target_ok and unseen_ok,
            "borderline": abs(cmp["target_gain"] - threshold) <= 1.0,
            # Damage is the only thing against the proposal, and every loss is within one cell of what is allowed. With a
            # dozen fields checked on two repeats, one of them dips this far by chance about once in ten comparisons of a
            # bundle with itself. Like a gain near the threshold, it is measured on two more repeats before it is believed.
            "damage_borderline": bool(lost) and target_ok and unseen_ok and total_ok and max(over) <= 1.0,
            "training_verified_only": cmp["unseen_error_cells"] == 0}
