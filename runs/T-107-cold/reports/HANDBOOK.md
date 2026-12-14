# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

6 live items, 1 retired.

## What we know about the data

### K-0003 · candidate

**Applies when:** The extractor's asset tag matches the printed tag but the label has one digit fewer.

The dropped leading zero is keyed by site. Inverloch Distillery labels are 10 of 10 four-digit and Kirkstead Sawmill 6 of 8. Fenwick, Birchfield, Hollins, Eskdale and Dunmore labels are always five-digit, and Northgate is mostly five-digit. Manufacturer and fault_class sit at chance on shape. A separate group of 4 labels (c0065, c0079, c0082, c0103) appears in no document and is not a stripped form of the printed tag. These are suspect labels, so no rule should be written for them.

*General form:* An identifier's padding convention can belong to the issuing location, not to the dataset as a whole. Crosstab label shape, not label value, against each printed key. Treat labels that match no document and no shape transform as noise.

- used in 3 experiments, 2 passed the gate
- shown 3 times, opened 0 times
- check `label_regex`: 60 of 60 labels match (100%, need 95%)
- evidence: E-0001, E-0003, E-0005

### K-0004 · disputed

**Applies when:** You are about to treat priority as underivable because no printed key maps to it.

priority is derived from printed text, even though code classes 60 of 60 labels as unexplained. "Priority: Urgent/High/Normal" maps to P1/P2/P3. "Response required within N hours" gives 2h→P1, 4h→P1, 24h→P2 and 48h→P3, read from the live order only. In E-0003 this card rule gained +29 priority cells and +11 on unseen cases. A rival explanation is a hidden per-site rule, but it is ruled out because the 24h and 48h windows label consistently across sites. c0046 (4h labelled P2) is a suspect label. 8h has never been seen in a live order.

*General form:* The "not in documents" support class only means the label is not copied verbatim. A small vocabulary of printed words or numeric thresholds can still determine it. When crosstabs against other fields sit at chance, search the documents for the field's own wording before concluding it cannot be derived.

- used in 0 experiments, 0 passed the gate, found false 1 time(s) (E-0003)
- shown 3 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 90%)
- evidence: E-0001, E-0003

## Which fixes work

### K-0001 · candidate

**Applies when:** A field's value is never printed and comes back empty, while a name or class that is printed in every case might determine it.

site_code, fault_code and technician_id were never printed. Each was keyed by a printed field: site_name gave 93% consistency over 8 keys, fault_class 90% over 6, technician_name 90% over 8. One learn_mapping per field with when="always", plus a card step telling the extractor to copy the memory value, fixed 167 cells and broke 1 (E-0002). The 6 to 10% of minority labels per key were left unfitted. This rests on one experiment covering 3 fields.

*General form:* When a value is absent from the documents but a printed key predicts it with 90% consistency or more, a learned key-to-value table plus an explicit "copy the stored value" instruction fixes nearly every empty answer. Leave the minority labels for each key unfitted.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- check `mapping`: 56 of 60 cases agree with their key's majority over 8 keys (93%, need 80%)
- evidence: E-0002

### K-0007 · candidate

**Applies when:** You are deciding whether to add a format rule for one more key value whose shape consistency is below 100%.

Two keyed zero-drop rules have been measured, and both were accepted. On the 100% key (Inverloch, E-0003) 4 of 4 named cells were turned right. On the 75% key (Kirkstead, E-0005) 2 of 5 named cells were turned right, total gain was +4.5, and none of the predicted 2 breaks happened. A key at 75% consistency still paid off, but its yield on the named cells was about 40%, not the 100% assumed. The evidence is 2 trials, so this is a thin result.

*General form:* A keyed format rule on a key at roughly 75% consistency can clear the gate, but expect it to fix only about half of the cells it names. Predict the net as (named cells × 0.5) minus the minority cells, and stop adding keys once that expected net falls under the gate threshold.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0003, E-0005

## How to generalise

### K-0002 · candidate

**Applies when:** You are deciding whether a key-to-value mapping learned from training labels will hold on cases it was not built from.

The three mappings in E-0002 were built only from training labels. They recovered 57 of 58 unseen error cells. The format rules in E-0001 recovered 80 of 186 unseen error cells. Both results come from one experiment each, on different error pools.

*General form:* A mapping keyed on a printed field with 90% or more consistency carried over to held-out cases almost completely (about 98%). Prose format rules carried over far less (about 43%). Treat a high-consistency mapping as low risk on unseen data.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0002, E-0001

## How the trainer should work

### K-0005 · candidate

**Applies when:** You are writing the predicted fixed and broken counts for an experiment.

Across 4 experiments, predicted minus measured fixes averages -59.5 cells. The errors run in two directions:
- Broad card rules ran low, because they also fixed cells the trainer had not named: E-0003 predicted 14 and measured 36.
- A narrow keyed rule ran high: E-0005 predicted 5 and measured 3.
- Breaks were overpredicted: 2+1 predicted against 2+0 measured.

*General form:* Predict scope separately. A rule phrased as a general instruction fixes every cell that shares the pattern, including unnamed ones, so count those cells. A rule keyed to a minority subgroup fixes fewer than the cells it names.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -59.5 cells over 4 experiments (claim <= -1.0)
- evidence: E-0001, E-0002, E-0003, E-0005

## Retired (kept so a failed idea is not re-learned)

- K-0006 (fixing): Write a keyed rule only for the keys with 100% consistency. Do not write a global stripping tool. (Written with E-0003: accep …[truncated] — *E-0005 contradicts its "100%-consistent keys only" rule. A key at 75% consistency was accepted with 0 breaks. The measured rates are folded into K-0007.*

