#!/bin/bash
# One pair of the registered test T1 (docs/prereg/T1.md): the cold and the warm run on one data seed, started together.
#
#   scripts/t1_run_pair.sh DATA_SEED ROUNDS STEPS BUDGET [SOURCE_RUN]
#
# Safe to run again. A run that already has its locked test is left alone. A run that was cut short (a usage limit,
# a time limit on the shell) continues from its records up to the registered round and then takes the test.
cd "$(dirname "$0")/.." || exit 1
export PYTHONUNBUFFERED=1
SEED=$1; ROUNDS=$2; STEPS=$3; BUDGET=$4; SOURCE=${5:-runs/G3-medium}
DATA=data/workorders-$SEED
COMMON="--problem $DATA --backend claude-cli --budget $BUDGET --concurrency 6 --kb on --flow full --seed $SEED --steps $STEPS"

one() {
  local WS=$1; shift
  if [ ! -d "$WS" ]; then amls init $COMMON --workspace "$WS" "$@" > /dev/null || return 1; fi
  local LEFT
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
  if [ "$LEFT" = "done" ]; then echo "$WS: already finished"; return 0; fi
  if [ "$LEFT" -le 0 ]; then amls test --workspace "$WS" >> "$WS.log" 2>&1
  else amls run --workspace "$WS" --rounds "$LEFT" --test >> "$WS.log" 2>&1; fi
  echo "$WS: exit code $?"
}

one "runs/T-$SEED-cold" &
one "runs/T-$SEED-warm" --kb-from "$SOURCE" &
wait
echo "pair $SEED finished"
