"""The workspace: every record the system keeps, as plain files.

Nothing here is edited by an agent. Logs are append-only, and the event
log is hash-chained so that tampering or a lost line can be detected by
`amls verify`.
"""
from __future__ import annotations

import gzip
import json
import threading
from pathlib import Path
from typing import Any

from .util import canonical, now, read_json, read_jsonl, sha, write_json


class Workspace:
    """A directory holding one learning run on one problem."""

    def __init__(self, root: str | Path, create: bool = False):
        self.root = Path(root)
        if create:
            for sub in ("log", "state", "bundles", "kb/items", "notes", "reports"):
                (self.root / sub).mkdir(parents=True, exist_ok=True)
        elif not (self.root / "config.json").exists():
            raise FileNotFoundError(f"{self.root} is not a workspace (no config.json). Run `amls init` first.")
        self._lock = threading.RLock()
        self._last_hash: str | None = None
        self._seq: int | None = None
        self._blob_seen: set[str] | None = None

    # ---- config and small state files -------------------------------
    @property
    def config(self) -> dict:
        return read_json(self.root / "config.json", {})

    def save_config(self, cfg: dict) -> None:
        write_json(self.root / "config.json", cfg)

    def state(self, name: str, default: Any = None) -> Any:
        return read_json(self.root / "state" / f"{name}.json", default)

    def save_state(self, name: str, obj: Any) -> None:
        with self._lock:
            write_json(self.root / "state" / f"{name}.json", obj)

    def next_id(self, prefix: str) -> str:
        with self._lock:
            counters = self.state("counters", {})
            n = counters.get(prefix, 0) + 1
            counters[prefix] = n
            self.save_state("counters", counters)
            return f"{prefix}-{n:04d}"

    # ---- append-only logs -------------------------------------------
    def log_path(self, name: str) -> Path:
        return self.root / "log" / f"{name}.jsonl"

    def append(self, name: str, record: dict) -> dict:
        record = {"ts": now(), **record}
        line = json.dumps(record, ensure_ascii=False, sort_keys=True)
        with self._lock:
            with self.log_path(name).open("a", encoding="utf-8") as f:
                f.write(line + "\n")
        return record

    def read(self, name: str) -> list[dict]:
        return read_jsonl(self.log_path(name))

    # ---- the hash-chained event log ---------------------------------
    def event(self, type_: str, **data: Any) -> dict:
        """Record that something happened. Each event carries the hash of
        the one before it."""
        with self._lock:
            if self._seq is None:
                events = self.read("events")
                self._seq = len(events)
                self._last_hash = events[-1]["hash"] if events else "genesis"
            body = {"seq": self._seq + 1, "ts": now(), "type": type_, "data": data}
            h = sha(str(self._last_hash) + canonical(body))
            rec = {**body, "prev": self._last_hash, "hash": h}
            with self.log_path("events").open("a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False, sort_keys=True) + "\n")
            self._seq += 1
            self._last_hash = h
            return rec

    def verify_chain(self) -> tuple[bool, str]:
        prev = "genesis"
        events = self.read("events")
        for i, e in enumerate(events, 1):
            body = {"seq": e["seq"], "ts": e["ts"], "type": e["type"], "data": e["data"]}
            if e["seq"] != i or e["prev"] != prev or e["hash"] != sha(prev + canonical(body)):
                return False, f"event {i} breaks the chain"
            prev = e["hash"]
        return True, f"{len(events)} events, chain intact"

    # ---- content-addressed blobs (prompts and replies) ---------------
    def _blob_file(self) -> Path:
        return self.root / "log" / "blobs.jsonl.gz"

    def put_blob(self, text: str) -> str:
        """Store a text once, keyed by its hash. Returns the hash."""
        h = sha(text)[:24]
        with self._lock:
            if self._blob_seen is None:
                self._blob_seen = {b["sha"] for b in self._iter_blobs()}
            if h not in self._blob_seen:
                with gzip.open(self._blob_file(), "ab") as f:
                    f.write((json.dumps({"sha": h, "text": text}, ensure_ascii=False) + "\n").encode("utf-8"))
                self._blob_seen.add(h)
        return h

    def _iter_blobs(self):
        p = self._blob_file()
        if not p.exists():
            return
        with gzip.open(p, "rb") as f:
            for line in f:
                line = line.strip()
                if line:
                    yield json.loads(line)

    def blobs(self) -> dict[str, str]:
        return {b["sha"]: b["text"] for b in self._iter_blobs()}
