# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

12 live items, 0 retired.

## What we know about the data

### K-0003 · candidate

**Applies when:** asset_tag disagrees with the label only by a leading zero, or you are writing a format rule for asset_tag.

Documents print the asset tag zero-padded to five digits ("AT-04264", c0005). 20 of 60 labels drop the zero after the hyphen, and the site decides which. In the shape crosstab, Hollins Feed Mill is 10 of 11 unpadded, Kirkstead Sawmill 9 of 10, and the other sites with n≥3 have 38 of 38 padded. A keyed rule on those two sites fixed 20 cells and broke 1 (E-0004). The plain value crosstab shows 9–33% because tags are unique, so only the shape view reveals the key.

*General form:* A format convention can hold for one group of records and not another. When the values themselves are unique, it shows only when label shapes are crosstabbed against the key.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `label_regex`: 20 of 60 labels match (33%, need 30%)
- evidence: E-0004

### K-0004 · disputed

**Applies when:** You are attempting priority and need to know which printed Priority word or response window maps to which code, and how firm each row is.

No priority label is printed literally, so code classes 60 of 60 as unexplained. The code is still derivable from the live (non-SUPERSEDED) order. The Priority word maps High→P2, Normal→P3, Urgent→P1 (14 of 14). The response window maps 72h→P3 (2/2) and 2h→P1 (1/1). This fixed 48 cells in E-0003. Two rows are weaker. 8h→P2 holds in only 4 of 6 live cases (c0029 is P1, c0077 is P3; E-0005). 4h→P1 is 2 of 2 and has never been tested.

*General form:* A field whose labels are never printed may still follow from a fixed mapping of a printed word or deadline. Rate each row of such a mapping on its own tally, because the rows differ in how firmly they hold.

- used in 1 experiments, 0 passed the gate, found false 1 time(s) (E-0003)
- shown 3 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 95%)
- evidence: E-0003, E-0005

## Which fixes work

### K-0001 · candidate

**Applies when:** A field's labels are never printed, the extractor returns empty, and you are deciding whether a learned lookup on another visible field will fill it.

In E-0002, three unprinted code fields (site_code, technician_id, fault_code) were filled by learn_mapping from a printed key. The cards were rewritten to say "not printed, use the memory entry, else empty" and to read the key from the active order. The result was +160 cells with 0 broken. With only_unexplained, the key's majority label covered 86–88% of cases. What remains is minority labels and keys skipped for having fewer than two agreeing cases. Not every unprinted field has such a key: priority (60/60 unexplained) gets only 38–57% consistency from fault_class. The claim that a break in an untouched field is noise rests on one experiment only.

*General form:* When a field is never printed, run a crosstab against each visible field before mapping. A key whose majority label covers about 85% or more of cases can be turned into a lookup, with the instructions pointing at the stored entry. Expect the remaining errors to be minority labels and rare keys, and leave them alone. Some unprinted fields have no such key, so measure the consistency rather than assuming it.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- check `mapping`: 53 of 60 cases agree with their key's majority over 8 keys (88%, need 85%)
- evidence: E-0002

### K-0006 · candidate

**Applies when:** A field's label is never printed and the extractor returns empty, while the card tells it to ignore a related printed word or number.

Tally the label against that word on live documents only. If agreement is about 85% or more, replace the prohibition with an ordered mapping and treat outliers as suspect labels. (Written with E-0003: accepted, +48.0 cells.)

*General form:* Before declaring a label underivable, check whether the card forbids the visible signal, tally it against the label, and write a mapping procedure if it agrees.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- evidence: E-0003

### K-0007 · candidate

**Applies when:** A label differs from the printed value only by a format such as padding. The extractor copies the printed form faithfully, and the label form is mixed across the training cases.

Crosstab the label shape against each visible key with shapes="true". Write a keyed rule only for keys with about 90% consistency or more, and leave the other keys on the default card rule. (Written with E-0004: accepted, +20.0 cells.)

*General form:* When labels differ from the printed value only by format, check which visible key makes the label's shape consistent. A site-level convention is a keyed rule, not a global format rule.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- evidence: E-0004

### K-0009 · candidate

**Applies when:** Errors are hinted label_not_in_docs and you are choosing between a card rule, a keyed rule and leaving the field.

Rule fixes aimed at label_not_in_docs errors passed the gate in 3 of 3 experiments: E-0002 mapped code fields, E-0003 priority from the word or window, and E-0004 a site-keyed asset_tag format. Together they gained 230 target cells with 1 broken. Each rule rested on a tally of 90% or more between the label and a visible signal or key.

*General form:* Errors flagged as labels absent from the documents were reliably fixed by rules whenever a tally first showed about 90% agreement between the label and a visible signal or key. The tally, not the flag, decided whether a fix existed. The evidence is three trials.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `experiments`: 3 of 3 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0002, E-0003, E-0004

### K-0012 · candidate

**Applies when:** You have an uncontradicted mapping row resting on only two cases and are inclined to propose nothing because of a minimum case count.

E-0005 declined to test the 4h→P1 row. It agrees in 2 of 2 cases with no contradiction, but the trainer cited a 3-case bar it had set for itself. Meanwhile it kept 8h→P2, which is contradicted in 2 of 6. Rule fixes on label_not_in_docs errors have passed the gate in 3 of 3 experiments, and the gate measures unseen gain, so a no_change leaves the row's value unmeasured rather than safe. This rests on one decision, so it is a note on method, not a measured rate.

*General form:* When a small but uncontradicted row is cheap to test and an external gate guards against harm, propose it and let the gate measure it rather than apply a self-set case-count bar. Apply any bar equally to rows kept and rows added.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 3 of 3 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0005, E-0003, E-0002

## How to generalise

### K-0002 · candidate

**Applies when:** You are about to build a value lookup from a crosstab and want to know whether it will hold on cases it was not learned from.

The majority mappings in E-0002 learned site_code, technician_id and fault_code from training cases. Code skipped keys with fewer than two agreeing cases. On unseen cases the mappings gained +54.2 of 56 unseen error cells, close to their training effect. The minority labels inside each key were not turned into exceptions, and leaving them out cost nothing on unseen cases. This rests on one experiment covering three fields.

*General form:* A lookup built from each key's majority label, with rare keys dropped and minority labels left unexplained, carried over to unseen cases almost completely in the one test so far. Writing exceptions for the minority labels was not needed.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0002

### K-0008 · candidate

**Applies when:** A field's label support says "unexplained" or its errors are hinted label_not_in_docs, and you are about to conclude it cannot be derived.

The support class and the error hint count only literal or normalised matches. After E-0003 derived 48 priority cells from the printed word, priority support was still 60 of 60 unexplained. E-0004 derived 20 asset_tag cells hinted label_not_in_docs from a site-keyed format. Both rest on 1 trial per field.

*General form:* Automatic "not in the documents" tags mean "not copied verbatim". They stay on cells that a word-to-code mapping or a keyed format rule derives, so they cannot be used as proof that a field is underivable.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 95%)
- evidence: E-0003, E-0004

### K-0011 · candidate

**Applies when:** You are about to call a group of disagreeing labels "noise" because more cases of the same format follow the other pattern.

In E-0005 total_cost labels for non-decimal times include labour in 3 cases (c0001, c0021, c0022). They are parts-only in c0048 and c0078, and probably also in c0015, whose label 23.60 equals c0078's. That is roughly 3 against 3, so neither group is an outlier, yet the parts-only group was dismissed as noise. On priority the 8h→P2 row was kept at 4 of 6. Neither tally is strong enough to separate a rule from noise. If a hidden key splits the total_cost groups, that would show the noise reading wrong.

*General form:* Treat disagreeing labels as suspect only when the main explanation covers most of the cases, about 85% or more, and the remainder share no feature. When the groups are about even, look for the key that splits them before ruling either out.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 43% of labels are direct (claim: >= 40%)
- evidence: E-0005, E-0003

## How the trainer should work

### K-0005 · candidate

**Applies when:** You are writing the predicted number of fixed cells for an experiment.

The trainer undershoots its fix predictions. The mean bias is -50 cells over 4 experiments, all accepted. In round 1 it missed by 129 (E-0001) and 60 (E-0002). In round 2, predicting from counted cases, it missed by 8 (E-0003, 40 vs 48) and 3 (E-0004, 17 vs 20). The remaining undershoot comes from cases the rule reaches but the notes did not list.

*General form:* Estimating fixes from listed examples undershoots. Estimating from the count of error cells the rule's condition reaches cut the miss from tens of cells to single digits.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -50.0 cells over 4 experiments (claim <= +0.0)
- evidence: E-0001, E-0002, E-0003, E-0004

### K-0010 · candidate

**Applies when:** You are about to close a field or propose no edit because "the remaining errors are single cases or suspect labels".

The E-0005 claim that no pattern remained rested on notes for 8 of the 19 stable errors. The trainer counted "3 and 5", but the error tool lists 12 priority errors and 7 total_cost errors. Six of the seven empty priority answers (c0015, c0033, c0087, c0097, c0101, c0102), the wrong codes c0012, c0037 and c0080, and total_cost c0059 were never examined. A rival reading is that those cells were inspected but not noted. The tool calls rule this out: they opened none of these cases.

*General form:* A claim that no fixable pattern remains is only as wide as the errors actually examined. Count the errors from the tool, not from memory, and give each one a note before closing.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 90%)
- evidence: E-0005

