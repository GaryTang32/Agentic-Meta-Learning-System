"""What a fix written for the pattern would have been worth. No model is called.

Every finished run on the noisy invoices problem ended with a tool that corrects letters printed for digits in the
invoice number. Each trainer wrote it for the letters it had seen in its notes. This script takes the stored
answers of each shipped bundle and applies, on top of them, the same kind of tool written for the whole pattern:
every letter that is commonly printed for a digit, inside a value that is otherwise digits. It then counts what
changes, against the labels and against the sealed truth.

It is a counterfactual worked out by hand after the runs, not something the system learned. It answers one
question: how much was left on the table by listing instances.

    python scripts/whatif_general_fix.py            prints the table and writes docs/results/generalise/whatif.{json,md}
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from amls import audit                      # noqa: E402
from amls.context import Context           # noqa: E402
from amls.scoring import is_correct        # noqa: E402
from amls.trainer import reserve           # noqa: E402
from amls.util import read_jsonl           # noqa: E402

RUNS = ["N-low", "N-medium", "N-high", "N2-low", "N2-medium", "N2-high", "G-medium", "G2-medium", "G3-medium"]
FIELD = "invoice_number"
# Letters commonly printed for digits. The class, not the instances of any one run.
LOOKALIKE = {"O": "0", "o": "0", "Q": "0", "D": "0", "l": "1", "I": "1", "i": "1", "|": "1", "Z": "2", "z": "2",
             "S": "5", "s": "5", "G": "6", "b": "6", "B": "8", "g": "9", "q": "9"}


def general_tool(value: str) -> str:
    """The pattern, with its guard: an optional prefix, then a body that is mostly digits and whose other
    characters are all letters that look like digits. Anything else is returned unchanged."""
    m = re.match(r"^([A-Za-z]{2,5}-)?(\S{4,})$", value.strip())
    if not m:
        return value
    body = m.group(2)
    digits = sum(c.isdigit() for c in body)
    if digits == len(body) or digits < 3 or digits < 0.6 * len(body) or any(not c.isdigit() and c not in LOOKALIKE for c in body):
        return value
    return (m.group(1) or "") + "".join(LOOKALIKE.get(c, c) for c in body)


def shipped_fix(champ) -> tuple[str, str]:
    """(form, letters it handles) of the shipped bundle's own fix for this pattern: a tool, read from its code, or
    a rule in the field's card, read from the sentences that speak of letters. ("none", "") when there is neither."""
    for t in champ.d.get("tools", {}).values():
        if t.get("field") == FIELD and t.get("kind") == "post":
            code = t.get("code", "")
            letters = ({c for c in re.findall(r"['\"]([A-Za-z|])['\"]\s*[:,]\s*['\"]\d['\"]", code)}
                       | {c for c in re.findall(r"replace\(\s*['\"]([A-Za-z|])['\"]", code)})
            if letters:
                return "tool", "".join(sorted(letters))
    card = " ".join(str(v) for v in (champ.d.get("cards", {}).get(FIELD) or {}).values())
    letters = set()
    for sentence in re.split(r"(?<=[.!?])\s+", card):
        if re.search(r"letter|lookalike", sentence, re.I):
            letters |= {c for c in re.findall(r"(?<![A-Za-z0-9-])([A-Za-z|])(?![A-Za-z0-9-])", sentence) if c in LOOKALIKE}
    return ("card rule", "".join(sorted(letters))) if letters else ("none", "")


def one(run: str) -> dict | None:
    path = ROOT / "runs" / run
    if not path.exists():
        return None
    ctx = Context.open(str(path))
    ds, champ = ctx.ds, ctx.champion()
    truth = {r["case_id"]: r["cells"] for r in read_jsonl(Path(ds.root) / "sealed" / "truth.jsonl")}
    form, letters = shipped_fix(champ)
    out = {"run": run, "problem": ds.name, "shipped": champ.version, "form_of_the_shipped_fix": form, "letters_it_names": letters, "splits": {}}
    h, mk = champ.content_hash(), ctx.llm.models["extractor"]
    held = reserve(ctx)                     # training cases no step ever showed the trainer
    out["changed_training_cases_the_trainer_was_shown"] = 0
    for split in ("train", "val", "test"):
        ids = ds.splits[split]
        recs = [ctx.runner.cache.get((h, mk, c, 0)) for c in ids]
        if any(r is None for r in recs):
            continue
        row = {"cases": len(ids), "changed": 0, "right_before_label": 0, "right_after_label": 0, "right_before_truth": 0,
               "right_after_truth": 0, "broken_label": 0, "broken_truth": 0, "instances": {}}
        for c, rec in zip(ids, recs):
            before = rec["values"].get(FIELD, "")
            after = general_tool(before)
            lab, tru = ds.labels(c).get(FIELD, ""), truth[c][FIELD]["truth"]
            row["right_before_label"] += is_correct(before, lab)
            row["right_after_label"] += is_correct(after, lab)
            row["right_before_truth"] += is_correct(before, tru)
            row["right_after_truth"] += is_correct(after, tru)
            if after != before:
                row["changed"] += 1
                out["changed_training_cases_the_trainer_was_shown"] += split == "train" and c not in held
                row["broken_label"] += is_correct(before, lab) and not is_correct(after, lab)
                row["broken_truth"] += is_correct(before, tru) and not is_correct(after, tru)
                for p, inst in audit.diff_patterns(after, before):
                    for piece in [x for x in inst.split(", ") if x and p == "letter_for_digit"]:
                        row["instances"][piece] = row["instances"].get(piece, 0) + 1
        out["splits"][split] = row
    return out


def main() -> None:
    rows = [r for r in (one(run) for run in RUNS) if r]
    out_dir = ROOT / "docs" / "results" / "generalise"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "whatif.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    head = ["Run", "The shipped fix", "Split", "Cases", "Answers the general tool changes", "Instances it corrects",
            "Right against the truth, before → after", "Right against the labels, before → after", "Right answers it breaks"]
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    total = {"changed": 0, "gain_truth": 0, "gain_label": 0, "broken": 0}
    for r in rows:
        for split, s in r["splits"].items():
            inst = ", ".join(f"{k} ×{v}" for k, v in sorted(s["instances"].items())) or "-"
            fix = "none" if r["form_of_the_shipped_fix"] == "none" else f"{r['form_of_the_shipped_fix']}: {' '.join(r['letters_it_names'])}"
            lines.append(f"| {r['run']} | {fix} | {split} | {s['cases']} | {s['changed']} | {inst} | "
                         f"{s['right_before_truth']} → {s['right_after_truth']} | {s['right_before_label']} → {s['right_after_label']} | "
                         f"{s['broken_truth']} |")
            total["changed"] += s["changed"]
            total["gain_truth"] += s["right_after_truth"] - s["right_before_truth"]
            total["gain_label"] += s["right_after_label"] - s["right_before_label"]
            total["broken"] += s["broken_truth"]
    text = "\n".join(lines) + (f"\n\nAll runs and splits together: {total['changed']} answers changed, {total['gain_truth']:+d} cells right against the "
                               f"truth, {total['gain_label']:+d} against the labels, {total['broken']} right answers broken.\n")
    (out_dir / "whatif.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
