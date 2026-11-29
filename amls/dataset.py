"""Read access to a problem on disk, with the split rule enforced in code.

Agents never get a Dataset. They get a `View` limited to the training
split; asking it for a validation or test case raises AccessError. The
sealed truth file is not reachable through this module at all.
"""
from __future__ import annotations

from pathlib import Path

from .util import read_json, read_jsonl


class AccessError(PermissionError):
    """Raised when something asks for a case outside its allowed split."""


class Dataset:
    def __init__(self, root: str | Path):
        self.root = Path(root)
        meta = read_json(self.root / "problem.json")
        if meta is None:
            raise FileNotFoundError(f"{self.root} is not a problem directory (no problem.json)")
        self.name: str = meta["name"]
        self.description: str = meta.get("description", "")
        self.fields: list[str] = meta["fields"]
        self.splits: dict[str, list[str]] = read_json(self.root / "splits.json")
        self._labels = {r["case_id"]: r["labels"] for r in read_jsonl(self.root / "labels.jsonl")}
        self._split_of = {c: s for s, cs in self.splits.items() for c in cs}
        self._docs: dict[str, list[dict]] = {}

    def split_of(self, case_id: str) -> str:
        return self._split_of[case_id]

    def docs(self, case_id: str) -> list[dict]:
        """The documents of a case. Documents are inputs, so any role may read them."""
        if case_id not in self._docs:
            cdir = self.root / "cases" / case_id
            self._docs[case_id] = [{"name": p.name, "text": p.read_text(encoding="utf-8")}
                                   for p in sorted(cdir.iterdir())]
        return self._docs[case_id]

    def labels(self, case_id: str) -> dict:
        return self._labels[case_id]

    def view(self, *splits: str) -> "View":
        return View(self, set(splits))


class View:
    """A Dataset restricted to some splits."""

    def __init__(self, ds: Dataset, allowed: set[str]):
        self._ds = ds
        self.allowed = allowed
        self.fields = ds.fields
        self.name = ds.name
        self.description = ds.description

    @property
    def case_ids(self) -> list[str]:
        return sorted(c for s in self.allowed for c in self._ds.splits[s])

    def _check(self, case_id: str) -> None:
        if case_id not in self._ds._split_of:
            raise KeyError(f"no such case: {case_id}")
        if self._ds.split_of(case_id) not in self.allowed:
            raise AccessError(f"case {case_id} is outside the allowed split(s) {sorted(self.allowed)}")

    def docs(self, case_id: str) -> list[dict]:
        self._check(case_id)
        return self._ds.docs(case_id)

    def labels(self, case_id: str) -> dict:
        self._check(case_id)
        return self._ds.labels(case_id)
