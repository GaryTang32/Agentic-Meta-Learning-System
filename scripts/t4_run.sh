#!/bin/bash
# Runs of the registered test T4 (docs/prereg/T4.md): the weaker trainer, for more rounds. The runs named are started together.
#
#   scripts/t4_run.sh ROUNDS STEPS BUDGET SEED [SEED ...]
#
# SEED is a data seed of the work-orders problem (data/workorders-SEED, run runs/T4-SEED-haiku), or the word "dev" for
# the pilot on the development instance (data/workorders-dev, run runs/T4-pilot-haiku).
#
# Safe to run again. A run that already has its locked test is left alone. A run that was cut short (a usage limit,
# a time limit on the shell) continues from its records up to the registered round and then takes the test.
cd "$(dirname "$0")/.." || exit 1
export PYTHONUNBUFFERED=1
ROUNDS=$1; STEPS=$2; BUDGET=$3; shift 3

one() {
  local SEED=$1 DATA WS RUNSEED
  if [ "$SEED" = "dev" ]; then DATA=data/workorders-dev; WS=runs/T4-pilot-haiku; RUNSEED=100
  else DATA=data/workorders-$SEED; WS=runs/T4-$SEED-haiku; RUNSEED=$SEED; fi
  if [ ! -d "$WS" ]; then
    amls init --problem "$DATA" --workspace "$WS" --backend claude-cli --budget "$BUDGET" --concurrency 6 --kb on --flow full \
      --seed "$RUNSEED" --steps "$STEPS" --model trainer=haiku > /dev/null || return 1
  fi
  if [ -n "$INIT_ONLY" ]; then echo "$WS: created"; return 0; fi    # INIT_ONLY=1 makes the workspaces and runs nothing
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

for SEED in "$@"; do one "$SEED" & done
wait
echo "runs $* finished"
