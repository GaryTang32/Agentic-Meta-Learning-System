# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

29 live items, 2 retired.

## What we know about the data

### K-0002 · candidate

**Applies when:** You are choosing which site, if any, may carry a leading-zero-stripping rule for asset_tag.

On this instance 15 of 60 asset_tag labels are stripped. The stripped sites are (a value of that instance) (8 of 10) and Juniper Lane Bakery (5 of 6). Inverloch Distillery has a single case. On the other instance it was the reverse: Inverloch was 10 of 10 stripped and Northgate was 1 of 9. A rule keyed on Northgate and Juniper fixed 15 cells and broke 0 (an experiment there). The selecting site must therefore be re-measured with a shape crosstab on each instance and never copied from a prior one.

- used in 1 experiments, 1 passed the gate
- shown 1 times, opened 0 times
- check `support_rate`: 27% of labels are unexplained (claim: >= 25%)
- transferred from problem `workorders` (K-0002)

### K-0003 · disputed

**Applies when:** You are weighing a priority word or hours table carried over from another instance, or deciding what to do with the priority errors left after a lookup is in place.

The values this item first quoted (8 h mostly P1, Urgent sometimes P2) came from another instance and were contradicted here in E-0004. On this instance 8 h is P2 (c0019, c0040), and the table in K-0029 fixed 33 cells and broke 1. After that lookup, 7 priority errors remain: c0052, c0072, c0083, c0090, c0093, c0096 and c0102. They point in five directions, but three of them (c0072, c0093, c0096) share one direction: the label is P1 where the extractor answers P2. Run a crosstab on those three before calling them noise; treat the other four as suspect labels.

- used in 0 experiments, 0 passed the gate, found false 1 time(s) (E-0004)
- shown 1 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 90%)
- evidence: E-0004
- transferred from problem `workorders` (K-0003)

### K-0004 · unverified

**Applies when:** You are reading label support, or a label split, on a YES/NO field whose source line is missing on some cases, before choosing its default.

Confirmed on this instance by an experiment there. 11 of the 15 label-NO warranty errors are classed "direct", yet five wording searches found no warranty statement, and a case of that problem has none at all. Among the 17 no-line cases of the 40 the trainer could see, labels split 9 NO and 8 YES. Five further NO errors (several cases of that problem) lie outside that count, so the split over all 60 cases is not yet measured.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 73% of labels are direct (claim: >= 65%)
- transferred from problem `workorders` (K-0004)

### K-0009 · unverified

**Applies when:** A site_code label disagrees with its site's usual code, or site_code returns empty, and you are deciding whether any edit is possible.

site_name predicts site_code in 52 of 60 labels. Of the 9 stable errors at v006, 6 are empty answers on cases that load no site_code memory entry: several cases of that problem are labelled (a value of that instance), and a case of that problem is labelled (a value of that instance). Both repeats are not_found. The other 3 (several cases of that problem) carry another site's majority code and are copy slips, not a second convention. Corran Bay agrees on (a value of that instance) in only 4 of 7 labels, yet 5 empty cells carry (a value of that instance), so at least one of them is not a Corran case by its site name. This was not resolved in an experiment there.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `mapping`: 54 of 59 cases agree with their key's majority over 7 keys (92%, need 85%)
- transferred from problem `workorders` (K-0009)

### K-0016 · candidate

**Applies when:** You are treating completed_date (or another date field) errors as underivable because they are hinted label_not_in_docs or classed unexplained.

Code classes most date labels as unexplained, yet the labels are the printed date in ISO form. On this instance a format card in an experiment there gained +55.0 on completed_date and +52.5 on reported_date, and completed_date now has 0 of 57 stable errors. reported_date keeps 6 of 60 errors, 2 of them hinted wrong_candidate. The class "unexplained" means a format conversion code does not recognise. It does not mean the date cannot be derived.

- used in 1 experiments, 1 passed the gate
- shown 5 times, opened 0 times
- check `support_rate`: 92% of labels are unexplained (claim: >= 50%)
- transferred from problem `workorders` (K-0016)

### K-0024 · candidate

**Applies when:** You are deciding whether total_cost's remaining errors are worth a fix step.

The three one-cent total_cost errors are c0006 (74.97 against 74.98), c0065 (274.27 against 274.28) and c0083 (176.22 against 176.23). In each, the label is one cent below the extractor's correct sum, and in round 3 code marked all three labels unsupported. c0026 and c0092 are marked conflicting, and c0102 is marked unsupported. That leaves 2 fixable cells, c0072 (reading) and c0073 (wrong_candidate), among 8 listed errors. E-0006 ended with no change because only 1 cell was named as fixable and a fix needs 2.

*General form:* Off-by-one-unit labels that code later marks unsupported are rounding artefacts in the labels, not extraction errors. Subtract cells marked unsupported or conflicting before you treat a field as a target, because the remainder can fall below the minimum a fix needs.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 67% of labels are unexplained (claim: >= 60%)
- evidence: E-0006

### K-0025 · candidate

**Applies when:** A site_code label disagrees with the majority code for its printed site_name, and you are deciding whether it is noise or a second convention.

site_name predicts site_code in 54 of 59 labelled cases (92%). Two of the minority labels are not random. In c0017 (Inverloch) the label is S-9989, which is Corran Bay's code. In c0030 (Fenwick) the label is S-8638, which is Inverloch's code. That pattern fits the code coming from another site named in the case, for example in a superseded or transferred order, better than it fits random label noise. Read those two cases for a second site name before you write any exception. If neither prints another site, treat them as suspect labels.

*General form:* When minority labels of a mapped code equal other keys' majority codes, check whether the case mentions a second key value before you dismiss them as noise. Random noise would not reuse codes that already exist.

- used in 1 experiments, 1 passed the gate
- shown 3 times, opened 0 times
- check `mapping`: 54 of 59 cases agree with their key's majority over 7 keys (92%, need 80%)
- evidence: E-0002

### K-0029 · candidate

**Applies when:** You are writing or extending the priority lookup on this instance, or weighing a transferred priority item against it.

On this instance priority follows Urgent=P1, High=P2, Normal=P3, and response windows 4 h=P1, 8 h=P2, 48 h or more=P3. The cases are c0003, c0022, c0042, c0046 (High=P2), c0019 and c0040 (8 h=P2), c0016 and c0031 (Normal=P3). This table fixed 33 cells and broke 1 in E-0004, even though code classes all 60 labels unexplained. It contradicts K-0003's sibling-instance claim that 8 h is mostly P1. Low=P3 is inferred and has never been observed.

*General form:* A printed categorical word or numeric window can map to a code under a different table in each instance of the same document family. Build the table from this instance's labelled cases, and mark any entry with no observed case as inferred.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 90%)
- evidence: E-0004

## What we know about the extractor

### K-0011 · unverified

**Applies when:** A field fails because the extractor copies the printed form (dates, hour formats, decimals), and you are choosing between card prose and a post tool.

Card prose that states the exact label format, with a conversion procedure, is followed by this extractor. In an experiment there, reported_date rose by +54, completed_date by +51 and labour_hours by +53.5 cells with 0 broken. The printed forms were "24.06.2026" or "2 June 2026" for dates, and "4:00" or "0 h 30 min" for hours. This is now 2 experiments across two instances.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- transferred from problem `workorders` (K-0011)

### K-0021 · unverified

**Applies when:** A card gives a "when nothing is found, answer X" default and a field's errors all equal X.

The extractor answers with a card's not-found default whenever the named line wording is missing. On warranty several cases of that problem it answered how=default with the snippet "No warranty line printed", in both repeats (an experiment there), and an experiment there confirmed this. The extractor is not missing the value in another wording: an experiment there found none, so on these cases the default is the only possible answer, and only its value is in question.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `support_rate`: 27% of labels are unexplained (claim: <= 35%)
- transferred from problem `workorders` (K-0022)

## Which fixes work

### K-0001 · candidate

**Applies when:** A field is empty on every case because its value is never printed, and you are deciding whether a printed key field can supply it.

The three code fields (site code, fault code, technician id) had key consistency of 85–87% on crosstab, from site name, fault class and technician name. Loading the mappings into memory with learn_mapping when="always" fixed 163 cells, broke 0, and gained +54 on unseen cases (an experiment there, 1 experiment). Minority labels under a key, such as a case of that problem (a value of that instance) under (a value of that instance), stayed wrong; treat them as suspect labels, not as exceptions to encode. The claim that card rewrites disturb unrelated fields was not measured: the rewrites were withdrawn before the run.

- used in 2 experiments, 1 passed the gate
- shown 3 times, opened 0 times
- check `mapping`: 54 of 59 cases agree with their key's majority over 7 keys (92%, need 90%)
- transferred from problem `workorders` (K-0001)

### K-0006 · unverified

**Applies when:** A YES/NO field is empty where its source line is missing, and the labels of those cases split between both values with nothing printed separating them.

Default to the majority label of the absent-line cases, guarded on the topic word appearing in no document, and leave the minority as not derivable. In an experiment there the split was only 9 NO against 8 YES. The rule still fixed 13 cells with 0 broken and +5.0 unseen gain. This rests on one experiment.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 73% of labels are direct (claim: >= 75%)
- transferred from problem `workorders` (K-0006)

### K-0007 · candidate

**Applies when:** A lookup-driven or seemingly underivable field is mostly wrong because the extractor returns empty answers.

Read the documents of the empty cases for a differently worded printed line. Turn it into a short lookup, and when new keys turn up, extend the table and re-check any guard step that forbids the new outputs. In an experiment there the table plus guard fixed 20 cells. In an experiment there the empties were all unseen keys (4 h, 72 h) plus a P1 guard that blocked them, and extending both fixed 7. Rule fixes for label_not_in_docs passed the gate in 3 of 3 experiments.

- used in 1 experiments, 1 passed the gate
- shown 3 times, opened 0 times
- transferred from problem `workorders` (K-0007)

### K-0010 · unverified

**Applies when:** A field is empty on nearly every case because its value is never printed, and a printed key field predicts it with high crosstab consistency.

The fix has two parts. Add learn_mapping with when="always" from the printed key, and remove the card text telling the extractor to return empty. Here an experiment there fixed 162 cells (site_code +53, technician_id +53, fault_code +56) with 0 broken, at key consistency of 80–100% per technician and 86% overall for site. Minority labels under a key were left unencoded. This now rests on 2 experiments on two instances of this problem.

- used in 1 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `mapping`: 54 of 59 cases agree with their key's majority over 7 keys (92%, need 80%)
- transferred from problem `workorders` (K-0010)

### K-0012 · unverified

**Applies when:** A coded field is empty where the documents print a categorical word that the card does not map, and a first rewrite broke a case that was already right.

Extend the existing lookup with the missing words and keep the original order of the steps that already worked. In an experiment there (+18.0, 0 broken), a first draft with "word wins" and "never empty" lines flipped a case of that problem from P3 to P2, and the draft without them passed. The trainer did not open a case of that problem, so it is unverified that those lines caused the flip rather than run noise. This rests on 1 experiment.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- transferred from problem `workorders` (K-0012)

### K-0013 · unverified

**Applies when:** A format-convention error (such as zero padding) affects only part of a field, and only one value of a visible key separates the affected cases cleanly.

Write a keyed rule for the clean key value only, cite only cases the rule reaches, and leave mixed keys alone. In an experiment there a rule keyed on the one site with 10 of 10 stripped labels fixed 8 cells and broke 1. The same edit also replaced a card example that contradicted the rule, so the two changes' effects are not separated. Unseen gain was only +1.0, and the item rests on 1 experiment.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- transferred from problem `workorders` (K-0013)

### K-0014 · candidate

**Applies when:** A field's errors are all hinted label_not_in_docs and you are deciding whether to write a rule or leave them as underivable.

The label_not_in_docs hint was attached to the targets of 3 rule experiments (experiments there), and all 3 passed the gate. an experiment there alone fixed 17 of a hinted 12. In each, the label came from a printed line the card did not use, or from a convention keyed on a printed field. Only cells whose digits appear in no document were truly underivable: 4 asset_tag cases.

- used in 1 experiments, 1 passed the gate
- shown 4 times, opened 0 times
- transferred from problem `workorders` (K-0014)

### K-0017 · unverified

**Applies when:** You are writing a card rule that turns a printed number (hours, counts) into a code, and you are deciding between ranges and an explicit table.

In an experiment there's pre-run check, a range rule ("above 36") sent a case of that problem (72 h) to P1. An explicit value-to-code table for each observed window (2, 4 and 8 h to P1, 24 h to P2, 48 and 72 h to P3) then fixed 53 cells and broke 0. The evidence for the range failure is one case in one pre-check, so this is a preference, not a measured failure rate.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- transferred from problem `workorders` (K-0017)

### K-0018 · unverified

**Applies when:** A field's errors are the printed value with leading zeros removed, but most labels keep the printed form.

A shape crosstab by site, with keyed rules only on sites that are 80% or more stripped, fixed 15 cells and broke 0 in an experiment there. The trainer had predicted 6 breaks from the minority five-digit cases at those sites, and none broke. The lint refuses rule text that quotes example values, so state the operation only. Five stripped error cases at other sites remain without a selector.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- transferred from problem `workorders` (K-0018)

### K-0020 · candidate

**Applies when:** A code field is empty on every case, its cards say to return empty, and a printed key field (name, class) predicts it with about 90% agreement.

learn_mapping with when="always" from the printed key, plus card text telling the extractor to copy the memory value instead of returning empty, filled three never-printed code fields at once. Measured in an experiment there: 165 fixed, 0 broken, +55.0 on unseen cases. The key consistencies were 88% (fault_class→fault_code), 87% (technician_name→technician_id) and 90% (site_name→site_code). Minority labels, such as the Lubrication exceptions several cases of that problem, were left wrong rather than ruled. This rests on one experiment covering three fields.

- used in 3 experiments, 2 passed the gate
- shown 3 times, opened 0 times
- check `mapping`: 54 of 59 cases agree with their key's majority over 7 keys (92%, need 85%)
- transferred from problem `workorders` (K-0020)

### K-0026 · candidate

**Applies when:** A large fix is rejected because a field it did not target lost a few cells, and you plan to repair it by adding a tool or card text to that field in the same experiment.

In the E-0002 repair turn, a pre tool giving total_cost a deterministic sum, plus a how_to_get rewrite, cut the collateral loss only from 3.0 cells to 1.8. The allowance was 1.3, so the experiment stayed rejected. The trainer called the loss arithmetic noise but did not identify which total_cost cells had flipped before writing the repair. Before repairing, identify the flipped cells; if they are the existing cent-off or large-mismatch errors, a sum tool is not the right target. This rests on 1 trial.

*General form:* A same-turn repair aimed at a collateral loss reduced the loss but did not clear the gate. Identify the flipped cells first, and consider resubmitting the main fix unchanged rather than bundling an untargeted repair into it.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 0 of 1 matching experiments passed the gate (0%; claim <= 0% over at least 1)
- evidence: E-0002

### K-0027 · candidate

**Applies when:** A large fix was rejected only because a field it did not target lost a few cells, and you are deciding whether to resubmit it or add a repair.

E-0002's mapping (162 fixed, 0 broken) was rejected because total_cost lost 1.8 cells against an allowance of 1.3. In E-0003 the same mapping, with shorter cards and no repair tool, was accepted: 162 fixed, 1 broken, total_cost -0.5. This is one resubmission. The flipped cost cells were never listed, so it cannot tell whether the shorter wording helped or the noise (±0.5) moved. Either way, resubmitting beat repairing: K-0026's repair tool only cut the loss to 1.8.

*General form:* When a fix with a large, clean gain is rejected for a loss near the noise level in an untargeted field, resubmit it with minimal changes before building a repair. One trial does not show whether trimming the wording matters. List the damaged cells first so the next case can tell.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 1 of 2 matching experiments passed the gate (50%; claim >= 50% over at least 2)
- evidence: E-0002, E-0003

### K-0028 · candidate

**Applies when:** A field is classed unexplained or label_not_in_docs, but the documents print a categorical word or a numeric window that the extractor maps wrongly or leaves empty.

Run doc_search per printed word and per window. Take the label for each from the stable cases and write a short explicit lookup. Add a rule never to answer empty when the line is present. Skip any word that has a single contradicting case. (Written with E-0004: accepted, +34.0 cells.)

*General form:* When labels look underivable, tabulate the printed keyword or window against the labels first. A small explicit lookup with a no-empty guard usually turns most of the errors right, and the one-off exceptions are left alone.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- evidence: E-0004

### K-0030 · candidate

**Applies when:** A normalisation such as leading-zero stripping applies to some labels and not others, and the tag itself shows no pattern.

A shape crosstab of asset_tag by site_name found two sites that were mostly in the stripped shape: Aldgate 6 of 7 and Eskdale 5 of 6. Keyed memory rules on those two sites, written in words without example values, fixed 13 cells, broke 0 and gained +3 on unseen cases (E-0005). Keys of 83–86% purity were therefore enough, because the minority cells at those sites were already wrong or flagged conflicting. The manufacturer crosstab, at 67–88%, was mixed across all values and was rightly passed over. This rests on 1 experiment.

*General form:* When a format convention is mixed across a field, choose the key that has a few nearly pure values while all its other values are pure in the opposite shape. Attach the rule only to those values. A purity of about 85% per key value was enough, with no breakage. Describe the convention in words, because rules that quote example answers are rejected.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 3 of 4 matching experiments passed the gate (75%; claim >= 75% over at least 3)
- evidence: E-0005

## How to generalise

### K-0019 · unverified

**Applies when:** You are about to apply a knowledge item transferred from another instance of the same problem, and it quotes specific values, codes or percentages.

Specific value tables have now failed to transfer three times. Two transferred items failed on the other instance. Here, K-0003's "8 h is mostly P1" was false: c0019 and c0040 label 8 h as P2. The method in the same items did transfer: a printed-word and window lookup fixed 33 cells and broke 1 in E-0004.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- evidence: E-0004
- transferred from problem `workorders` (K-0019)

## How the trainer should work

### K-0005 · unverified

**Applies when:** You are writing the numeric prediction for any rule, mapping or keyed rule, including small single-field edits.

Predictions run low on this instance. The mean of predicted minus measured fixes is -126.5 over 2 experiments: an experiment there predicted 150 and measured 268, and an experiment there predicted 30 and measured 165. Both under-predictions were on field-wide rules or mappings, where the trainer counted the cases in its notes rather than the erroring cells the change reaches.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- transferred from problem `workorders` (K-0005)

### K-0015 · unverified

**Applies when:** You are about to close a field with no edit and your diagnosis names fewer cases than the field's stable-error list.

an experiment there stopped completed_date with no edit, claiming 4 stable errors when the errors list held 8. several cases of that problem, which show the same report-versus-label date disagreement, and a case of that problem, an empty answer like a case of that problem, were never read. The stopping test the trainer wrote ("planned wins in 3 or more cases, or a fallback fixes 2 or more") was therefore never run, and the unread cases could have met it. The decision may still be right, but it was not measured. This rests on one experiment.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- transferred from problem `workorders` (K-0015)

### K-0023 · candidate

**Applies when:** You are writing the numeric fixed-cell prediction for an experiment.

Over 5 experiments, predictions averaged 29.2 cells below the measured fixes. The pairs were E-0001 150 against 235, E-0002 140 against 162, E-0003 150 against 162, E-0004 9 against 33, and E-0005 10 against 13. In E-0005 the trainer predicted from the 11 stable errors that the rule's trigger reaches, as coached, and was off by only 3. Those 3 extra fixes were flaky cells. In E-0004 the trainer counted inspected cases and was off by 24.

*General form:* Predict fixes from how many error cells the fix's condition reaches, not from the cases you inspected. A rule fires on every case that matches its trigger, and that count includes flaky cells that are not stable errors.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -29.2 cells over 5 experiments (claim <= -5.0)
- evidence: E-0001, E-0002, E-0003, E-0004, E-0005

### K-0031 · candidate

**Applies when:** You are choosing which field to work on next, and the field with the most listed errors has labels flagged unsupported or conflicting.

In E-0006 the trainer chose total_cost because it had the most stable errors left. Of its 8 listed errors, 6 are hinted label_not_in_docs and 4 of those are marked unsupported or conflicting. Only 1 cell was named as fixable, so code ended the step with no change and the step was spent for nothing. The count that matters is errors minus flagged labels.

*General form:* Rank candidate fields by the error cells whose labels are not flagged unsupported or conflicting, not by raw error count. A field left mostly with flagged labels cannot reach the minimum gain a fix needs.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 67% of labels are unexplained (claim: >= 60%)
- evidence: E-0006

## Retired (kept so a failed idea is not re-learned)

- K-0008 (fixing): Run shape crosstabs on every approved key. Write a keyed rule only for keys that are 100% one shape, and describe the transfo …[truncated] — *This item is superseded by K-0030. Its demand that key values be 100% one shape is stricter than needed: E-0005 put keyed rules on site values of 83–86% purity, fixed 13 cells and broke 0. Keeping it would make trainers skip usable keys.*
- K-0022 (fixing): The mapping fix (learn_mapping with when="always", plus cards that say to copy the memory value) worked on its targets in E-0 …[truncated] — *Its "failed" status is contradicted by E-0003: the same mapping, resubmitted, was accepted with 162 fixed and 1 broken, and total_cost lost only 0.5 cells. That rules out the rival it named. The lesson that survives is kept in a revised K-0027.*

