"""Everything a step needs, in one object."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from . import flow as flowmod
from .bundle import Bundle
from .dataset import Dataset
from .kb import KB
from .llm import LLM
from .runner import Runner
from .store import Workspace

DEFAULTS = {
    "backend": "sim", "models": {}, "effort": {}, "budget_usd": 25.0, "concurrency": 12,
    "kb": "on", "senior": True, "kb_from": None, "kb_carry": "auto",
    "repeats_train": 2, "repeats_val": 3, "steps_per_round": 3,
    "min_gain": 2.0, "noise_mult": 2.0, "trainer_turns": 5, "senior_turns": 4, "seed": 0,
    "shown_cases": 3, "repair": True, "flow": "full", "approve_keys": [],
}


@dataclass
class Context:
    ws: Workspace
    ds: Dataset
    cfg: dict
    llm: LLM
    runner: Runner
    kb: KB
    flow_now: dict | None = None     # the flow as loaded at the start of the round in progress

    @property
    def flow(self) -> dict:
        """The trainer's loop as data (see flow.py). Fixed for the length of a round."""
        if self.flow_now is None:
            flow, h, _ = flowmod.load(self.ws)      # reading the flow leaves no trace; only a round records which flow it ran
            flow["_hash"] = h
            self.flow_now = flow
        return self.flow_now

    def reload_flow(self) -> dict:
        self.flow_now = flowmod.active(self.ws)
        return self.flow_now

    @classmethod
    def open(cls, workspace: str | Path) -> "Context":
        ws = Workspace(workspace)
        cfg = {**DEFAULTS, **ws.config}
        ds = Dataset(cfg["problem_root"])
        llm = LLM(ws, cfg["backend"], cfg.get("models"), cfg["budget_usd"], cfg.get("effort"))
        return cls(ws, ds, cfg, llm, Runner(ws, llm, ds, cfg["concurrency"]), KB(ws, enabled=cfg["kb"] in ("on", "random")))

    @property
    def train(self):
        return self.ds.view("train")

    @property
    def ledger(self) -> dict:
        return self.ws.state("ledger")

    @property
    def approved_keys(self) -> list[str]:
        return self.ledger.get("keys", [])

    def bundle(self, version: str) -> Bundle:
        return Bundle.load(self.ws.root / "bundles" / version)

    def working(self) -> Bundle:
        return self.bundle(self.ws.state("pointers")["working"])

    def champion(self) -> Bundle:
        return self.bundle(self.ws.state("pointers")["champion"])
