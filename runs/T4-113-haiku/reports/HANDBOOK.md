# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

6 live items, 0 retired.

## What we know about the data

### K-0002 · candidate

**Applies when:** You are about to write exceptions for the few site_code, technician_id or fault_code cells that disagree with their key's mapping.

Key-to-code consistency is 97% for fault_class to fault_code (58 of 60), 90% for technician_name to technician_id (54 of 60) and 85% for site_name to site_code (50 of 59). The cases that disagree mostly carry another key's majority code: Aldgate gets S-2236 (Dunmore's code), and three technicians get T-193 (Yusuf Demir's code). They are best treated as label noise, not as a second rule. Do not chase them.

*General form:* When a key-to-code mapping holds for most cases and the minority values are other keys' codes, treat the minority as swapped or noisy labels, not as conditions to model.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `mapping`: 50 of 59 cases agree with their key's majority over 8 keys (85%, need 80%)
- evidence: E-0002

### K-0004 · candidate

**Applies when:** You are working on the 11 remaining priority errors.

All 60 priority labels are P1, P2 or P3 (17, 17 and 26), and none is printed in that form. Every label is derived, from a Priority word or from a response window, under the E-0001 rule. The 11 remaining errors are all label_not_in_docs. Compare them with the cases the rule gets right before adding a fallback, because they may be documents with neither a priority word nor a response window.

*General form:* When a field's labels are never printed in their own form, every label is derived. Find which source of the derivation is missing in the failing cases before widening the rule.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 90%)
- evidence: E-0001

## What we know about the extractor

### K-0005 · candidate

**Applies when:** You are fixing warranty errors where the extractor returns empty but the label is NO.

13 of the 30 warranty errors are "NO" labels with direct support where the extractor answers empty with how=not_found. In the c0008 and c0057 transcripts it reports "No Warranty line". The negative seems to be printed in a wording the card does not name. The extractor does not treat that wording as an answer, and it does not fill in NO on its own. This rests on two transcripts. If no shared phrase is found in those documents, the support class is suspect.

*General form:* A small extractor looks only for the labelled line the instruction names. When a negative value is written in other words, it returns empty rather than the negative label, unless the card lists those wordings.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `support_rate`: 72% of labels are direct (claim: >= 70%)
- evidence: E-0001

## Which fixes work

### K-0001 · candidate

**Applies when:** A field's label never appears in the documents, and you suspect a printed name or category determines it.

Learn a conditional mapping from the printed key, used only when no code is printed. This fixed site_code, technician_id and fault_code in one move: 168 cells right, 0 broken, +54 on unseen cases. The mapping was written from 12 noted cases per field but reached every cell with the same key, so it generalised beyond the notes. Measure the key's consistency with a crosstab first. Keys at 85–97% loaded and gained, so a residue of that size does not block the fix.

*General form:* When an absent identifier is fixed by a visible key, recover it with a mapping from that key that applies only when the identifier is silent. Do not ask the extractor to infer it. Measure the key's consistency first. A key around 85% or better was enough here, and one mapping covered every case sharing the key, not only the inspected ones.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0002

### K-0006 · failed

**Applies when:** A field's label differs from the printed value in one consistent direction (for example, a dropped leading zero) for one key value, while the printed value is the same everywhere.

Count the shape of the labels per key with a crosstab. If one key holds the convention in most of its cases, write a keyed memory rule for that key and not a general rule. Leave the minority alone unless something visible explains them, and check the held-back cases for a separating trait before you rely on the rule. (Written with E-0003: rejected, +0.5 cells; target gain +0.5 cells is below the threshold 2.0 (noise ±0.5 cells).)

*General form:* A field's label drops a leading character from the printed value for one key value only. Write a keyed rule for that key and leave the exceptions alone.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- evidence: E-0003

## How the trainer should work

### K-0003 · candidate

**Applies when:** You are writing the predicted-fixed number for a proposal.

Predictions were far below the results. E-0001 predicted 150 and measured 236. E-0002 predicted 30 and measured 168. That is a mean of −112 cells over 2 runs. The gap in E-0002 came from counting only the noted cases when the fix acted on every cell with the same mechanism: 3 fields × about 56 cells. Only 2 runs so far, so the size of the bias is uncertain, but the direction is consistent.

*General form:* When a fix acts on a mechanism rather than on named cases, predict from the number of cells that share the mechanism, not from the number of cases you inspected. Lowering a forecast for caution compounds the error.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -112.0 cells over 2 experiments (claim <= -50.0)
- evidence: E-0001, E-0002

