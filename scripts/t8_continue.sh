#!/bin/bash
# Runs of the registered test T8 (docs/prereg/T8.md): a run that stopped is continued with the stop check on.
#
#   scripts/t8_continue.sh ROUNDS BUDGET SOURCE WORKSPACE
#
# The first time, WORKSPACE is made as a copy of the finished run SOURCE, with two changes: the line `review = true` is
# added to `[moves.stop]` in its flow file, so the senior reviews a stop before code honours it, and its spending cap
# is set to BUDGET, because the run it continues has spent part of its own. The copy then runs on until round ROUNDS
# or until a round makes no proposal, and takes the locked test again, which is counted as its second use.
# The records of SOURCE are not touched.
#
# Safe to run again: a copy that was cut short continues from its records.
cd "$(dirname "$0")/.." || exit 1
export PYTHONUNBUFFERED=1
ROUNDS=$1; BUDGET=$2; SRC=$3; WS=$4

if [ ! -d "$WS" ]; then
  [ -s "$SRC/log/tests.jsonl" ] || { echo "$SRC is not a finished run"; exit 1; }
  cp -r "$SRC" "$WS" || exit 1
  python3 scripts/t8_setup.py "$WS" "$BUDGET" "$SRC" || exit 1
fi
if [ -n "$INIT_ONLY" ]; then echo "$WS: created"; exit 0; fi

LEFT=$(python3 scripts/t8_setup.py --left "$WS" "$ROUNDS")
if [ "$LEFT" = "done" ]; then echo "$WS: already finished"; exit 0; fi
if [ "$LEFT" -le 0 ]; then amls test --workspace "$WS" >> "$WS.log" 2>&1
else amls run --workspace "$WS" --rounds "$LEFT" --test >> "$WS.log" 2>&1; fi
CODE=$?
echo "$WS: exit code $CODE"
exit $CODE
