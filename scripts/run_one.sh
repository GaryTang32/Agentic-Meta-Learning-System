#!/bin/bash
# One run of a registered test, from the creation of its workspace to the locked test.
#
#   scripts/run_one.sh WORKSPACE DATA RUNSEED ROUNDS STEPS BUDGET [options for amls init ...]
#
# Used by the tests registered in docs/prereg/T5.md and T6.md. The options name what the run differs in, for example
#   --model trainer=haiku --no-senior
#   --model trainer=haiku --kb-from runs/T-106-cold
#
# Safe to run again. A run that already has its locked test is left alone. A run that was cut short (a usage limit,
# a time limit on the shell) continues from its records up to the registered round and then takes the test.
# INIT_ONLY=1 makes the workspace and runs nothing.
cd "$(dirname "$0")/.." || exit 1
export PYTHONUNBUFFERED=1
WS=$1; DATA=$2; RUNSEED=$3; ROUNDS=$4; STEPS=$5; BUDGET=$6; shift 6

if [ ! -d "$WS" ]; then
  amls init --problem "$DATA" --workspace "$WS" --backend claude-cli --budget "$BUDGET" --concurrency 6 --kb on --flow full \
    --seed "$RUNSEED" --steps "$STEPS" "$@" > /dev/null || exit 1
fi
if [ -n "$INIT_ONLY" ]; then echo "$WS: created"; exit 0; fi

LEFT=$(python3 - "$WS" "$ROUNDS" <<'PY'
import json, pathlib, sys
ws, rounds = pathlib.Path(sys.argv[1]), int(sys.argv[2])
tests = ws / "log" / "tests.jsonl"
if tests.exists() and tests.read_text().strip():
    print("done")
else:
    f = ws / "state" / "round.json"
    st = json.loads(f.read_text()) if f.exists() else {"n": 0, "open": False}
    print(rounds - st["n"] + (1 if st.get("open") else 0))
PY
)
if [ "$LEFT" = "done" ]; then echo "$WS: already finished"; exit 0; fi
if [ "$LEFT" -le 0 ]; then amls test --workspace "$WS" >> "$WS.log" 2>&1
else amls run --workspace "$WS" --rounds "$LEFT" --test >> "$WS.log" 2>&1; fi
CODE=$?
echo "$WS: exit code $CODE"
exit $CODE
