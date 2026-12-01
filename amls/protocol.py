"""How agents talk to the code: plain tagged text, parsed here.

An agent step is a short loop. The agent may ask for tools with
<call tool="..." .../> tags; code runs them and hands back the results;
the agent ends with its final tagged answer. The same protocol works on
every backend, because it needs nothing but text in and text out.
"""
from __future__ import annotations

import html
import json
import re

from .bundle import CARD_SECTIONS
from .util import clip

# Attributes may hold a ">" inside quotes (op=">="), so a tag's attribute part is
# "anything but > or a quote, or a whole quoted string".
_A = r'((?:[^>"]|"[^"]*")*?)'
# Models sometimes write <invoke name="..."> for a tool call; it is accepted as <call tool="...">.
_CALL = re.compile(r"<(?:call|invoke)\b" + _A + r"(?:/>|>(.*?)</(?:call|invoke)>)", re.S)
_EDIT = re.compile(r"<edit\b" + _A + r"(?:/>|>(.*?)</edit>)", re.S)
_OP = re.compile(r"<op\b" + _A + r"(?:/>|>(.*?)</op>)", re.S)
_CHECK = re.compile(r"<check\b" + _A + r"/?>", re.S)
_ATTR = re.compile(r'([\w-]+)\s*=\s*"([^"]*)"')
_JITEM = re.compile(r"<(cause|solution|rival|related)\b" + _A + r"(?:/>|>(.*?)</\1>)", re.S)


def attrs(s: str) -> dict:
    return {k: html.unescape(v) for k, v in _ATTR.findall(s or "")}


def tag(text: str, name: str) -> str | None:
    m = re.search(rf"<{name}\b[^>]*>(.*?)</{name}>", text or "", re.S)
    return m.group(1).strip("\n") if m else None


def parse_journey(text: str) -> dict | None:
    """The trainer's own account of a step, as linked items: the causes it found, how it approached them, the
    solutions it proposes for each, the rival explanations it ruled out, and how causes relate to each other."""
    body = tag(text, "journey")
    if body is None:
        return None
    out = {"approach": (tag(body, "approach") or "").strip(), "causes": [], "solutions": [], "rivals": [], "related": []}
    for kind, a, inner in _JITEM.findall(body):
        at, words = {k: v.strip() for k, v in attrs(a).items()}, (inner or "").strip()
        if kind == "cause" and at.get("name"):
            out["causes"].append({"name": at["name"], "error": at.get("error", ""), "text": words})
        elif kind == "solution" and (words or at.get("kind")):
            try:
                expect = int(float(at["expect"])) if at.get("expect") else None
            except ValueError:
                expect = None
            out["solutions"].append({"for": at.get("for", ""), "kind": at.get("kind", "").lower(), "expect": expect, "text": words})
        elif kind == "rival" and words:
            out["rivals"].append({"for": at.get("for", ""), "ruled_out": at.get("ruled_out", ""), "text": words})
        elif kind == "related" and at.get("from") and at.get("to"):
            out["related"].append({"from": at["from"], "to": at["to"], "how": at.get("how", "") or words})
    return out if out["approach"] or out["causes"] or out["solutions"] else None


def parse_calls(text: str) -> list[dict]:
    out = []
    for a, body in _CALL.findall(text or ""):
        at = attrs(a)
        tool = at.pop("tool", None) or at.pop("name", None)
        if tool:
            out.append({"tool": tool, "attrs": at, "body": (body or "").strip()})
    return out


def parse_form(text: str) -> dict:
    """The scientific-method form: `key: value` lines inside <form>."""
    body = tag(text, "form") or ""
    form = {}
    for line in body.splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            form[k.strip().lower().replace(" ", "_")] = v.strip()
    return form


def _strip_fence(code: str) -> str:
    code = code.strip("\n")
    m = re.match(r"^```[a-zA-Z]*\n(.*?)\n```\s*$", code, re.S)
    return m.group(1) if m else code


def parse_edits(text: str) -> list[dict]:
    block = tag(text, "edits")
    out = []
    for a, body in _EDIT.findall(block if block is not None else (text or "")):
        e = attrs(a)
        body = body or ""
        op = e.get("op", "")
        if op == "set_card":
            e["sections"] = {s: tag(body, s).strip() for s in CARD_SECTIONS if tag(body, s) is not None}
        elif op == "add_tool":
            e["code"] = _strip_fence(tag(body, "code") or "")
            try:
                e["tests"] = json.loads(tag(body, "tests") or "[]")
            except json.JSONDecodeError:
                e["tests"] = []
        elif op in ("set_shared_rules", "set_goal"):
            e["body"] = body.strip()
        else:
            e["note"] = body.strip()
        out.append(e)
    return out


def parse_ops(text: str) -> list[dict]:
    block = tag(text, "kb_ops")
    out = []
    for a, body in _OP.findall(block if block is not None else (text or "")):
        o = attrs(a)
        body = body or ""
        for t in ("applies_when", "statement", "general", "evidence", "reason"):
            v = tag(body, t)
            if v is not None:
                o[t] = v.strip()
        m = _CHECK.search(body)
        if m:
            o["check"] = attrs(m.group(1))
        out.append(o)
    return out


NOT_SHOWN = "(a case you were not shown)"


def case_guard(ctx, hidden=(), where: str = ""):
    """A filter for everything an agent writes: the name of a case it may not see is taken out before any code reads
    the reply, so it cannot reach a record, another agent or a later prompt.

    An agent cannot learn such a name from its tools, which refuse those cases. It can still write one, by mistyping
    a case it was shown or by inventing a reference, and every problem numbers its cases alike. The registered test
    T1 found one: a trainer cited a test case in its reasoning, and the senior's digest then quoted it."""
    ds = ctx.ds
    forbidden = set(ds.splits.get("val", [])) | set(ds.splits.get("test", [])) | set(hidden)
    if not forbidden:
        return None
    pattern = re.compile(r"(?<![A-Za-z0-9_])(" + "|".join(re.escape(c) for c in sorted(forbidden, key=len, reverse=True)) + r")(?![A-Za-z0-9_])")

    def guard(text: str) -> tuple[str, list[str]]:
        named = sorted(set(pattern.findall(text or "")))
        if not named:
            return text, []
        ctx.ws.event("case_not_shown_named", where=where, cases=len(named))     # how many, never which: the log is read by agents too
        return pattern.sub(NOT_SHOWN, text), named

    return guard


def run_agent(llm, role: str, system: str, first_prompt: str, tools: dict, final_tag: str | tuple, purpose: str,
              max_turns: int = 5, sim_meta: dict | None = None, free_tools: tuple = (), max_free_turns: int = 0,
              require: tuple = (), on_final=None, guard=None) -> dict:
    """Drive one agent step. tools: name -> fn(attrs, body) -> str.

    final_tag may be several tags: any of them ends the step.
    A turn whose calls are all to `free_tools` does not use up one of `max_turns` (a conversation with the
    senior is not tool use), up to `max_free_turns` such turns.
    `require` names blocks the final answer must contain. If one is missing the agent is told so, once.
    `on_final(text)` is called on a complete final answer. If it returns a note, the agent reads the note and may use
    its tools before it answers again. It is called at most twice in a step, so the second answer can be checked too.
    `guard(text)` returns the reply with the names of cases the agent may not see taken out, and how many there were.
    It is applied to every reply before anything else reads it. The agent is told once, so that it can name the case
    it meant."""
    finals = (final_tag,) if isinstance(final_tag, str) else tuple(final_tag)
    shown = " or ".join(f"<{t}>" for t in finals)
    transcript = first_prompt
    tool_log, call_ids, cost = [], [], 0.0
    text = ""
    used = free_used = turn = 0
    asked_again, checked = False, 0
    unseen, told = 0, False
    while True:
        turn += 1
        last = used + 1 >= max_turns
        prompt = transcript + ("\n\n[This is your last turn. Give your final answer now and do not call tools.]" if last else "")
        res = llm.complete(role, system, prompt, purpose=f"{purpose} · turn {turn}", sim_meta=sim_meta)
        call_ids.append(res.call_id)
        cost += res.cost
        text = res.text
        slip = ""
        if guard is not None:
            text, named = guard(text)
            unseen += len(named)
            if named and not told:
                told = True
                slip = (f"Your reply named {len(named)} case(s) that you were not shown. Code removed "
                        + ("it" if len(named) == 1 else "them") + f" and wrote \"{NOT_SHOWN}\" in "
                        + ("its" if len(named) == 1 else "their") + " place. If you meant a case you were shown, name that case. "
                        "Do not cite a case you have not opened.")
        final = any(f"<{t}" in text for t in finals)
        missing = [t for t in require if f"<{t}" not in text]
        if slip and final and not last:               # a wrong reference in a final answer: one turn to put it right
            used += 1
            transcript += (f"\n\n--- Your reply, turn {turn} ---\n{text}\n\n--- Note from the code ---\n{slip} "
                           "Give your whole final answer again.")
            tool_log.append({"turn": turn, "tool": "(a case not shown was named)", "attrs": {}, "chars": len(text), "error": True})
            continue
        if final and missing and not asked_again and not last:
            asked_again = True
            used += 1
            transcript += (f"\n\n--- Your reply, turn {turn} ---\n{text}\n\n--- Note from the code ---\n"
                           + " ".join(f"Your answer has no <{t}> block, and this step requires one." for t in missing)
                           + " Give your whole final answer again with it. You may change the rest of the answer if writing it changes your mind.")
            tool_log.append({"turn": turn, "tool": "(required block missing: " + ", ".join(missing) + ")", "attrs": {}, "chars": len(text), "error": True})
            continue
        if final and on_final is not None and checked < 2 and not last and not (missing and not asked_again):
            checked += 1
            note = on_final(text)
            if note:
                used += 1
                transcript += f"\n\n--- Your reply, turn {turn} ---\n{text}\n\n--- Note from the code ---\n{note}"
                tool_log.append({"turn": turn, "tool": "(check of the final answer)", "attrs": {}, "chars": len(note), "error": False})
                continue
        calls = [] if (last or final) else parse_calls(text)
        if not calls:
            if final or last:
                break
            # Neither a tool call nor a final answer: say so and give the agent another turn.
            used += 1
            transcript += (f"\n\n--- Your reply, turn {turn} ---\n{text}\n\n--- Note from the code ---\n"
                           f'That reply contained no tool call in the form <call tool="..." .../> and no {shown} block, '
                           "so nothing was done. Use exactly the formats described in your instructions.")
            tool_log.append({"turn": turn, "tool": "(unparsed reply)", "attrs": {}, "chars": len(text), "error": True})
            continue
        free = bool(free_tools) and all(c["tool"] in free_tools for c in calls) and free_used < max_free_turns
        if free:
            free_used += 1
        else:
            used += 1
        results = []
        for call in calls[:10]:
            fn = tools.get(call["tool"])
            try:
                out = fn(call["attrs"], call["body"]) if fn else f"error: unknown tool {call['tool']!r}. Available: {', '.join(sorted(tools))}"
            except Exception as e:  # a tool refusing is information for the agent, not a crash
                if type(e).__name__ in ("BudgetExceeded", "UsageLimit"):
                    raise           # the run is stopping; that is not something for the agent to work around
                out = f"error: {type(e).__name__}: {e}"
            tool_log.append({"turn": turn, "tool": call["tool"], "attrs": call["attrs"], "chars": len(str(out)),
                             "error": str(out).startswith("error:")})
            at = " ".join(f'{k}="{v}"' for k, v in call["attrs"].items())
            results.append(f'<result tool="{call["tool"]}" {at}>\n{clip(str(out), 7000)}\n</result>')
        transcript += (f"\n\n--- Your reply, turn {turn} ---\n{text}\n\n--- Tool results ---\n" + "\n".join(results)
                       + (f"\n\n--- Note from the code ---\n{slip}" if slip else "")
                       + "\n\nContinue: call more tools if you need them, or give your final answer.")
    return {"text": text, "turns": turn, "tool_log": tool_log, "call_ids": call_ids, "cost": round(cost, 4), "cases_not_shown_named": unseen}
