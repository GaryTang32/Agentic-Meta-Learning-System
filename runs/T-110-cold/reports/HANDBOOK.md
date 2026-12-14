# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

6 live items, 0 retired.

## What we know about the data

### K-0002 · candidate

**Applies when:** You are deciding whether priority, or a field like it whose labels look unexplained, still needs a fix or a new key search.

The priority labels are coded and never printed. Code still classes them as 100% unexplained, but they follow two printed sources. The urgency word gave +31.5 in E-0001. The "Response required within N hours" line follows one table: 2 or 4 hours gives P1, 8 gives P2, 48 or 72 gives P3, and superseded orders are ignored. That table fixed 23 cells with 0 broken in E-0004, plus 9 on unseen cases. Stable errors are now 0 of 54. The leftover word-to-code conflicts (c0052, c0072) point in opposite directions and look like label noise.

*General form:* A support class of "unexplained" only means the label string is not printed. It does not mean the label cannot be derived. A coded label can follow several printed forms of the same information. Once each form is mapped, the field can reach zero errors while the support statistic does not change.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 90%)
- evidence: E-0001, E-0004

### K-0003 · candidate

**Applies when:** asset_tag still shows stable errors, and you are considering a strip-zeros rule, a tool, or another search for a key.

The documents print tags zero-padded to 5 digits, and 46 of 60 labels keep that form. 14 labels are stripped: 11 have four digits and 3 have three, and c0031's AT-966 matches no printed tag. In E-0003 the trainer crosstabbed the label shape against site_name, manufacturer, fault_class and technician_name. Every value was mixed, with sites at 83–100% padded. A strip rule would trade about 10 fixed cells for about 46 broken, so the 16 stable errors are label noise. The field is done unless a document-level separator is found.

*General form:* When a minority of labels differ from the printed value by a formatting change, check four or more candidate keys for a split. If the minority shows no consistent split across them, treat it as label noise. A global formatting rule would then break the majority to fix the minority.

- used in 1 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `support_rate`: 27% of labels are unexplained (claim: <= 30%)
- evidence: E-0001, E-0003

## What we know about the extractor

### K-0004 · candidate

**Applies when:** You are planning a post-processing tool to enforce date or number formats that card rules already state.

Card format rules alone took labour_hours, reported_date and completed_date to 0 stable errors. They gained 50, 57.5 and 52 cells in E-0001. The card stated two-decimal hours, ISO dates, dotted dates as day-first and slashed dates as month-first. The post tool that the trainer planned for these fields is therefore not needed. Both rule-based experiments so far passed the gate.

*General form:* This extractor follows explicit format instructions in its card, including date-order conventions that differ by separator. Measure the residual format errors after a card rule before building a tool to enforce the format.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0001, E-0002

## Which fixes work

### K-0001 · candidate

**Applies when:** A field comes back empty because its value is never printed, and a printed field with few distinct values might determine it.

For site_code, technician_id and fault_code, the labels were never printed but followed a printed key (site name, technician name, fault class) at 92%, 95% and 88% overall. The fix had two parts: a learn_mapping from the key, and card text changed from "return empty" to "use the memory entry if shown". It fixed 159 cells and broke 1, with +53 on unseen cases. This rests on one experiment that covered three fields. Keys with weak majorities (Mechanical at 57%, Fenwick at 71%) were still mapped to their majority label, and no exception rules were written.

*General form:* When a value is absent from the text but a visible key with few values predicts it at about 85% or better overall, learn a key-to-value mapping. Also remove any card instruction that says to return empty, because it competes with the memory entry. Map weak keys to their majority value rather than writing exceptions that nothing visible supports.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `mapping`: 53 of 60 cases agree with their key's majority over 6 keys (88%, need 80%)
- evidence: E-0002

### K-0006 · candidate

**Applies when:** A field returns empty in many cases because the card maps only one printed form of a value, and your notes show the other forms agreeing on one table.

In E-0004 the trainer built a lookup table from 10 noted empty-answer cases that agreed with one another. The table maps response hours to a P-code and skips superseded orders. It turned 10 of its 10 own cells right and 23 field cells overall, with 0 broken. On unseen cases it gained 9 of 11 error cells. The table was not checked with crosstab before the run, and it still held. Across both runs, rules aimed at unprinted labels were accepted 2 of 2 times (E-0002, E-0004).

*General form:* When empty answers come from a source form the instruction does not cover, a complete lookup over every observed form can be built from about ten agreeing cases. It can then generalise to held-out cases without a statistical check. The same build should exclude stale or superseded source documents. A range fallback for unseen values is untested by this evidence.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0004, E-0002

## How the trainer should work

### K-0005 · candidate

**Applies when:** You are writing the predicted-fixes number for any experiment.

Predictions in E-0001 and E-0002 were counted from inspected notes. They ran 160 and 59 cells low. In E-0004 the trainer instead started from the field's total of empty answers (23, from K-0002) and predicted 20 fixed against 23 measured. That is 3 cells low. The mean bias over 3 runs is still −74, which comes entirely from the note-count method.

*General form:* Predict fixes by starting from the count of all error cells in the field that share the cause. Then apply a hit rate. Counting only the inspected cases underestimates field-wide edits by a large factor. Counting the whole field brought the error close to zero.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -74.0 cells over 3 experiments (claim <= -1.0)
- evidence: E-0001, E-0002, E-0004

