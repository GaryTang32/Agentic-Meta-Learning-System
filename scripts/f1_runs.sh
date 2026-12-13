#!/bin/bash
# The five runs of docs/prereg/F1.md: the six fixes on fresh real runs, one per problem family.
#
#   scripts/f1_runs.sh
#
# Safe to run again. A run that already has its locked test is left alone. A run that was cut short (a usage limit,
# a time limit on the shell) continues from its records. Runs 1 and 2 go together; runs 3 to 5 follow one at a time,
# and none is started once the total spent is at or over the ceiling.
cd "$(dirname "$0")/.." || exit 1
export PYTHONUNBUFFERED=1
CEILING=14

spent() {
  python3 - <<'PY'
import glob, json
total = 0.0
for f in glob.glob("runs/F-*/log/llm_calls.jsonl"):
    for line in open(f):
        if line.strip():
            total += json.loads(line).get("cost") or 0
print(f"{total:.2f}")
PY
}

# one WORKSPACE ROUNDS init-options...
one() {
  local WS=$1 ROUNDS=$2; shift 2
  if [ ! -d "$WS" ]; then
    amls init --workspace "$WS" --backend claude-cli --kb on --flow full "$@" > /dev/null || return 1
  fi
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

# The same, unless the ceiling is reached and the run has not been started.
guarded() {
  local WS=$1
  if [ ! -d "$WS" ] && python3 -c "import sys; sys.exit(0 if float('$(spent)') >= $CEILING else 1)"; then
    echo "$WS: not started, \$$(spent) spent of a ceiling of \$$CEILING"; return 0
  fi
  one "$@"
}

one runs/F-invoices-medium 3 --problem data/invoices-medium --budget 7 --concurrency 8 --seed 1 --steps 3 \
    --kb-from runs/A-quotes --approve-key vendor_name &
one runs/F-workorders-dev 5 --problem data/workorders-dev --budget 10 --concurrency 6 --seed 1 --steps 2 &
wait
guarded runs/F-shipments 3 --problem data/shipments --budget 4 --concurrency 8 --seed 2 --steps 3 --kb-from runs/A-quotes
guarded runs/F-claims 3 --problem data/claims --budget 4 --concurrency 8 --seed 1 --steps 3 --kb-from runs/A-quotes
guarded runs/F-quotes 3 --problem data/quotes --budget 10 --concurrency 9 --seed 1 --steps 4
echo "F1 finished, \$$(spent) spent"
