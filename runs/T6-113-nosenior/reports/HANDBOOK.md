# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

2 live items, 0 retired.

## Which fixes work

### K-0001 · candidate

**Applies when:** A field's value is missing from the documents, but a different printed field reliably determines it in the training labels, and the card forbids inferring it.

Use a name-keyed mapping with the `if_silent` form, and rewrite the card so the extractor may copy the memory-supplied value and otherwise leaves the field empty. Check with crosstab first, and let the gate test it on held-back cases. (Written with E-0002: accepted, +110.0 cells.)

*General form:* When a field is absent from the documents but a printed key determines it in the labels, map from the key with a conditional memory entry, and make the card allow the mapped value.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- evidence: E-0002

### K-0002 · candidate

**Applies when:** A code field is empty in every case because the documents never print it, but another printed field (a category) predicts the code consistently in the labels.

Replace the card rule that forbids derivation with a memory-supplied default applied only when the code is silent, and let the gate test it on held-back cases before trusting it. (Written with E-0003: accepted, +58.0 cells.)

*General form:* When a field's value is absent from the documents but a printed category determines it in the labels, add a silent-only mapping from that category and rewrite the card so the extractor copies a supplied value and otherwise leaves the field empty.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- evidence: E-0003

