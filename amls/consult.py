"""Asking the senior: a consultation.

When the trainer feels lost it calls the tool `ask_senior`. That opens a
short conversation in which the senior is the trainer's tutor and its
interviewer, following two published skills (see skills/vendor/NOTICE.md):

  grilling         interview the owner of a plan in rounds, until
                   nothing is left assumed; the decisions stay theirs
  socratic-tutor   teach by asking one question at a time; keep a
                   skill map; do not hand over the answer

Three things from the blueprint are added when the flow turns them on:

  blind opinion    before it reads what the trainer thinks, the senior
                   forms its own diagnosis from the evidence
  direction        the senior may end with the smallest next experiment
                   and its own prediction, which the next run scores
  escalation       after repeated failures on a field, code opens the
                   consultation itself

What does not change: the senior never writes the bundle (code removes
any edit block from what it says), it sees only what the trainer may
see, and the trainer's proposal is still judged by the run alone. Every
consultation is stored word for word in consults.jsonl.
"""
from __future__ import annotations

import json
import re

from . import brief, flow as flowmod
from .protocol import case_guard, run_agent, tag
from .util import clip

_EDIT_BLOCK = re.compile(r"<edits\b.*?</edits>|<edit\b.*?</edit>|<edit\b[^>]*/>", re.S)


def strip_edits(text: str) -> tuple[str, int]:
    """The senior asks; it does not write the bundle. Returns (text without edit blocks, how many were removed)."""
    out, n = _EDIT_BLOCK.subn("[removed by code: the senior does not write edits]", text or "")
    return out, n


def experiment_tool(ctx):
    """The senior's view of one past experiment."""
    def experiment(a, body):
        e = next((x for x in ctx.ws.read("experiments") if x["id"] == a.get("id", "").strip()), None)
        if not e:
            raise KeyError(f"no experiment {a.get('id')!r}")
        keep = {k: e.get(k) for k in ("id", "round", "kind", "targets", "verdict", "reasons", "claim", "diagnosis", "form",
                                      "prediction", "applied", "problems", "fix_types", "hints", "kb_used", "kb_opened", "note",
                                      "first_attempt", "consults")}
        keep["result"] = {k: v for k, v in (e.get("result") or {}).items() if k != "per_field"}
        keep["per_field_gain"] = {f: p["gain"] for f, p in (e.get("result") or {}).get("per_field", {}).items() if p["gain"]}
        keep["trainer_tool_calls"] = [f"{t['tool']} {t['attrs']}" for t in e.get("tool_calls", [])]
        if e.get("repair"):
            keep["repair"] = {k: e["repair"].get(k) for k in ("outcome", "applied", "note", "lost_fields")}
        return json.dumps(keep, indent=1, ensure_ascii=False)
    return experiment


class Consult:
    """The consultations of one trainer step. `ask` is the trainer's tool."""

    def __init__(self, ctx, tools, flow: dict, round_no: int, step: str, targets: list[str], situation: str):
        self.ctx, self.tools, self.flow, self.round_no = ctx, tools, flow, round_no
        self.step, self.targets, self.situation = step, targets, situation
        self.cfg = flow["consult"]
        self.ids: list[str] = []
        self.session: dict | None = None

    # ---- limits ---------------------------------------------------------------------
    def used_this_round(self) -> int:
        return sum(1 for c in self.ctx.ws.read("consults") if c["round"] == self.round_no) + (1 if self.session else 0)

    def left(self) -> int:
        return max(0, self.cfg["max_per_round"] - self.used_this_round()) if self.cfg["enabled"] else 0

    def directed(self) -> bool:
        """Has the senior given a direction in a consultation of this step?"""
        if self.session and self.session.get("direction"):
            return True
        return any(c["id"] in self.ids and c.get("direction") for c in self.ctx.ws.read("consults"))

    # ---- the trainer's tool ----------------------------------------------------------
    def ask(self, a, body) -> str:
        body = (body or "").strip()
        if not body:
            raise ValueError("say what you are unsure of, what you think is going on, and what you have checked")
        cap = self.cfg["max_question_chars"]
        if cap and len(body) > cap:
            body = body[:cap].rstrip() + f"\n[cut by code at {cap} characters: one precise question at a time]"
        if self.session is None:
            if self.left() <= 0:
                raise PermissionError(f"no consultations left this round (the flow allows {self.cfg['max_per_round']})")
            self._open(clip(a.get("topic", "").strip() or body.splitlines()[0], 120), "the trainer")
        s = self.session
        s["messages"].append({"who": "trainer", "round": s["rounds"] + 1, "text": body})
        return self._senior_turn()

    def _open(self, topic: str, opened_by: str) -> None:
        earlier = [c for c in self.ctx.ws.read("consults") if set(c["targets"]) & set(self.targets) and len(self.targets) <= 3]
        self.session = {"id": self.ctx.ws.next_id("C"), "topic": topic, "messages": [], "rounds": 0, "cost": 0.0, "calls": [],
                        "edits_removed": 0, "state_before": self.ctx.ws.state("tutor", {}).get("state", ""),
                        "opened_by": opened_by, "blind_opinion": "", "direction": "", "prediction": "",
                        "earlier": [{"id": c["id"], "settled": clip(c.get("settled", ""), 300), "direction": clip(c.get("direction", ""), 300)}
                                    for c in earlier[-3:]]}
        self.ids.append(self.session["id"])
        if self.cfg["blind_opinion"] and 0 < len(self.targets) <= 3:
            self._blind_opinion()

    def _blind_opinion(self) -> None:
        """The senior's own diagnosis, formed from the evidence before it has read a word of the trainer's."""
        s, ctx = self.session, self.ctx
        rows = []
        for f in self.targets:
            rows += [f"### {f}", self.tools.errors({"field": f}, ""), self.tools.card({"field": f}, ""), self.tools.history({"field": f}, "")]
        prompt = "\n".join([f"# Consultation {s['id']} · your own diagnosis first", "", brief.build(ctx), "",
                            "## The step the trainer is in", self.step, self.situation, "",
                            "The trainer has asked for you" + (" (code escalated after repeated failures)" if s["opened_by"] == "code" else "")
                            + ". Before you read what it thinks, form your own view from the evidence below and your tools. "
                            "A second opinion is only worth having if it is not an echo.", "", *rows, "",
                            "End with:", "<opinion>", "The cause as you see it, the cases that show it, and the one check you would make first. "
                            "Name cases. Say what you are unsure of.", "</opinion>"])
        agent = run_agent(ctx.llm, "senior", flowmod.prompt(self.flow, "senior_consult", ctx.ws.root), prompt, self._senior_tools(),
                          "opinion", purpose=f"senior consult {s['id']} blind opinion", max_turns=self.cfg["senior_turns"],
                          guard=case_guard(ctx, self.tools.held_out, where=f"senior consult {s['id']} blind opinion"),
                          sim_meta={"step": "opinion", "topic": s["topic"], "targets": self.targets})
        s["blind_opinion"], n = strip_edits((tag(agent["text"], "opinion") or agent["text"]).strip())
        s["edits_removed"] += n
        s["cost"] = round(s["cost"] + agent["cost"], 4)
        s["calls"] += agent["call_ids"]

    def escalate(self, reason: str) -> str:
        """Code opens the consultation: the trainer did not ask, but its proposals for this field keep failing."""
        if self.session is None:
            if self.left() <= 0:
                return ""
            self._open(clip(f"escalated by code: {reason}", 120), "code")
        self.session["messages"].append({"who": "code", "round": self.session["rounds"] + 1, "text":
                                         f"Code escalation. {reason} The trainer has not asked a question. Tell it what you see "
                                         "and give it a direction: the smallest next experiment."})
        return self._senior_turn()

    def _prompt(self) -> str:
        s = self.session
        r, m = s["rounds"] + 1, self.cfg["max_rounds"]
        out = [f"# Consultation {s['id']} · round {r} of {m}", "", brief.build(self.ctx), "",
               "## The step the trainer is in", self.step, self.situation, "",
               "## Your skill map of this trainer"]
        out.append(("resume from:\n" + s["state_before"]) if s["state_before"]
                   else "This is the first consultation of the run. There is no saved state yet.")
        if s["earlier"]:
            out += ["", "## Earlier consultations about the same field(s)"]
            out += [f"- {e['id']}: settled: {e['settled'] or '-'} · your direction then: {e['direction'] or '-'}" for e in s["earlier"]]
            out.append("The trainer is back on the same ground. Do not repeat the earlier answer: it was evidently not usable. "
                       "Ask what blocked it, or change the form of your direction (a checklist, a single check to run).")
        if s["blind_opinion"]:
            out += ["", "## Your own diagnosis, formed before you read the trainer's", s["blind_opinion"]]
        out += ["", f"## The conversation so far · topic: {s['topic']}"]
        who = {"trainer": "The trainer", "senior": "You", "code": "Code"}
        for msg in s["messages"]:
            out += [f"### {who[msg['who']]} · round {msg['round']}", msg["text"], ""]
        out.append("[Directions are allowed in this run: you may add <direction> and <prediction> to your answer.]" if self.cfg["direction"]
                   else "[Directions are not allowed in this run: questions only.]")
        out.append(f"[After this round, {m - r} round(s) remain.]" if r < m
                   else "[This is the last round. Close the session now with a <close> block.]")
        if self.cfg["max_answer_chars"]:
            out.append(f"[Keep it short: your answer is cut at {self.cfg['max_answer_chars']} characters. Ask at most three questions, "
                       "the most decisive first. If the trainer came with one doubt, answer that doubt before anything else.]")
        return "\n".join(out)

    def _senior_tools(self) -> dict:
        t = self.tools
        out = {"experiment": experiment_tool(self.ctx), "history": t.history, "errors": t.errors, "case": t.case,
               "transcript": t.transcript, "card": t.card, "label_profile": t.label_profile, "crosstab": t.crosstab,
               "doc_search": t.doc_search}
        g = self.ctx.flow["graph"]
        if g["enabled"] and g["tools"]:        # the same journey graph the trainer reads
            out.update(playbook=t.playbook, trace=t.trace, graph=t.graph)
        m = self.ctx.flow["method"]
        if m["notes"] and m["generalise"]:     # the same count of patterns the trainer is shown
            out["patterns"] = t.patterns
        return out

    def _senior_turn(self) -> str:
        s, ctx = self.session, self.ctx
        r, m = s["rounds"] + 1, self.cfg["max_rounds"]
        g = ctx.flow["graph"]
        system = flowmod.prompt(self.flow, "senior_consult", ctx.ws.root)
        if g["enabled"] and g["tools"]:
            from . import graph as graphmod
            system += "\n\n" + graphmod.SENIOR_NOTE + graphmod.SCHEMA_HINT
        agent = run_agent(ctx.llm, "senior", system, self._prompt(),
                          self._senior_tools(), ("ask", "close"), purpose=f"senior consult {s['id']} round {r}",
                          max_turns=self.cfg["senior_turns"],
                          guard=case_guard(ctx, self.tools.held_out, where=f"senior consult {s['id']} round {r}"),
                          sim_meta={"step": "consult", "consult_round": r, "max_rounds": m, "topic": s["topic"], "targets": self.targets,
                                    "direction": self.cfg["direction"], "opened_by": s["opened_by"]})
        s["rounds"], s["cost"] = r, round(s["cost"] + agent["cost"], 4)
        s["calls"] += agent["call_ids"]
        text = agent["text"]
        if self.cfg["direction"]:
            for key in ("direction", "prediction"):
                got, n = strip_edits((tag(text, key) or "").strip())
                s["edits_removed"] += n
                if got:
                    s[key] = got
        close = tag(text, "close")
        if close is not None:
            settled, n1 = strip_edits((tag(close, "settled") or "").strip())
            state, n2 = strip_edits((tag(close, "state") or "").strip())
            s["edits_removed"] += n1 + n2
            s["messages"].append({"who": "senior", "round": r, "text": f"(closed)\nSettled:\n{settled}\n\nState:\n{state}"
                                  + (f"\n\nDirection:\n{s['direction']}" if s["direction"] else "")})
            return self._close("the senior", settled, state)
        said, n = strip_edits((tag(text, "ask") if tag(text, "ask") is not None else text).strip())
        s["edits_removed"] += n
        # The direction is the part the trainer acts on, so it is kept whole where it can be and the rest is cut to fit.
        extra = ""
        if s["direction"] and s["direction"] not in said:
            extra = "\n\nDirection, the smallest next experiment:\n" + s["direction"] + (
                "\nThe senior's own prediction: " + s["prediction"] if s["prediction"] else "")
        cap = self.cfg["max_answer_chars"]
        if cap:
            extra = extra[:cap]
            room = max(0, cap - len(extra))
            if len(said) > room:
                said = (said[:max(0, room - 40)].rstrip() + f"\n[cut by code at {cap} characters]") if room > 80 else ""
        said = (said + extra).strip()
        s["messages"].append({"who": "senior", "round": r, "text": said})
        if r >= m:
            return said + "\n\n" + self._close("the round limit", "", "")
        return (f"The senior · consultation {s['id']} · round {r} of {m}\n\n{said}\n\n"
                'Answer with <call tool="ask_senior">your answers</call>. Check a fact with your other tools first if you need to. '
                "You own the decisions: push back where you disagree, and say \"I don't know\" where you do not know.")

    # ---- closing and recording ---------------------------------------------------------
    def _close(self, by: str, settled: str, state: str) -> str:
        s, ws = self.session, self.ctx.ws
        if state:
            ws.save_state("tutor", {"state": state, "consult": s["id"], "round": self.round_no})
        rec = {"id": s["id"], "round": self.round_no, "step": self.step, "targets": self.targets, "topic": s["topic"],
               "rounds": s["rounds"], "closed_by": by, "settled": settled, "state": state, "state_before": s["state_before"],
               "messages": s["messages"], "senior_calls": s["calls"], "cost": s["cost"], "edits_removed": s["edits_removed"],
               "limits": {"max_rounds": self.cfg["max_rounds"], "max_per_round": self.cfg["max_per_round"]},
               "opened_by": s["opened_by"], "blind_opinion": s["blind_opinion"], "direction": s["direction"],
               "prediction": s["prediction"],
               "flow": self.flow.get("_hash")}
        ws.append("consults", rec)
        ws.event("consult", id=s["id"], round=self.round_no, step=self.step, topic=s["topic"], rounds=s["rounds"],
                 closed_by=by, cost=s["cost"], edits_removed=s["edits_removed"])
        self.session = None
        if by == "the trainer's step ending":
            return ""
        head = f"The senior closed consultation {rec['id']}." if by == "the senior" else f"Consultation {rec['id']} is closed: the rounds are used up."
        return (head + ("\n\nWhat you settled:\n" + settled if settled else "")
                + ("\n\nThe senior's direction, the smallest next experiment:\n" + s["direction"] if s["direction"] else "")
                + ("\n\nYour skill map as the senior sees it:\n" + state if state else "")
                + "\n\nCarry on with your step now. Your proposal is still judged by the run, not by this conversation.")

    def finish(self) -> None:
        """The trainer's step is over. A session it left open is recorded as it stands."""
        if self.session is not None:
            self._close("the trainer's step ending", "", "")
