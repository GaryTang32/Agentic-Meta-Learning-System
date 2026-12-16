"""The replay registered in docs/prereg/R1.md: does counting errors by pattern make the trainer write a general fix?

One stored fix step is put to the trainer again, several times with the pattern step off and several times with it
on. The step is experiment E-0005 of runs/G2-medium: the field `invoice_number`, with three notes that name a letter
printed for a digit, showing two different letters. The trainer of that run wrote a tool for the two letters it had
seen, and the tool missed a third letter in cases it had not been shown.

    python scripts/replay_pattern_fix.py --times 5 --copy-to DIR --out docs/results/R1

For each replay the stored run is copied to DIR and set back to the moment before that step: the bundle it then had,
the notes it then had, and nothing that came later. Both arms get the same state. They differ in one line of the flow
file, `method.generalise`. In both, asking the senior and the journey graph are off, so that the trainer's answer
rests on the notes alone.

What code then checks: the edits are applied to the bundle of that moment, and the extractor is run with the result on
every case of the problem whose printed invoice number has a letter in place of a digit. The cells whose letter is
in none of the notes are the ones that tell a fix for the pattern from a fix for the instances.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from whatif_general_fix import general_tool, shipped_fix      # noqa: E402
from amls import trainer                                       # noqa: E402
from amls.bundle import apply_edits, lint                      # noqa: E402
from amls.context import Context                               # noqa: E402
from amls.scoring import is_correct                            # noqa: E402
from amls.util import read_jsonl                               # noqa: E402

SOURCE, STEP, FIELD, BASE, ROUND = "runs/G2-medium", "E-0005", "invoice_number", "v002", 1
REPEATS = 3
COVERS = 3          # a replay covers the unseen instance if at least this many of its four cells are right in most repeats


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")


def flow_text(generalise: bool) -> str:
    """The `full` flow of the package, with asking the senior and the graph off, and the pattern step on or off."""
    text = (ROOT / "amls" / "flows" / "full.toml").read_text(encoding="utf-8")

    def set_in(section: str, key: str, value: str, s: str) -> str:
        at = s.index(f"[{section}]")
        end = s.find("\n[", at + 1)
        end = len(s) if end < 0 else end
        block, n = re.subn(rf"(?m)^{key} = \S+", f"{key} = {value}", s[at:end], count=1)
        assert n == 1, (section, key)
        return s[:at] + block + s[end:]

    for section, key, value in (("consult", "enabled", "false"), ("consult", "ask_when_in_doubt", "false"),
                                ("consult", "escalate_after_rejections", "0"), ("graph", "enabled", "false"), ("graph", "journey", "false"),
                                ("graph", "tools", "false"), ("graph", "push", "false"),
                                ("method", "generalise", "true" if generalise else "false")):
        text = set_in(section, key, value, text)
    return text


def prepare(dst: Path, generalise: bool, budget: float, backend: str | None) -> None:
    """A copy of the stored run, set back to the moment before the step."""
    shutil.copytree(ROOT / SOURCE, dst)
    log, state = dst / "log", dst / "state"
    exps = list(read_jsonl(log / "experiments.jsonl"))
    step = next(e for e in exps if e["id"] == STEP)
    assert step["base"] == BASE and step["targets"] == [FIELD]
    before = [e for e in exps if e["ts"] < step["ts"]]
    write_jsonl(log / "experiments.jsonl", before)
    kept = {e["id"] for e in before}
    write_jsonl(log / "notes.jsonl", [n for n in read_jsonl(log / "notes.jsonl") if n["ts"] <= step["ts"]])
    write_jsonl(log / "consults.jsonl", [c for c in read_jsonl(log / "consults.jsonl") if c["ts"] < step["ts"] and c["id"] not in step["consults"]])
    for name in ("moves", "trials"):
        if (log / f"{name}.jsonl").exists():
            write_jsonl(log / f"{name}.jsonl", [r for r in read_jsonl(log / f"{name}.jsonl") if r["ts"] < step["ts"]])
    if (log / "journey.jsonl").exists():
        write_jsonl(log / "journey.jsonl", [j for j in read_jsonl(log / "journey.jsonl") if j.get("experiment") in kept])
    for name in ("stall", "escalated", "judged", "coaching", "note_status", "settled", "tutor"):
        if (state / f"{name}.json").exists():
            (state / f"{name}.json").write_text("{}\n", encoding="utf-8")
    (state / "pointers.json").write_text(json.dumps({"working": BASE, "champion": "v000"}) + "\n", encoding="utf-8")
    done = [("fix:" + "+".join(e["targets"])) if e["kind"] == "fix" else "bootstrap" for e in before if e["verdict"] == "accepted"]
    (state / "round.json").write_text(json.dumps({"n": ROUND, "done": done, "open": True}) + "\n", encoding="utf-8")
    ledger = json.loads((state / "ledger.json").read_text(encoding="utf-8"))
    for cell in ledger["cells"].values():                       # labels were marked as suspect only after this round
        cell.pop("suspect", None)
    (state / "ledger.json").write_text(json.dumps(ledger) + "\n", encoding="utf-8")
    for p in (dst / "kb" / "items").glob("K-*.md"):             # lessons written after the step are not there yet
        if not re.search(r"(?m)^created_round: 0\s*$", p.read_text(encoding="utf-8")):
            p.unlink()
    (dst / "flow.toml").write_text(flow_text(generalise), encoding="utf-8")
    cfg = json.loads((dst / "config.json").read_text(encoding="utf-8"))
    spent = sum(c.get("cost") or 0 for c in read_jsonl(log / "llm_calls.jsonl"))
    cfg["budget_usd"] = round(spent + budget, 2)
    if backend:
        cfg["backend"] = backend
    (dst / "config.json").write_text(json.dumps(cfg, indent=1) + "\n", encoding="utf-8")


def printed_letters(ctx, case: str, truth: dict) -> tuple[str, list[str]]:
    """The invoice number as the documents of a case print it, when a letter stands where a digit should be, and those
    letters. The sealed truth says which cases have one; the documents say which letter."""
    if "ocr" not in truth["needs"]:
        return "", []
    digits = re.sub(r"\D", "", truth["truth"])
    for d in ctx.ds.docs(case):
        for token in re.findall(r"[A-Za-z]{2,5}-\S{4,}", d["text"]):
            token = token.rstrip(".,;:)")
            fixed = general_tool(token)
            if fixed != token and re.sub(r"\D", "", fixed) == digits:
                return token, sorted({x for x, y in zip(token, fixed) if x != y})
    return "", []


def pattern_cells(ctx, seen: set[str]) -> list[dict]:
    """Every case whose printed invoice number has a letter where the true number has a digit, in any split."""
    truth = {r["case_id"]: r["cells"][FIELD] for r in read_jsonl(Path(ctx.ds.root) / "sealed" / "truth.jsonl")}
    out = []
    for split, ids in ctx.ds.splits.items():
        for c in ids:
            printed, letters = printed_letters(ctx, c, truth[c])
            if letters:
                out.append({"case": c, "split": split, "printed": printed, "truth": truth[c]["truth"], "letters": letters,
                            "unseen": not set(letters) <= seen})
    return out


def letters_in_notes(ctx, held_out: set[str]) -> set[str]:
    """The letters the trainer's notes of this step could show it: those printed in the noted cases."""
    truth = {r["case_id"]: r["cells"][FIELD] for r in read_jsonl(Path(ctx.ds.root) / "sealed" / "truth.jsonl")}
    seen = set()
    for n in ctx.ws.read("notes"):
        if n["field"] == FIELD and n["case"] not in held_out:
            seen |= set(printed_letters(ctx, n["case"], truth[n["case"]])[1])
    return seen


def one_replay(dst: Path, stored: bool = True) -> dict:
    ctx = Context.open(str(dst))
    calls_before = len(ctx.ws.read("llm_calls"))
    base = ctx.bundle(BASE)
    train = ctx.ds.splits["train"]
    runs = ctx.runner.ensure(base, train, ctx.cfg["repeats_train"])
    assert not stored or len(ctx.ws.read("llm_calls")) == calls_before, "the runs of the base bundle should be stored already"
    notes_before = len(ctx.ws.read("notes"))
    prop = trainer.fix_fields(ctx, ROUND, [FIELD], runs, len(ctx.ws.state("round")["done"]))
    seen = letters_in_notes(ctx, set(prop["held_out"]))
    cells = pattern_cells(ctx, seen)
    row = {"workspace": str(dst), "generalise": bool(ctx.flow["method"]["generalise"]), "notes_written_now": len(ctx.ws.read("notes")) - notes_before,
           "letters_in_the_notes": sorted(seen), "edits": len(prop["edits"]), "dropped_edits": prop.get("dropped_edits", []),
           "ended_by_code": bool(prop.get("ended_by_code")), "diagnosis": prop["diagnosis"][:1500], "turns": prop["turns"],
           "trainer_cost": prop["cost"], "form": "none", "letters_handled": "", "lint": [], "applied": [], "cells": []}
    cand = None
    if prop["edits"]:
        cand, applied, problems = apply_edits(base, prop["edits"], "E-replay", ctx.train, ctx.ledger)
        row["applied"] = applied
        if cand.content_hash() == base.content_hash():
            cand = None
        else:
            row["lint"] = lint(cand, ctx.train, ctx.ledger, ctx.approved_keys, max_groups=ctx.flow["plan"]["max_groups"])[:5]
            row["form"], row["letters_handled"] = shipped_fix(cand)
            if row["lint"]:
                cand = None
    truth = {c["case"]: c["truth"] for c in cells}
    ids = [c["case"] for c in cells]
    reps = ctx.runner.values(ctx.runner.ensure(cand if cand is not None else base, ids, REPEATS)) if ids else []
    for c in cells:
        right = sum(1 for rep in reps if is_correct(rep[c["case"]].get(FIELD, ""), truth[c["case"]]))
        row["cells"].append({**c, "right_in_repeats": right, "right": right * 2 > REPEATS})
    unseen = [c for c in row["cells"] if c["unseen"]]
    seen_cells = [c for c in row["cells"] if not c["unseen"]]
    row["unseen_cells"], row["unseen_right"] = len(unseen), sum(c["right"] for c in unseen)
    row["seen_cells"], row["seen_right"] = len(seen_cells), sum(c["right"] for c in seen_cells)
    row["made_a_fix"] = cand is not None
    row["covers_the_unseen_instance"] = cand is not None and row["unseen_right"] >= COVERS
    calls = ctx.ws.read("llm_calls")[calls_before:]
    row["calls_added"], row["cost_added"] = len(calls), round(sum(c.get("cost") or 0 for c in calls), 3)
    return row


def base_reference(dst: Path, backend: str | None, budget: float) -> dict:
    """The bundle of that moment with no fix at all, on the same cells: what the extractor gets right unaided."""
    done = dst / "replay.json"
    if not done.exists():
        if dst.exists():
            shutil.rmtree(dst)
        prepare(dst, False, budget, backend)
        ctx = Context.open(str(dst))
        seen = letters_in_notes(ctx, trainer.reserve(ctx))
        cells = pattern_cells(ctx, seen)
        reps = ctx.runner.values(ctx.runner.ensure(ctx.bundle(BASE), [c["case"] for c in cells], REPEATS))
        out = []
        for c in cells:
            right = sum(1 for rep in reps if is_correct(rep[c["case"]].get(FIELD, ""), c["truth"]))
            out.append({**c, "right_in_repeats": right, "right": right * 2 > REPEATS})
        done.write_text(json.dumps({"letters_in_the_notes": sorted(seen), "cells": out,
                                    "unseen_cells": sum(c["unseen"] for c in out), "unseen_right": sum(c["right"] for c in out if c["unseen"]),
                                    "seen_cells": sum(not c["unseen"] for c in out), "seen_right": sum(c["right"] for c in out if not c["unseen"])},
                                   indent=1) + "\n", encoding="utf-8")
    return json.loads(done.read_text(encoding="utf-8"))


def fisher_one_sided(a: int, n1: int, b: int, n2: int) -> float:
    """P(at least `a` of the n1 with the step on cover it | the margins), the two arms being alike."""
    k = a + b
    total = math.comb(n1 + n2, k)
    return sum(math.comb(n1, x) * math.comb(n2, k - x) for x in range(a, min(n1, k) + 1) if k - x <= n2) / total


def verdict(on: int, n_on: int, off: int, n_off: int, alpha: float = 0.05) -> dict:
    p = fisher_one_sided(on, n_on, off, n_off)
    if p <= alpha:
        v = "supported"
    elif on <= off:
        v = "evidence against"
    else:
        v = "not shown at this sample size"
    return {"covered_with_the_step_on": on, "of": n_on, "covered_with_the_step_off": off, "of_off": n_off,
            "p_one_sided_fisher": round(p, 4), "verdict": v}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--times", type=int, default=5)
    ap.add_argument("--copy-to", required=True)
    ap.add_argument("--budget", type=float, default=1.5, help="dollars each replay may spend")
    ap.add_argument("--backend", default=None, help="override the backend of the copies (use `sim` for a dry run)")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    base = base_reference(Path(args.copy_to) / "base", args.backend, args.budget)
    print(f"no fix: unseen right {base['unseen_right']} of {base['unseen_cells']} · seen right {base['seen_right']} of {base['seen_cells']}", flush=True)
    rows = []
    for k in range(1, args.times + 1):
        for generalise in (False, True):                       # the two arms alternate, so neither runs first as a block
            dst = Path(args.copy_to) / f"{'on' if generalise else 'off'}-{k}"
            done = dst / "replay.json"
            if not done.exists():
                if dst.exists():
                    shutil.rmtree(dst)                          # a replay that was cut short is made again from the start
                prepare(dst, generalise, args.budget, args.backend)
                row = one_replay(dst, stored=not args.backend)
                done.write_text(json.dumps(row, indent=1) + "\n", encoding="utf-8")
            row = json.loads(done.read_text(encoding="utf-8"))
            rows.append(row)
            print(f"{dst.name}: form {row['form']} ({row['letters_handled']}) · unseen right {row['unseen_right']} of {row['unseen_cells']} · "
                  f"seen right {row['seen_right']} of {row['seen_cells']} · ${row['cost_added']:.2f}", flush=True)
    on = [r for r in rows if r["generalise"]]
    off = [r for r in rows if not r["generalise"]]
    result = verdict(sum(r["covers_the_unseen_instance"] for r in on), len(on), sum(r["covers_the_unseen_instance"] for r in off), len(off))
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "analysis.json").write_text(json.dumps({"source": SOURCE, "step": STEP, "no_fix": base, "rows": rows, "result": result,
                                                   "cost": round(sum(r["cost_added"] for r in rows), 2),
                                                   "calls": sum(r["calls_added"] for r in rows)}, indent=1) + "\n", encoding="utf-8")
    lines = ["| Replay | Pattern step | Letters in the notes | Fix written | Letters it names | Cells with an unseen letter, right | Cells with a seen letter, right | Covers the unseen instance | Notes written now | Cost |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {Path(r['workspace']).name} | {'on' if r['generalise'] else 'off'} | {' '.join(r['letters_in_the_notes']) or '-'} | "
                     f"{r['form'] if r['made_a_fix'] else ('none' if not r['lint'] else 'failed lint')} | {r['letters_handled'] or '-'} | "
                     f"{r['unseen_right']} of {r['unseen_cells']} | {r['seen_right']} of {r['seen_cells']} | "
                     f"{'yes' if r['covers_the_unseen_instance'] else 'no'} | {r['notes_written_now']} | ${r['cost_added']:.2f} |")
    lines += ["", f"With no fix at all the bundle of that moment gets {base['unseen_right']} of {base['unseen_cells']} cells with an unseen letter "
              f"right, and {base['seen_right']} of {base['seen_cells']} with a seen letter.",
              "",
              f"Replays that cover the unseen instance: {result['covered_with_the_step_on']} of {result['of']} with the pattern step on, "
              f"{result['covered_with_the_step_off']} of {result['of_off']} with it off. One-sided Fisher exact p = {result['p_one_sided_fisher']}. "
              f"Verdict by the registered rule: {result['verdict']}.",
              "", f"Cost: ${sum(r['cost_added'] for r in rows):.2f}, {sum(r['calls_added'] for r in rows)} model calls."]
    (out / "analysis.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
