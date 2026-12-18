# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

2 live items, 0 retired.

## Which fixes work

### K-0001 · candidate

**Applies when:** A field is empty in every training case, its labels are not printed in the documents, and a printed field is a consistent key for it. Its card edit also breaks an unrelated field in the same call.

Use learn_mapping keyed on the printed field with when="always", and rewrite the card so it checks that mapping before returning empty. If the edit breaks another field, split the target field into its own group rather than weakening the card. Leave keys with one case alone. (Written with E-0003: accepted, +47.0 cells.)

*General form:* A field whose label is a lookup from a printed key is blank on every case, so write a keyed mapping from the key and let the card consult it. If a card edit disturbs an unrelated field in the shared call, move the field into its own group. Keys with fewer than two agreeing cases get no entry.

- used in 1 experiments, 1 passed the gate
- shown 1 times, opened 0 times
- evidence: E-0003

### K-0002 · candidate

**Applies when:** A field is blank in nearly every case because its value is a code that is not printed, but a printed field (a name or a class) recurs with a stable code across training cases. The check then shows one wrong code for a name.

Write a memory entry keyed on the printed field, only for keys with at least two agreeing training cases. Keep the card's worked examples. Put the target fields in their own group so they cannot disturb other fields. (Written with E-0004: accepted, +59.0 cells.)

*General form:* When a code is absent from the documents but a printed key recurs with a stable code, map the key to the code. Map only keys with agreeing support. Keep existing worked examples and isolate the fields you change.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- evidence: E-0004

