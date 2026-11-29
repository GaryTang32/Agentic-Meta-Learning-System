"""Runs the extractor over cases and repeats, and remembers every run.

A run is identified by (bundle content, model, case, repeat number).
Asking for a run that already exists returns the stored one, which is
what makes a crashed round resumable and lets scores be recomputed
later without re-running anything.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

from .bundle import Bundle
from .extractor import extract_case


class Runner:
    def __init__(self, ws, llm, ds, concurrency: int = 8):
        self.ws, self.llm, self.ds, self.concurrency = ws, llm, ds, concurrency
        self.cache: dict[tuple, dict] = {}
        for r in ws.read("extractions"):
            self.cache[(r["bundle_hash"], r["model_key"], r["case_id"], r["repeat"])] = r

    def ensure(self, bundle: Bundle, case_ids: list[str], repeats: int, role: str = "extractor",
               model: str | None = None) -> list[dict[str, dict]]:
        """Make sure `repeats` runs exist for every case. Returns one dict per repeat: case -> record."""
        model_key = model or self.llm.models[role]
        h = bundle.content_hash()
        todo = [(c, r) for r in range(repeats) for c in case_ids if (h, model_key, c, r) not in self.cache]

        def one(job):
            c, r = job
            rec = extract_case(self.llm, bundle, c, self.ds.docs(c), r, role=role, model=model,
                               problem_root=str(self.ds.root))
            rec["model_key"] = model_key
            return self.ws.append("extractions", rec)

        if todo:
            with ThreadPoolExecutor(max_workers=self.concurrency) as pool:
                for rec in pool.map(one, todo):
                    self.cache[(h, model_key, rec["case_id"], rec["repeat"])] = rec
        return [{c: self.cache[(h, model_key, c, r)] for c in case_ids} for r in range(repeats)]

    @staticmethod
    def values(runs: list[dict[str, dict]]) -> list[dict[str, dict]]:
        """Strip run records down to case -> field -> value, one dict per repeat."""
        return [{c: rec["values"] for c, rec in rep.items()} for rep in runs]
