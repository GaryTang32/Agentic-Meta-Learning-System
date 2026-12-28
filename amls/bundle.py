"""The bundle: everything the extractor is given, and nothing else.

  sop      the task procedure (goal and shared rules)
  plan     how the fields are divided into extraction groups: one model
           call per group, each seeing only that group's cards
  cards    one output card per field, in eight fixed sections
  tools    small Python functions with their own tests
  memory   facts keyed on something visible in the documents

The trainer never writes a bundle directly. It proposes itemised edits;
`apply_edits` builds a candidate, `lint` checks it against the hard
rules, and only the gate can make it the working bundle.
"""
from __future__ import annotations

import copy
import json
import re
from collections import Counter
from pathlib import Path

from . import audit, sandbox
from .scoring import clean_value
from .util import canonical, norm, read_json, sha, write_json

CARD_SECTIONS = ["definition", "where_to_look", "how_to_get", "how_to_choose",
                 "known_cases", "when_not_found", "format", "limits"]
SECTION_TITLES = {"definition": "Definition", "where_to_look": "Where to look", "how_to_get": "How to get it",
                  "how_to_choose": "How to choose", "known_cases": "Known cases",
                  "when_not_found": "When nothing is found", "format": "Format and check", "limits": "Limits"}

OUTPUT_CONTRACT = (
    "Return one JSON object and nothing else. It has one key per field. Each value is an object:\n"
    '  {"value": "<the value as text>", "source": "<document name, or empty>", '
    '"snippet": "<the short text you relied on, or empty>", "how": "found|derived|mapped|default|not_found"}\n'
    'Use "" as the value when the field cannot be determined. Do not guess.'
)

LIMITS = {"card_chars": 1800, "shared_rules_chars": 1800, "system_chars": 22000,
          "examples_per_card": 3, "memory_min_cases": 2, "memory_min_agree": 0.6, "tool_notes_chars": 700,
          "memory_rule_min_cases": 3, "memory_rule_chars": 300}


class Bundle:
    def __init__(self, data: dict):
        self.d = data

    @classmethod
    def empty(cls, problem: str, description: str, fields: list[str]) -> "Bundle":
        """The zero-knowledge bundle: field names and nothing else."""
        return cls({"problem": problem, "fields": list(fields), "version": "v000", "parent": None,
                    "sop": {"goal": description, "shared_rules": ""},
                    "cards": {f: {s: "" for s in CARD_SECTIONS} for f in fields},
                    "tools": {}, "memory": [], "provenance": {}})

    # ---- access ------------------------------------------------------
    @property
    def fields(self) -> list[str]:
        return self.d["fields"]

    @property
    def version(self) -> str:
        return self.d["version"]

    @property
    def groups(self) -> list[list[str]]:
        """The extraction plan: each group of fields is filled by its own model call. Default: one call for all."""
        g = (self.d.get("plan") or {}).get("groups")
        return [list(x) for x in g] if g else [list(self.fields)]

    def group_of(self, field: str) -> int:
        return next(i for i, g in enumerate(self.groups) if field in g)

    def set_groups(self, groups: list[list[str]]) -> None:
        groups = [[f for f in self.fields if f in g] for g in groups]       # keep the fields' own order inside a group
        self.d["plan"] = {"groups": [g for g in groups if g]}

    def copy(self) -> "Bundle":
        return Bundle(copy.deepcopy(self.d))

    def content(self) -> dict:
        c = {k: self.d[k] for k in ("problem", "fields", "sop", "cards", "tools", "memory")}
        if len(self.groups) > 1:            # a one-call plan is the default and adds nothing to the content
            c["plan"] = {"groups": self.groups}
        return c

    def content_hash(self) -> str:
        return sha(canonical(self.content()))[:16]

    def counts(self) -> dict:
        lines = sum(len([ln for ln in sec.splitlines() if ln.strip()]) for card in self.d["cards"].values() for sec in card.values())
        return {"card_lines": lines, "tools": len(self.d["tools"]), "memory": len(self.d["memory"]),
                "chars": sum(len(self.render_system(g)) for g in self.groups), "groups": len(self.groups)}

    # ---- rendering for the extractor ----------------------------------
    def render_card(self, field: str) -> str:
        card = self.d["cards"][field]
        parts = [f"{SECTION_TITLES[s]}: {card[s].strip()}" for s in CARD_SECTIONS if card.get(s, "").strip()]
        post = [n for n, t in self.d["tools"].items() if t["kind"] == "post" and t.get("field") == field]
        if post:
            parts.append("Note: your value for this field is passed through the tool(s) " + ", ".join(post)
                         + " after you answer.")
        return f"## {field}\n" + ("\n".join(parts) if parts else "(no description yet)")

    def render_system(self, fields: list[str] | None = None) -> str:
        """The system prompt of one model call: the task, the shared rules and the cards of the fields it fills."""
        sop = self.d["sop"]
        fields = list(fields) if fields is not None else list(self.fields)
        out = ["You extract structured fields from the documents of one case. Follow the procedure exactly.",
               "", "# Task", sop.get("goal", "").strip() or "(no description yet)"]
        if sop.get("shared_rules", "").strip():
            out += ["", "# Rules for every field", sop["shared_rules"].strip()]
        out += ["", "# Fields"] + [self.render_card(f) for f in fields]
        out += ["", "# Output contract", OUTPUT_CONTRACT]
        return "\n".join(out)

    def match_memory(self, text: str) -> list[dict]:
        """Memory entries whose key is visible in the documents (already normalised)."""
        return [m for m in self.d["memory"] if norm(m["key"]) and norm(m["key"]) in text]

    # ---- persistence ---------------------------------------------------
    def save(self, directory: Path) -> None:
        directory = Path(directory)
        directory.mkdir(parents=True, exist_ok=True)
        write_json(directory / "bundle.json", {**self.d, "content_hash": self.content_hash()})
        # Human-readable copies of the same content.
        (directory / "extractor_prompt.md").write_text(self.render_system() + "\n", encoding="utf-8")
        (directory / "tools").mkdir(exist_ok=True)
        for name, t in self.d["tools"].items():
            head = f'"""{t["kind"]} tool' + (f' for {t["field"]}' if t.get("field") else "") + f'. Tests: {json.dumps(t["tests"])}"""\n'
            (directory / "tools" / f"{name}.py").write_text(head + t["code"].rstrip() + "\n", encoding="utf-8")
        with (directory / "memory.jsonl").open("w", encoding="utf-8") as f:
            for m in self.d["memory"]:
                f.write(json.dumps(m, ensure_ascii=False, sort_keys=True) + "\n")

    @classmethod
    def load(cls, directory: Path) -> "Bundle":
        data = read_json(Path(directory) / "bundle.json")
        data.pop("content_hash", None)
        return cls(data)


# ---- applying the trainer's itemised edits ----------------------------------

def _mem_id(m: dict) -> str:
    return f"{m['key_field']}={m['key']}|{m['field']}"


def apply_edits(bundle: Bundle, edits: list[dict], exp_id: str, train_view, ledger: dict) -> tuple[Bundle, list[str], list[str]]:
    """Build a candidate bundle. Returns (candidate, applied, problems).
    An edit that cannot be applied is reported and skipped; nothing is guessed."""
    b = bundle.copy()
    applied, problems = [], []
    for e in edits:
        op = e.get("op", "")
        try:
            if op == "set_card":
                f = e["field"]
                if f not in b.fields:
                    raise ValueError(f"unknown field {f!r}")
                changed = [s for s in CARD_SECTIONS if s in e["sections"]]
                if not changed:
                    raise ValueError("set_card carried no known section")
                for s in changed:
                    b.d["cards"][f][s] = e["sections"][s].strip()
                    b.d["provenance"][f"card:{f}:{s}"] = exp_id
                applied.append(f"card {f}: " + ", ".join(changed))
            elif op == "set_shared_rules":
                b.d["sop"]["shared_rules"] = e["body"].strip()
                b.d["provenance"]["sop:shared_rules"] = exp_id
                applied.append("shared rules")
            elif op == "set_goal":
                b.d["sop"]["goal"] = e["body"].strip()
                b.d["provenance"]["sop:goal"] = exp_id
                applied.append("goal")
            elif op == "add_tool":
                name = re.sub(r"[^a-z0-9_]", "_", e["name"].lower())
                kind = e.get("kind", "post")
                if kind not in ("post", "pre"):
                    raise ValueError("tool kind must be post or pre")
                if kind == "post" and e.get("field") not in b.fields:
                    raise ValueError("a post tool needs a known field")
                b.d["tools"][name] = {"kind": kind, "field": e.get("field") if kind == "post" else None,
                                      "code": e["code"].strip("\n") + "\n", "tests": e.get("tests", [])}
                b.d["provenance"][f"tool:{name}"] = exp_id
                applied.append(f"tool {name} ({kind})")
            elif op == "remove_tool":
                if b.d["tools"].pop(e["name"], None) is None:
                    raise ValueError(f"no tool named {e['name']!r}")
                applied.append(f"removed tool {e['name']}")
            elif op == "add_memory":
                m = {"key_field": e["key_field"], "key": e["key"].strip(), "field": e["field"],
                     "value": e.get("value", "").strip(), "when": e.get("when", "always"), "note": e.get("note", "").strip()}
                if m["field"] not in b.fields:
                    raise ValueError(f"unknown field {m['field']!r}")
                # A keyed rule: not the answer itself, but how the field is recorded when this key is visible
                # ("written without its prefix"). Stored only when used, so older bundles keep their identity.
                if e.get("rule", "").strip():
                    if m["value"]:
                        raise ValueError("add_memory takes a value or a rule, not both")
                    m["rule"] = e["rule"].strip()
                b.d["memory"] = [x for x in b.d["memory"] if _mem_id(x) != _mem_id(m)] + [m]
                b.d["provenance"][f"memory:{_mem_id(m)}"] = exp_id
                applied.append(f"memory {_mem_id(m)}")
            elif op == "remove_memory":
                before = len(b.d["memory"])
                b.d["memory"] = [x for x in b.d["memory"] if not (x["key_field"] == e["key_field"] and x["field"] == e["field"]
                                                                  and (not e.get("key") or x["key"] == e["key"]))]
                applied.append(f"removed {before - len(b.d['memory'])} memory entries for {e['field']}")
            elif op == "split_group":
                moved = [f.strip() for f in e.get("fields", "").replace(";", ",").split(",") if f.strip()]
                if not moved or any(f not in b.fields for f in moved):
                    raise ValueError("split_group needs known field names in `fields`")
                rest = [[f for f in g if f not in moved] for g in b.groups]
                if not any(rest):
                    raise ValueError("split_group would leave no field in the other groups")
                b.set_groups(rest + [moved])
                b.d["provenance"][f"plan:{'+'.join(moved)}"] = exp_id
                applied.append(f"plan: {', '.join(moved)} moved to their own extraction group ({len(b.groups)} groups)")
            elif op == "join_group":
                moved = [f.strip() for f in e.get("fields", "").replace(";", ",").split(",") if f.strip()]
                target = e.get("with", "").strip()
                if not moved or any(f not in b.fields for f in moved) or target not in b.fields or target in moved:
                    raise ValueError("join_group needs known field names in `fields` and a different known field in `with`")
                groups = [[f for f in g if f not in moved] for g in b.groups]
                groups[next(i for i, g in enumerate(groups) if target in g)] += moved
                b.set_groups(groups)
                b.d["provenance"][f"plan:{'+'.join(moved)}"] = exp_id
                applied.append(f"plan: {', '.join(moved)} joined the group of {target} ({len(b.groups)} groups)")
            elif op == "learn_mapping":
                added, skipped = _learn_mapping(b, e, exp_id, train_view, ledger)
                applied.append(f"mapping {e['key_field']} -> {e['field']} ({e.get('when', 'always')}): "
                               f"{added} entries, {skipped} keys skipped for thin evidence")
                if not added:
                    problems.append(f"learn_mapping {e['key_field']} -> {e['field']}: no key met the evidence bar")
            else:
                raise ValueError(f"unknown edit op {op!r}")
        except (KeyError, ValueError) as err:
            problems.append(f"{op or 'edit'}: {err}")
    return b, applied, problems


def _learn_mapping(b: Bundle, e: dict, exp_id: str, train_view, ledger: dict) -> tuple[int, int]:
    """The trainer proposes a mapping; code derives the entries from training
    labels and keeps only keys that meet the evidence bar."""
    key_field, field, when = e["key_field"], e["field"], e.get("when", "always")
    if field not in b.fields or key_field not in b.fields:
        raise ValueError("learn_mapping needs two known fields")
    rows = audit.crosstab(key_field, field, train_view, ledger, only_unexplained=(when == "if_silent"))
    added = skipped = 0
    for r in rows:
        if not r["key"] or not r["majority"]:
            continue
        if r["n"] >= LIMITS["memory_min_cases"] and r["consistency"] >= LIMITS["memory_min_agree"]:
            m = {"key_field": key_field, "key": r["key"], "field": field, "value": r["majority"], "when": when,
                 "note": e.get("note", "").strip()}
            b.d["memory"] = [x for x in b.d["memory"] if _mem_id(x) != _mem_id(m)] + [m]
            b.d["provenance"][f"memory:{_mem_id(m)}"] = exp_id
            added += 1
        else:
            skipped += 1
    return added, skipped


# ---- lint: the hard rules, checked by code -----------------------------------

# Identifiers of the record. None of them may be in a text the extractor reads: a case identifier would point at one
# case, and an experiment or knowledge-base identifier is a piece of the trainer's own bookkeeping. verify.py scans
# every extractor prompt for the same three, so a bundle that passes here cannot fail that check.
IDENTIFIERS = (("a case identifier", re.compile(r"\bc\d{4}\b"), "the bundle must never refer to a specific case"),
               ("an experiment identifier", re.compile(r"\bE-\d{4}\b"),
                "the extractor never sees the experiment log; say what the rule is, not where it came from"),
               ("a knowledge-base identifier", re.compile(r"\bK-\d{4}\b"),
                "the extractor never sees the knowledge base; say what the rule is, not where it came from"))
ANY_IDENTIFIER = re.compile("|".join(rx.pattern for _, rx, _ in IDENTIFIERS))


def unique_label_values(train_view) -> set[str]:
    """Label values that belong to exactly one training case: an answer, not a pattern."""
    cnt = Counter()
    for c in train_view.case_ids:
        for v in {clean_value(v) for v in train_view.labels(c).values()}:
            if len(v) >= 5:
                cnt[v] += 1
    return {v for v, n in cnt.items() if n == 1}


def lint(bundle: Bundle, train_view, ledger: dict, approved_keys: list[str], run_tool_tests: bool = True,
         max_groups: int | None = None) -> list[str]:
    """Return every violation of the hard rules. An empty list means the bundle may be tested."""
    v = []
    placed = [f for g in bundle.groups for f in g]
    if sorted(placed) != sorted(bundle.fields):
        v.append("plan: every field must be in exactly one extraction group")
    if max_groups is not None and len(bundle.groups) > max_groups:
        v.append(f"plan: {len(bundle.groups)} extraction groups; the flow allows {max_groups}. Each group is one more model call per case")
    uniq = unique_label_values(train_view)
    texts = {"shared rules": bundle.d["sop"].get("shared_rules", ""), "goal": bundle.d["sop"].get("goal", "")}
    for f in bundle.fields:
        texts[f"card {f}"] = "\n".join(bundle.d["cards"][f].values())
    for name, t in bundle.d["tools"].items():
        texts[f"tool {name}"] = t["code"]
    for m in bundle.d["memory"]:
        texts[f"memory {_mem_id(m)}"] = f"{m['key']} {m['value']} {m.get('note', '')}"
        if m.get("rule"):
            texts[f"keyed rule {_mem_id(m)}"] = m["rule"]

    for where, text in texts.items():
        for what, rx, why in IDENTIFIERS:
            if rx.search(text):
                v.append(f"{where}: contains {what}; {why}")
        low = norm(text)
        hits = [u for u in uniq if u in low]
        limit = 1 if where.startswith("tool") else 0 if where.startswith("keyed rule") else LIMITS["examples_per_card"]
        if where.startswith("memory"):
            continue
        if len(hits) > limit:
            v.append(f"{where}: contains {len(hits)} values that are each the answer to a single training case "
                     f"(limit {limit}); this looks like a list of answers, not a rule")
    for f in bundle.fields:
        n = len("\n".join(bundle.d["cards"][f].values()))
        if n > LIMITS["card_chars"]:
            v.append(f"card {f}: {n} characters, over the budget of {LIMITS['card_chars']}")
    if len(bundle.d["sop"].get("shared_rules", "")) > LIMITS["shared_rules_chars"]:
        v.append(f"shared rules: over the budget of {LIMITS['shared_rules_chars']} characters")
    if max(len(bundle.render_system(g)) for g in bundle.groups) > LIMITS["system_chars"]:
        v.append(f"the whole procedure is over the budget of {LIMITS['system_chars']} characters")

    for m in bundle.d["memory"]:
        mid = _mem_id(m)
        if m["key_field"] not in approved_keys:
            v.append(f"memory {mid}: key type {m['key_field']!r} is not on the approved list {approved_keys}")
            continue
        if m["when"] not in ("always", "if_silent"):
            v.append(f"memory {mid}: when must be always or if_silent")
        cases = [c for c in train_view.case_ids if clean_value(train_view.labels(c).get(m["key_field"], "")) == clean_value(m["key"])]
        if m.get("rule"):
            # A keyed rule holds no answer, so there is no label to count agreement with. The key must recur, the text must
            # be short, and the run decides whether the rule is right.
            if len(cases) < LIMITS["memory_rule_min_cases"]:
                v.append(f"memory {mid}: a keyed rule needs its key in at least {LIMITS['memory_rule_min_cases']} training cases; "
                         f"this key is in {len(cases)}")
            if len(m["rule"]) > LIMITS["memory_rule_chars"]:
                v.append(f"memory {mid}: the rule is {len(m['rule'])} characters, over the budget of {LIMITS['memory_rule_chars']}")
            continue
        if not m["value"]:
            v.append(f"memory {mid}: empty value. Give value=\"...\" for a fact, or rule=\"...\" for how the field is recorded with this key")
        if m["when"] == "if_silent":
            cases = [c for c in cases if ledger["cells"][f"{c}|{m['field']}"]["support"] not in ("direct", "normalised")]
        agree = sum(1 for c in cases if clean_value(train_view.labels(c).get(m["field"], "")) == clean_value(m["value"]))
        if len(cases) < LIMITS["memory_min_cases"] or agree < LIMITS["memory_min_cases"]:
            hint = (" A value is the answer itself. If this is an instruction for how the field is recorded with this key, "
                    "give it as rule=\"...\" instead of value") if len(cases) >= LIMITS["memory_rule_min_cases"] and not agree else ""
            v.append(f"memory {mid}: evidence bar not met ({agree} agreeing of {len(cases)} training cases with this key; "
                     f"need at least {LIMITS['memory_min_cases']}).{hint}")
        elif agree / len(cases) < LIMITS["memory_min_agree"]:
            v.append(f"memory {mid}: only {agree} of {len(cases)} training cases with this key agree")

    for name, t in bundle.d["tools"].items():
        for p in sandbox.check_code(t["code"]):
            v.append(f"tool {name}: {p}")
        if not t["tests"]:
            v.append(f"tool {name}: no tests; every tool carries at least one test")
    if run_tool_tests and not any(x.startswith("tool ") for x in v):
        v += run_tool_tests_(bundle, train_view)
    return v


def run_tool_tests_(bundle: Bundle, train_view) -> list[str]:
    """Run each tool's own tests in the sandbox."""
    calls, meta = [], []
    for name, t in bundle.d["tools"].items():
        for test in t["tests"]:
            try:
                if t["kind"] == "post":
                    arg, expect = test[0], test[1]
                    calls.append({"tool": name, "args": [arg]})
                else:
                    arg, expect = test[0], test[1]
                    calls.append({"tool": name, "args": [train_view.docs(arg)]})
                meta.append((name, t["kind"], arg, expect))
            except Exception as err:  # a malformed test, or a case outside training
                return [f"tool {name}: bad test {test!r} ({err})"]
    out = []
    results = sandbox.run_tools({n: t["code"] for n, t in bundle.d["tools"].items()}, calls)
    for (name, kind, arg, expect), r in zip(meta, results):
        if not r["ok"]:
            out.append(f"tool {name}: test on {arg!r} raised {r['error']}")
        elif kind == "post" and str(r["value"]).strip() != str(expect).strip():
            out.append(f"tool {name}: test failed: run({arg!r}) returned {r['value']!r}, expected {expect!r}")
        elif kind == "pre" and str(expect).casefold() not in str(r["value"]).casefold():
            out.append(f"tool {name}: test failed on case {arg}: output {str(r['value'])[:80]!r} does not contain {expect!r}")
    return out
