# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

11 live items, 1 retired.

## What we know about the data

### K-0002 · candidate

**Applies when:** You are working on a code field whose value is never printed, and a name field in the same record is printed.

Both looked-up codes follow a printed name 90% of the time. site_code follows site_name in 53 of 59 cases over 8 keys, and technician_id follows technician_name in 54 of 60. technician_id still has 56 of 56 stable errors because no mapping exists for it yet. Two keys are unreliable: Maeve Lindqvist is 33% consistent over 3 cases, and Garrow Hill Quarry has only 1 case. The roughly 10% of minority labels on the other keys are probably label noise; they are not a sign of a second rule.

*General form:* In this kind of dataset, an unprinted identifier is often a fixed lookup from a printed name. The same structure tends to recur across several identifier fields. When a mapping is about 90% consistent, the leftover cells are best treated as label noise, not as exceptions to encode.

- used in 1 experiments, 1 passed the gate
- shown 4 times, opened 0 times
- check `mapping`: 54 of 60 cases agree with their key's majority over 8 keys (90%, need 80%)
- evidence: E-0002

### K-0006 · disputed

**Applies when:** You are asking whether a site-to-value lookup could give exact asset_tag values. This item does not cover whether the dropped-zero shape follows a site, which E-0005 left open.

asset_tag is a per-asset value. site_name predicts the exact value in only 8–33% of cases per site, so no site-to-value map can exist. This is a value-level figure. E-0005 measured the shape-level figure separately: at Corran Bay the majority shape is 75%, and at Juniper Lane it is 83%. That figure is still open, because the count of padded-tag cells that keep the zero at each site has not been taken. 22 of 60 labels are unexplained. About 12 drop a leading zero, 3 are unrelated digits (c0027, c0059, c0068), and 7 have not been examined. E-0004's JOB CARD tool fixed 0 cells and broke 2.

*General form:* A key that cannot predict an identifier's exact value may still predict its format. Keep the value-level and format-level measurements separate. Do not use the first to rule out the second.

- used in 0 experiments, 0 passed the gate, found false 1 time(s) (E-0005)
- shown 1 times, opened 0 times
- check `support_rate`: 37% of labels are unexplained (claim: >= 30%)
- evidence: E-0004, E-0005

### K-0007 · disputed

**Applies when:** You are sorting the 11 fault_code residuals after the fault_class map into groups (repeated substitution, unmapped class, single cases). This item does not claim the residuals are unfixable. The Lubrication F-47 default is still uncosted.

fault_class reaches 82% consistency over 6 classes (49 of 60). Electrical is 16/16, Controls 9/10, Pneumatic 3/4, Hydraulic 7/9, Mechanical 10/14 and Lubrication 4/7. The 11 residuals are not scattered. They form three groups:
- Mechanical labelled F-16 where the map gives F-15 (c0007, c0082, c0083), the one repeated substitution.
- Three empty answers on Lubrication, which has no map entry (c0062 F-47, c0091 F-15, c0096 F-47).
- Five single cases: c0046, c0052, c0059, c0057 and c0101.

E-0007 found no approved key (manufacturer, site_name, technician_name) that reaches more than about 50% on the Mechanical F-16 group. The senior's estimate for an F-47 Lubrication default is 2 fixed and 2 broken. That estimate has not been checked against the two F-46 cases.

*General form:* After a majority map, sort the residuals into three kinds: a repeated substitution within one key, a key with no map entry, and single cases. Only the first two are candidates for a fix. A repeated substitution still needs a second key that splits it before it can be written. A default for an unmapped key must be costed against the minority-label cells it would overwrite.

- used in 0 experiments, 0 passed the gate, found false 1 time(s) (E-0007)
- shown 2 times, opened 0 times
- check `mapping`: 49 of 60 cases agree with their key's majority over 6 keys (82%, need 80%)
- evidence: E-0003, E-0007

### K-0008 · candidate

**Applies when:** You are choosing the next field to work on and warranty still has the largest error count, or you are reading the card's default for a missing Warranty line.

The warranty card still says that a case with no Warranty line is YES, and that every such case is labelled YES. After round 4, all 22 stable errors are still label NO with extractor answer YES. Together with asset_tag, this is the largest error group in the bundle, and no experiment has tested it in two rounds. NO is 44 of 60 labels (73%). One count decides the fix: how many correct YES cells (at most 16) also lack a Warranty line. Those are the cells a flipped default would break.

*General form:* When every residual error of a two-valued field goes the same way, toward the majority label, first suspect the default the instruction gives for the "not stated" case. Before flipping the default, count the minority-label cells that fall under the same condition. That count is the cost of the flip.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `label_regex`: 44 of 60 labels match (73%, need 70%)
- evidence: E-0006, E-0008

### K-0011 · candidate

**Applies when:** You are about to pick completed_date as the next field, or you are reading its residual errors and asking whether a rule could fix any of them.

All 8 stable completed_date errors carry the label_not_in_docs hint. E-0009 found that in 6 of 6 noted cases the extractor already returns the printed "Work completed on" date, or returns empty when no completion line exists. Those labels match no date in the documents: no swap, and not the reported or planned date, apart from one-offs (c0006 equals the reported date, c0019 equals the planned date). No two cases share a derivation, so code counted 0 fixable cells. This field has no edit left. Treat its 8 errors as label noise and do not reopen it unless a new pattern covers 2 or more cases.

*General form:* When every residual error on a field is a case where the extractor returns the printed value and the label matches nothing in the documents, the field is finished. The remaining errors are label noise, and no instruction can reach them.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 73% of labels are unexplained (claim: >= 50%)
- evidence: E-0009

## Which fixes work

### K-0001 · candidate

**Applies when:** A field's label is a fixed code for a name printed in the documents, but the extractor returns empty because the card says the code is not printed.

Crosstab the printed name against the code. If each kept key reaches about 80% or more, write learn_mapping with when="always" keyed on the name, and leave thin or split keys out. This has passed the gate in 2 of 2 experiments. E-0002 (site_code) gained +53 with 1 broken. E-0003 (technician_id at 83–100% per key, and fault_code at 57–100% per key) gained +104 with 0 broken and +34 on unseen cases.

*General form:* When an unprinted code is fixed by a printed name and the extractor leaves it empty, a name-to-code map applied always, with weak keys left out, repairs nearly every in-map cell and breaks almost none.

- used in 2 experiments, 1 passed the gate
- shown 4 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 90% over at least 2)
- evidence: E-0002, E-0003

## How to generalise

### K-0005 · candidate

**Applies when:** You found a visible feature shared by every error case and plan to gate a fix on it, but you have not counted the right cases that share the feature.

In E-0004, all 9 leading-zero-drop cases of asset_tag carried a JOB CARD header. But JOB CARD appeared in 16 of 40 visible cases, so the header did not split them, and the tool fixed 0 and broke 2. In E-0005 the same mistake recurred with site as the key: the "6 of 6 at Juniper Lane" figure counted all labels at the site, not the padded-tag cells where a drop was possible. Over 2 experiments, the wrong denominator made a key look clean when it was not.

*General form:* A feature present in every error case is not a key until you know how often it appears among the correct cases. Before proposing a fix, count both sides. If the feature does not split the outcome at the mapping threshold, do not gate a rule on it.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `experiments`: 0 of 1 matching experiments passed the gate (0%; claim <= 0% over at least 1)
- evidence: E-0004, E-0005

## How the trainer should work

### K-0003 · candidate

**Applies when:** You are about to write the predicted number of fixed cells for an experiment.

Predictions run low overall: predicted minus measured averages -43.2 cells over 4 experiments. Mapping and card fixes were under-predicted 3 of 3 times: 170 vs 254 (E-0001), 9 vs 53 (E-0002), and 50 vs 104 (E-0003). The one tool fix was over-predicted, 9 vs 0 (E-0004). So the bias depends on the kind of fix, and the 4 trials do not support a single correction factor.

*General form:* Predictions miss in a direction set by the fix kind. Maps applied to every keyed case are under-counted. Narrow conditional fixes built from the cases already inspected are over-counted. For a multi-field fix, the structured prediction must hold the sum over all targets.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -43.2 cells over 4 experiments (claim <= -20.0)
- evidence: E-0001, E-0002, E-0003, E-0004

### K-0009 · candidate

**Applies when:** You are writing error notes for a field and are about to mark a group of them fix="none" as wrong labels or undocumented.

In round 3 the trainer marked 11 of 12 warranty notes fix="none" (7 reading, 3 label_not_in_docs, 1 wrong_candidate). Yet all 22 errors share one direction (NO→YES), and 75% of warranty labels are directly supported by the documents. Code then ended the step because the notes named only 1 fixable cell (E-0006). Calling a uniform 22-cell group "noise" removed the field from fixing, although the likely cause is the card's own default.

*General form:* Label noise is scattered across values and directions. A large group of errors that all go the same way, on a field whose labels are mostly supported by the documents, points to a convention or a wrong instruction. Marking such a group "no fix" silently closes the field. Check for one direction and the group's size before assigning no-fix.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `support_rate`: 75% of labels are direct (claim: >= 70%)
- evidence: E-0006

### K-0010 · candidate

**Applies when:** You have been given a single decisive check, and you are about to report "no edit" because you could not complete it.

In E-0007 the decisive check was to open a Lubrication case labelled F-46 that is answered right today. The trainer opened c0066, which is labelled F-47, so the check's condition was not met. It then proposed nothing and cited the missing check as the reason. That made four no-edit experiments in a row (E-0005 to E-0008), and accuracy stayed at 93% for rounds 2 to 4. In E-0005 the asset_tag count the senior had asked for was likewise left untaken.

*General form:* When a decision hangs on one check, pick a case that actually meets the check's condition: its label must be the value at risk. Name that case before you open it. A step that ends in "no edit, check not done" costs a full step and teaches nothing. Spend the step on the check itself.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -43.2 cells over 4 experiments (claim <= +0.0)
- evidence: E-0005, E-0007

### K-0012 · candidate

**Applies when:** You are choosing which field to work on next and are ranking fields by their stable error counts.

Rounds 3 to 5 produced five no_change steps in a row (E-0005 to E-0009), and training-clean accuracy stayed at 93%. Three of those steps went to fields whose errors were all label_not_in_docs (asset_tag, fault_code, completed_date). E-0009 picked completed_date because it was the "largest group with no tested edit". Code then found 0 fixable cells in it. Error count was the wrong ranking key. The field with the most errors carrying reading or wrong_candidate hints is warranty (16 of 22) and is still untested.

*General form:* Rank candidate fields by errors whose hint says the extractor misread or mis-chose something in the documents, not by raw error count. Errors whose labels are absent from the documents usually cannot be fixed. Choosing by raw count produced a run of steps with no edit.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 75% of labels are direct (claim: >= 70%)
- evidence: E-0005, E-0006, E-0007, E-0008, E-0009

## Retired (kept so a failed idea is not re-learned)

- K-0004 (fixing): Crosstab the name against the code. If one code takes at least 85% of cases per key, write learn_mapping with when="always" a …[truncated] — *Duplicate of K-0001, which now carries the evidence from E-0003. Its general form had nothing beyond K-0001.*

