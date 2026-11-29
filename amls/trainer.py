"""The trainer: the outer loop's agent.

It diagnoses the extractor's errors and proposes itemised edits to the
bundle. It never extracts, never sees validation or test cases, and
never decides whether its own proposal is kept.

Three kinds of step:
  bootstrap   the first, whole-bundle step: a first card for every field
  fix         one field at a time, aimed at that field's stable errors
  repair      one more turn on a proposal that helped its target and hurt
              other fields: the trainer is shown the damage and may edit
              the damaged fields too

Every step runs in a fresh context. What the trainer knows about the
past arrives as the journey brief and through its search tools.
"""
from __future__ import annotations

import json
import random
import re
from collections import Counter
from importlib import resources

from . import audit, brief, gate
from .protocol import parse_edits, parse_form, run_agent, tag
from .scoring import is_correct
from .util import clip


def skill(name: str) -> str:
    return resources.files("amls").joinpath("skills", f"{name}.md").read_text(encoding="utf-8")


def system_prompt() -> str:
    return skill("trainer_role") + "\n\n" + skill("scientific_method")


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
        rows.append(f"{c}: label {json.dumps(lab)} · extractor {json.dumps(outs[0])} · hint {h} · label support {status['support']}{flag}")
    return rows[:limit], hints


class TrainerTools:
    """The trainer's search tools. Training split only, and never the held-back cases."""

    def __init__(self, ctx, runs: list[dict], held_out: set[str], context_id: str, kb_on: bool | None = None,
                 bundle=None):
        self.ctx, self.runs, self.held_out, self.context_id = ctx, runs, held_out, context_id
        self.bundle = bundle   # the bundle the runs came from, when it is a candidate and not the working bundle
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
        rows = audit.crosstab(key, f, self.ctx.train, self.ctx.ledger, only_unexplained=a.get("only_unexplained", "") in ("true", "1", "yes"))
        head = f"{key} -> {f}" + (" (only cases where the label is not found in the documents)" if a.get("only_unexplained") else "")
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
            out.append(f"--- {len(mem)} memory entries, e.g. " + "; ".join(f"{m['key']} -> {m['value']} ({m['when']})" for m in mem[:4]))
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
        return (f"{it['id']} · {it['kind']} · {it['status']} · scope {it['scope']} · used {it.get('tried', 0)}, passed the gate {it.get('worked', 0)}\n"
                f"Applies when: {it.get('applies_when', '')}\nStatement: {it['statement']}\n"
                + (f"General form: {it['general']}\n" if it.get("general") else "")
                + (f"Check: {chk.get('detail', '')}\n" if chk else "")
                + (f"Evidence: {', '.join(it.get('evidence', []))}\n" if it.get("evidence") else "")
                + (f"Origin: transferred from problem {it['origin']['problem']}; there it was used {it['origin']['tried']} times and passed the gate {it['origin']['worked']} times. "
                   "Treat it as a hypothesis to test here.\n" if it.get("origin") else ""))

    def table(self) -> dict:
        return {n: getattr(self, n) for n in ("case", "errors", "transcript", "doc_search", "label_profile", "crosstab",
                                              "card", "history", "kb_search", "kb_open")}


def _hit_list(ctx, tools: TrainerTools, query: str, k: int) -> str:
    if not tools.kb_on:
        return "## Knowledge base\nThe knowledge base is off for this step.\n"
    hits = ctx.kb.search(query, k=k)
    if not hits:
        return "## Knowledge base\nThe knowledge base is on but holds nothing relevant yet.\n"
    ids = [h["id"] for h in hits]
    tools.kb_listed += ids
    ctx.kb.log_access("trainer", "hitlist", ids, tools.context_id, query)
    return ("## Knowledge base: pointers to past lessons\nOne line each. Open the ones that fit with kb_open; "
            "items marked unverified come from a different problem and are hypotheses to test, not facts.\n"
            + "\n".join("- " + ctx.kb.index_line(h) for h in hits) + "\n")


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


def _finish(ctx, agent: dict, tools: TrainerTools, kind: str, targets: list[str], visible: list[str], held_out: set[str]) -> dict:
    text = agent["text"]
    form = parse_form(text)

    def num(key):
        try:
            return int(float(form.get(key, "").split()[0]))
        except (ValueError, IndexError):
            return None

    used = sorted(set(re.findall(r"K-\d{4}", form.get("kb_used", ""))))
    return {"kind": kind, "targets": targets, "visible": sorted(set(visible) | tools.opened_cases),
            "held_out": sorted(held_out), "diagnosis": tag(text, "diagnosis") or "", "form": form,
            "prediction": {"fixed": num("prediction_fixed"), "broken": num("prediction_broken")},
            "edits": parse_edits(text), "note": tag(text, "note") or "", "kb_used": used,
            "kb_listed": sorted(set(tools.kb_listed)), "kb_opened": sorted(set(tools.kb_opened)),
            "tool_calls": agent["tool_log"], "turns": agent["turns"], "call_ids": agent["call_ids"], "cost": agent["cost"],
            "has_edits_tag": tag(text, "edits") is not None}


def bootstrap(ctx, round_no: int, runs: list[dict]) -> dict:
    """The first step: a first description of every field, from a sample of cases."""
    rng = random.Random(f"{ctx.cfg['seed']}-bootstrap-{round_no}")
    cases = ctx.train.case_ids
    held_out = set(rng.sample(cases, len(cases) // 2))
    visible = [c for c in cases if c not in held_out]
    shown = rng.sample(visible, min(ctx.cfg["shown_cases"] + 1, len(visible)))
    tools = TrainerTools(ctx, runs, held_out, f"bootstrap-r{round_no}")
    values = tools.values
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
            "", "## Every field, measured by code on the training split", _field_stats(ctx, values), "",
            _hit_list(ctx, tools, "first bundle new problem label format convention mapping code default when documents silent "
                                   "several versions revision which candidate derived value normaliser tool", 8),
            f"## {len(shown)} training cases in full",
            "\n\n".join(fmt_case(ctx, c, values) for c in shown), "",
            f"You may open more of the {len(visible)} visible training cases with the case tool: {', '.join(visible[:40])}"
            + (" …" if len(visible) > 40 else ""),
            f"{len(held_out)} training cases are held back to test your proposal on cases you did not see."]
    for c in shown:
        tools.opened_cases.add(c)
    agent = run_agent(ctx.llm, "trainer", system_prompt(), "\n".join(pack), tools.table(), "edits",
                      purpose=f"trainer bootstrap r{round_no}", max_turns=ctx.cfg["trainer_turns"],
                      sim_meta={"step": "bootstrap", "problem_root": str(ctx.ds.root), "bundle": ctx.working().d,
                                "kb": [i for i in ctx.kb.items()] if tools.kb_on else [], "seed": f"{ctx.cfg['seed']}-{round_no}"})
    out = _finish(ctx, agent, tools, "bootstrap", list(ctx.ds.fields), shown, held_out)
    kept = [e for e in out["edits"] if in_scope(e, "bootstrap", set())]
    out["dropped_edits"] = [f"{e.get('op')} {e.get('field', '')}".strip() for e in out["edits"] if e not in kept]
    out["edits"], out["kb_arm"] = kept, "on" if tools.kb_on else "off"
    return out


def fix_field(ctx, round_no: int, field: str, runs: list[dict], step_no: int, kb_on: bool | None = None) -> dict:
    """One field, aimed at its stable errors. Half of them are held back for the gate."""
    rng = random.Random(f"{ctx.cfg['seed']}-fix-{round_no}-{field}")
    values = ctx.runner.values(runs)
    cases = ctx.train.case_ids
    m = gate.matrix(values, ctx.train.labels, cases, [field])
    clean = set(audit.clean_cells(ctx.ledger, cases, [field]))
    err_cases = sorted(c for (c, f) in gate.stable_errors(m, [(c, field) for c in cases]) if (c, f) in clean)
    held_err = set(rng.sample(err_cases, len(err_cases) // 2)) if len(err_cases) >= 4 else set()
    ok_cases = [c for c in cases if c not in err_cases]
    held_out = held_err | set(rng.sample(ok_cases, len(ok_cases) // 3))
    visible_err = [c for c in err_cases if c not in held_out]
    shown = rng.sample(visible_err, min(ctx.cfg["shown_cases"], len(visible_err)))
    tools = TrainerTools(ctx, runs, held_out, f"fix-r{round_no}-{field}", kb_on)
    rows, hints = error_rows(ctx, field, values, [c for c in cases if c not in held_out])
    hint_text = " ".join(audit.HINTS[h] for h, _ in hints.most_common(3))
    past = tools.history({"field": field}, "")
    notes = ctx.ws.root / "notes" / f"{field}.md"
    pack = [brief.build(ctx, kb_on=tools.kb_on), "",
            f"# This step: fix the field `{field}`",
            f"Your edits must concern `{field}` only: its card, post tools for it, pre tools, and memory for it. "
            "Edits to other fields are dropped.",
            f"`{field}` has {len(err_cases)} stable errors on clean training cells. {len(visible_err)} are listed below; "
            f"the other {len(held_err)} are held back to test your change on cases you did not see.",
            f"Approved memory key types: {ctx.approved_keys or 'none'}",
            "", "## Current card, tools and memory", tools.card({"field": field}, ""),
            "", "## Stable errors you may see", "\n".join(rows) or "(none)",
            "", "## Past experiments on this field", past]
    if notes.exists():
        pack += ["", "## Your earlier notes on this field", clip(notes.read_text(encoding="utf-8"), 1500)]
    pack += ["", _hit_list(ctx, tools, f"{hint_text} {field.replace('_', ' ')}", 5),
             f"## {len(shown)} of the error cases in full",
             "\n\n".join(fmt_case(ctx, c, values) for c in shown)]
    for c in shown:
        tools.opened_cases.add(c)
    agent = run_agent(ctx.llm, "trainer", system_prompt(), "\n".join(pack), tools.table(), "edits",
                      purpose=f"trainer fix {field} r{round_no}", max_turns=ctx.cfg["trainer_turns"],
                      sim_meta={"step": "fix", "field": field, "problem_root": str(ctx.ds.root), "bundle": ctx.working().d,
                                "kb": [i for i in ctx.kb.items()] if tools.kb_on else [],
                                "top_hint": hints.most_common(1)[0][0] if hints else "", "seed": f"{ctx.cfg['seed']}-{round_no}-{step_no}",
                                "attempts": len([e for e in ctx.ws.read("experiments") if field in e["targets"] and e["kind"] == "fix"])})
    out = _finish(ctx, agent, tools, "fix", [field], shown + visible_err, held_out)
    out["top_hint"] = hints.most_common(1)[0][0] if hints else ""
    out["hints"] = dict(hints)
    out["kb_arm"] = "on" if tools.kb_on else "off"
    # One change at a time: drop edits that reach outside the target field.
    kept = [e for e in out["edits"] if in_scope(e, "fix", {field})]
    out["dropped_edits"] = [f"{e.get('op')} {e.get('field', '')}".strip() for e in out["edits"] if e not in kept]
    out["edits"] = kept
    return out


def in_scope(e: dict, kind: str, fields: set[str]) -> bool:
    """May this edit be part of a step of this kind aimed at these fields?"""
    if kind == "bootstrap":
        return e.get("op") in ("set_card", "set_shared_rules")
    return e.get("field") in fields or (e.get("op") == "add_tool" and e.get("kind") == "pre") or e.get("op") == "remove_tool"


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
    tools = TrainerTools(ctx, cand_runs, held_out, f"repair-{exp_id}", kb_on=prop.get("kb_arm") == "on", bundle=cand)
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
    agent = run_agent(ctx.llm, "trainer", system_prompt(), "\n".join(pack), tools.table(), "edits",
                      purpose=f"trainer repair {exp_id} r{round_no}", max_turns=ctx.cfg["trainer_turns"],
                      sim_meta={"step": "repair", "problem_root": str(ctx.ds.root), "bundle": cand.d, "lost": lost,
                                "kb": [], "seed": f"{ctx.cfg['seed']}-{round_no}-repair"})
    out = _finish(ctx, agent, tools, "repair", scope, sorted(set(shown)), held_out)
    kept = [e for e in out["edits"] if in_scope(e, kind, set(scope))]
    out["dropped_edits"] = [f"{e.get('op')} {e.get('field', '')}".strip() for e in out["edits"] if e not in kept]
    out["edits"], out["scope"] = kept, scope
    return out
