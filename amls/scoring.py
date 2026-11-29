"""The scoring function. It exists from the start and no agent can change it.

A cell is correct when the extractor's value equals the label after
trimming, collapsing whitespace and ignoring letter case. Nothing else
is forgiven: a date in the wrong format is an error, which is what makes
format conventions something the trainer has to learn.
"""
from __future__ import annotations

from .util import norm

SCORER_VERSION = "exact-v1"
_EMPTY = {"", "not found", "not_found", "n/a", "na", "none", "null", "unknown"}


def clean_value(value) -> str:
    v = norm(value)
    return "" if v in _EMPTY else v


def is_correct(output, label) -> bool:
    return clean_value(output) == clean_value(label)


def score_run(outputs: dict[str, dict[str, str]], labels: dict[str, dict[str, str]], fields: list[str]) -> dict:
    """outputs/labels: case -> field -> value. Returns cell -> 0/1."""
    return {(c, f): int(is_correct(outputs.get(c, {}).get(f, ""), labels[c].get(f, "")))
            for c in labels for f in fields}


def accuracy(cell_scores: dict, cells=None) -> float:
    keys = list(cell_scores) if cells is None else [k for k in cells if k in cell_scores]
    return sum(cell_scores[k] for k in keys) / len(keys) if keys else 0.0
