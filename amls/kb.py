"""The knowledge base: what the system has learned about learning.

Each item is one Markdown file that a person can read and an agent can
search. The senior writes the words. Code writes the numbers: it runs
the item's check, counts how often the item was used and how often that
use passed the gate, and decides the status from those counts.

Kinds of knowledge
  data          what the documents and labels look like
  extractor     how the cheap model behaves
  fixing        which kind of fix works on which kind of error
  generalising  which ways of turning notes into rules hold on unseen cases
  behaviour     how the trainer should work (calibration, recurring slips)
"""
from __future__ import annotations

import json
import math
import re
from collections import Counter
from pathlib import Path

from . import audit
from .util import clip, tokens, without_case_ids, without_instance_values, without_record_ids

KINDS = ["data", "extractor", "fixing", "generalising", "behaviour"]
SCOPES = ["problem", "domain", "universal"]
FRONT = ["id", "kind", "scope", "status", "author", "tried", "worked", "worked_fields", "contradicted", "contradicted_in", "created_round", "verified_on",
         "origin", "evidence", "supersedes", "check", "check_result", "retired_reason"]


# ---- files ---------------------------------------------------------------

def item_to_md(it: dict) -> str:
    lines = ["---"]
    for k in FRONT:
        v = it.get(k)
        if v in (None, "", [], {}):
            continue
        lines.append(f"{k}: {json.dumps(v, ensure_ascii=False) if not isinstance(v, str) else v}")
    lines += ["---", f"# {it['id']} · {it['kind']} · {it['status']}", "",
              "## Applies when", it.get("applies_when", "").strip(), "",
              "## Statement", it.get("statement", "").strip(), ""]
    if it.get("general", "").strip():
        lines += ["## General form", it["general"].strip(), ""]
    return "\n".join(lines)


def md_to_item(text: str) -> dict:
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        raise ValueError("not a knowledge item: missing front matter")
    it: dict = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(": ")
        v = v.strip()
        if v[:1] in "[{" or re.fullmatch(r"-?\d+(\.\d+)?", v):
            try:
                it[k] = json.loads(v)
                continue
            except json.JSONDecodeError:
                pass
        it[k] = v
    for name, key in (("Applies when", "applies_when"), ("Statement", "statement"), ("General form", "general")):
        s = re.search(rf"^## {name}\n(.*?)(?=^## |\Z)", m.group(2), re.S | re.M)
        it[key] = s.group(1).strip() if s else ""
    for k, d in (("tried", 0), ("worked", 0), ("evidence", []), ("supersedes", []), ("worked_fields", [])):
        it.setdefault(k, d)
    return it


_KID = re.compile(r"K-\d{4}")
_SAYS_FALSE = re.compile(r"contradict|refut|disprov|does not hold|doesn't hold|did not hold|not true|is false|false here|wrong here|"
                         r"fails here|failed here|does not apply|doesn't apply|overruled|exception to", re.I)
_SAYS_UNUSED = re.compile(r"\bnot (?:used|relied|needed|applicable|relevant)|\bdid not (?:use|rely)|\bdidn't (?:use|rely)|\bignored\b|"
                          r"\bconsidered\b|\bset aside\b|\bnot applied\b", re.I)


def citations(form: dict) -> tuple[list[str], list[str]]:
    """Which lessons the trainer relied on, and which it found false here. Returns (used, contradicted).

    The trainer names items in two lines of its form. Naming an item is not relying on it: "none (K-0006
    considered; the weight exception contradicts it)" relies on nothing and contradicts K-0006. A lesson
    must never gain credit from a proposal that argued against it."""
    contradicted = set(_KID.findall(form.get("kb_contradicted", "")))
    used: set[str] = set()
    text = form.get("kb_used", "") or ""
    whole_none = text.strip().lower().startswith("none")
    for piece in re.split(r"[;\n]", text):
        ids = _KID.findall(piece)
        if not ids:
            continue
        if _SAYS_FALSE.search(piece) or (whole_none and _SAYS_FALSE.search(text)):
            contradicted.update(ids)
        elif whole_none or _SAYS_UNUSED.search(piece):
            continue                      # named, neither relied on nor contradicted
        else:
            used.update(ids)
    return sorted(used - contradicted), sorted(contradicted)


class KB:
    def __init__(self, ws, enabled: bool = True):
        self.ws = ws
        self.enabled = enabled
        self.dir = ws.root / "kb" / "items"

    def items(self, include_retired: bool = False) -> list[dict]:
        out = [md_to_item(p.read_text(encoding="utf-8")) for p in sorted(self.dir.glob("K-*.md"))]
        return out if include_retired else [i for i in out if i["status"] != "retired"]

    def get(self, item_id: str) -> dict | None:
        p = self.dir / f"{item_id}.md"
        return md_to_item(p.read_text(encoding="utf-8")) if p.exists() else None

    def save(self, it: dict) -> None:
        (self.dir / f"{it['id']}.md").write_text(item_to_md(it), encoding="utf-8")

    # ---- retrieval: the step is given the lessons that match, in full; a search gives one line each ----
    @staticmethod
    def index_line(it: dict) -> str:
        tag = f"{it['kind']} · {'FAILED when tried' if it['status'] == 'failed' else it['status']} · used {it.get('tried', 0)}, passed the gate {it.get('worked', 0)}"
        if it.get("author") == "trainer":
            tag += " · your own lesson"
        if it.get("contradicted"):
            tag += f", found false here {it['contradicted']} time(s)"
        if same_family(it):
            tag += " · from another instance of this problem"
        return f"{it['id']} [{tag}] applies when: {clip(it.get('applies_when', ''), 110)} — {clip(KB.body(it)[1], 170)}"

    @staticmethod
    def body(it: dict) -> tuple[str, str]:
        """What of a lesson is put in front of the trainer. A lesson made here: its statement. One from another problem:
        only its general form, because its statement is about other fields. One from another instance of this problem:
        its statement again, because the fields are the same."""
        if it.get("origin") and it.get("general") and not same_family(it):
            return "general form", it["general"]
        return ("lesson from that instance" if same_family(it) else "lesson"), it["statement"]

    @staticmethod
    def rule_lines(it: dict) -> str:
        """A lesson as it is put in front of the trainer: the tag, then the whole rule. A pointer that has to be opened is
        a lesson that is not read: in 24 runs the trainer was shown 809 pointers and opened 4."""
        head = KB.index_line(it).split("] applies when:", 1)[0] + "]"
        label, body = KB.body(it)
        chk = it.get("check_result") or {}
        here = (f"\n  code's check of it on this instance: {'holds' if chk.get('passed') else 'does not hold'} ({chk.get('detail', '')})"
                if same_family(it) and chk else "")
        # A lesson from another instance is worth its detail: which field follows which line. It is given more room.
        return (f"{head}\n  applies when: {clip(it.get('applies_when', ''), 300)}\n"
                f"  {label}: {clip(body, 900 if same_family(it) else 600)}{here}")

    def search(self, query: str, k: int = 5, kind: str | None = None) -> list[dict]:
        items = [i for i in self.items() if i["status"] != "note" or True]
        if kind:
            items = [i for i in items if i["kind"] == kind]
        if not items:
            return []
        docs = {i["id"]: Counter(tokens(" ".join([i["kind"], i.get("applies_when", ""), i.get("statement", ""), i.get("general", "")])))
                for i in items}
        df = Counter(t for d in docs.values() for t in d)
        q = set(tokens(query))
        scored = []
        for i in items:
            d = docs[i["id"]]
            s = sum(math.log(1 + len(items) / df[t]) * (1 + math.log(d[t])) for t in q if t in d)
            s *= {"proven": 1.25, "candidate": 1.0, "unverified": 0.95, "note": 0.7, "disputed": 0.8, "failed": 0.7}.get(i["status"], 1.0)
            if s > 0:
                scored.append((s, i))
        scored.sort(key=lambda x: (-x[0], x[1]["id"]))
        return [i for _, i in scored[:k]]

    def log_access(self, role: str, action: str, ids: list[str], context: str, query: str = "") -> None:
        self.ws.append("kb_access", {"role": role, "action": action, "ids": ids, "context": context, "query": query})

    # ---- the numbers, written by code ----------------------------------------
    def refresh_counts(self) -> None:
        """Recount use and gate outcomes from the experiment log, and set statuses."""
        exps = self.ws.read("experiments")
        for it in self.items(include_retired=True):
            used = [e for e in exps if it["id"] in e.get("kb_used", [])]
            worked = [e for e in used if e["verdict"] == "accepted"]
            against = [e["id"] for e in exps if it["id"] in e.get("kb_contradicted", [])]
            fields = sorted({f for e in worked for f in e["targets"]})
            before = (it.get("tried"), it.get("worked"), it.get("contradicted", 0), it["status"])
            it["tried"], it["worked"], it["worked_fields"] = len(used), len(worked), fields
            it["contradicted"], it["contradicted_in"] = len(against), against
            if it["status"] in ("candidate", "unverified", "proven", "disputed"):
                base = "unverified" if it.get("origin") and not worked else "candidate"
                if len(against) > len(worked):
                    it["status"] = "disputed"          # found false here more often than it helped
                elif len(worked) >= 3 and len(fields) >= 2 and not against:
                    it["status"] = "proven"
                elif it["status"] in ("proven", "disputed"):
                    it["status"] = base
                elif it["status"] == "unverified" and worked:
                    it["status"] = "candidate"
            if before != (it["tried"], it["worked"], it["contradicted"], it["status"]):
                self.save(it)

    # ---- import for transfer ------------------------------------------------------
    def import_from(self, src_root: Path, scopes=("domain", "universal"), here=None, ledger: dict | None = None) -> list[str]:
        """Bring lessons from another run in as hypotheses. Counts restart here.

        From another problem: an item transfers if the senior scoped it beyond its own problem, or if it is a
        problem-scoped fact whose general form is free of that problem's own words. Only the general form crosses over.

        From another instance of this problem (`here` is this run's training view, and the source has the same name and
        the same fields): every live item transfers with its statement, because the fields it speaks of are the fields
        here. The earlier instance's cases and its own values are taken out of the text. A check that reads only the
        data (a mapping, a support rate) is run again on this instance, and its result here travels with the lesson."""
        from .dataset import Dataset
        src_root = Path(src_root)
        cfg = json.loads((src_root / "config.json").read_text())
        src = Dataset(cfg["problem_root"])
        src_train = src.view("train")
        src_cases = {c for cs in src.splits.values() for c in cs}
        src_keys = json.loads((src_root / "state" / "ledger.json").read_text()).get("keys", [])
        family = here is not None and src.name == here.name and list(src.fields) == list(here.fields)
        if family:
            there_values = {v for c in src_train.case_ids for v in src_train.labels(c).values() if v}
            here_values = {v for c in here.case_ids for v in here.labels(c).values() if v}

        def carried(text: str) -> str:
            text = without_case_ids((text or "").strip(), src_cases)       # a case named there is another case here
            return without_record_ids(without_instance_values(text, there_values, here_values)) if family else text

        ids = []
        for p in sorted((src_root / "kb" / "items").glob("K-*.md")):
            it = md_to_item(p.read_text(encoding="utf-8"))
            general = carried(it.get("general", ""))
            if it["status"] in ("retired", "note", "failed"):
                continue
            origin = {"problem": cfg["problem_name"], "id": it["id"], "tried": it.get("tried", 0), "worked": it.get("worked", 0),
                      "scope_there": it["scope"]}
            if family:
                statement = carried(it.get("statement", ""))
                if not statement:
                    continue
                new = {"scope": it["scope"], "origin": {**origin, "same_family": True}, "applies_when": carried(it.get("applies_when", "")),
                       "statement": statement, "general": general}
                if (it.get("check") or {}).get("type") in ("mapping", "support_rate") and ledger is not None:
                    new["check"] = it["check"]
                    new["check_result"] = run_check(it["check"], here, ledger, [])
            else:
                if not general or (it["scope"] not in scopes and general_form_problems(general, src_train, src_keys)):
                    continue
                new = {"scope": it["scope"] if it["scope"] in scopes else "domain", "origin": origin,
                       "applies_when": carried(it.get("applies_when", "")) if it["scope"] in scopes
                       else "a situation like the one this lesson came from (read the lesson)",
                       "statement": "(Transferred from another problem as a hypothesis; not yet verified here.) " + general,
                       "general": general}
            new = {"id": self.ws.next_id("K"), "kind": it["kind"], "status": "unverified", "tried": 0, "worked": 0, "worked_fields": [],
                   "created_round": 0, "evidence": [], "supersedes": [], **new}
            self.save(new)
            ids.append(new["id"])
        return ids

    # ---- the handbook, for people --------------------------------------------------
    def handbook(self, title: str) -> str:
        items = self.items(include_retired=True)
        opened = Counter(i for a in self.ws.read("kb_access") if a["action"] == "open" for i in a["ids"])
        listed = Counter(i for a in self.ws.read("kb_access") if a["action"] in ("hitlist", "search") for i in a["ids"])
        out = [f"# Handbook: {title}", "",
               "What the system has learned, written by the senior agent and counted by code. "
               "Rebuilt from the knowledge base files and the logs.", "",
               f"{len([i for i in items if i['status'] != 'retired'])} live items, "
               f"{len([i for i in items if i['status'] == 'retired'])} retired.", ""]
        heads = {"data": "What we know about the data", "extractor": "What we know about the extractor",
                 "fixing": "Which fixes work", "generalising": "How to generalise", "behaviour": "How the trainer should work"}
        for kind in KINDS:
            live = [i for i in items if i["kind"] == kind and i["status"] != "retired"]
            if not live:
                continue
            out += [f"## {heads[kind]}", ""]
            for it in live:
                chk = it.get("check_result") or {}
                out += [f"### {it['id']} · {it['status']}", "", f"**Applies when:** {it.get('applies_when', '')}", "",
                        it["statement"], ""]
                if it.get("general") and not it.get("origin"):
                    out += [f"*General form:* {it['general']}", ""]
                facts = [f"used in {it.get('tried', 0)} experiments, {it.get('worked', 0)} passed the gate"
                         + (f", found false {it['contradicted']} time(s) ({', '.join(it.get('contradicted_in', []))})" if it.get("contradicted") else ""),
                         f"shown {listed[it['id']]} times, opened {opened[it['id']]} times"]
                if chk:
                    facts.append(f"check `{it['check'].get('type')}`: {chk.get('detail', '')}")
                if it.get("evidence"):
                    facts.append("evidence: " + ", ".join(it["evidence"]))
                if it.get("origin"):
                    facts.append(f"transferred from problem `{it['origin']['problem']}` ({it['origin']['id']})")
                out += ["- " + f for f in facts] + [""]
        retired = [i for i in items if i["status"] == "retired"]
        if retired:
            out += ["## Retired (kept so a failed idea is not re-learned)", ""]
            out += [f"- {i['id']} ({i['kind']}): {clip(i['statement'], 140)} — *{i.get('retired_reason', '')}*" for i in retired] + [""]
        return "\n".join(out)


# ---- checks: the re-runnable test every lesson carries ---------------------------

def run_check(check: dict, train_view, ledger: dict, experiments: list[dict]) -> dict:
    """Run a lesson's check. Returns {passed, detail}. Unknown check types fail."""
    t = check.get("type", "")
    try:
        if t == "label_regex":
            vals = [train_view.labels(c).get(check["field"], "") for c in train_view.case_ids]
            vals = [v for v in vals if v]
            hit = sum(1 for v in vals if re.fullmatch(check["regex"], v))
            rate = hit / len(vals) if vals else 0.0
            need = float(check.get("min_rate", 0.9))
            return {"passed": rate >= need, "detail": f"{hit} of {len(vals)} labels match ({rate:.0%}, need {need:.0%})"}
        if t == "mapping":
            rows = audit.crosstab(check["key_field"], check["field"], train_view, ledger,
                                  only_unexplained=check.get("only_unexplained", "") in ("true", "1", "yes"))
            rows = [r for r in rows if r["n"] >= 2 and r["key"]]
            n = sum(r["n"] for r in rows)
            agree = sum(round(r["consistency"] * r["n"]) for r in rows)
            rate = agree / n if n else 0.0
            need = float(check.get("min_consistency", 0.8))
            return {"passed": bool(rows) and rate >= need,
                    "detail": f"{agree} of {n} cases agree with their key's majority over {len(rows)} keys ({rate:.0%}, need {need:.0%})"}
        if t == "support_rate":
            cls = check.get("cls", "documented")
            want = {"documented": ("direct", "normalised")}.get(cls, (cls,))
            cells = [ledger["cells"][f"{c}|{check['field']}"]["support"] for c in train_view.case_ids]
            rate = sum(1 for s in cells if s in want) / len(cells)
            need = float(check.get("rate", 0.5))
            ok = rate <= need if check.get("op", ">=") == "<=" else rate >= need
            return {"passed": ok, "detail": f"{rate:.0%} of labels are {cls} (claim: {check.get('op', '>=')} {need:.0%})"}
        if t == "experiments":
            sel = [e for e in experiments if e["verdict"] in ("accepted", "rejected")]
            if check.get("fix_type"):
                sel = [e for e in sel if check["fix_type"] in e.get("fix_types", [])]
            if check.get("hint"):
                sel = [e for e in sel if e.get("top_hint") == check["hint"]]
            acc = sum(1 for e in sel if e["verdict"] == "accepted")
            need_n = int(check.get("min_n", 2))
            need = float(check.get("min_accept_rate", 0.5))
            rate = acc / len(sel) if sel else 0.0
            ok = len(sel) >= need_n and (rate <= need if check.get("op", ">=") == "<=" else rate >= need)
            return {"passed": ok, "detail": f"{acc} of {len(sel)} matching experiments passed the gate ({rate:.0%}; "
                                            f"claim {check.get('op', '>=')} {need:.0%} over at least {need_n})"}
        if t == "prediction_bias":
            sel = [e for e in experiments if e["verdict"] in ("accepted", "rejected") and e.get("prediction", {}).get("fixed") is not None]
            if len(sel) < int(check.get("min_n", 3)):
                return {"passed": False, "detail": f"only {len(sel)} scored predictions"}
            bias = sum(e["prediction"]["fixed"] - e["result"]["fixed"] for e in sel) / len(sel)
            need = float(check.get("bias", 0))
            ok = bias <= need if check.get("op", ">=") == "<=" else bias >= need
            return {"passed": ok, "detail": f"mean predicted minus measured fixes is {bias:+.1f} cells over {len(sel)} experiments "
                                            f"(claim {check.get('op', '>=')} {need:+.1f})"}
    except (KeyError, ValueError, re.error) as e:
        return {"passed": False, "detail": f"check could not run: {type(e).__name__}: {e}"}
    return {"passed": False, "detail": f"unknown check type {t!r}"}


CHECK_HELP = """Check types (code runs them on the training split and the experiment log):
  <check type="label_regex" field="F" regex="^...$" min_rate="0.9"/>      share of non-empty labels of F that fully match
  <check type="mapping" key_field="K" field="F" min_consistency="0.8"/>   how consistently K's value leads to one label of F
        (add only_unexplained="true" to count only cases where the documents do not state F)
  <check type="support_rate" field="F" cls="documented|direct|normalised|unexplained" op=">=|<=" rate="0.5"/>
  <check type="experiments" fix_type="rule|tool|memory|mapping" hint="format|wrong_candidate|reading|empty_output|should_be_empty|label_not_in_docs"
         op=">=|<=" min_accept_rate="0.6" min_n="2"/>                       gate outcomes of matching experiments
  <check type="prediction_bias" op=">=|<=" bias="1.0" min_n="3"/>         mean of predicted minus measured fixes"""


def same_family(it: dict) -> bool:
    """The lesson was carried from another instance of this problem, and so speaks of this problem's fields."""
    return bool((it.get("origin") or {}).get("same_family"))


def general_form_problems(general: str, ds_view, approved_keys: list[str]) -> list[str]:
    """A general form must not carry this problem's own words."""
    low = general.casefold()
    bad = []
    for f in ds_view.fields:
        if f.casefold() in low or (len(f) > 6 and f.replace("_", " ").casefold() in low):
            bad.append(f"field name {f!r}")
    for k in approved_keys:
        for c in ds_view.case_ids:
            v = ds_view.labels(c).get(k, "")
            if v and v.casefold() in low:
                bad.append(f"key value {v!r}")
                break
    if ds_view.name.casefold() in low:
        bad.append(f"problem name {ds_view.name!r}")
    return sorted(set(bad))
