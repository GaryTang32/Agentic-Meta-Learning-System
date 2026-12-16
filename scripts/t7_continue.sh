#!/bin/bash
# Runs of the registered test T7 (docs/prereg/T7.md): a run that stopped is made to go on.
#
#   scripts/t7_continue.sh ROUNDS BUDGET SOURCE WORKSPACE
#
# The first time, WORKSPACE is made as a copy of the finished run SOURCE, with two changes: the move `stop` is switched
# off in its flow file, and its spending cap is set to BUDGET, because the run it continues has spent part of its own.
# The copy then runs on until round ROUNDS and takes the locked test again, which is counted as its second use.
# The records of SOURCE are not touched.
#
# Safe to run again: a copy that was cut short continues from its records.
cd "$(dirname "$0")/.." || exit 1
export PYTHONUNBUFFERED=1
ROUNDS=$1; BUDGET=$2; SRC=$3; WS=$4

if [ ! -d "$WS" ]; then
  [ -s "$SRC/log/tests.jsonl" ] || { echo "$SRC is not a finished run"; exit 1; }
  cp -r "$SRC" "$WS" || exit 1
  python3 - "$WS" "$BUDGET" "$SRC" <<'PY' || exit 1
import json, pathlib, sys
ws, budget, src = pathlib.Path(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
flow = ws / "flow.toml"
text = flow.read_text(encoding="utf-8")
at = text.index("[moves.stop]")
line = text.index("enabled = true", at)
assert "[" not in text[at + 1:line], "the stop move is not switched on in this flow file"
flow.write_text(text[:line] + "enabled = false" + text[line + len("enabled = true"):], encoding="utf-8")
cfg = json.loads((ws / "config.json").read_text(encoding="utf-8"))
st = json.loads((ws / "state" / "round.json").read_text(encoding="utf-8"))
cfg["continued_from"] = {"run": src, "rounds_made": st["n"], "budget_usd": cfg["budget_usd"],
                         "tests_taken": sum(1 for _ in (ws / "log" / "tests.jsonl").open(encoding="utf-8"))}
cfg["budget_usd"] = budget
(ws / "config.json").write_text(json.dumps(cfg, indent=1) + "\n", encoding="utf-8")
PY
fi
if [ -n "$INIT_ONLY" ]; then echo "$WS: created"; exit 0; fi

LEFT=$(python3 - "$WS" "$ROUNDS" <<'PY'
import json, pathlib, sys
ws, rounds = pathlib.Path(sys.argv[1]), int(sys.argv[2])
cfg = json.loads((ws / "config.json").read_text(encoding="utf-8"))
tests = sum(1 for line in (ws / "log" / "tests.jsonl").open(encoding="utf-8") if line.strip())
if tests > cfg["continued_from"]["tests_taken"]:
    print("done")
else:
    st = json.loads((ws / "state" / "round.json").read_text(encoding="utf-8"))
    print(rounds - st["n"] + (1 if st.get("open") else 0))
PY
)
if [ "$LEFT" = "done" ]; then echo "$WS: already finished"; exit 0; fi
if [ "$LEFT" -le 0 ]; then amls test --workspace "$WS" >> "$WS.log" 2>&1
else amls run --workspace "$WS" --rounds "$LEFT" --test >> "$WS.log" 2>&1; fi
CODE=$?
echo "$WS: exit code $CODE"
exit $CODE
