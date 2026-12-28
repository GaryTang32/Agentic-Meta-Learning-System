# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

16 live items, 1 retired.

## What we know about the data

### K-0002 · candidate

**Applies when:** You are working on asset_tag errors that differ from the label only by a leading zero, or on a tag from a site with no padding rule.

Site selects the padding: 20 of 60 labels have four digits, with 10 of 11 at Hollins Feed Mill, 9 of 10 at Kirkstead Sawmill and 1 of 2 at Inverloch Distillery. All other sites use five digits. Keyed rules for Hollins and Kirkstead gained 20 asset_tag cells in E-0004, and the field now has 0 stable errors in 57 clean cells. Inverloch has only two cases, so its convention is unknown.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 1 times
- check `label_regex`: 20 of 60 labels match (33%, need 30%)
- evidence: E-0001, E-0004
- transferred from problem `workorders` (K-0002)

### K-0003 · disputed

**Applies when:** All priority labels are classed unexplained and the live copy prints a Priority word. For jobs that print only a response time, treat this item's hour rows as unproven.

Priority is derivable although all 60 labels are classed unexplained: the live copy's printed word gives the code (Urgent P1, High P2, Normal P3) in 9 of 9 cases checked in E-0001, and the field has 0 stable errors in 58 clean cells. The hour rows are not established. 8 h to P2 fits c0046 but is contradicted by c0029 (labelled P1, a suspect label), 72 h to P3 rests on c0048 alone, and the 2, 4 and 24 h rows had no visible case.

- used in 0 experiments, 0 passed the gate, found false 1 time(s) (E-0001)
- shown 5 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 95%)
- evidence: E-0001
- transferred from problem `workorders` (K-0003)

### K-0004 · candidate

**Applies when:** You are about to learn a silent-only mapping, or read an only_unexplained crosstab, for a YES/NO field whose source line is sometimes missing.

The only_unexplained crosstab showed Bexley Controls as 3 of 3 YES, while the full crosstab shows 11 NO and 3 YES. E-0003 stored YES for silent Bexley jobs; removing that entry in E-0005 fixed 5 cells and broke 1. Hartwell Dynamics has the same blind spot on a smaller scale: c0080 is silent and labelled NO, but the entry gives YES (10 of 11 YES overall). The subset still scores 93% (14 of 15), so that score does not validate a mapping.

- used in 1 experiments, 1 passed the gate
- shown 4 times, opened 0 times
- check `mapping`: 14 of 15 cases agree with their key's majority over 4 keys (93%, need 80%)
- evidence: E-0003, E-0005
- transferred from problem `workorders` (K-0004)

### K-0009 · candidate

**Applies when:** A site_code label disagrees with its site's usual code, or site_code returns empty, and you are deciding whether any edit is possible.

site_name predicts site_code in 52 of 60 labels. Of the 9 stable errors at v006, 6 are empty answers on cases that load no site_code memory entry: several cases of that problem are labelled (a value of that instance), and a case of that problem is labelled (a value of that instance). Both repeats are not_found. The other 3 (several cases of that problem) carry another site's majority code and are copy slips, not a second convention. Corran Bay agrees on (a value of that instance) in only 4 of 7 labels, yet 5 empty cells carry (a value of that instance), so at least one of them is not a Corran case by its site name. This was not resolved in an experiment there.

- used in 1 experiments, 1 passed the gate
- shown 3 times, opened 0 times
- check `mapping`: 51 of 59 cases agree with their key's majority over 8 keys (86%, need 85%)
- transferred from problem `workorders` (K-0010)

### K-0015 · candidate

**Applies when:** A total_cost label is far below labour times rate plus parts, and no Total charge line is printed.

Three total_cost labels equal the parts amount alone, although a rate and time on site are printed: c0015 (23.60), c0048 (75.80) and c0078 (23.60). The extractor adds labour as the card directs, so these are not misreadings. E-0006 counted only two of them. No feature separating them from the cases that include labour is known; the search in E-0006 covered c0048 and c0078 but not c0015. Whether this is a convention or label noise is open.

*General form:* Some labels of a computed amount can equal one component of the sum. A support classifier then calls them directly supported and the error looks like a misreading, although the extractor followed the formula correctly. Group such cases by which component the label equals before deciding between a convention and label noise.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 57% of labels are unexplained (claim: >= 50%)
- evidence: E-0006, E-0001

## What we know about the extractor

### K-0011 · candidate

**Applies when:** Many fields are wrong because the extractor copies the printed form, and you are deciding whether card rules are enough or a tool is needed.

E-0001 wrote conversion rules for all fields into the cards in one step, with no tools: 256 cells fixed, 2 broken, +93 on unseen cases. At v002 both date fields, downtime_minutes, parts_cost and priority have 0 stable errors, and labour_hours has 1 in 59. The date card covered three printed forms with different day and month order. total_cost, which can need a multiplication and a sum, still has 9 stable errors in 60; their cause has not been established. This is one experiment, so the effect of any single rule was not isolated.

*General form:* A small extractor can follow written conversion rules for dates, durations, units and word-to-code translations without a tool when each printed form is covered. Start with such rules for copied-form errors. Consider a tool only for the errors that remain, after checking whether they come from arithmetic, reading or suspect labels.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0001

### K-0016 · candidate

**Applies when:** A computed amount is wrong on list lines that print a quantity and a unit price but no line amount, or a field shows 0 clean errors while the errors tool still lists some.

Under a parts_cost card that says to add the amounts of all parts lines, the extractor summed unit prices and ignored quantities in c0005 (147.30 for 504.30) and c0031 (37.90 for 75.80). E-0006 found six CSV cases with quantities above 1 and an amount column, all right. Both failures also carry into total_cost. The brief shows parts_cost at 0 errors because all 8 of its listed errors have labels marked unsupported or conflicting, yet these two labels equal quantity times unit price.

*General form:* Told to add line amounts, a small extractor may add unit prices when no line amount is printed, while handling lists that print one. Such errors can be missing from the clean error count, because a computed value that is not printed gets its label marked as unsupported. Test excluded labels against the arithmetic before accepting that a field is finished.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 50% of labels are unexplained (claim: >= 45%)
- evidence: E-0006

## Which fixes work

### K-0001 · candidate

**Applies when:** A field is empty on every case because its value is never printed, and you are deciding whether a printed key field can supply it.

One experiment (E-0002) learned site_name→site_code, technician_name→technician_id and fault_class→fault_code with learn_mapping when="always". It fixed 163 cells, broke 2, and gained +55 on 56 unseen error cells. Leave-one-out counts from the crosstabs forecast 46, 53 and 53 recovered cells; the measured net gains were 54, 54 (fault_code) and 55 (technician_id), so the count was a slightly low estimate. Keys with fewer than two agreeing cases got no entry, and minority labels under a key were left as suspect labels.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `mapping`: 53 of 60 cases agree with their key's majority over 8 keys (88%, need 80%)
- evidence: E-0002
- transferred from problem `workorders` (K-0001)

### K-0006 · candidate

**Applies when:** A YES/NO field is empty where its source line is missing, and the labels of those cases split between both values with nothing printed separating them.

Default to the majority label of the absent-line cases, guarded on the topic word appearing in no document, and leave the minority as not derivable. In an experiment there the split was only 9 NO against 8 YES. The rule still fixed 13 cells with 0 broken and +5.0 unseen gain. This rests on one experiment.

- used in 1 experiments, 1 passed the gate
- shown 4 times, opened 0 times
- check `support_rate`: 75% of labels are direct (claim: >= 75%)
- transferred from problem `workorders` (K-0006)

### K-0007 · unverified

**Applies when:** A lookup-driven or seemingly underivable field is mostly wrong because the extractor returns empty answers.

Read the documents of the empty cases for a differently worded printed line. Turn it into a short lookup, and when new keys turn up, extend the table and re-check any guard step that forbids the new outputs. In an experiment there the table plus guard fixed 20 cells. In an experiment there the empties were all unseen keys (4 h, 72 h) plus a P1 guard that blocked them, and extending both fixed 7. Rule fixes for label_not_in_docs passed the gate in 3 of 3 experiments.

- used in 0 experiments, 0 passed the gate
- shown 6 times, opened 0 times
- transferred from problem `workorders` (K-0007)

### K-0008 · unverified

**Applies when:** One field has two label conventions (zero-padded vs stripped) and the extractor copies the printed form, so a global rule would break the majority.

Run shape crosstabs on every approved key. Write a keyed rule only for keys that are 100% one shape, and describe the transformation without quoting example values. (Written with an experiment there: accepted, +9.0 cells.)

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- transferred from problem `workorders` (K-0008)

### K-0012 · candidate

**Applies when:** A field is blank because the documents have no line for it, and you plan a default value plus a keyed mapping for the exceptions.

E-0003 combined a NO default for silent warranty jobs with a silent-only manufacturer mapping: 16 fixed, 2 broken, +6.0 on unseen cases. The diagnosis said Bexley Controls would stay NO, but the stored entry was YES. The extractor followed that entry over the card default in both repeats, which accounts for 5 of the 10 remaining stable errors. The gate accepted the experiment because the net gain hid the bad entry.

*General form:* A majority default for silent cases plus a keyed mapping for the exceptions can gain cells, but learned entries may differ from the plan and they override the default. Compare each stored entry with the intended value and with the key's silent-case count. A passed gate shows a net gain, not that every entry is right.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 1 times
- check `mapping`: 53 of 60 cases agree with their key's majority over 6 keys (88%, need 80%)
- evidence: E-0003

### K-0013 · candidate

**Applies when:** The extractor copies an identifier correctly as printed, but some labels use a different format and the printed text does not show which.

In E-0004 a shape crosstab by site_name found two sites at 10 of 11 and 9 of 10 short tags, and a plain-language rule was stored for each. The small extractor applied them: asset_tag gained 20 cells against 19 predicted, with no broken cells recorded. The keys were not 100% one shape, so about 90% was enough here. This rests on one experiment, and a global tool was rejected by reasoning, not tested.

*General form:* When the printed form does not reveal which format a label uses, crosstab label shape against the available keys and write a rule only for keys that strongly favour one shape. A key at about 90% was sufficient in one experiment. Leave keys with only one or two cases without a rule.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `label_regex`: 20 of 60 labels match (33%, need 30%)
- evidence: E-0004

### K-0014 · candidate

**Applies when:** One stored if_silent entry is producing errors, and the only removal tool clears every entry of that field.

In E-0005 the trainer cleared all 3 manufacturer entries for warranty and re-added the 2 good ones with the same value and scope. The result was 5 fixed, 1 broken, +4.0 on the target and +1.0 on unseen cases, against a prediction of 4 fixed and 1 broken. The card needed no edit, because its NO default took over once the entry was gone. This is one trial.

*General form:* When a stored exception overrides a correct default, removing the exception can be enough and the instruction text can stay as it is. If the removal tool clears more than the target, list the other entries first and restore them with the same value and scope. Name the currently right cases that rely on the bad entry, so the cost is predicted as well as the gain.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0005

## How the trainer should work

### K-0005 · unverified

**Applies when:** You are writing the numeric prediction for an experiment, or judging your calibration from the logged bias.

The logged bias of -49.5 over 4 experiments comes mostly from round 1: E-0001 predicted 180 against 256, and E-0002 was logged as 46 when about 144 was meant, against 163. The two single-field predictions in round 2 were close: 16 against 16 in E-0003, and 19 against a gain of 20 on asset_tag in E-0004. E-0004's recorded 24 fixed also reflects a follow_up repair added after the prediction.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -49.5 cells over 4 experiments (claim <= -20.0)
- evidence: E-0001, E-0002, E-0003, E-0004
- transferred from problem `workorders` (K-0005)

### K-0017 · note

**Applies when:** You are about to close a field with no edit because each remaining cause has too few cases.

E-0006 closed total_cost with no edit after accounting for 7 cases, but the errors tool lists 9 for the current bundle. c0015 and c0059 have no note. c0015 belongs to the "label omits labour" cause and raises it from 2 to 3 cases, which is the trainer's own evidence bar. The no-edit decision may still be right, but its stated count was wrong.

*General form:* A decision to leave a field alone because causes are too small depends on a complete count. Reconcile the diagnosed cases with the full current error list first, since one unread case can move a cause across the evidence bar.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- evidence: E-0006

## Retired (kept so a failed idea is not re-learned)

- K-0010 (fixing): Count the agreement with crosstab before writing anything: hide each case and see whether the rest vote the same code. Learn  …[truncated] — *Duplicates K-0001, which rests on the same experiment (E-0002). Its leave-one-out check and two-case minimum are now merged into K-0001.*

