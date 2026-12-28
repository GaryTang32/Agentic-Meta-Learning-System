"""The trainer: the outer loop's agent.

It diagnoses the extractor's errors and proposes itemised edits to the
bundle. It never extracts, never sees validation or test cases, and
never decides whether its own proposal is kept.

Its steps:
  plan        choose the next move from the ones the flow allows
  survey      look at every field's errors together and write a plan
  bootstrap   the first, whole-bundle step: a first card for every field
  fix         one field, or a few that fail for the same reason
  repair      one more turn on a proposal that helped its target and hurt
              other fields: the trainer is shown the damage and may edit
              the damaged fields too

In any step the trainer has three ways to think harder, if the flow allows
them: load a skill and apply it to itself (`use_skill`), write a rethink
after a failed proposal (required, see the critical_thinking skill), and
ask the senior (consult.py). Which steps exist, how many, and which skill files make up
the prompts is set in the workspace's flow file (flow.py).

Every step runs in a fresh context. What the trainer knows about the
past arrives as the journey brief and through its search tools.
"""
from __future__ import annotations

import json
import random
import re
from collections import Counter, defaultdict
from importlib import resources

from . import audit, brief, flow as flowmod, gate, kb as kbmod
from . import graph as graphmod
from .bundle import apply_edits, lint
from .consult import Consult
from .protocol import attrs, case_guard, parse_edits, parse_form, run_agent, tag, parse_journey
from .scoring import is_correct
from .util import clip


def skill(name: str) -> str:
    return resources.files("amls").joinpath("skills", f"{name}.md").read_text(encoding="utf-8")


# One line per tool the flow may offer on top of the standing ones. Shown only for the tools that are offered.
OFFER_LINES = {
    "kb_search": '<call tool="kb_search" text="what you are facing"/>     search the knowledge base for more lessons than your step lists',
    "patterns": '<call tool="patterns" field="FIELD"/>                   your open notes counted by how the answer differs from the label, with the\n'
                '                                                        instances seen; leave out the field to see every field',
    "try": '<call tool="try"> ...edit blocks... </call>             a test run of your edits on a few training cases, when your step allows one',
    "use_skill": '<call tool="use_skill" name="NAME"/>                    load one of the skills listed below; it does not use up a turn',
    "playbook": '<call tool="playbook" error="ERROR_TYPE"/>              from the journey graph: which kinds of fix were tried on an error type and how\n'
                '                                                        they fared, the causes found under it and what was proposed for each\n'
                '                                                        (or field="FIELD" for the error type that dominates a field\'s open notes)',
    "trace": '<call tool="trace" id="E-0003"/>                        from the journey graph: everything joined to one record: an experiment, a note,\n'
             '                                                        a lesson, a bundle version, or a cause (cause: and its name with hyphens)',
    "graph": '<call tool="graph">MATCH ... RETURN ... LIMIT 20</call>  any read-only Cypher query over the journey graph',
}


def offered(ctx) -> list[str]:
    """The further tools this flow offers the trainer, each only if the feature behind it is on."""
    f = ctx.flow
    on = {"kb_search": True, "patterns": f["method"]["notes"] and f["method"]["generalise"],
          "try": f["trial"]["enabled"] and f["trial"]["max_per_step"] > 0, "use_skill": bool(f["skills"]["trainer"]),
          "playbook": f["graph"]["enabled"] and f["graph"]["tools"], "trace": f["graph"]["enabled"] and f["graph"]["tools"],
          "graph": f["graph"]["enabled"] and f["graph"]["tools"]}
    return [n for n in flowmod.OFFERS if n in f["trainer"]["offers"] and on[n]]


def system_prompt(ctx, planner: bool = False, consult: bool = False) -> str:
    """The trainer's system prompt: the skill files the flow lists, plus the planner and consult pages when they apply."""
    root = ctx.ws.root
    parts = [flowmod.prompt(ctx.flow, "trainer", root)]
    if planner:
        parts.append(flowmod.prompt(ctx.flow, "trainer_planner", root))
    offers = offered(ctx)
    if offers:
        parts.append("## Further tools in this flow\n\n```\n" + "\n".join(OFFER_LINES[n] for n in offers) + "\n```"
                     + ("\n\n`try` runs the extractor with your edits on a small sample and shows, for every field, how many cells "
                        "were right before and after, and which broke. It is your instrument for managing side effects inside a "
                        "group: test, read what broke, reword, test again. It is a sample. The gate still runs every case."
                        if "try" in offers else ""))
    names = ctx.flow["skills"]["trainer"] if "use_skill" in offers else []
    if names:
        parts.append("## Skills you can load\n\nA skill is a written procedure for thinking. Load one with "
                     '`<call tool="use_skill" name="NAME"/>` and apply it to your own problem. Where a skill speaks of "the user", '
                     "that is you; if it describes an interviewer or a tutor, play that part for yourself and answer your own "
                     "questions from the evidence. Loading a skill does not use up a turn.\n\n"
                     + "\n".join(f"- `{n}`: {flowmod.skill_summary(n, root)}" for n in names))
    if consult:
        parts.append(flowmod.prompt(ctx.flow, "trainer_consult", root))
    g = ctx.flow["graph"]
    if g["enabled"] and (g["tools"] or g["journey"] or g["push"]):
        page = flowmod.prompt(ctx.flow, "trainer_graph", root)
        if "graph" in offers:           # the table and relationship names are only of use to someone who writes a query
            page += "\n\n### What is in the graph\n\n" + graphmod.SCHEMA_HINT
        parts.append(page)
    return "\n\n".join(parts)


def reserve(ctx) -> set[str]:
    """With a fixed holdout, the training cases the trainer never sees. Every proposal is tested on them."""
    if ctx.flow["round"]["holdout"] != "fixed":
        return set()
    cases = ctx.train.case_ids
    rng = random.Random(f"{ctx.cfg['seed']}-reserve")
    return set(rng.sample(cases, max(2, round(len(cases) * ctx.flow["round"]["holdout_share"]))))


def fmt_case(ctx, case_id: str, values: list[dict], fields: list[str] | None = None) -> str:
    """Documents, labels and what the extractor returned, for one training case."""
    fields = fields or ctx.ds.fields
    out = [f"### Case {case_id}"]
    for d in ctx.train.docs(case_id):
        out += [f"--- {d['name']} ---", d["text"].rstrip()]
    out.append("--- labels and extractor outputs ---")
    lab = ctx.train.labels(case_id)
    for f in fields:
        outs = [rep[case_id].get(f, "") for rep in values]
        same = len(set(outs)) == 1
        shown = json.dumps(outs[0]) if same else " | ".join(json.dumps(o) for o in outs)
        mark = "ok" if all(is_correct(o, lab.get(f, "")) for o in outs) else "WRONG"
        out.append(f"{f}: label {json.dumps(lab.get(f, ''))} · extractor {shown} · {mark}")
    return "\n".join(out)


def error_rows(ctx, field: str, values: list[dict], cases: list[str], limit: int = 30) -> tuple[list[str], Counter]:
    """Stable errors of a field among `cases`, with the string-matching hint."""
    rows, hints = [], Counter()
    for c in cases:
        lab = ctx.train.labels(c).get(field, "")
        outs = [rep[c].get(field, "") for rep in values]
        if any(is_correct(o, lab) for o in outs):
            continue
        status = ctx.ledger["cells"][f"{c}|{field}"]
        h = audit.hint(lab, outs[0], audit.docs_text(ctx.train.docs(c)))
        hints[h] += 1
        flag = "" if status["status"] == "ok" else f" · label marked {status['status']}"
        differs = ""
        if ctx.flow["method"]["generalise"]:
            differs = " · differs: " + " + ".join(p + (f" ({i})" if i else "") for p, i in audit.diff_patterns(lab, outs[0]))
        rows.append(f"{c}: label {json.dumps(lab)} · extractor {json.dumps(outs[0])} · hint {h}{differs} · label support {status['support']}{flag}")
    return rows[:limit], hints


class TrainerTools:
    """The trainer's search tools. Training split only, and never the held-back cases."""

    def __init__(self, ctx, runs: list[dict], held_out: set[str], context_id: str, kb_on: bool | None = None,
                 bundle=None):
        self.ctx, self.runs, self.held_out, self.context_id = ctx, runs, held_out, context_id
        self.bundle = bundle   # the bundle the runs came from, when it is a candidate and not the working bundle
        self.consult: Consult | None = None   # set when the flow lets the trainer ask the senior in this step
        self.skills_used: list[str] = []
        self.trial_cfg: dict | None = None    # set when the flow lets the trainer run small tests in this step
        self.graph_calls: list[str] = []      # what this step asked of the journey graph
        self.doubt: dict | None = None        # the doubt the proposal stated, and whether it went to the senior
        self.tried_hash: str | None = None    # the bundle the last small test ran, so code need not test the same edits again
        self.checked: dict | None = None      # what code's check of the proposal found, if it ran
        self.kb_on = ctx.kb.enabled if kb_on is None else (kb_on and ctx.kb.enabled)
        self.values = ctx.runner.values(runs)
        self.opened_cases: set[str] = set()
        self.kb_listed: list[str] = []
        self.kb_opened: list[str] = []

    def _case_ok(self, cid: str) -> str:
        cid = cid.strip()
        self.ctx.train.labels(cid)  # raises AccessError outside the training split
        if cid in self.held_out:
            raise PermissionError(f"case {cid} is held back in this step so the gate can test your change on it")
        return cid

    def _field(self, a: dict, key: str = "field") -> str:
        f = a.get(key, "").strip()
        if f not in self.ctx.ds.fields:
            raise ValueError(f"unknown field {f!r}. Fields: {', '.join(self.ctx.ds.fields)}")
        return f

    def case(self, a, body):
        cid = self._case_ok(a.get("id", ""))
        self.opened_cases.add(cid)
        return fmt_case(self.ctx, cid, self.values)

    def errors(self, a, body):
        f = self._field(a)
        visible = [c for c in self.ctx.train.case_ids if c not in self.held_out]
        rows, hints = error_rows(self.ctx, f, self.values, visible)
        if not rows:
            return f"no stable errors for {f} among the cases you may see"
        return f"{len(rows)} stable errors for {f} (hints: {dict(hints)}):\n" + "\n".join(rows)

    def transcript(self, a, body):
        cid = self._case_ok(a.get("case", ""))
        f = self._field(a)
        self.opened_cases.add(cid)
        out = [f"case {cid} · field {f} · label {json.dumps(self.ctx.train.labels(cid).get(f, ''))}"]
        for r, rep in enumerate(self.runs):
            rec = rep[cid]
            raw = rec["raw"][f]
            out.append(f"repeat {r}: answered {json.dumps(raw['value'])} · how={raw['how']} · source={raw['source']} · snippet={json.dumps(raw['snippet'])}")
            for step in rec.get("tool_trace", {}).get(f, []):
                out.append(f"   tool {step['tool']}: {json.dumps(step['before'])} -> " + (json.dumps(step["after"]) if "after" in step else "ERROR " + step.get("error", "")))
            out.append(f"   final value {json.dumps(rec['values'][f])}")
            if r == 0:
                if rec.get("memory"):
                    out.append("   memory loaded for this case: " + "; ".join(rec["memory"]))
                if rec.get("tool_notes"):
                    out.append("   tool notes shown: " + rec["tool_notes"].replace("\n", " | "))
        return "\n".join(out)

    def doc_search(self, a, body):
        needle = a.get("text", "").strip()
        if len(needle) < 2:
            raise ValueError("give at least two characters of text")
        hits, snippets = 0, []
        for c in self.ctx.train.case_ids:
            if c in self.held_out:
                continue
            for d in self.ctx.train.docs(c):
                i = d["text"].casefold().find(needle.casefold())
                if i >= 0:
                    hits += 1
                    if len(snippets) < 6:
                        snippets.append(f"{c}/{d['name']}: …{d['text'][max(0, i - 70): i + len(needle) + 70].strip()}…".replace("\n", " ⏎ "))
                    break
        n = len([c for c in self.ctx.train.case_ids if c not in self.held_out])
        return f"{hits} of {n} visible training cases contain {needle!r}\n" + "\n".join(snippets)

    def label_profile(self, a, body):
        return json.dumps(audit.label_profile(self._field(a), self.ctx.train, self.ctx.ledger), indent=1, ensure_ascii=False)

    def crosstab(self, a, body):
        key, f = self._field(a, "key"), self._field(a)
        yes = ("true", "1", "yes")
        shapes = a.get("shapes", "") in yes
        rows = audit.crosstab(key, f, self.ctx.train, self.ctx.ledger, only_unexplained=a.get("only_unexplained", "") in yes, shapes=shapes)
        head = (f"{key} -> {f}" + (" (only cases where the label is not found in the documents)" if a.get("only_unexplained") else "")
                + (" · by the shape of the label: 9 is a digit, A and a are letters" if shapes else ""))
        note = "" if key in self.ctx.approved_keys else f"\nNote: {key} is not an approved memory key. Approved: {self.ctx.approved_keys}"
        return head + "\n" + "\n".join(f"{json.dumps(r['key'])}: n={r['n']} majority={json.dumps(r['majority'])} "
                                       f"consistency={r['consistency']:.0%} distribution={json.dumps(r['distribution'], ensure_ascii=False)}" for r in rows) + note

    def card(self, a, body):
        f = self._field(a)
        b = self.bundle or self.ctx.working()
        tools = {n: t for n, t in b.d["tools"].items() if t.get("field") == f or t["kind"] == "pre"}
        mem = [m for m in b.d["memory"] if m["field"] == f]
        out = [b.render_card(f)]
        for n, t in tools.items():
            out += [f"--- tool {n} ({t['kind']}) ---", t["code"].rstrip()]
        if mem:
            out.append(f"--- {len(mem)} memory entries, e.g. " + "; ".join(f"{m['key']} -> {m.get('rule') or m['value']} ({'rule' if m.get('rule') else m['when']})" for m in mem[:4]))
        return "\n".join(out)

    def history(self, a, body):
        f = self._field(a)
        rows = [e for e in self.ctx.ws.read("experiments") if f in e["targets"]]
        if not rows:
            return f"no experiments on {f} yet"
        return "\n".join(
            f"{e['id']} round {e['round']} [{e['verdict']}] {clip(e['claim'], 160)} · edits: {'; '.join(e['applied'])[:160]} · "
            + (f"predicted {e['prediction'].get('fixed', '?')} fixed, measured {e['result']['fixed']} fixed/{e['result']['broken']} broken, "
               f"gain {e['result']['target_gain']:+.1f}" if e.get("result") else "not run")
            + (f" · first try damaged {', '.join(e['first_attempt']['lost_fields'])}; repair: {e['repair']['outcome']}" if e.get("repair") else "")
            + (f" · gate: {'; '.join(e['reasons'])[:200]}" if e["reasons"] else "") for e in rows[-8:])

    def kb_search(self, a, body):
        if not self.kb_on:
            return "the knowledge base is off for this step"
        hits = self.ctx.kb.search(a.get("text", ""), k=6, kind=a.get("kind"))
        ids = [h["id"] for h in hits]
        self.kb_listed += ids
        self.ctx.kb.log_access("trainer", "search", ids, self.context_id, a.get("text", ""))
        return "\n".join(self.ctx.kb.index_line(h) for h in hits) or "nothing relevant found"

    def kb_open(self, a, body):
        if not self.kb_on:
            return "the knowledge base is off for this step"
        it = self.ctx.kb.get(a.get("id", "").strip())
        if not it:
            raise KeyError(f"no knowledge base item {a.get('id')!r}")
        self.kb_opened.append(it["id"])
        self.ctx.kb.log_access("trainer", "open", [it["id"]], self.context_id)
        chk = it.get("check_result") or {}
        return (f"{it['id']} · {it['kind']} · {it['status']} · scope {it['scope']} · used {it.get('tried', 0)}, passed the gate {it.get('worked', 0)}"
                + (f", found false here {it['contradicted']} time(s) (in {', '.join(it.get('contradicted_in', []))})" if it.get("contradicted") else "") + "\n"
                f"Applies when: {it.get('applies_when', '')}\nStatement: {it['statement']}\n"
                + (f"General form: {it['general']}\n" if it.get("general") else "")
                + (f"Check: {chk.get('detail', '')}\n" if chk else "")
                + (f"Evidence: {', '.join(it.get('evidence', []))}\n" if it.get("evidence") else "")
                + (f"Origin: {'carried from another instance of this problem' if kbmod.same_family(it) else 'transferred from problem ' + it['origin']['problem']}; there it was used {it['origin']['tried']} times and passed the gate {it['origin']['worked']} times. "
                   "Treat it as a hypothesis to test here.\n" if it.get("origin") else ""))

    def use_skill(self, a, body):
        names = self.ctx.flow["skills"]["trainer"]
        name = a.get("name", "").strip()
        if name not in names:
            raise KeyError(f"no skill {name!r} to load. Available: {', '.join(names) or 'none'}")
        self.skills_used.append(name)
        return (f"Skill `{name}`. Apply it to the problem in front of you now, and show the work in your answer.\n\n"
                + flowmod.skill_body(name, self.ctx.ws.root))

    def trial(self, a, body):
        """A small-sample test: run the extractor with the trainer's edits on a few training cases and show what moved.
        The extractor does the extracting; the gate still decides on all cases."""
        t, ctx = self.trial_cfg, self.ctx
        if t is None:
            raise PermissionError("test runs are not available in this step")
        if t["used"] >= t["max"]:
            raise PermissionError(f"no test runs left in this step (the flow allows {t['max']})")
        edits = [e for e in parse_edits(body or "") if in_scope(e, t["kind"], set(t["fields"]), groups=True)]
        if not edits:
            raise ValueError("put the <edit> blocks you want to test inside the call; edits outside this step's fields are dropped")
        return self.sample_run(edits, by="trainer")["text"]

    def sample_run(self, edits: list[dict], by: str) -> dict:
        """Run the extractor with these edits on a few training cases. Returns the text shown to the trainer, what moved
        per field, the lint violations, and the hash of the bundle that was tried. `by` is who asked: trainer or code."""
        t, ctx = self.trial_cfg, self.ctx
        base = self.bundle or ctx.working()
        cand, applied, problems = apply_edits(base, [dict(e) for e in edits], "TRIAL", ctx.train, ctx.ledger)
        out = {"text": "", "moved": {}, "broke": {}, "violations": [], "hash": cand.content_hash(), "ran": False}
        if cand.content_hash() == base.content_hash():
            out["text"] = "error: these edits change nothing. " + "; ".join(problems)
            return out
        t["used"] += 1
        self.tried_hash = cand.content_hash()
        violations = lint(cand, ctx.train, ctx.ledger, ctx.approved_keys, max_groups=ctx.flow["plan"]["max_groups"])
        if violations:
            out["violations"] = violations
            out["text"] = "These edits fail the lint, so the gate would refuse them without a run:\n" + "\n".join(f"- {v}" for v in violations[:6])
            return out
        rng = random.Random(f"{self.context_id}-trial-{t['used']}")
        visible = [c for c in ctx.train.case_ids if c not in self.held_out]
        wrong = [c for c in visible if any(not any(is_correct(rep[c].get(f, ""), ctx.train.labels(c).get(f, "")) for rep in self.values)
                                           for f in t["fields"])]
        pick = rng.sample(wrong, min(len(wrong), t["sample"] // 2))
        rest = [c for c in visible if c not in pick]
        pick += rng.sample(rest, min(len(rest), t["sample"] - len(pick)))
        cand.d["version"] = f"trial-{self.context_id}-{t['used']}"
        new = ctx.runner.values(ctx.runner.ensure(cand, pick, 1))[0]
        rows, table, moved, broke = [], [], {}, {}
        for f in ctx.ds.fields:
            before = after = 0
            for c in pick:
                lab = ctx.train.labels(c).get(f, "")
                was = all(is_correct(rep[c].get(f, ""), lab) for rep in self.values)
                now = is_correct(new[c].get(f, ""), lab)
                before, after = before + was, after + now
                if was and not now:
                    broke[f] = broke.get(f, 0) + 1
                    rows.append(f"BROKEN {c} {f}: label {json.dumps(lab)} · before {json.dumps(self.values[0][c].get(f, ''))} · after {json.dumps(new[c].get(f, ''))}")
                elif not was and not now and f in t["fields"]:
                    rows.append(f"still wrong {c} {f}: label {json.dumps(lab)} · after {json.dumps(new[c].get(f, ''))}")
            if before != after or f in t["fields"]:
                table.append(f"- {f}: right before {before}/{len(pick)} · right after {after}/{len(pick)}")
            moved[f] = after - before
        self.opened_cases.update(pick)
        ctx.ws.append("trials", {"context": self.context_id, "n": t["used"], "fields": t["fields"], "cases": pick, "applied": applied,
                                 "moved": {f: v for f, v in moved.items() if v}, "broke": broke, "base": base.version, "by": by})
        head = (f"Test run {t['used']} of {t['max']}" if by == "trainer" else "A test run made by code")
        out.update(ran=True, moved=moved, broke=broke,
                   text=(f"{head} on {len(pick)} training cases, one repeat. It is a sample: the gate runs every case twice.\n"
                         f"Edits applied: {'; '.join(applied)}\n" + "\n".join(table)
                         + ("\n" + "\n".join(rows[:14]) if rows else "\nNothing broke on this sample.")))
        return out

    def patterns(self, a, body):
        """How the wrong answers differ from their labels, counted by code over the open notes."""
        f = a.get("field", "").strip()
        fields = [self._field(a)] if f else list(self.ctx.ds.fields)
        lines = _pattern_lines(self.ctx, live_notes(self.ctx, fields, self.held_out), others=[])
        return "\n".join(lines) if lines else "no open notes" + (f" for {f}" if f else "") + " among the cases you may see"

    # ---- the journey graph: read-only, and always rebuilt from the records before it is read --------------
    def playbook(self, a, body):
        err, f = a.get("error", "").strip(), a.get("field", "").strip()
        if f and f not in self.ctx.ds.fields:
            raise ValueError(f"unknown field {f!r}. Fields: {', '.join(self.ctx.ds.fields)}")
        if not err and not f:
            raise ValueError('give error="ERROR_TYPE" or field="FIELD"')
        self.graph_calls.append(f"playbook {err or f}")
        return graphmod.playbook(self.ctx, error=err, field=f)

    def trace(self, a, body):
        node = (a.get("id") or a.get("node") or "").strip()
        if not node:
            raise ValueError('give id="..."; for a cause the id is cause: followed by its name in lower case with hyphens')
        if node.lower().startswith("cause:"):
            node = graphmod.cause_id(node.split(":", 1)[1])
        self.graph_calls.append(f"trace {node}")
        return "\n".join(graphmod.trace(self.ctx, node)) or f"nothing in the graph is joined to {node!r}"

    def graph(self, a, body):
        self.graph_calls.append("graph query")
        return graphmod.cypher(self.ctx, body or a.get("query", ""))

    def table(self) -> dict:
        t = {n: getattr(self, n) for n in ("case", "errors", "transcript", "doc_search", "label_profile", "crosstab",
                                           "card", "history", "kb_open")}
        # The rest is offered only where the flow names it. What these tools give, code already puts in the step: the
        # lessons that match, the pattern rows, the playbook, a small test of the final edits, the rethink procedure.
        for n in offered(self.ctx):
            if n != "try" or self.trial_cfg is not None:
                t[n] = {"try": self.trial}.get(n) or getattr(self, n)
        if self.consult is not None:
            t["ask_senior"] = self.consult.ask
        return t


def _hit_list(ctx, tools: TrainerTools, query: str, k: int) -> str:
    if not tools.kb_on:
        return "## Knowledge base\nThe knowledge base is off for this step.\n"
    hits = ctx.kb.search(query, k=k)
    if not hits:
        return "## Knowledge base\nThe knowledge base is on but holds nothing relevant yet.\n"
    ids = [h["id"] for h in hits]
    tools.kb_listed += ids
    ctx.kb.log_access("trainer", "hitlist", ids, tools.context_id, query)
    return ("## Knowledge base: the lessons that match this step\nEach is given in full, so read them here. Items marked "
            "unverified come from a different problem and are hypotheses to test, not facts. `kb_open` adds an item's evidence "
            "and where it came from. On the `kb_used:` line name only the lessons your proposal rests on.\n"
            + ("A lesson marked \"from another instance of this problem\" was learned on these same fields with other names, codes "
               "and tables. Where code's check of it on this instance is given, that is measured here. Test the rest before you rely on it.\n"
               if any(kbmod.same_family(h) for h in hits) else "")
            + "\n".join("- " + ctx.kb.rule_lines(h) for h in hits) + "\n")


def _field_stats(ctx, values: list[dict]) -> str:
    """One line per field: accuracy and the mix of error hints, measured by code."""
    lines = []
    cases = ctx.train.case_ids
    for f in ctx.ds.fields:
        right = sum(1 for c in cases if all(is_correct(rep[c].get(f, ""), ctx.train.labels(c).get(f, "")) for rep in values))
        _, hints = error_rows(ctx, f, values, cases, limit=10 ** 6)
        prof = audit.label_profile(f, ctx.train, ctx.ledger)
        shapes = ", ".join(f"{s['shape']}×{s['n']}" for s in prof["shapes"][:3])
        lines.append(f"- {f}: {right}/{len(cases)} right in every repeat · error hints {dict(hints) or '{}'} · "
                     f"label shapes {shapes} · {prof['distinct_values']} distinct · support {prof.get('support', {})}")
    return "\n".join(lines)


_HEUR = re.compile(r"<heuristic\b((?:[^>\"]|\"[^\"]*\")*?)>(.*?)</heuristic>", re.S)


def parse_heuristic(text: str) -> dict | None:
    """The lesson the trainer writes with a proposal: in this scenario, do this."""
    m = _HEUR.search(text or "")
    if not m:
        return None
    body = m.group(2)
    h = {"scope": attrs(m.group(1)).get("scope", "problem").strip(), "scenario": (tag(body, "scenario") or "").strip(),
         "action": (tag(body, "action") or "").strip(), "general": (tag(body, "general") or "").strip()}
    return h if h["scenario"] and h["action"] else None


def _finish(ctx, agent: dict, tools: TrainerTools, kind: str, targets: list[str], visible: list[str], held_out: set[str]) -> dict:
    text = agent["text"]
    form = parse_form(text)

    def num(key):
        try:
            return int(float(form.get(key, "").split()[0]))
        except (ValueError, IndexError):
            return None

    consults = []
    if tools.consult is not None:
        tools.consult.finish()
        consults = list(tools.consult.ids)
    used, contradicted = kbmod.citations(form)
    return {"kind": kind, "targets": targets, "visible": sorted(set(visible) | tools.opened_cases),
            "held_out": sorted(held_out), "diagnosis": tag(text, "diagnosis") or "", "form": form,
            "prediction": {"fixed": num("prediction_fixed"), "broken": num("prediction_broken")},
            "edits": parse_edits(text), "note": tag(text, "note") or "", "kb_used": used, "kb_contradicted": contradicted,
            "kb_listed": sorted(set(tools.kb_listed)), "kb_opened": sorted(set(tools.kb_opened)),
            "tool_calls": agent["tool_log"], "turns": agent["turns"], "call_ids": agent["call_ids"], "cost": agent["cost"],
            "has_edits_tag": tag(text, "edits") is not None, "consults": consults,
            "rethink": (tag(text, "rethink") or "").strip(), "skills_used": list(tools.skills_used),
            "heuristic": parse_heuristic(text), "trials": (getattr(tools, "trial_cfg", None) or {}).get("used", 0),
            "journey": parse_journey(text), "graph_calls": list(getattr(tools, "graph_calls", [])),
            "doubt": _doubt_record(tools, form, consults)}


def _doubt_record(tools: TrainerTools, form: dict, consults: list[str]) -> dict | None:
    """What the step did about doubt: what it first stated, whether the senior was asked, what is still open at the end."""
    first = getattr(tools, "doubt", None)
    left = stated_doubt(form)
    if first is None and not left:
        return None
    first = first or {"text": left, "asked": bool(consults), "sent_back": False}
    return {"stated": first["text"], "judged_alone": list(first.get("judged_alone") or []), "asked_senior": bool(consults),
            "sent_back_by_code": first.get("sent_back", False), "no_consultation_left": first.get("no_allowance", False), "still_open": left}


# ---- shared by every step: tools, the consult, and the agent call --------------------------------------

def _situation(ctx, tools: TrainerTools, fields: list[str]) -> str:
    """What the senior is told about the step it is consulted in. Facts only, measured by code."""
    visible = [c for c in ctx.train.case_ids if c not in tools.held_out]
    stall = ctx.ws.state("stall", {})
    lines = []
    for f in fields:
        rows, hints = error_rows(ctx, f, tools.values, visible, limit=10 ** 6)
        lines.append(f"- {f}: {len(rows)} stable errors among the {len(visible)} cases the trainer may see · hints {dict(hints) or '{}'} · "
                     f"proposals failed in a row: {stall.get(f, 0)}")
    return "\n".join(lines)


def _step_tools(ctx, runs, held_out: set[str], context_id: str, round_no: int, step: str, targets: list[str],
                kb_on: bool | None = None, bundle=None, trial_kind: str | None = None) -> TrainerTools:
    tools = TrainerTools(ctx, runs, held_out, context_id, kb_on, bundle)
    tr = ctx.flow["trial"]
    if trial_kind and tr["enabled"] and tr["max_per_step"]:
        tools.trial_cfg = {"kind": trial_kind, "fields": list(targets), "sample": tr["sample"], "max": tr["max_per_step"], "used": 0}
    if ctx.flow["consult"]["enabled"]:
        shown = targets if len(targets) <= 4 else [f for f in ctx.ds.fields]
        tools.consult = Consult(ctx, tools, ctx.flow, round_no, step, targets, _situation(ctx, tools, shown))
    return tools


def _consult_note(ctx, tools: TrainerTools, fields: list[str]) -> list[str]:
    """One paragraph in the evidence pack: may the trainer ask the senior here, and is this a moment to?"""
    c = tools.consult
    if c is None:
        return []
    left = c.left()
    if left <= 0:
        return ["", "## Asking the senior", "No consultations are left this round."]
    stall = ctx.ws.state("stall", {})
    failed = {f: stall.get(f, 0) for f in fields if stall.get(f, 0) >= max(1, ctx.flow["consult"]["suggest_after_rejections"])}
    cfg = ctx.flow["consult"]
    out = ["", "## Asking the senior", f"You may ask the senior with `ask_senior`. Consultations left this round: {left}. "
           f"When to ask: {cfg['when']}",
           f"A conversation is short by design: at most {cfg['max_rounds']} rounds"
           + (f", each message of yours cut at {cfg['max_question_chars']} characters" if cfg["max_question_chars"] else "")
           + ". Ask one precise question, with the evidence that makes it a question."]
    if cfg["ask_when_in_doubt"]:
        out.append("State your doubt on the `doubt:` line of the form: `none`, or the one thing you are still unsure of. A stated doubt "
                   "costs you nothing: it gets you a short conversation with the senior before your answer is used.")
        out.append("Two decisions always go to the senior, whatever you write on that line: proposing no edit for a field that has "
                   f"errors, and leaving alone, as wrong labels, a cause that {ctx.flow['method']['evidence_min_cases']} or more cases show. "
                   "Those are judgements about the labels, and you do not make them alone. Ask before you give your final answer; "
                   "if you do not, code sends your answer back once and tells you to. A field the senior has already been asked about "
                   "is not asked about again."
                   + (f" The exception is a one-off: a field whose open notes come from fewer than {low_bar(ctx)} cases. Leaving a "
                      "single error alone is the rule, not a judgement, so nobody is asked."
                      if ctx.flow["method"]["notes"] and ctx.flow["method"]["generalise"] else ""))
    if failed and ctx.flow["consult"]["suggest_after_rejections"]:
        out.append("Proposals for " + ", ".join(f"`{f}` ({n} in a row)" for f, n in failed.items())
                   + " have failed. This is a moment to ask before you propose again.")
    return out


def _run(ctx, tools: TrainerTools, pack: list[str], final_tag, purpose: str, sim_meta: dict, planner: bool = False,
         require: tuple = (), on_final=None) -> dict:
    c = tools.consult
    can_ask = c is not None and c.left() > 0
    skills = ctx.flow["skills"]["trainer"] if "use_skill" in offered(ctx) else []
    free = (c.cfg["max_rounds"] * c.left() if can_ask else 0) + (2 if skills else 0)   # talking and loading a skill are not tool turns
    return run_agent(ctx.llm, "trainer", system_prompt(ctx, planner=planner, consult=can_ask), "\n".join(pack), tools.table(),
                     final_tag, purpose=purpose, max_turns=ctx.flow["trainer"]["turns"],
                     sim_meta={**sim_meta, "can_consult": can_ask, "skills": skills, "rethink_required": bool(require)},
                     free_tools=("ask_senior", "use_skill"), max_free_turns=free, require=require, on_final=on_final,
                     guard=case_guard(ctx, tools.held_out, where=purpose))


def _rethink_note(ctx, fields: list[str]) -> tuple[list[str], bool]:
    """After a failed proposal the next one for that field must carry a written rethink. Returns (pack lines, required?)."""
    need = ctx.flow["rethink"]["required_after_rejections"]
    stall = ctx.ws.state("stall", {})
    failed = {f: stall.get(f, 0) for f in fields if need and stall.get(f, 0) >= need}
    if not failed:
        return [], False
    return ["", "## Rethink first (required in this step)",
            "Proposals for " + ", ".join(f"`{f}` ({n} in a row)" for f, n in failed.items()) + " have failed. Their records are under "
            "\"Past experiments\" above. Before you propose again, rethink the problem with the procedure below, using your tools at "
            "step 5. Your answer must contain the `<rethink>` block, placed before `<edits>`. If the rethink shows that no edit "
            "would help, give an empty `<edits></edits>`.", "",
            flowmod.skill_body(ctx.flow["rethink"]["skill"], ctx.ws.root)], True


def in_scope(e: dict, kind: str, fields: set[str], groups: bool = False) -> bool:
    """May this edit be part of a step of this kind aimed at these fields?
    `groups`: the step may also move its own fields between extraction groups."""
    if e.get("op") in ("split_group", "join_group"):
        moved = [f.strip() for f in e.get("fields", "").replace(";", ",").split(",") if f.strip()]
        return groups and bool(moved) and all(f in fields for f in moved)
    if kind == "bootstrap":
        return e.get("op") in ("set_card", "set_shared_rules")
    return e.get("field") in fields or (e.get("op") == "add_tool" and e.get("kind") == "pre") or e.get("op") == "remove_tool"


def _plan_note(ctx) -> list[str]:
    plan = ctx.ws.root / "notes" / "_plan.md"
    return ["", "## Your plan from the last survey", clip(plan.read_text(encoding="utf-8"), 1800)] if plan.exists() else []


# ---- plan: choose the next move ----------------------------------------------------------------------

def board(ctx, values: list[dict], hidden: set[str]) -> tuple[str, dict]:
    """The situation board: one line per field, measured by code. Returns (text, facts per field)."""
    cases = [c for c in ctx.train.case_ids if c not in hidden]
    stall = ctx.ws.state("stall", {})
    judged = ctx.ws.state("judged", {})
    settled = settled_fields(ctx, values)
    exps = ctx.ws.read("experiments")
    working = ctx.working()
    lines, facts = [], {}
    for f in ctx.ds.fields:
        rows, hints = error_rows(ctx, f, values, cases, limit=10 ** 6)
        clean = [c for c in cases if ctx.ledger["cells"][f"{c}|{f}"]["status"] == "ok"]
        clean_err = sum(1 for r in rows if "label marked" not in r)
        last = next((e for e in reversed(exps) if f in e["targets"] and e["kind"] in ("fix", "repair")), None)
        card = "empty" if not any(working.d["cards"][f].values()) else "written"
        closed = stall.get(f, 0) >= ctx.flow["round"]["stall_after"] or f in settled
        facts[f] = {"errors": clean_err, "hints": dict(hints), "closed": closed, "card": card, "failed": stall.get(f, 0)}
        lines.append(f"- {f}: {clean_err} stable errors on {len(clean)} clean cells · hints {dict(hints) or '{}'} · card {card} · "
                     + (f"last proposal {last['id']} {last['verdict']}" + (f" ({clip(last['reasons'][0], 90)})" if last["reasons"] else "")
                        if last else "no proposal yet")
                     + (" · CLOSED by code: every open error has a note, and fewer than two of them are cells a fix could turn "
                        "right. It opens again when a new error appears" if f in settled
                        else f" · CLOSED: left as it is after the senior checked ({judged[f]})" if f in judged and closed
                        else f" · CLOSED after {stall.get(f, 0)} failed proposals" if closed else ""))
    return "\n".join(lines), facts


def plan_move(ctx, round_no: int, runs: list[dict], step_no: int, open_moves: dict, steps_left: int) -> dict:
    """One planning turn. The trainer reads the board and names its next move."""
    hidden = reserve(ctx)
    tools = _step_tools(ctx, runs, hidden, f"plan-r{round_no}-s{step_no}", round_no, f"choosing the next move (round {round_no})",
                        list(ctx.ds.fields))
    text, facts = board(ctx, tools.values, hidden)
    reopen = ctx.flow["round"]["reopen_after_consult"] and tools.consult is not None
    pack = [brief.build(ctx, kb_on=tools.kb_on), "", f"# Choose your next move (round {round_no}, {steps_left} step(s) left)", "",
            "## Situation board, measured by code on the training cases you may see", text, "",
            "## Moves open to you now"]
    pack += [f"- `{name}`" + (f" (up to {m['max_fields']} fields)" if name == "fix" and m.get("max_fields", 1) > 1 else "")
             + f": {m['when']}" for name, m in open_moves.items()]
    if any(v["closed"] for v in facts.values()):
        pack.append("A CLOSED field cannot be chosen" + (", unless you ask the senior about it in this turn first." if reopen else "."))
    pack += _plan_note(ctx) + _consult_note(ctx, tools, [f for f, v in facts.items() if v["failed"]])
    agent = _run(ctx, tools, pack, "move", f"trainer plan r{round_no} s{step_no}", planner=True,
                 sim_meta={"step": "plan", "problem_root": str(ctx.ds.root), "bundle": ctx.working().d, "facts": facts,
                           "open_moves": list(open_moves), "seed": f"{ctx.cfg['seed']}-{round_no}-{step_no}"})
    consults = []
    if tools.consult is not None:
        tools.consult.finish()
        consults = list(tools.consult.ids)
    m = re.search(r"<move\b((?:[^>\"]|\"[^\"]*\")*?)>(.*?)</move>", agent["text"], re.S) or \
        re.search(r"<move\b((?:[^>\"]|\"[^\"]*\")*?)/>()", agent["text"], re.S)
    a = attrs(m.group(1)) if m else {}
    fields = [f.strip() for f in a.get("fields", "").replace(";", ",").split(",") if f.strip()]
    return {"move": a.get("name", "").strip(), "fields": fields, "reason": clip((m.group(2) if m else "").strip(), 400),
            "facts": facts, "consults": consults, "call_ids": agent["call_ids"], "cost": agent["cost"], "turns": agent["turns"],
            "tool_calls": agent["tool_log"], "parsed": bool(m)}


# ---- survey: every field's errors together, and a plan ---------------------------------------------------

def survey(ctx, round_no: int, runs: list[dict]) -> dict:
    """Changes nothing in the bundle. The trainer writes down which errors share a cause and in what order to fix them."""
    hidden = reserve(ctx)
    tools = _step_tools(ctx, runs, hidden, f"survey-r{round_no}", round_no, f"surveying every field's errors (round {round_no})",
                        list(ctx.ds.fields))
    visible = [c for c in ctx.train.case_ids if c not in hidden]
    text, facts = board(ctx, tools.values, hidden)
    by_hint: dict[str, list[str]] = {}
    sections = []
    for f in ctx.ds.fields:
        rows, hints = error_rows(ctx, f, tools.values, visible, limit=8)
        if not rows:
            continue
        top = hints.most_common(1)[0][0]
        by_hint.setdefault(top, []).append(f)
        sections += [f"### {f} · hints {dict(hints)}"] + rows
    shared = [f"- {h} ({audit.HINTS[h]}): {', '.join(fs)}" for h, fs in by_hint.items() if len(fs) > 1]
    pack = [brief.build(ctx, kb_on=tools.kb_on), "", "# This step: survey the errors of every field and write a plan",
            "You change nothing in the bundle in this step. Look across the fields: which errors have the same cause, which "
            "fields can be fixed together in one move, which fix has to come first because another depends on it, and which "
            "errors no bundle could fix. Your plan is shown to you again each time you choose a move.",
            "", "## Situation board", text, "",
            "## Fields whose commonest error is of the same type (counted by code; the same type is not yet the same cause)",
            "\n".join(shared) or "(none)", "", "## Up to eight stable errors per field", "\n".join(sections) or "(no stable errors)"]
    pack += _consult_note(ctx, tools, []) + ["", "End with:", "<plan>", "One line per group: the fields, the shared cause as you see it, "
                                             "the kind of fix, and the order.", "</plan>"]
    agent = _run(ctx, tools, pack, "plan", f"trainer survey r{round_no}",
                 sim_meta={"step": "survey", "problem_root": str(ctx.ds.root), "bundle": ctx.working().d, "facts": facts})
    consults = []
    if tools.consult is not None:
        tools.consult.finish()
        consults = list(tools.consult.ids)
    plan = (tag(agent["text"], "plan") or "").strip()
    if plan:
        (ctx.ws.root / "notes" / "_plan.md").write_text(f"(survey of round {round_no})\n{clip(plan, 2400)}\n", encoding="utf-8")
    return {"plan": plan, "groups_by_hint": by_hint, "consults": consults, "call_ids": agent["call_ids"], "cost": agent["cost"],
            "turns": agent["turns"], "tool_calls": agent["tool_log"], "visible": sorted(tools.opened_cases)}


# ---- bootstrap -------------------------------------------------------------------------------------------

def bootstrap(ctx, round_no: int, runs: list[dict]) -> dict:
    """The first step: a first description of every field, from a sample of cases."""
    rng = random.Random(f"{ctx.cfg['seed']}-bootstrap-{round_no}")
    cases = ctx.train.case_ids
    held_out = reserve(ctx) or set(rng.sample(cases, len(cases) // 2))
    visible = [c for c in cases if c not in held_out]
    shown = rng.sample(visible, min(ctx.flow["trainer"]["shown_cases"] + 1, len(visible)))
    tools = _step_tools(ctx, runs, held_out, f"bootstrap-r{round_no}", round_no, f"writing the first bundle (round {round_no})",
                        list(ctx.ds.fields))
    values = tools.values
    past = [e for e in ctx.ws.read("experiments") if e["kind"] == "bootstrap"]
    pack = [brief.build(ctx, kb_on=tools.kb_on), "",
            "# This step: write the first bundle",
            f"Problem: {ctx.ds.description}",
            f"Fields: {', '.join(ctx.ds.fields)}",
            f"Approved memory key types (visible in the documents and recurring): {ctx.approved_keys or 'none'}",
            "", "The extractor currently has field names and nothing else. Write a first card for every field: what the "
                "field means, where to look, which candidate wins, and how the label is written, which may differ from how "
                "the documents print it. Work this out from the labels. In this first step you may use only `set_card` and "
                "`set_shared_rules`; tools and memory come later, one field at a time, so that each can be tested on its own. "
                "This one proposal is tested as a whole: it must raise the total, and no field may get worse.",
            "", "## Every field, measured by code on the training split", _field_stats(ctx, values), ""]
    if past:
        pack += ["## Earlier attempts at a first bundle", "\n".join(
            f"{e['id']} [{e['verdict']}] edits: {clip('; '.join(e['applied']), 200)} · gate: {clip('; '.join(e['reasons']), 240) or '-'}"
            for e in past[-3:]), ""]
    pack += [_hit_list(ctx, tools, "first bundle new problem label format convention mapping code default when documents silent "
                                    "several versions revision which candidate derived value normaliser tool", 8),
             f"## {len(shown)} training cases in full",
             "\n\n".join(fmt_case(ctx, c, values) for c in shown), "",
             f"You may open more of the {len(visible)} visible training cases with the case tool: {', '.join(visible[:40])}"
             + (" …" if len(visible) > 40 else ""),
             f"{len(held_out)} training cases are held back to test your proposal on cases you did not see."]
    pack += _plan_note(ctx) + _consult_note(ctx, tools, [])
    for c in shown:
        tools.opened_cases.add(c)
    agent = _run(ctx, tools, pack, "edits", f"trainer bootstrap r{round_no}",
                 sim_meta={"step": "bootstrap", "problem_root": str(ctx.ds.root), "bundle": ctx.working().d,
                           "kb": [i for i in ctx.kb.items()] if tools.kb_on else [], "seed": f"{ctx.cfg['seed']}-{round_no}"})
    out = _finish(ctx, agent, tools, "bootstrap", list(ctx.ds.fields), shown, held_out)
    kept = [e for e in out["edits"] if in_scope(e, "bootstrap", set())]
    out["dropped_edits"] = [f"{e.get('op')} {e.get('field', '')}".strip() for e in out["edits"] if e not in kept]
    out["edits"], out["kb_arm"] = kept, "on" if tools.kb_on else "off"
    return out


def proposal_check(ctx, tools: TrainerTools, kind: str, fields: list[str], notes: list[dict], can_group: bool):
    """What code checks on a finished proposal before spending a full run on it. Returns a function for `on_final`.

    Three things are checked, in the order the gate would meet them: edits the evidence bar would drop, the lint,
    and a small test run. If any of them finds a problem the trainer is told what, and has one turn to revise.
    A clean check costs no turn. The trainer still decides: it may send the same edits again."""
    method, trial, consult = ctx.flow["method"], ctx.flow["trial"], ctx.flow["consult"]
    ask_doubt = consult["enabled"] and consult["ask_when_in_doubt"]
    stage = {"doubt": False, "edits": False}

    def check(text: str) -> str | None:
        # First the doubt. A trainer that says it is unsure and has not asked is told to ask: it must not guess.
        if ask_doubt and not stage["doubt"]:
            stage["doubt"] = True
            doubt = stated_doubt(parse_form(text))
            alone = judged_alone(ctx, text, kind, fields, notes, can_group, method["evidence_min_cases"])
            tools.doubt = {"text": doubt, "judged_alone": alone, "asked": bool(tools.consult and tools.consult.ids), "sent_back": False}
            if (doubt or alone) and tools.consult is not None and not tools.consult.ids:
                if tools.consult.left() > 0:
                    tools.doubt["sent_back"] = True
                    cap = consult["max_question_chars"]
                    why = []
                    if doubt:
                        why.append("You state a doubt:\n  " + clip(doubt, 400))
                    if alone:
                        why.append("Your proposal decides something on your own judgement that you do not decide alone:\n"
                                   + "\n".join(f"  - {a}" for a in alone))
                    return ("\n\n".join(why) + "\n\nDo not settle this by yourself. Ask the senior to check it now:\n"
                            '<call tool="ask_senior" topic="a few words">what you concluded, the cases and counts behind it, and what you checked</call>\n'
                            f"The conversation is at most {consult['max_rounds']} rounds"
                            + (f", and each message of yours is cut at {cap} characters" if cap else "") + ". Ask one precise question. "
                            "When it is over, give your whole final answer again. If the senior agrees, it may be the same answer. "
                            "Write on the `doubt:` line what is still open, or `none`.")
                tools.doubt["no_allowance"] = True
        if not trial["preflight"] or stage["edits"]:
            return None
        stage["edits"] = True
        edits = [e for e in parse_edits(text) if in_scope(e, kind, set(fields), groups=can_group)]
        found, lines = {"dropped": [], "violations": [], "broke": {}, "ran": False}, []
        if method["notes"] and kind == "fix":
            edits, below = evidence_bar([dict(e) for e in edits], notes, fields, bar_for(ctx, tools))
            if below:
                found["dropped"] = below
                lines += ["Code would drop these edits before the run:"] + [f"- {b}" for b in below]
        if edits and tools.trial_cfg is not None:
            cand, _, _ = apply_edits(tools.bundle or ctx.working(), [dict(e) for e in edits], "CHECK", ctx.train, ctx.ledger)
            if cand.content_hash() != tools.tried_hash:          # the trainer has not already tried exactly these edits
                res = tools.sample_run(edits, by="code")
                found.update(violations=res["violations"], broke=res["broke"], ran=res["ran"], moved={f: v for f, v in res["moved"].items() if v})
                if res["violations"] or res["broke"]:
                    lines += ["", res["text"]]
        tools.checked = found
        if not lines:
            return None
        return ("Code checked your proposal before running it on every case.\n" + "\n".join(lines) + "\n\n"
                "You have one more turn. Give your whole final answer again. Revise the edits so that the problem above is gone, "
                "or withdraw the edit that causes it. If you judge the check wrong, you may send the same edits; say why in the diagnosis.")

    return check if (trial["preflight"] or ask_doubt) else None


def judged_alone(ctx, text: str, kind: str, fields: list[str], notes: list[dict], can_group: bool, min_cases: int) -> list[str]:
    """Decisions a trainer does not take alone, read from the proposal itself and not from what it says about its doubt.

    Leaving errors unfixed is a judgement about the labels: either the proposal makes no edit at all, or it leaves alone
    a cause that enough cases show. A field whose errors the senior has already been asked about is not asked about again."""
    if kind != "fix":
        return []
    seen = ctx.ws.state("judged", {})
    open_fields = [f for f in fields if f not in seen]
    if not open_fields:
        return []
    out = []
    edits = [e for e in parse_edits(text) if in_scope(e, kind, set(fields), groups=can_group)]
    m = ctx.flow["method"]
    if m["notes"] and m["generalise"]:
        # A single open error is a one-off. Leaving it alone is the rule, so it is no judgement to send to the senior.
        open_fields = [f for f in open_fields if len({n["case"] for n in notes if n["field"] == f}) >= low_bar(ctx)]
    if not edits and open_fields:
        out.append("it makes no edit for " + ", ".join(f"`{f}`" for f in open_fields) + ", so the errors of "
                   + ("that field" if len(open_fields) == 1 else "those fields") + " stay as they are")
    left: dict[tuple, set] = {}
    for n in notes:
        if n["field"] in open_fields and n.get("fix") == "none":
            left.setdefault((n["field"], n.get("cause", "")), set()).add(n["case"])
    for (f, cause), cases in sorted(left.items(), key=lambda kv: -len(kv[1])):
        if len(cases) >= min_cases:
            out.append(f"it leaves alone the cause \"{cause}\" in `{f}`, which {len(cases)} cases show, as labels that are wrong")
    return out[:4]


def bar_for(ctx, tools: TrainerTools) -> int:
    """How many cases an edit needs behind it in this step. One fewer when the senior gave a direction here: its
    diagnosis was formed before it read the trainer's, so it is an independent confirmation of the cause."""
    m = ctx.flow["method"]
    directed = bool(tools.consult is not None and getattr(tools.consult, "directed", lambda: False)())
    return min(m["evidence_min_cases"], m["evidence_min_cases_after_direction"]) if directed else m["evidence_min_cases"]


def stated_doubt(form: dict) -> str:
    """The doubt a proposal declares, or "" when it declares none."""
    d = (form.get("doubt") or "").strip()
    return "" if d.lower().strip(" .") in ("", "none", "no", "n/a", "na", "-", "nothing", "no doubt") else d



# ---- generalising: one fix for a pattern, none for a one-off ------------------------------------------------

# Patterns that name a transformation. Two cells that share one are kin. The other patterns only say that the
# values differ (a wrong label with two other digits "differs in two characters" too), so sharing one means nothing.
SPECIFIC = ("letter_for_digit", "digit_for_letter", "case_or_spacing", "extra_at_start", "missing_at_start",
            "extra_at_end", "missing_at_end", "day_month_exchanged", "parts_reordered")


def low_bar(ctx) -> int:
    """The fewest cases any fix can rest on in this flow. Fewer open cases than this cannot become a rule."""
    m = ctx.flow["method"]
    return min(m["evidence_min_cases"], m["evidence_min_cases_after_direction"])


def one_offs(notes: list[dict], cited: set[str], low: int) -> list[dict]:
    """Open notes that stand alone: a cell a fix could turn right that no edit rests on, whose cause and whose
    pattern are each shown by fewer than `low` open cases of its field. Such a cell gets no fix and no question:
    one error among a few hundred cases is not worth a rule, and it may be a wrong label."""
    by_cause, by_pattern = defaultdict(set), defaultdict(set)
    for n in notes:
        by_cause[(n["field"], n.get("cause", ""))].add(n["case"])
        for p, _ in audit.note_patterns(n):
            if p in SPECIFIC:
                by_pattern[(n["field"], p)].add(n["case"])
    out = []
    for n in notes:
        if n.get("fix") == "none" or n["id"] in cited or len(by_cause[(n["field"], n.get("cause", ""))]) >= low:
            continue
        pats = audit.note_patterns(n)
        if any(len(by_pattern[(n["field"], p)]) >= low for p, _ in pats if p in SPECIFIC):
            continue
        out.append({"note": n["id"], "field": n["field"], "case": n["case"], "cause": n.get("cause", ""),
                    "pattern": pats[0][0], "instance": pats[0][1]})
    return out


def _pattern_lines(ctx, notes: list[dict], others: list[dict]) -> list[str]:
    """The open notes of a step as rows of (field, pattern), with what code can count: cases, cells a fix could turn
    right, the instances seen and the causes the trainer named. `others` are open notes of fields outside the step."""
    out = []
    for r in audit.pattern_rows(notes):
        inst = " · instances: " + ", ".join(f"{k} ×{v}" for k, v in r["instances"].most_common(8)) if r["instances"] else ""
        causes = "; ".join(f"\"{c}\"" + (f" ×{k}" if k > 1 else "") for c, k in r["causes"].most_common(4))
        out.append(f"- `{r['field']}` · {r['pattern']} ({audit.PATTERNS[r['pattern']]}) · {len(r['cases'])} case(s), "
                   f"{len(r['fixable'])} a fix could turn right{inst} · your causes: {causes} · notes {', '.join(r['notes'][:10])}")
    mine = {p for n in notes for p, _ in audit.note_patterns(n)} & set(SPECIFIC)
    kin = [r for r in audit.pattern_rows(others) if r["pattern"] in mine]
    if kin:
        out.append("The same patterns among the open notes of other fields: "
                   + "; ".join(f"{r['pattern']} in `{r['field']}` ({len(r['cases'])} case(s)"
                               + (": " + ", ".join(r["instances"]) if r["instances"] else "") + ")" for r in kin[:6]))
    return out


def _generalise_section(ctx, notes: list[dict], fields: list[str], hidden: set[str]) -> list[str]:
    """The step between the notes and the fix: what the errors have in common, counted by code, and the rule that a
    fix is written for the pattern and not for the instances seen."""
    lines = _pattern_lines(ctx, notes, live_notes(ctx, [f for f in ctx.ds.fields if f not in fields], hidden))
    if not lines:
        return []
    low = low_bar(ctx)
    return ["", "## Generalise before you fix",
            "Your cause names are yours. The rows below are code's: every open note of this step, sorted by how the extractor's "
            "answer differs from the label. Two causes you worded differently, and two instances of one mechanism, land in one row."] + lines + [
            "", "Use the rows in this order:",
            "1. **Pool.** A row with several instances is one cause with several faces. One instance in two cases and another "
            "instance in a third case are three cases of one cause. Their notes count together towards the evidence bar when one "
            "edit names them all.",
            "2. **Write the fix for the pattern, not for the instances you happened to see.** A fix that lists the instances in "
            "your notes will miss the next instance. Work out what the instances share, and write the fix for that. "
            "Say in the diagnosis what the fix covers beyond the cases you saw. Give a tool one test for an instance you have "
            "not seen, and one for a value it must leave unchanged.",
            "3. **Keep the guard.** A general fix acts only where the value itself shows the pattern. Everything else it returns "
            "unchanged. The gate counts what it breaks.",
            f"4. **Leave one-offs.** A cause that is still alone after pooling, in fewer than {low} cases, gets no fix, and it is "
            "not a question for the senior. One error among a few hundred cases is not worth a rule and may be a wrong label. Do "
            "not widen an existing fix for one new instance either: widen it only when you can state it for the whole pattern "
            f"and at least {low} open cases would turn right.",
            "If a pattern spans fields outside this step, say so in your `<note>`: a later move can take those fields together."]


# ---- the learning method: one note per error cell, then one consolidated rewrite ---------------------------

_NOTE = re.compile(r"<note\b((?:[^>\"]|\"[^\"]*\")*?)>(.*?)</note>", re.S)


def refresh_notes(ctx, values: list[dict]) -> dict:
    """A note stays open while its cell is still wrong. Returns note id -> open | failed | resolved."""
    status = ctx.ws.state("note_status", {})
    for n in ctx.ws.read("notes"):
        if status.get(n["id"], "open") != "resolved":
            lab = ctx.train.labels(n["case"]).get(n["field"], "")
            right = all(is_correct(rep[n["case"]].get(n["field"], ""), lab) for rep in values)
            status[n["id"]] = "resolved" if right else status.get(n["id"], "open")
    ctx.ws.save_state("note_status", status)
    return status


def live_notes(ctx, fields: list[str], hidden: set[str]) -> list[dict]:
    """The open notes of these fields: the latest per cell, for cells the trainer may see."""
    status = ctx.ws.state("note_status", {})
    latest = {}
    for n in ctx.ws.read("notes"):
        if n["field"] in fields and n["case"] not in hidden:
            latest[(n["case"], n["field"])] = n
    return [n for n in latest.values() if status.get(n["id"], "open") == "open"]


def write_notes(ctx, round_no: int, field: str, tools: TrainerTools, visible: list[str]) -> list[dict]:
    """One note per error cell: the cause, the evidence, a suggested fix. Nothing is installed.
    Cells are taken in small sittings, similar errors together. A cell whose last fix failed gets a new note."""
    m, values, flow = ctx.flow["method"], tools.values, ctx.flow
    status = ctx.ws.state("note_status", {})
    by_cell = {}
    for n in ctx.ws.read("notes"):
        if n["field"] == field:
            by_cell[n["case"]] = n
    todo = []
    for c in visible:
        cell = ctx.ledger["cells"][f"{c}|{field}"]
        lab = ctx.train.labels(c).get(field, "")
        outs = [rep[c].get(field, "") for rep in values]
        if cell["status"] != "ok" or cell.get("suspect") or any(is_correct(o, lab) for o in outs):
            continue
        old = by_cell.get(c)
        if old and status.get(old["id"], "open") == "open":
            continue                                    # it already has a note that no fix has contradicted
        h = audit.hint(lab, outs[0], audit.docs_text(ctx.train.docs(c)))
        todo.append((h, c, old))
    todo.sort(key=lambda x: (x[0], x[1]))
    todo = todo[:m["notes_max_per_field"]]
    sittings = [todo[i:i + m["notes_batch"]] for i in range(0, len(todo), m["notes_batch"])]
    written = []
    for k, sitting in enumerate(sittings, 1):
        causes = sorted({n["cause"] for n in ctx.ws.read("notes") if n["field"] == field})
        pack = [brief.build(ctx, kb_on=tools.kb_on), "",
                f"# This step: write one note per error cell · field `{field}` · sitting {k} of {len(sittings)}",
                "You change nothing in the bundle in this step. For each cell below, work out why the extractor's answer differs "
                "from the label, and write it down. Rules are written later, from all the notes of the field together.",
                "", "A note has three parts:",
                "- `cause`: a few words that name the cause. Use the same words for the same cause, so that notes can be counted. "
                + (f"Causes named so far for this field: {'; '.join(causes)}." if causes else "No cause has been named for this field yet."),
                "- the text: what you saw in the documents and in the extractor's answer, and the fix you would suggest, in one or "
                "two lines. Name what you saw. \"May be too broad\" is not evidence; \"the label is the amount in the document titled "
                "Amendment 2\" is.",
                "- `fix`: `rule`, `tool`, `memory`, `mapping`, or `none`. Use `none` when you think the label itself is wrong, or "
                "nothing in the documents leads to it. Such a cell gets no rule, and the senior will look at it without your note.",
                "", "## Current card, tools and memory", tools.card({"field": field}, ""),
                "", f"## The {len(sitting)} cells of this sitting"]
        for h, c, old in sitting:
            pack += [fmt_case(ctx, c, values, [field]), f"error hint by string matching: {h} ({audit.HINTS[h]})",
                     tools.transcript({"case": c, "field": field}, "").split("\n", 1)[-1]]
            if old:
                pack.append(f"Your earlier note {old['id']} for this cell (a fix built on it did not correct the cell): "
                            f"cause \"{old['cause']}\" · {clip(old['text'], 240)}")
            pack.append("")
            tools.opened_cases.add(c)
        pack += _consult_note(ctx, tools, [field]) + ["", "End with:", "<notes>",
                                                     '<note case="c0000" cause="a few words" fix="rule">What you saw, and the fix you suggest.</note>',
                                                     "</notes>"]
        agent = _run(ctx, tools, pack, "notes", f"trainer notes {field} r{round_no} s{k}",
                     sim_meta={"step": "notes", "field": field, "problem_root": str(ctx.ds.root), "bundle": ctx.working().d,
                               "cells": [c for _, c, _ in sitting]})
        block = tag(agent["text"], "notes") or ""
        allowed = {c: (h, old) for h, c, old in sitting}
        for at, body in _NOTE.findall(block):
            a = attrs(at)
            c = a.get("case", "").strip()
            if c not in allowed or not a.get("cause", "").strip() or not body.strip():
                continue
            h, old = allowed.pop(c)
            fix = a.get("fix", "rule").strip().lower()
            rec = ctx.ws.append("notes", {
                "id": ctx.ws.next_id("N"), "round": round_no, "field": field, "case": c, "cause": clip(" ".join(a["cause"].split()).lower(), 90),
                "fix": fix if fix in ("rule", "tool", "memory", "mapping", "none") else "rule", "text": clip(body.strip(), 600),
                "hint": h, "label": ctx.train.labels(c).get(field, ""), "output": values[0][c].get(field, ""),
                "patterns": [list(x) for x in audit.diff_patterns(ctx.train.labels(c).get(field, ""), values[0][c].get(field, ""))],
                "bundle": (tools.bundle or ctx.working()).version, "replaces": old["id"] if old else None, "calls": agent["call_ids"]})
            status[rec["id"]] = "open"
            written.append(rec)
        ctx.ws.save_state("note_status", status)
    return written


def _notes_section(notes: list[dict], field: str, min_cases: int) -> list[str]:
    """The open notes of a field, grouped by the cause the trainer named, with the count code can vouch for."""
    mine = [n for n in notes if n["field"] == field]
    if not mine:
        return ["(no notes: no error cell of this field is open to a rule)"]
    groups: dict[str, list[dict]] = {}
    for n in mine:
        groups.setdefault(n["cause"], []).append(n)
    out = []
    for cause, ns in sorted(groups.items(), key=lambda kv: -len(kv[1])):
        out.append(f"#### cause \"{cause}\" · {len(ns)} case(s)" + (" · suggested: " + ", ".join(sorted({n['fix'] for n in ns}))))
        out += [f"- {n['id']} ({n['case']}): label {json.dumps(n['label'])} · extractor {json.dumps(n['output'])} · {clip(n['text'], 260)}" for n in ns]
    out.append(f"A rule, tool or memory entry needs notes from at least {min_cases} cases that show its cause, and at least two of those "
               "must be cells it would turn right. A note marked `none` may be named when its documents show the same cause and only "
               "its label is in doubt. Causes worded differently may be the same cause: merge them when you group.")
    return out


def evidence_bar(edits: list[dict], notes: list[dict], fields: list[str], min_cases: int) -> tuple[list[dict], list[str]]:
    """Code's check on the consolidation: an edit that writes a rule, a tool or a memory entry must name notes
    from enough different cases. Returns (edits kept, what was dropped and why).

    The cases must show the cause. A note whose own label looks wrong (fix "none") can still show it: a misprinted
    character is on the page whatever the label says. Such notes count towards the bar, but at least two of the
    cases must be cells the fix is meant to turn right, so that suspect labels are never most of the evidence."""
    by_id = {n["id"]: n for n in notes if n["field"] in fields}
    need_fixable = min(2, min_cases)
    kept, dropped = [], []
    for e in edits:
        if e.get("op") not in ("set_card", "add_tool", "add_memory") or (e.get("op") == "add_memory" and not (e.get("rule") or "").strip()):
            # Mappings and memory values have their own bar, which the lint counts from the labels: two training cases
            # with the key that agree. Removals and group moves write no rule.
            kept.append(e)
            continue
        ids = [i for i in re.findall(r"N-\d{4}", e.get("notes", "")) if i in by_id]
        cases = {by_id[i]["case"] for i in ids}
        fixable = {by_id[i]["case"] for i in ids if by_id[i]["fix"] != "none"}
        if len(cases) >= min_cases and len(fixable) >= need_fixable:
            e["note_ids"] = sorted(set(ids))
            kept.append(e)
        else:
            dropped.append(f"{e.get('op')} {e.get('field') or e.get('name', '')}: below the evidence bar "
                           f"({len(cases)} case(s) named in its notes, {min_cases} needed; {len(fixable)} of them cells the fix "
                           f"would turn right, {need_fixable} needed)")
    return kept, dropped


# ---- fix: one field, or a few that fail for the same reason ------------------------------------------------

def fix_fields(ctx, round_no: int, fields: list[str], runs: list[dict], step_no: int, kb_on: bool | None = None,
               reason: str = "", escalate: str = "", direction: str = "") -> dict:
    """Aimed at the stable errors of the target fields. Part of the cases is held back for the gate.

    `direction` is what the senior said when it reviewed a stop and asked for this step (stopcheck.py). It is shown
    to the trainer first. It does not lower the evidence bar: the senior read the trainer's reason before it answered,
    so it is not the independent confirmation that a consultation's blind opinion is.

    With `method.notes` on, this is the blueprint's learning round: first one note per error cell, then one
    consolidated rewrite of the card from all the notes of the field, each edit naming the notes behind it."""
    key = "+".join(fields)
    method = ctx.flow["method"]
    rng = random.Random(f"{ctx.cfg['seed']}-fix-{round_no}-{key}")
    values = ctx.runner.values(runs)
    cases = ctx.train.case_ids
    m = gate.matrix(values, ctx.train.labels, cases, fields)
    clean = set(audit.clean_cells(ctx.ledger, cases, fields))
    err_by_field = {f: sorted(c for (c, g) in gate.stable_errors(m, [(c, f) for c in cases]) if (c, g) in clean) for f in fields}
    err_cases = sorted({c for cs in err_by_field.values() for c in cs})
    fixed = reserve(ctx)
    if fixed:
        held_out = set(fixed)
    else:
        held_err = set(rng.sample(err_cases, len(err_cases) // 2)) if len(err_cases) >= 4 else set()
        ok_cases = [c for c in cases if c not in err_cases]
        held_out = held_err | set(rng.sample(ok_cases, len(ok_cases) // 3))
    visible_err = [c for c in err_cases if c not in held_out]
    shown = rng.sample(visible_err, min(ctx.flow["trainer"]["shown_cases"], len(visible_err)))
    names = ", ".join(f"`{f}`" for f in fields)
    tools = _step_tools(ctx, runs, held_out, f"fix-r{round_no}-{key}", round_no, f"fixing {', '.join(fields)} (round {round_no})",
                        fields, kb_on, trial_kind="fix")
    visible = [c for c in cases if c not in held_out]
    notes, new_notes = [], []
    if method["notes"]:
        refresh_notes(ctx, values)
        for f in fields:
            new_notes += write_notes(ctx, round_no, f, tools, visible)
        notes = live_notes(ctx, fields, held_out)
        bare = nothing_to_rest_on(ctx, fields, notes, values, visible)
        if bare:
            return _no_proposal(ctx, tools, fields, visible_err, held_out, new_notes, notes, bare)
    can_group = ctx.flow["plan"]["max_groups"] > 1
    all_hints: Counter = Counter()
    pack = [brief.build(ctx, kb_on=tools.kb_on), "",
            f"# This step: fix the field{'s' if len(fields) > 1 else ''} {names}"]
    if reason:
        pack.append(f"Why you chose this move: {reason}")
    if direction:
        pack += ["", "## Why this step is made: the senior reviewed your stop", direction, ""]
    pack += [f"Your edits must concern {names} only: the card, post tools and memory of "
             + ("that field" if len(fields) == 1 else "those fields") + ", and pre tools. Edits to other fields are dropped.",
             f"Approved memory key types: {ctx.approved_keys or 'none'}"]
    if method["notes"]:
        pack += ["", "This is the consolidation step. You have written a note for each error cell; they are listed below by the "
                     "cause you named. Now:", "1. Group the notes by cause, merging causes that are the same thing in different words.",
                 "2. Count the cases behind each group. Where notes contradict each other, decide which is right from the cases, "
                 "or leave the group out.",
                 "3. Choose the form for each group: a rule in the card, a tool, a memory entry or a mapping.",
                 "4. Rewrite the card as one procedure, through itemised edits. Do not append a line per note.",
                 f"Each edit that writes a rule, a tool or a memory entry must name the notes it rests on, as an attribute: "
                 f"`<edit op=\"set_card\" field=\"...\" notes=\"N-0003,N-0005,N-0011\">`. Code drops an edit whose notes come from "
                 f"fewer than {method['evidence_min_cases']} cases, or from fewer than two cells the edit would turn right. A cause with "
                 "fewer cases than that gets no rule: those cells may be wrong labels, and a rule written for them would fit noise."]
    for f in fields:
        rows, hints = error_rows(ctx, f, values, visible)
        all_hints.update(hints)
        held = len([c for c in err_by_field[f] if c in held_out])
        mine = ctx.ws.root / "notes" / f"{f}.md"
        pack += ["", f"## `{f}`", f"{len(err_by_field[f])} stable errors on clean training cells. {len(err_by_field[f]) - held} are listed "
                 f"below; the other {held} are held back to test your change on cases you did not see.",
                 "", "### Current card, tools and memory", tools.card({"field": f}, "")]
        if method["notes"]:
            pack += ["", "### Your notes, by cause"] + _notes_section(notes, f, method["evidence_min_cases"])
        else:
            pack += ["", "### Stable errors you may see", "\n".join(rows) or "(none)"]
        pack += ["", "### Past experiments on this field", tools.history({"field": f}, "")]
        if mine.exists():
            pack += ["", "### Your earlier remarks on this field", clip(mine.read_text(encoding="utf-8"), 1500)]
    if method["notes"] and method["generalise"]:
        pack += _generalise_section(ctx, notes, list(fields), held_out)
    hint_text = " ".join(audit.HINTS[h] for h, _ in all_hints.most_common(3))
    pack += ["", _hit_list(ctx, tools, f"{hint_text} {' '.join(f.replace('_', ' ') for f in fields)}", 5)]
    if not method["notes"]:
        pack += [f"## {len(shown)} of the error cases in full", "\n\n".join(fmt_case(ctx, c, values) for c in shown)]
        for c in shown:
            tools.opened_cases.add(c)
    may_try = tools.trial_cfg is not None and "try" in offered(ctx)
    if may_try:
        pack += ["", "## Testing before you propose", f"You may run up to {tools.trial_cfg['max']} small test runs with `try`: put the "
                 "edits inside the call, and code runs the extractor with them on a few training cases and shows what moved in every "
                 "field. Use it to see whether your wording disturbs a neighbouring field before the gate does."]
    if ctx.flow["trial"]["preflight"]:
        pack += ["", "## Code checks your answer before the full run", "When you give your final answer, code checks it: the "
                 "evidence bar, the lint, and"
                 + (" a small test of the edits on a few training cases" if tools.trial_cfg is not None else " nothing else in this flow")
                 + (" if you have not tried exactly those edits yourself" if may_try else "")
                 + ". If the check finds a problem you are shown it and have one turn to revise."]
    if can_group:
        g = (tools.bundle or ctx.working()).groups
        pack += ["", "## Extraction groups", "The extractor fills the fields in " + (f"{len(g)} separate model calls: "
                 + " | ".join(", ".join(x) for x in g) if len(g) > 1 else "one model call") + ". A field in its own group is filled by a "
                 "call that sees only that group's cards, so nothing written for another group can disturb it, at the price of one "
                 f"more call per case (limit {ctx.flow['plan']['max_groups']} groups). You may move your target fields with "
                 '`<edit op="split_group" fields="a,b"/>` or `<edit op="join_group" fields="a" with="b"/>`. Do it only when a test run '
                 "or a past experiment shows the fields disturbing each other."]
    if method["heuristics"]:
        pack += ["", "## Your lesson", "After `<note>`, add one lesson for your future self and for other problems:",
                 '<heuristic scope="problem|domain|universal">', "<scenario>the situation, in words that would let you recognise it again</scenario>",
                 "<action>what to do in it</action>", "<general>the same lesson with this problem's field names and values removed</general>",
                 "</heuristic>", "Code records whether the proposal it came with passed the gate. A failed lesson is kept too, so it is not tried again."]
    g = ctx.flow["graph"]
    if g["enabled"] and g["push"]:
        try:
            known = graphmod.push(ctx, dict(all_hints), list(fields))
            top = all_hints.most_common(1)[0][0] if all_hints else ""
            book = graphmod.playbook(ctx, error=top) if top else ""
        except graphmod.GraphError as e:
            known, book = [], ""
            ctx.ws.event("graph_error", where="push", error=str(e)[:300])
        if known:
            pack += ["", "## From the journey graph", "What has been tried so far against the error types you face, in this run and on "
                     "earlier problems:"] + known
        if book and "No proposal has been aimed" not in book:
            tools.graph_calls.append(f"shown playbook {top}")
            pack += ["", f"The playbook for `{top}`, the error type most of your errors have"
                     + (" (ask for another with the `playbook` tool):" if "playbook" in offered(ctx) else ":"),
                     clip(book, 2200)]
    if g["enabled"] and g["journey"]:
        pack += ["", "## Your journey entry", "End your answer with a `<journey>` block, as described under \"Write your part of it\": "
                 "one `<cause>` and one `<solution>` for every cause you acted on or left alone, and your `<approach>`. "
                 "Use the cause names from your notes. Code joins the measured result to them."]
    senior_says = ""
    if escalate and tools.consult is not None and tools.consult.left() > 0:
        senior_says = tools.consult.escalate(escalate)
        pack += ["", "## The senior's direction (code escalated this field after repeated failures)", senior_says]
    rethink_lines, need_rethink = _rethink_note(ctx, fields)
    pack += _plan_note(ctx) + rethink_lines + _consult_note(ctx, tools, fields)
    agent = _run(ctx, tools, pack, "edits", f"trainer fix {key} r{round_no}", require=("rethink",) if need_rethink else (),
                 on_final=proposal_check(ctx, tools, "fix", list(fields), notes, can_group),
                 sim_meta={"step": "fix", "field": fields[0], "fields": fields, "problem_root": str(ctx.ds.root),
                           "bundle": ctx.working().d, "kb": [i for i in ctx.kb.items()] if tools.kb_on else [],
                           "top_hint": all_hints.most_common(1)[0][0] if all_hints else "",
                           "seed": f"{ctx.cfg['seed']}-{round_no}-{step_no}",
                           "notes": [{"id": n["id"], "field": n["field"], "cause": n["cause"], "fix": n["fix"]} for n in notes],
                           "use_notes": method["notes"], "heuristics": method["heuristics"], "trials": may_try,
                           "journey": bool(g["enabled"] and g["journey"]),
                           "can_group": can_group,
                           "attempts": len([e for e in ctx.ws.read("experiments") if fields[0] in e["targets"] and e["kind"] == "fix"])})
    out = _finish(ctx, agent, tools, "fix", list(fields), shown + visible_err, held_out)
    out["top_hint"] = all_hints.most_common(1)[0][0] if all_hints else ""
    out["hints"] = dict(all_hints)
    out["kb_arm"] = "on" if tools.kb_on else "off"
    out["rethink_required"] = need_rethink
    out["notes_written"] = [n["id"] for n in new_notes]
    out["escalated"] = bool(senior_says)
    out["checked"] = tools.checked
    # One reason at a time: drop edits that reach outside the target fields.
    kept = [e for e in out["edits"] if in_scope(e, "fix", set(fields), groups=can_group)]
    out["dropped_edits"] = [f"{e.get('op')} {e.get('field', '')}".strip() for e in out["edits"] if e not in kept]
    if method["notes"]:
        out["evidence_bar"] = bar_for(ctx, tools)
        kept, below = evidence_bar(kept, notes, fields, out["evidence_bar"])
        out["dropped_edits"] += below
        out["notes_cited"] = sorted({i for e in kept for i in e.get("note_ids", [])})
        if method["generalise"]:
            out["one_offs"] = one_offs(notes, set(out["notes_cited"]), low_bar(ctx))
            out["patterns"] = [{"field": r["field"], "pattern": r["pattern"], "cases": len(r["cases"]), "fixable": len(r["fixable"]),
                                "instances": dict(r["instances"])} for r in audit.pattern_rows(notes)]
    out["edits"] = kept
    return out


NEED_FIXABLE = 2      # cells a fix must be able to turn right: the gate's smallest gain, and the evidence bar's own floor


def open_cells(ctx, field: str, values: list[dict], visible: list[str]) -> list[str]:
    """The cases whose cell of this field a note can be written for: wrong in every repeat, on a label that the audit
    has not set aside and the senior has not marked suspect."""
    out = []
    for c in visible:
        cell = ctx.ledger["cells"][f"{c}|{field}"]
        lab = ctx.train.labels(c).get(field, "")
        if cell["status"] == "ok" and not cell.get("suspect") and not any(is_correct(rep[c].get(field, ""), lab) for rep in values):
            out.append(c)
    return out


def settled_fields(ctx, values: list[dict]) -> set[str]:
    """Fields that code closed because their open errors were all diagnosed and fewer than two could carry a fix. A field
    stays closed while every cell a note can be written for is one of the cells counted then. A new error opens it again."""
    settled = ctx.ws.state("settled", {})
    if not settled:
        return set()
    hidden = reserve(ctx)
    visible = [c for c in ctx.train.case_ids if c not in hidden]
    return {f for f, s in settled.items() if f in ctx.ds.fields and set(open_cells(ctx, f, values, visible)) <= set(s["cells"])}


def nothing_to_rest_on(ctx, fields: list[str], notes: list[dict], values: list[dict], visible: list[str]) -> dict | None:
    """After the notes of a step are written, code can count whether any fix could follow. A fix needs two cells it
    would turn right: the evidence bar asks for them, and the gate accepts no gain below two cells. If the open notes
    of the step's fields name fewer than that, and every open error of those fields has a note, the step ends here. No
    consolidation turn is spent, and no question to the senior: the count is code's, not a judgement. The notes marked
    `none` still go to the senior's blind check of labels. Returns None when the step goes on, else what was counted.

    In the 29 recorded runs every step that made an edit had at least two such cells."""
    fixable = {(n["case"], n["field"]) for n in notes if n.get("fix") != "none"}
    if len(fixable) >= NEED_FIXABLE:
        return None
    noted = {(n["case"], n["field"]) for n in notes}
    cells = {f: open_cells(ctx, f, values, visible) for f in fields}
    if any((c, f) not in noted for f, cs in cells.items() for c in cs):
        # A field with more errors than one move takes notes for. The notes are a sample then, and what to make of the
        # rest is a judgement: the trainer decides and the senior is asked, as before.
        return None
    return {"open_notes": len(notes), "fixable": len(fixable), "cells": cells, "settled": list(fields), "waiting": {}}


def _no_proposal(ctx, tools: TrainerTools, fields: list[str], visible_err: list[str], held_out: set[str], new_notes: list[dict],
                 notes: list[dict], bare: dict) -> dict:
    """The record of a fix step that code ended after the notes."""
    consults = []
    if tools.consult is not None:
        tools.consult.finish()
        consults = list(tools.consult.ids)
    why = (f"code ended the step after the notes: the open notes of {', '.join(fields)} name {bare['fixable']} cell(s) a fix could "
           f"turn right ({bare['open_notes']} open note(s) in all), and a fix needs {NEED_FIXABLE}")
    calls = sorted({c for n in new_notes for c in n.get("calls", [])})
    cost = round(sum(c["cost"] for c in ctx.ws.read("llm_calls") if c["id"] in set(calls)), 6) if calls else 0.0
    method = ctx.flow["method"]
    out = {"kind": "fix", "targets": list(fields), "visible": sorted(set(visible_err) | tools.opened_cases), "held_out": sorted(held_out),
           "diagnosis": why, "form": {}, "prediction": {"fixed": None, "broken": None}, "edits": [], "note": why,
           "kb_used": [], "kb_contradicted": [], "kb_listed": sorted(set(tools.kb_listed)), "kb_opened": sorted(set(tools.kb_opened)),
           "tool_calls": [], "turns": 0, "call_ids": calls, "cost": cost, "has_edits_tag": True, "consults": consults,
           "rethink": "", "skills_used": [], "heuristic": None, "trials": 0, "journey": None, "graph_calls": [], "doubt": None,
           "top_hint": "", "hints": {}, "kb_arm": "on" if tools.kb_on else "off", "rethink_required": False,
           "notes_written": [n["id"] for n in new_notes], "escalated": False, "checked": None, "dropped_edits": [],
           "evidence_bar": method["evidence_min_cases"], "notes_cited": [],
           "ended_by_code": {"reason": why, "open_notes": bare["open_notes"], "fixable": bare["fixable"],
                             "settled": bare["settled"], "waiting": bare["waiting"],
                             "cells": {f: bare["cells"][f] for f in bare["settled"]}}}
    if method["generalise"]:
        out["one_offs"] = one_offs(notes, set(), low_bar(ctx))
        out["patterns"] = [{"field": r["field"], "pattern": r["pattern"], "cases": len(r["cases"]), "fixable": len(r["fixable"]),
                            "instances": dict(r["instances"])} for r in audit.pattern_rows(notes)]
    return out


def fix_field(ctx, round_no: int, field: str, runs: list[dict], step_no: int, kb_on: bool | None = None) -> dict:
    return fix_fields(ctx, round_no, [field], runs, step_no, kb_on)


# ---- repair --------------------------------------------------------------------------------------------------

def damage_rows(ctx, field: str, old_values: list[dict], new_values: list[dict], cases: list[str], limit: int = 12) -> list[str]:
    """Cells of a field that were right more often before the proposal than after it."""
    rows = []
    for c in cases:
        lab = ctx.train.labels(c).get(field, "")
        old = [rep[c].get(field, "") for rep in old_values]
        new = [rep[c].get(field, "") for rep in new_values]
        was = sum(is_correct(o, lab) for o in old) / len(old)
        now = sum(is_correct(o, lab) for o in new) / len(new)
        if now < was:
            after = " | ".join(json.dumps(o) for o in dict.fromkeys(new))
            rows.append(f"{c}: label {json.dumps(lab)} · before {json.dumps(old[0])} · after {after}")
    return rows[:limit]


def repair(ctx, round_no: int, exp_id: str, prop: dict, cand, base_runs: list[dict], cand_runs: list[dict],
           lost: list[str], cmp: dict, reasons: list[str]) -> dict:
    """One more turn on a proposal the gate would reject only for collateral damage.

    The damage is real and measured, so the gate's rule stays as it is. What changes is what the trainer
    may see and touch: the damaged cells before and after its edits, and the damaged fields' cards."""
    held_out = set(prop["held_out"])
    kind = prop["kind"]
    scope = sorted(set(prop["targets"]) | set(lost))
    tools = _step_tools(ctx, cand_runs, held_out, f"repair-{exp_id}", round_no, f"repairing proposal {exp_id} (round {round_no})",
                        scope if kind == "fix" else lost, kb_on=prop.get("kb_arm") == "on", bundle=cand, trial_kind="fix")
    if tools.trial_cfg:
        tools.trial_cfg["fields"] = scope if kind == "fix" else list(ctx.ds.fields)
    net = cmp["total_gain"]
    can_group = ctx.flow["plan"]["max_groups"] > len(cand.groups) and net > 0
    old_values, new_values = ctx.runner.values(base_runs), tools.values
    visible = [c for c in ctx.train.case_ids if c not in held_out]
    damage, shown = [], []
    for f in lost:
        p = cmp["per_field"][f]
        rows = damage_rows(ctx, f, old_values, new_values, visible)
        shown += [r.split(":", 1)[0] for r in rows]
        damage += [f"### {f}: {p['old']:.1f} right before, {p['new']:.1f} after, of {p['cells']} clean training cells ({p['gain']:+.1f})",
                   "\n".join(rows) or "(the cells that got worse are all among the held-back cases)", "",
                   "Its card as the extractor saw it:", cand.render_card(f), ""]
    own = [cand.render_card(f) for f in prop["targets"] if f not in lost] if kind == "fix" else []
    rules = cand.d["sop"].get("shared_rules", "").strip()
    allowed = ("any card and the shared rules, with `set_card` and `set_shared_rules` only" if kind == "bootstrap"
               else "the cards, post tools and memory of " + ", ".join(f"`{f}`" for f in scope) + ", and pre tools")
    pack = [brief.build(ctx, kb_on=tools.kb_on), "",
            f"# This step: repair your proposal {exp_id}",
            f"Your proposal gained {cmp['target_gain']:+.1f} cells on its target ({', '.join(prop['targets'][:4])}"
            + (" …" if len(prop["targets"]) > 4 else "") + "). The gate will still reject it:",
            "\n".join(f"- {r}" for r in reasons), "",
            "The loss is a side effect of your edits. The extractor reads the whole prompt in one pass, so a change made for "
            "one field can change how it reads another. A field whose card says little is the easiest to disturb: with nothing "
            "to pin it, the extractor may pick a different candidate or write the value in a different form than before.",
            "", f"You get one repair. You may edit: {allowed}. Your earlier edits stay in place unless you overwrite them. "
                "Look at what the damaged field returned before and after, work out what its label is, and write that down in "
                "the damaged field's own card: which candidate wins and how the label is written. If one of your own sentences "
                "caused the damage, reword it so that it names its field.",
            "The repaired proposal is run once more against the same starting bundle. The damaged fields count as targets too.",
            "", "## Your edits as applied", "\n".join(f"- {a}" for a in prop.get("applied", [])) or "(none)"]
    if rules:
        pack += ["", "## Shared rules as the extractor saw them", rules]
    if own:
        pack += ["", "## Your target card as the extractor saw it", "\n\n".join(own)]
    pack += ["", "## Damage, field by field, on training cases you may see"] + damage
    pack += ["The tools `case`, `errors`, `transcript` and `card` now show the run WITH your edits.",
             f"{len(held_out)} training cases stay held back, the same ones as before."]
    if tools.trial_cfg:
        pack += ["", "## Test your repair first", f"You have {tools.trial_cfg['max']} small test runs with `try`. Put the repair edits inside "
                 "the call. The run is compared with your proposal as it stands, so a damaged cell that comes back shows as fixed."]
    if can_group:
        pack += ["", "## Or separate the fields", f"Over all fields your proposal is ahead by {net:+.1f} cells, so the target is worth keeping. "
                 "If the damaged field and your target have nothing to do with each other, you may put one of them in its own extraction "
                 'group: `<edit op="split_group" fields="FIELD"/>`. That field is then filled by a separate model call that does not '
                 "see the other cards, so the wording of one cannot disturb the other. It costs one more model call per case "
                 f"(the flow allows {ctx.flow['plan']['max_groups']} groups; the plan has {len(cand.groups)}). Fields that fail for a "
                 "shared reason belong in the same group: there, fix the wording instead."]
    pack += _consult_note(ctx, tools, lost)
    agent = _run(ctx, tools, pack, "edits", f"trainer repair {exp_id} r{round_no}",
                 sim_meta={"step": "repair", "problem_root": str(ctx.ds.root), "bundle": cand.d, "lost": lost,
                           "kb": [], "seed": f"{ctx.cfg['seed']}-{round_no}-repair-{exp_id}", "can_group": can_group,
                           "targets": prop["targets"]})
    out = _finish(ctx, agent, tools, "repair", scope, sorted(set(shown)), held_out)
    everything = set(ctx.ds.fields) if kind == "bootstrap" else set(scope)
    kept = [e for e in out["edits"] if in_scope(e, kind, set(scope)) or
            (can_group and e.get("op") in ("split_group", "join_group") and in_scope(e, "fix", everything, groups=True))]
    out["dropped_edits"] = [f"{e.get('op')} {e.get('field', '')}".strip() for e in out["edits"] if e not in kept]
    out["edits"], out["scope"] = kept, scope
    out["regrouped"] = any(e.get("op") in ("split_group", "join_group") for e in kept)
    return out
