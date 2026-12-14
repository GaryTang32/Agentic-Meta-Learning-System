# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

21 live items, 2 retired.

## What we know about the data

### K-0002 · unverified

**Applies when:** You are working on asset_tag errors where the extractor's value differs from the label only by leading zeros.

46 of 60 asset_tag labels are zero-padded to 5 digits ((a value of that instance)). The other 14 have the zeros stripped ((values of that instance)). The extractor always writes the padded form. Those 14 cases account for 14 of the 19 stable errors (several cases of that problem). The other 5 errors are a different value altogether; two of those cases (several cases of that problem) carry the same label, (a value of that instance), which makes their labels suspect. Nothing has yet been found that predicts which padding convention a label uses.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- transferred from problem `workorders` (K-0002)

### K-0003 · candidate

**Applies when:** Priority is empty or wrong on a case that prints a "Priority:" word or a "Response required within N hours" line.

All 60 priority labels are classed unexplained, but the printed lines map well. "Response required within N hours" maps as described in the original item. "Priority: High" maps to P2 in 3 of 4 cases (c0004, c0036 and c0076 are P2; c0096 is P3). Adding High→P2 in E-0006 fixed 5 cells against 3 predicted. c0096 (High→P3) and c0027 (Normal→P1) have no visible separator and are probably wrong labels.

- used in 2 experiments, 2 passed the gate
- shown 4 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 90%)
- evidence: E-0006
- transferred from problem `workorders` (K-0003)

### K-0004 · candidate

**Applies when:** You are about to read an only_unexplained crosstab, or a label split, on a YES/NO field whose source line is sometimes missing.

Counted directly, the 17 warranty cases with no warranty line split 9 NO and 8 YES, and no key separates them (an experiment there). The only_unexplained subset reads 100% YES because the classifier counts a NO label as direct support whenever the token appears anywhere. The round-1 YES default drawn from that subset was wrong. The default that worked is recorded in another lesson there.

- used in 2 experiments, 2 passed the gate
- shown 8 times, opened 0 times
- check `support_rate`: 75% of labels are direct (claim: >= 75%)
- transferred from problem `workorders` (K-0004)

### K-0009 · unverified

**Applies when:** A site_code label disagrees with its site's usual code, or site_code returns empty, and you are deciding whether any edit is possible.

site_name predicts site_code in 52 of 60 labels. Of the 9 stable errors at v006, 6 are empty answers on cases that load no site_code memory entry: several cases of that problem are labelled (a value of that instance), and a case of that problem is labelled (a value of that instance). Both repeats are not_found. The other 3 (several cases of that problem) carry another site's majority code and are copy slips, not a second convention. Corran Bay agrees on (a value of that instance) in only 4 of 7 labels, yet 5 empty cells carry (a value of that instance), so at least one of them is not a Corran case by its site name. This was not resolved in an experiment there.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `mapping`: 53 of 59 cases agree with their key's majority over 8 keys (90%, need 85%)
- transferred from problem `workorders` (K-0010)

### K-0012 · candidate

**Applies when:** You are looking at fault_code errors that remain after the fault_class mapping is loaded.

fault_class predicts fault_code at 82% overall (49 of 60). By class: Electrical 100%, Controls 90%, Hydraulic 78%, Pneumatic 75%, Mechanical 71%, Lubrication 57% (4 of 7 F-47). E-0008 tested other keys within the weak classes and found none: manufacturer at most 50%, technician at most 54%, the Mechanical "Response required within 24 hours" phrase 1 of 3, and c0091 and c0096 identical on every visible field yet labelled F-15 and F-47. The remaining 13 errors are a tested label ceiling.

*General form:* When a mapped field still has errors, compare them with each key's minority labels before you diagnose. Errors that equal a weak key's minority value are label inconsistency, and writing exceptions for them overfits. Empty answers among them are a separate problem worth reading.

- used in 3 experiments, 1 passed the gate
- shown 3 times, opened 0 times
- check `mapping`: 49 of 60 cases agree with their key's majority over 6 keys (82%, need 70%)
- evidence: E-0007, E-0008

### K-0016 · candidate

**Applies when:** You are reading follow_up errors or labels that look contradictory.

A printed "Follow-up required: [ ]" box means NO: 5 of 5 cases (c0004, c0020, c0036, c0066, c0072), even with the remark "Work carried out as described". "[x]" means YES (c0031). Completion remarks such as "Tested under load, all in order" are NO in 4 of 4 visible cases. Cases with no service report (c0006 YES and c0040 NO on matching documents; c0092 NO despite a return-visit remark) are a label ceiling of about 3 cells.

*General form:* When a field has both a checkbox and a free-text remark, the box decides the label and the remark does not. Remarks that only report a clean outcome carry the negative value. Cases with matching documents and opposite labels mark a ceiling, not a rule.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 58% of labels are direct (claim: >= 50%)
- evidence: E-0003, E-0004

### K-0022 · candidate

**Applies when:** You are deciding whether completed_date's remaining errors are worth an edit.

73% of completed_date labels are classed unexplained, yet the extractor's copy of the printed "Work completed on" date is right on 50 of 58 clean cells. The 8 stable errors fall into three groups. Three are labels that match no document date (c0036, c0107, c0116); c0116's label falls before the date raised. Two are cases with no service report that disagree with each other (c0006, c0040). One is a single case where the label used the planned date (c0019). None of these supports a rule.

*General form:* A high "unexplained" share for a date field can come from a format conversion rather than from wrong answers. Count the remaining errors directly. When those errors match no date in the documents, or are impossible, they are suspect labels and not a gap in the extractor.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 73% of labels are unexplained (claim: >= 50%)
- evidence: E-0007, E-0008

## Which fixes work

### K-0001 · candidate

**Applies when:** A field is empty on every case because its value is never printed, and you are deciding whether a printed key field can supply it.

The three code fields (site code, fault code, technician id) had key consistency of 85–87% on crosstab, from site name, fault class and technician name. Loading the mappings into memory with learn_mapping when="always" fixed 163 cells, broke 0, and gained +54 on unseen cases (an experiment there, 1 experiment). Minority labels under a key, such as a case of that problem (a value of that instance) under (a value of that instance), stayed wrong; treat them as suspect labels, not as exceptions to encode. The claim that card rewrites disturb unrelated fields was not measured: the rewrites were withdrawn before the run.

- used in 1 experiments, 1 passed the gate
- shown 7 times, opened 0 times
- check `mapping`: 53 of 59 cases agree with their key's majority over 8 keys (90%, need 80%)
- transferred from problem `workorders` (K-0001)

### K-0006 · unverified

**Applies when:** A YES/NO field is empty where its source line is missing, and the labels of those cases split between both values with nothing printed separating them.

Default to the majority label of the absent-line cases, guarded on the topic word appearing in no document, and leave the minority as not derivable. In an experiment there the split was only 9 NO against 8 YES. The rule still fixed 13 cells with 0 broken and +5.0 unseen gain. This rests on one experiment.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `support_rate`: 75% of labels are direct (claim: >= 75%)
- transferred from problem `workorders` (K-0006)

### K-0007 · unverified

**Applies when:** A lookup-driven or seemingly underivable field is mostly wrong because the extractor returns empty answers.

Read the documents of the empty cases for a differently worded printed line. Turn it into a short lookup, and when new keys turn up, extend the table and re-check any guard step that forbids the new outputs. In an experiment there the table plus guard fixed 20 cells. In an experiment there the empties were all unseen keys (4 h, 72 h) plus a P1 guard that blocked them, and extending both fixed 7. Rule fixes for label_not_in_docs passed the gate in 3 of 3 experiments.

- used in 0 experiments, 0 passed the gate
- shown 6 times, opened 0 times
- transferred from problem `workorders` (K-0007)

### K-0008 · unverified

**Applies when:** One field's labels come in two formats (such as padded vs stripped), the extractor copies the printed form, and a global format rule would break the majority.

Verified here in E-0005. A shape crosstab by site_name found Corran Bay at 11 of 12 stripped and Juniper Lane at 6 of 6 stripped, while manufacturer, fault_class and technician_name did not separate the shapes. A site-keyed rule to drop leading zeros fixed 18 cells and broke 0, with +5 on unseen cases. The first draft quoted a tag value and was refused by the lint; it passed once rewritten without values. Keys at about 90% one shape were enough, so 100% is not required.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `experiments`: 3 of 3 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0005
- transferred from problem `workorders` (K-0008)

### K-0010 · candidate

**Applies when:** A code field is empty on every case because it is never printed, but a printed name field is visible in every case.

Add learn_mapping keyed on the printed name with when="always", and tell the card to use the live document's key when a superseded duplicate exists. In E-0002 the three mapped code fields reached 155 fixed cells. That is within 2 of the 157 the crosstab majorities allow (fault_class→fault_code 49/60, site_name→site_code 54/60, technician_name→technician_id 54/60). Cells under weak keys are the ceiling of the mapping, not new causes to fix.

*General form:* When a field's value is never in the documents but a printed field determines it, load a learned mapping from that key and point the field's instructions at the memory entry. Expect the mapping to reach about the key's majority agreement and no further. Treat the remainder as label inconsistency unless a second key separates it.

- used in 1 experiments, 0 passed the gate
- shown 6 times, opened 0 times
- check `mapping`: 54 of 60 cases agree with their key's majority over 8 keys (90%, need 85%)
- evidence: E-0002

### K-0013 · candidate

**Applies when:** You are about to flip the default of a YES/NO field for cases where its source line is missing, because every error cell carries the other label.

The error cells were all NO, but the warranty no-line subgroup was mixed. A plain NO default broke c0083 and c0074 in E-0003's test run and was withdrawn. E-0004 set the default to NO and added a site_name if_silent memory for the YES-leaning sites. Warranty gained +12 and the proposal +23.5 (+12 on unseen cases). That rests on 2 experiments.

*General form:* Error cells are selected by being wrong, so they overstate how wrong a default is. Count the labels of the whole no-source subgroup. Set the default to its majority, and give the minority a keyed memory only for keys that agree within that subgroup. Do not leave the minority to break.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0003, E-0004

### K-0019 · candidate

**Applies when:** A memory value for a key is refused at the agreement bar (such as Lubrication→F-47 at 4 of 7), and you are deciding whether the subgroup is a ceiling.

The lint refused Lubrication→F-47 in both E-0005 and E-0006, even though all 4 target cells were empty and so already wrong. Resending the value is pointless. The recommended next step, crosstabbing manufacturer and technician_name on the 7 Lubrication cases alone, was deferred twice and has never been run. Calling this subgroup a ceiling is therefore not yet supported.

*General form:* An agreement bar on stored values refuses a thin majority even when every affected cell is currently wrong. The only remaining route is a second key that splits the subgroup, and a subgroup is a ceiling only after that subgroup-only search has actually been run.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 3 of 3 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0005, E-0006

### K-0020 · failed

**Applies when:** A lookup for one key value is refused at the agreement bar, and you are thinking of writing the same majority as a card step so it gets past the lint.

This failed. E-0007 wrote "Lubrication with no memory entry → F-47" (majority 4 of 7) as a guarded card step. It fixed 3 shown cells (+3.5) but scored +0.0 over the 4 unseen error cells, and the gate rejected it. The cells the trainer was shown were the F-47 ones, so the unseen errors were mostly the minority labels.

*General form:* Moving a refused low-agreement lookup into an instruction step does not avoid the reason it was refused. In one trial it gained on the cases that were shown and nothing on held-out cases. Treat the agreement bar as a forecast of what will transfer, not as an obstacle to work around.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 3 of 4 matching experiments passed the gate (75%; claim <= 90% over at least 2)
- evidence: E-0007, E-0008

## How to generalise

### K-0011 · candidate

**Applies when:** You are about to write the numeric prediction for a lookup or mapping fix and have a crosstab of key against label.

For E-0002, summing each key's majority count from the crosstabs gave 157 cells. The run measured 155 fixed. The trainer's note-based guess was 100. Counting from the crosstab predicted a mapping's gain within about 1%, while extrapolating from the noted cases undercounted by a third.

*General form:* Predict a key→value mapping's gain as the sum of the majority counts of the keys it will cover, minus the cells already correct. Do not extrapolate from the handful of cases you inspected. In one measured trial this estimate was within 2 cells of 155, and the note-based estimate missed by 55.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0002

### K-0015 · candidate

**Applies when:** A crosstab of a key against a field over all cases shows weak consistency, and you are about to conclude that no key explains the cases where the source line is missing.

Over all cases, site_name looks useless for warranty (Eskdale 6 NO / 5 YES, 55%). On the unexplained no-line cases it separates them: Hollins 5/5 NO, Eskdale 4/4 YES, 11 of 12 agreeing over 3 keys. In E-0003 the trainer looked only at full-table crosstabs, found no key and withdrew the edit. E-0004 used the subgroup crosstab and was accepted at +23.5, with +12 on unseen cases.

*General form:* Cases where the printed value is present dilute a key's signal for the cases where it is absent. Before deciding a residual subgroup is underivable, crosstab each candidate key on that subgroup alone, and keep only keys with at least 2 agreeing cases.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `mapping`: 11 of 12 cases agree with their key's majority over 3 keys (92%, need 80%)
- evidence: E-0003, E-0004

### K-0021 · candidate

**Applies when:** Every error case you were shown carries the same label, that label holds only a slim majority under its key, and you are about to write it as the default.

In E-0007 all 4 shown empty Lubrication cells were F-47, which holds 4 of the 7 Lubrication labels. The held-out error cells had their own labels, and the default gained +0.0 on them. The trainer read "every shown case agrees" as support for the rule, but what it reflected was which cases had been sampled. This rests on 1 trial.

*General form:* When the shown errors all agree on the majority label of a weak key, the held-out errors are probably weighted toward the minority labels. Estimate the held-out gain from the key's overall agreement rate, not from how well the shown cases agree. Below roughly two-thirds agreement, expect no held-out gain.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 3 of 4 matching experiments passed the gate (75%; claim <= 90% over at least 2)
- evidence: E-0007

## How the trainer should work

### K-0005 · unverified

**Applies when:** You are writing the numeric fixed-count prediction for any rule, mapping or keyed rule.

Predictions on this run came in low by 22.7 cells on average over 7 experiments, and the earlier instance of this problem was also low (−26.7 over 6). The gap comes from the large first-round fixes (E-0001, E-0002). Small late fixes were close: E-0006 predicted 3 and measured 5, and E-0007 predicted 4 and measured 3. Scale up only forecasts for broad rules or mappings.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -22.7 cells over 7 experiments (claim <= -5.0)
- evidence: E-0001, E-0002, E-0006, E-0007
- transferred from problem `workorders` (K-0005)

### K-0017 · candidate

**Applies when:** You are about to submit a card edit without dry-running fields whose cards you did not touch.

In 4 of 4 card-edit experiments (E-0003, E-0004, E-0006, E-0007), fields whose cards were not touched moved by 1 to 2 cells. In E-0007 a fault_code card edit moved total_cost by −1.0. Two of these experiments needed a repair turn. Dry-run the untouched fields before submitting.

*General form:* Editing one field's instructions shifts how a small extractor answers other fields, including fields whose text is unchanged. Dry-run the fields that moved in the last interference report on every card edit; skipping this has cost a repair turn 2 times in 3.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 3 of 4 matching experiments passed the gate (75%; claim <= 90% over at least 2)
- evidence: E-0003, E-0004, E-0006, E-0007

### K-0023 · candidate

**Applies when:** You are choosing the next field to work on, late in a run, by counting its error hints.

In E-0009 the trainer picked warranty because of 3 reading and 1 wrong_candidate hints, and described it as having 6 errors when the field had 10. Code then found that its 6 notes named 0 fixable cells, so the round produced nothing. Earlier experiments with reading-type hints on this field (E-0003, E-0004, E-0006) were accepted while the main printed-line rule was still missing. After that rule was in place, the same hints no longer marked fixable cells. This rests on one late experiment.

*General form:* Once the main rule for a field is in, its automatic "misread" or "wrong candidate" hints may no longer point at fixable errors. Open the field's error list and read the hinted cases before choosing the field or forecasting a gain.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 75% of labels are direct (claim: >= 70%)
- evidence: E-0009, E-0003, E-0004, E-0006

## Retired (kept so a failed idea is not re-learned)

- K-0014 (fixing): Set the card default to the majority label of the no-line cases and add a keyed if_silent mapping for the minority key values …[truncated] — *Merged into K-0013, which now carries both the counting step and the keyed-minority remedy with the evidence of E-0003 and E-0004.*
- K-0018 (fixing): Run a shape crosstab on every approved key and write a keyed rule only for keys where one shape dominates. Write the rule tex …[truncated] — *Duplicates K-0008, which now carries E-0005 as local evidence. Its general form ("often tied to one or two values of a key") over-reaches from a single experiment.*

