"""The gate: code that decides whether a change is kept.

Old and new bundles are compared cell by cell on the same cases with the
same number of repeats. A change is accepted only if

  1. the target field gains more cells than the measurement noise,
  2. the gain also shows on cases the trainer was not shown,
  3. no other field loses more than its noise, and
  4. the total over all fields goes up.

Noise is measured, not assumed: it is the difference in correct cells
between two runs of the same bundle, taken from Round 0 and from the
repeats of this very comparison, whichever is larger.
"""
from __future__ import annotations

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
            "noise": max(spread(old, cells), spread(new, cells)),
            "old": round(sum(mean(old[k]) for k in cells), 2), "new": round(sum(mean(new[k]) for k in cells), 2),
            "cells": len(cells)}
    tcells = [k for k in old if k[1] in targets and k in clean_set]
    unseen = [k for k in tcells if k[0] in unseen_cases]
    return {
        "per_field": per_field, "targets": targets,
        "target_gain": round(sum(per_field[f]["gain"] for f in targets), 2),
        "target_noise": max(spread(old, tcells), spread(new, tcells)),
        "total_gain": round(sum(p["gain"] for p in per_field.values()), 2),
        "unseen_gain": round(sum(mean(new[k]) - mean(old[k]) for k in unseen), 2),
        "unseen_error_cells": len([k for k in unseen if mean(old[k]) < 1]),
        "fixed": sum(len(per_field[f]["fixed"]) for f in targets),
        "broken": sum(len(p["broken"]) for p in per_field.values()),
        "repeats": len(next(iter(old.values()))) if old else 0}


def decide(cmp: dict, floor: dict, min_gain: float = 2.0, noise_mult: float = 2.0, min_break: float = 1.0) -> dict:
    """floor: field -> noise in cells measured in Round 0."""
    reasons = []
    targets = cmp["targets"]
    target_noise = max(cmp["target_noise"], max((floor.get(f, 0) for f in targets), default=0) if len(targets) == 1
                       else floor.get("__all__", 0))
    threshold = max(min_gain, noise_mult * target_noise)
    if cmp["target_gain"] < threshold:
        reasons.append(f"target gain {cmp['target_gain']:+.1f} cells is below the threshold {threshold:.1f} "
                       f"(noise {target_noise} cells)")
    if cmp["unseen_error_cells"] > 0 and cmp["unseen_gain"] <= 0:
        reasons.append(f"no gain on cases the trainer was not shown ({cmp['unseen_gain']:+.1f} over "
                       f"{cmp['unseen_error_cells']} error cells)")
    for f, p in cmp["per_field"].items():
        allow = max(min_break, noise_mult * max(p["noise"], floor.get(f, 0)))
        if p["gain"] < -allow:
            where = "target field" if f in targets else "another field"
            reasons.append(f"{where} {f} lost {-p['gain']:.1f} cells (allowed {allow:.1f})")
    if cmp["total_gain"] <= 0:
        reasons.append(f"total over all fields did not rise ({cmp['total_gain']:+.1f})")
    return {"accept": not reasons, "reasons": reasons, "threshold": threshold, "target_noise": target_noise,
            "borderline": abs(cmp["target_gain"] - threshold) <= 1.0,
            "training_verified_only": cmp["unseen_error_cells"] == 0}
