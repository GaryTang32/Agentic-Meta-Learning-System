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


_NUMBERISH = re.compile(r"[\d\s.,:/\-+%]+")


def without_instance_values(text: str, there, here) -> str:
    """Text carried to another instance of the same problem must not pass the earlier instance's own values off as
    this one's. The fields are the same; the names, the codes and the tables behind them are drawn again. A label value
    of the earlier instance that is no label value here is replaced. A value both instances use stays: it is this
    problem's vocabulary. Short numbers stay too, because they are mostly counts in the prose and not values."""
    drop = [v for v in set(there) - set(here) if len(v) >= 3 and not (len(v) < 6 and _NUMBERISH.fullmatch(v))]
    for v in sorted(drop, key=lambda v: (-len(v), v)):
        text = re.sub(r"(?<![\w-])" + re.escape(v) + r"(?![\w-])", "(a value of that instance)", text or "")
    return text or ""


def without_record_ids(text: str) -> str:
    """Text carried from another run names that run's experiments and lessons by number. The same numbers mean other
    records here, so they are replaced. Lists of replaced names, cases and values are then shortened to one mention."""
    text = re.sub(r"\bE-\d{4}\b", "an experiment there", text or "")
    text = re.sub(r"\bK-\d{4}\b", "another lesson there", text)
    for one, many in (("a case of that problem", "several cases of that problem"), ("(a value of that instance)", "(values of that instance)"),
                      ("an experiment there", "experiments there")):
        e = re.escape(one)
        text = re.sub(e + r"(?:(?:,| and|, and| or|, or) " + e + r")+(?: and others)?", many, text)
    return text
