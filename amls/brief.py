"""The journey brief: one page of facts, rebuilt by code from the log.

It is pushed to the trainer at every step, shown to the senior, and is
the operator's progress page (`amls status`). The trainer cannot edit
the facts, so its account of the run cannot drift from what happened.
"""
from __future__ import annotations


def build(ctx, kb_on: bool | None = None) -> str:
    ws = ctx.ws
    seals = ws.read("seals")
    exps = ws.read("experiments")
    ptr = ws.state("pointers", {})
    rnd = ws.state("round", {"n": 0})["n"]
    lines = [f"JOURNEY BRIEF · problem {ctx.ds.name} · round {rnd} · working bundle {ptr.get('working', '-')} · "
             f"shipped bundle {ptr.get('champion', '-')}", ""]
    if seals:
        lines.append("Accuracy by sealed bundle (training clean / validation raw): "
                     + " → ".join(f"{s['version']} {s['train_clean']:.0%} / {s['val_raw']:.0%}" for s in seals[-6:]))
        last = seals[-1]
        lines.append("Stable errors per field now (of clean training cells): "
                     + " · ".join(f"{f} {v['stable_errors']}/{v['clean_cells']}" for f, v in last["fields"].items()))
        lines.append(f"Noise: {last['train_flips']} training cells flipped between two runs of the same bundle.")
    scored = [e for e in exps if e["verdict"] in ("accepted", "rejected")]
    if exps:
        lines.append("Last experiments:")
        for e in exps[-4:]:
            if e["verdict"] in ("accepted", "rejected"):
                lines.append(f"  {e['id']} {','.join(e['targets'])[:40]}: predicted {e['prediction'].get('fixed', '?')} fixed, "
                             f"measured {e['result']['fixed']} fixed / {e['result']['broken']} broken, gain {e['result']['target_gain']:+.1f} → {e['verdict']}"
                             + (f" ({e['reasons'][0]})" if e["reasons"] else ""))
            else:
                lines.append(f"  {e['id']} {','.join(e['targets'])[:40]}: {e['verdict']}" + (f" ({e['reasons'][0][:120]})" if e["reasons"] else ""))
    if scored:
        preds = [e for e in scored if isinstance(e["prediction"].get("fixed"), (int, float))]
        if preds:
            bias = sum(e["prediction"]["fixed"] - e["result"]["fixed"] for e in preds) / len(preds)
            lines.append(f"Your prediction record: predicted minus measured fixes averages {bias:+.1f} cells over {len(preds)} experiments; "
                         f"{sum(1 for e in scored if e['verdict'] == 'accepted')} of {len(scored)} proposals passed the gate.")
    b = ctx.working().counts() if ptr else {}
    if b:
        lines.append(f"Bundle: {b['card_lines']} card lines · {b['tools']} tools · {b['memory']} memory entries · {b['chars']} characters")
    if ctx.kb.enabled and kb_on is not False:
        items = ctx.kb.items()
        lines.append(f"Knowledge base: {len(items)} items ({sum(1 for i in items if i['status'] == 'proven')} proven, "
                     f"{sum(1 for i in items if i['status'] == 'unverified')} transferred and unverified here)")
    else:
        lines.append("Knowledge base: off for this " + ("step" if ctx.kb.enabled else "run"))
    coach = ws.state("coaching", {})
    if coach.get("lines"):
        lines.append(f"Coaching from the senior after round {coach['round']}: " + " · ".join(coach["lines"]))
    lines.append(f"Budget: ${ctx.llm.spent:.2f} of ${ctx.cfg['budget_usd']:.2f} spent")
    return "\n".join(lines)
