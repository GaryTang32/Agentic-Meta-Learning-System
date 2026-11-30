# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

14 live items, 0 retired.

## What we know about the data

### K-0002 · candidate

**Applies when:** You are filling site_code, technician_id or fault_code, or deciding whether a stray label for them is noise.

site_code, technician_id and fault_code are never printed in the documents. Each follows a printed key: site_name, technician_name and fault_class.
- site_name to site_code agrees in 52 of 59 cases (88%, over 8 keys).
- fault_class to fault_code agrees in 54 of 60 cases (90%). Five classes are at 88-100%; Hydraulic is 3 of 5.
The minority cells show no visible feature that separates them, so treat them as suspect labels rather than as rules to learn.

*General form:* Internal codes that documents never print often follow a printed entity key at roughly 85-100% consistency. The residue that disagrees with the majority, with no visible distinguishing feature, is better treated as label noise than modelled.

- used in 0 experiments, 0 passed the gate
- shown 6 times, opened 0 times
- check `mapping`: 52 of 59 cases agree with their key's majority over 8 keys (88%, need 85%)
- evidence: E-0002

### K-0003 · candidate

**Applies when:** You are about to look for a deriving key for priority, or to change how the card handles cases that print "Normal".

All 60 priority labels are unexplained by the documents (P1/P2/P3 only). Printed Urgent gives P1, High gives P2, and response hours give P1 at 4 h or less, P2 at 24 h and P3 at 48 h or more (E-0003, +33). Printed Normal gives P3, except P2 when fault_class is Mechanical or Electrical (E-0007, +7.5, unseen +3.0 of 7 unseen error cells). fault_class is still not a key on its own (40–75% consistency over 60 cases); it only acts inside the Normal branch. Normal with Controls and hours between 4 and 24 are still unread.

*General form:* A field that is never printed can be filled from a written scale over printed words and numbers. A second attribute that fails as a global key, with consistency near the base rate, can still be a valid conditional key inside one branch of the scale. Test it within that branch, not across all cases.

- used in 2 experiments, 2 passed the gate
- shown 4 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 95%)
- evidence: E-0003, E-0007

### K-0010 · candidate

**Applies when:** You are choosing whether to spend a move on completed_date, or on reported_date, which has the same document layout.

48 of 60 completed_date labels are unexplained by the documents, and only 12 are normalised from a printed date. The remaining errors are cases with no service report. In some of them the label equals "Planned completion" (c0062). In others it matches nothing printed (c0025). No rule tried so far separates these two groups, so most of the 9 stable errors are a ceiling, not a target.

*General form:* When a field's error cells come from documents that lack the source section entirely, and the labels there sometimes equal a nearby planned or estimated value and sometimes match nothing, treat those cells as unrecoverable until a visible key separates the two behaviours.

- used in 1 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `support_rate`: 80% of labels are unexplained (claim: >= 70%)
- evidence: E-0006

### K-0012 · candidate

**Applies when:** You see a case whose only documents are a work request or work order, with no service report, and it has open errors on cost, labour or completion date.

Cases with no service report (c0025, c0062, c0118) carry labels for total_cost, labour_hours and completed_date that come from a completion record not in the documents. Examples: total_cost 459.00, 557.75 and 694.80 are not linear in estimated hours of 2, 3 and 6, and labour_hours are 4, 8 and 8 against those estimates. c0062 also carries follow_up YES with no box or remarks to read it from (E-0009). These cells form one cross-field ceiling: the extractor's empty or default answer is the supportable one, and no per-field rule should be written for them.

*General form:* When one document type is missing from a case, several fields can carry labels taken from that unseen document. Group these cells by the missing source across fields and treat them as one unrecoverable cause. Fitting each field separately would fit noise.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 57% of labels are unexplained (claim: >= 50%)
- evidence: E-0008, E-0006, E-0009

### K-0014 · candidate

**Applies when:** You are deciding whether follow_up has errors worth a move, or whether to write a remarks-based YES rule for it.

Of the 8 stable follow_up errors, 4 are labels that contradict the printed cue and are marked conflicting. In c0052 the box is empty and the label is YES; in c0013 and c0057 "No further action required." goes with YES; in c0088 the box is ticked and the label is NO. A fifth, c0062, has no service report at all. These 5 are suspect labels, and writing a rule to fit them would break correct cells. The remaining errors c0096 and c0115 have label support "direct" and are the only candidates for a fix. 25 of 60 labels (42%) are unexplained by the documents.

*General form:* For a yes/no field read from a checkbox and free-text remarks, the errors that remain after a correct box-and-remarks rule tend to be labels that contradict the checkbox itself. Treat them as label noise. The few errors whose label is stated elsewhere in the documents are the only ones a fix can reach.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 42% of labels are unexplained (claim: >= 40%)
- evidence: E-0009

## Which fixes work

### K-0001 · candidate

**Applies when:** A field's value is never printed, the extractor returns empty on nearly every case, and a printed name or class recurs alongside it.

For an unprinted per-entity code, run crosstab on the printed key first. Then learn a mapping keyed on it and make the card copy the memory value when one is shown. In E-0002 this fixed 166 cells and broke 0 across site_code, technician_id and fault_code. It also scored 55 of 55 on unseen cases. fault_code recovered fully even though one class key (Hydraulic) was only 3 of 5 consistent, because a majority guess replaced an empty answer. This rests on a single experiment covering three fields.

*General form:* When a target is an unprinted lookup code and a visible key recurs with it, put the answer in key-based memory and make the instructions defer to it. Check the key's consistency before building the mapping. A key with a split majority is still worth including when the current output is empty, because a wrong guess costs nothing over a blank.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0002

### K-0005 · candidate

**Applies when:** A coded field comes back empty because the card lacks a map for a printed word or number, and one existing mapping looks wrong from only two or three notes.

Read the labels of every case that prints the word before changing an existing mapping. Add the missing mappings, and leave the suspect mapping unchanged when the labels split. (Written with E-0003: accepted, +33.0 cells.)

*General form:* Before changing a mapping, check all cases that carry the key; two notes are not enough. A split in the labels may come from a second key, from label noise, or from something not in the documents. Crosstab a candidate second key over all cases before assuming it exists.

- used in 1 experiments, 1 passed the gate
- shown 6 times, opened 0 times
- check `experiments`: 3 of 3 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0003

### K-0006 · candidate

**Applies when:** A card bans a source line, but the labels of failing cases equal that very line in a document of another type, and the extractor takes the other candidate.

Read cases that have both candidates, count which one the label follows, and reverse the ban with an ordered procedure and written-out conversions if one candidate wins nearly always. Leave a lone counterexample alone. (Written with E-0004: accepted, +24.0 cells.)

*General form:* When an instruction forbids a candidate and failing labels equal it, tabulate label against each candidate over the cases that have both. Write a prefer-the-winner procedure when one candidate follows in almost every case, and give isolated exceptions no rule.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- evidence: E-0004

### K-0008 · candidate

**Applies when:** Many errors differ from the document only by a format normalisation (zeros, padding, case), and the labels apply that normalisation in some cases and not in others.

In E-0005, 14 of the 15 asset_tag errors were leading-zero strips. The trainer's notes (N-0067, N-0070) proposed a global strip tool. A shape crosstab on site_name showed that only Aldgate Bottling Plant and Dunmore Paper Mill strip the zeros. A keyed rule for those two sites alone fixed 21 cells, broke 2, and gained +7 on cases the trainer was not shown. A global tool would have broken every padded label at the other sites. This rests on one accepted trial.

*General form:* When labels apply a normalisation in some cases and not others, cross-tabulate the normalised and unnormalised shapes against each visible key before writing a global transform. If one key splits cleanly, write the rule for those key values only. One trial supports this so far, so treat it as a first check, not a law.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 4 of 5 matching experiments passed the gate (80%; claim >= 50% over at least 2)
- evidence: E-0005

### K-0009 · failed

**Applies when:** You are about to write a date-format procedure for a field whose error cells are mostly hinted "label not in docs".

E-0006 stated the separator conventions as an ordered card procedure for completed_date: slash dates are month/day/year, dotted dates are day.month.year. It fixed 2 of 9 stable errors and gained +0.0 on unseen cases, so the gate rejected it at +1.5. The convention itself may be right. The procedure failed because most remaining errors are cases with no "Work completed on:" line (N-0073, N-0076), so there was nothing ambiguous left to read.

*General form:* A procedure for reading an ambiguous format can only fix cells where the value is actually printed. Before writing one, count how many error cells contain the ambiguous form. If that count cannot clear the acceptance threshold, the procedure will be rejected however correct it is.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 80% of labels are unexplained (claim: >= 70%)
- evidence: E-0006

### K-0011 · candidate

**Applies when:** A card rule fixes its target cells in a test run, but one unrelated case goes empty after the edit.

In E-0007 the priority edit added a how_to_choose section next to the reworded step. c0081, which does not concern the rule, went empty in the check run. Removing the section and keeping the rule inside how_to_get gave 8 fixed and 0 broken. This rests on one empty case in one run. The section was never re-added in isolation, so the attribution is likely but untested.

*General form:* When an edit both changes a rule and adds a new instruction section, and an untouched case goes empty, first try dropping the added section while keeping the rule inside the existing procedure. One observation supports this; it is not yet an established behaviour of the model.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `experiments`: 5 of 6 matching experiments passed the gate (83%; claim >= 60% over at least 3)
- evidence: E-0007

## How to generalise

### K-0007 · candidate

**Applies when:** You are writing a rule for cells hinted "label not in docs" and deciding how many cases it must rest on.

Rules for "label not in docs" cells passed the gate in 5 of 6 experiments. Two of them reached unseen cases:
  - E-0003 stated the whole priority scale and gained +33.
  - E-0007 was written from 5 error cases, plus 3 cases with the same printed value that were not errors, read to set the exception. It reached 3 of 7 unseen error cells.

The one rule built only from a few error cases, E-0006, was rejected.

*General form:* A rule for cells whose value is not printed generalises when it is written from every case that shares the triggering value, both errors and non-errors, or from a full scale. Error cases alone are not enough. Reading the non-error cases that share the condition is what sets correct exceptions.

- used in 3 experiments, 0 passed the gate
- shown 5 times, opened 0 times
- check `experiments`: 5 of 6 matching experiments passed the gate (83%; claim >= 60% over at least 3)
- evidence: E-0003, E-0005, E-0006, E-0007

## How the trainer should work

### K-0004 · candidate

**Applies when:** You are writing the predicted-fixes number for any change.

Over 7 experiments the mean of predicted minus measured fixes is -25.6, still dominated by round 1. Recent ratios of measured to predicted fixes:
  - E-0005: 21/16, about 1.3 times.
  - E-0006: 2/3, an over-prediction on a small target.
  - E-0007: 8/5, 1.6 times, because the rule also reached 3 unseen cells.

The trainer under-predicts when a rule covers a printed value seen in unread cases, and over-predicts when the target cells are only a few noted errors.

*General form:* Anchor the prediction to the count of matching error cells. Add the unread cases that share the triggering value when the rule keys on a printed value. Subtract cells with no source in the documents when the target is small.

- used in 2 experiments, 1 passed the gate
- shown 4 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -25.6 cells over 7 experiments (claim <= -1.0)
- evidence: E-0001, E-0002, E-0003, E-0004, E-0005, E-0006, E-0007

### K-0013 · candidate

**Applies when:** You are about to declare a field a ceiling and propose no edit.

E-0009 declared follow_up a ceiling after opening 6 of its 8 stable errors (5 cases plus c0088); c0052 and c0115 were never opened. Two of the errors, c0096 and c0115, carry label support "direct", and their transcripts show the extractor citing an unrelated line or none at all. The "no shared cue" verdict therefore covered only the conflicting-label errors and swept two possible reading misses into the ceiling. This rests on one experiment, and the "direct" class is unverified for these two cases.

*General form:* Before declaring that a field's remaining errors cannot be fixed, list every stable error and sort it by label-support class. Only errors whose label is unsupported or contradicted by the documents belong to the ceiling. Errors whose label is stated in a document are extraction misses and need their own diagnosis, even when they are few.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 58% of labels are direct (claim: >= 50%)
- evidence: E-0009

