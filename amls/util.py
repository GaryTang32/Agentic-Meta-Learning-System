"""Small shared helpers: JSON files, hashing, text normalisation."""
from __future__ import annotations

import hashlib
import json
import re
import time
from pathlib import Path
from typing import Any, Iterable


def now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def canonical(obj: Any) -> str:
    """Stable JSON text, used for hashing."""
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def read_json(path: Path, default: Any = None) -> Any:
    path = Path(path)
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, obj: Any) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    tmp.replace(path)


def read_jsonl(path: Path) -> list[dict]:
    path = Path(path)
    if not path.exists():
        return []
    out = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def write_jsonl(path: Path, rows: Iterable[dict]) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n")


_WS = re.compile(r"\s+")


def norm(value: Any) -> str:
    """Normalise a value for comparison: trim, collapse whitespace, casefold."""
    if value is None:
        return ""
    return _WS.sub(" ", str(value)).strip().casefold()


def clip(text: str, limit: int) -> str:
    text = str(text)
    return text if len(text) <= limit else text[: limit - 15] + " …[truncated]"


def tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.casefold())


def without_case_ids(text: str, case_ids) -> str:
    """Text carried to another problem must not name a case of the problem it came from. Every problem numbers its
    cases the same way, so an identifier that meant a training case there can name a validation case here: it would
    point the reader at the wrong case, and it trips the check that no prompt names a validation or test case."""
    ids = set(case_ids)
    return re.sub(r"\b[cC]\d{3,6}\b", lambda m: "a case of that problem" if m.group(0).lower() in ids else m.group(0), text or "")
