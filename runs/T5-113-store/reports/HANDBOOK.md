# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

32 live items, 2 retired.

## What we know about the data

### K-0002 · unverified

**Applies when:** You are choosing which site, if any, may carry a leading-zero-stripping rule for asset_tag.

On this instance 15 of 60 asset_tag labels are stripped. The stripped sites are (a value of that instance) (8 of 10) and Juniper Lane Bakery (5 of 6). (a value of that instance) has a single case. On the other instance it was the reverse: Inverloch was 10 of 10 stripped and Northgate was 1 of 9. A rule keyed on Northgate and Juniper fixed 15 cells and broke 0 (an experiment there). The selecting site must therefore be re-measured with a shape crosstab on each instance and never copied from a prior one.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 28% of labels are unexplained (claim: >= 25%)
- transferred from problem `workorders` (K-0002)

### K-0004 · unverified

**Applies when:** You are reading label support, or a label split, on a YES/NO field whose source line is missing on some cases, before choosing its default.

Confirmed on this instance by an experiment there. 11 of the 15 label-NO warranty errors are classed "direct", yet five wording searches found no warranty statement, and a case of that problem has none at all. Among the 17 no-line cases of the 40 the trainer could see, labels split 9 NO and 8 YES. Five further NO errors (several cases of that problem) lie outside that count, so the split over all 60 cases is not yet measured.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 72% of labels are direct (claim: >= 65%)
- transferred from problem `workorders` (K-0004)

### K-0008 · unverified

**Applies when:** A site_code label disagrees with its site's usual code, or site_code returns empty, and you are deciding whether any edit is possible.

site_name predicts site_code in 52 of 60 labels. Of the 9 stable errors at v006, 6 are empty answers on cases that load no site_code memory entry: several cases of that problem are labelled (a value of that instance), and a case of that problem is labelled (a value of that instance). Both repeats are not_found. The other 3 (several cases of that problem) carry another site's majority code and are copy slips, not a second convention. Corran Bay agrees on (a value of that instance) in only 4 of 7 labels, yet 5 empty cells carry (a value of that instance), so at least one of them is not a Corran case by its site name. This was not resolved in an experiment there.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `mapping`: 50 of 59 cases agree with their key's majority over 8 keys (85%, need 85%)
- transferred from problem `workorders` (K-0009)

### K-0015 · candidate

**Applies when:** You are treating completed_date (or another date field) errors as underivable because they are hinted label_not_in_docs or classed unexplained.

Code classes most date labels as unexplained, yet the labels are the printed date in ISO form. On this instance a format card in an experiment there gained +55.0 on completed_date and +52.5 on reported_date, and completed_date now has 0 of 57 stable errors. reported_date keeps 6 of 60 errors, 2 of them hinted wrong_candidate. The class "unexplained" means a format conversion code does not recognise. It does not mean the date cannot be derived.

- used in 1 experiments, 1 passed the gate
- shown 3 times, opened 0 times
- check `support_rate`: 35% of labels are unexplained (claim: >= 50%)
- transferred from problem `workorders` (K-0016)

### K-0022 · unverified

**Applies when:** You are deciding whether total_cost's remaining errors are worth a fix step.

The three one-cent total_cost errors are a case of that problem (74.97 against 74.98), a case of that problem ((a value of that instance) against 274.28) and a case of that problem ((a value of that instance) against 176.23). In each, the label is one cent below the extractor's correct sum, and in round 3 code marked all three labels unsupported. several cases of that problem are marked conflicting, and a case of that problem is marked unsupported. That leaves 2 fixable cells, a case of that problem (reading) and a case of that problem (wrong_candidate), among 8 listed errors. an experiment there ended with no change because only 1 cell was named as fixable and a fix needs 2.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `support_rate`: 62% of labels are unexplained (claim: >= 60%)
- transferred from problem `workorders` (K-0024)

### K-0023 · disputed

**Applies when:** A site_code label disagrees with the majority code for its labelled site_name, the documents print only one site, and you are deciding whether the mapping or the site_name label is wrong.

Labelled site_name predicts site_code in 50 of 59 cases (85%). In E-0002 the trainer opened five minority cases (c0012, c0036, c0061, c0106, c0119). It reported one printed site in each, with the code following that printed site, so the site_name label was the wrong part. The mapping on majority codes was part of a change that fixed 168 cells and broke 0. The other minority cases were not reported on and remain unexplained.

- used in 0 experiments, 0 passed the gate, found false 1 time(s) (E-0002)
- shown 2 times, opened 0 times
- check `mapping`: 50 of 59 cases agree with their key's majority over 8 keys (85%, need 80%)
- evidence: E-0002
- transferred from problem `workorders` (K-0025)

### K-0027 · unverified

**Applies when:** You are extending the priority lookup, or the extractor returns empty on a response time the card does not list.

The transferred table agrees with this instance wherever it was compared: High=P2, 8 h=P2, 48 h and 72 h=P3 (E-0003), and 4 h=P1 in both c0030 and c0096. This instance adds 24 h=P2 (3 cases) and 2 h=P1 (3 of 4 visible cases; c0015 is P2). The 4 h entry was already in this item when E-0003 ran without it, and those two cases stayed wrong. Low=P3 remains inferred.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 90%)
- evidence: E-0003
- transferred from problem `workorders` (K-0029)

### K-0032 · candidate

**Applies when:** You are deciding whether the remaining asset_tag errors are label noise or a convention.

In 16 of the 17 stable asset_tag errors, the label is the extractor's answer with its leading zeros removed. The exception is c0120, where the number itself differs. The other 43 of 60 labels keep five digits. E-0001 set these errors aside as noise, but a single transformation behind 16 of 17 is a mixed convention. What decides which form a label takes is not established: a crosstab on raw values cannot show it, because all 60 tags are distinct.

*General form:* When nearly all errors in a field are the same transformation of the correct reading, treat them as a mixed convention and not as random noise. For identifiers that are unique per case, compare the shape of the label across keys, since a crosstab of raw values shows low consistency whatever the convention is.

- used in 1 experiments, 1 passed the gate
- shown 1 times, opened 0 times
- check `label_regex`: 43 of 60 labels match (72%, need 60%)
- evidence: E-0001

## What we know about the extractor

### K-0010 · unverified

**Applies when:** A field fails because the extractor copies the printed form (dates, hour formats, decimals), and you are choosing between card prose and a post tool.

Card prose that states the exact label format, with a conversion procedure, is followed by this extractor. In an experiment there, reported_date rose by +54, completed_date by +51 and labour_hours by +53.5 cells with 0 broken. The printed forms were "24.06.2026" or "2 June 2026" for dates, and "4:00" or "0 h 30 min" for hours. This is now 2 experiments across two instances.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- transferred from problem `workorders` (K-0011)

### K-0020 · candidate

**Applies when:** A card gives a "when nothing is found, answer X" default and a field's errors all equal X.

The extractor answers with a card's not-found default whenever the named line wording is missing. On warranty several cases of that problem it answered how=default with the snippet "No warranty line printed", in both repeats (an experiment there), and an experiment there confirmed this. The extractor is not missing the value in another wording: an experiment there found none, so on these cases the default is the only possible answer, and only its value is in question.

- used in 1 experiments, 1 passed the gate
- shown 1 times, opened 0 times
- check `support_rate`: 28% of labels are unexplained (claim: <= 35%)
- transferred from problem `workorders` (K-0021)

### K-0031 · candidate

**Applies when:** A field with a word or number lookup in its card still has many empty answers, and the errors are hinted label_not_in_docs.

The priority card from E-0001 lists two words and two response times and says to return empty for anything else. Of the 23 stable errors left, 20 are empty answers. In c0008, one run cited "Response required within 2 hours" and still returned empty, because 2 hours is not in the table. Only that one empty case was opened, so the share caused by missing table entries is not yet known.

*General form:* The small model obeys "if not listed, return empty" literally: it can find the relevant line and still answer nothing. Empty answers after a partial lookup may therefore mark gaps in the table, even when the error hint says the label is not in the documents, because a mapped label is never printed as such.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 90%)
- evidence: E-0001

## Which fixes work

### K-0001 · unverified

**Applies when:** A field is empty on every case because its value is never printed, and you are deciding whether a printed key field can supply it.

The three code fields (site code, fault code, technician id) had key consistency of 85–87% on crosstab, from site name, fault class and technician name. Loading the mappings into memory with learn_mapping when="always" fixed 163 cells, broke 0, and gained +54 on unseen cases (an experiment there, 1 experiment). Minority labels under a key, such as a case of that problem (a value of that instance) under (a value of that instance), stayed wrong; treat them as suspect labels, not as exceptions to encode. The claim that card rewrites disturb unrelated fields was not measured: the rewrites were withdrawn before the run.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `mapping`: 50 of 59 cases agree with their key's majority over 8 keys (85%, need 90%)
- transferred from problem `workorders` (K-0001)

### K-0006 · unverified

**Applies when:** A YES/NO field is empty where its source line is missing, and the labels of those cases split between both values with nothing printed separating them.

Default to the majority label of the absent-line cases, guarded on the topic word appearing in no document, and leave the minority as not derivable. In an experiment there the split was only 9 NO against 8 YES. The rule still fixed 13 cells with 0 broken and +5.0 unseen gain. This rests on one experiment.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 72% of labels are direct (claim: >= 75%)
- transferred from problem `workorders` (K-0006)

### K-0007 · unverified

**Applies when:** A lookup-driven or seemingly underivable field is mostly wrong because the extractor returns empty answers.

Read the documents of the empty cases for a differently worded printed line. Turn it into a short lookup, and when new keys turn up, extend the table and re-check any guard step that forbids the new outputs. In an experiment there the table plus guard fixed 20 cells. In an experiment there the empties were all unseen keys (4 h, 72 h) plus a P1 guard that blocked them, and extending both fixed 7. Rule fixes for label_not_in_docs passed the gate in 3 of 3 experiments.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- transferred from problem `workorders` (K-0007)

### K-0009 · candidate

**Applies when:** A field is empty on nearly every case because its value is never printed, a printed key predicts it at roughly 80% or better, and you are deciding what the card should say alongside the mapping.

In E-0002, learn_mapping with when="always" plus a card procedure that copies the memory value fixed 168 cells with 0 broken and gained 54 on unseen cases. It covered site_code, technician_id and fault_code, with key consistency of 85%, 90% and 97%. The cards kept "return empty" as the last step when no memory value is loaded, so that text need not be deleted, only placed after the memory step. Mapping and card were changed together, so their separate effects are not measured. This is one experiment here, covering three fields.

- used in 1 experiments, 1 passed the gate
- shown 1 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0002
- transferred from problem `workorders` (K-0010)

### K-0011 · unverified

**Applies when:** A coded field is empty where the documents print a categorical word that the card does not map, and a first rewrite broke a case that was already right.

Extend the existing lookup with the missing words and keep the original order of the steps that already worked. In an experiment there (+18.0, 0 broken), a first draft with "word wins" and "never empty" lines flipped a case of that problem from P3 to P2, and the draft without them passed. The trainer did not open a case of that problem, so it is unverified that those lines caused the flip rather than run noise. This rests on 1 experiment.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- transferred from problem `workorders` (K-0012)

### K-0012 · unverified

**Applies when:** A format-convention error (such as zero padding) affects only part of a field, and only one value of a visible key separates the affected cases cleanly.

Write a keyed rule for the clean key value only, cite only cases the rule reaches, and leave mixed keys alone. In an experiment there a rule keyed on the one site with 10 of 10 stripped labels fixed 8 cells and broke 1. The same edit also replaced a card example that contradicted the rule, so the two changes' effects are not separated. Unseen gain was only +1.0, and the item rests on 1 experiment.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- transferred from problem `workorders` (K-0013)

### K-0013 · unverified

**Applies when:** A field's errors are all hinted label_not_in_docs and you are deciding whether to write a rule or leave them as underivable.

The label_not_in_docs hint was attached to the targets of 3 rule experiments (experiments there), and all 3 passed the gate. an experiment there alone fixed 17 of a hinted 12. In each, the label came from a printed line the card did not use, or from a convention keyed on a printed field. Only cells whose digits appear in no document were truly underivable: 4 asset_tag cases.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- transferred from problem `workorders` (K-0014)

### K-0016 · unverified

**Applies when:** You are writing a card rule that turns a printed number (hours, counts) into a code, and you are deciding between ranges and an explicit table.

In an experiment there's pre-run check, a range rule ("above 36") sent a case of that problem (72 h) to P1. An explicit value-to-code table for each observed window (2, 4 and 8 h to P1, 24 h to P2, 48 and 72 h to P3) then fixed 53 cells and broke 0. The evidence for the range failure is one case in one pre-check, so this is a preference, not a measured failure rate.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- transferred from problem `workorders` (K-0017)

### K-0017 · unverified

**Applies when:** A field's errors are the printed value with leading zeros removed, but most labels keep the printed form.

A shape crosstab by site, with keyed rules only on sites that are 80% or more stripped, fixed 15 cells and broke 0 in an experiment there. The trainer had predicted 6 breaks from the minority five-digit cases at those sites, and none broke. The lint refuses rule text that quotes example values, so state the operation only. Five stripped error cases at other sites remain without a selector.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- transferred from problem `workorders` (K-0018)

### K-0019 · unverified

**Applies when:** A code field is empty on every case, its cards say to return empty, and a printed key field (name, class) predicts it with about 90% agreement.

learn_mapping with when="always" from the printed key, plus card text telling the extractor to copy the memory value instead of returning empty, filled three never-printed code fields at once. Measured in an experiment there: 165 fixed, 0 broken, +55.0 on unseen cases. The key consistencies were 88% (fault_class→fault_code), 87% (technician_name→technician_id) and 90% (site_name→site_code). Minority labels, such as the Lubrication exceptions several cases of that problem, were left wrong rather than ruled. This rests on one experiment covering three fields.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `mapping`: 50 of 59 cases agree with their key's majority over 8 keys (85%, need 85%)
- transferred from problem `workorders` (K-0020)

### K-0024 · unverified

**Applies when:** A large fix is rejected because a field it did not target lost a few cells, and you plan to repair it by adding a tool or card text to that field in the same experiment.

In the an experiment there repair turn, a pre tool giving total_cost a deterministic sum, plus a how_to_get rewrite, cut the collateral loss only from 3.0 cells to 1.8. The allowance was 1.3, so the experiment stayed rejected. The trainer called the loss arithmetic noise but did not identify which total_cost cells had flipped before writing the repair. Before repairing, identify the flipped cells; if they are the existing cent-off or large-mismatch errors, a sum tool is not the right target. This rests on 1 trial.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- transferred from problem `workorders` (K-0026)

### K-0025 · unverified

**Applies when:** A large fix was rejected only because a field it did not target lost a few cells, and you are deciding whether to resubmit it or add a repair.

an experiment there's mapping (162 fixed, 0 broken) was rejected because total_cost lost 1.8 cells against an allowance of 1.3. In an experiment there the same mapping, with shorter cards and no repair tool, was accepted: 162 fixed, 1 broken, total_cost -0.5. This is one resubmission. The flipped cost cells were never listed, so it cannot tell whether the shorter wording helped or the noise (±0.5) moved. Either way, resubmitting beat repairing: another lesson there's repair tool only cut the loss to 1.8.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- transferred from problem `workorders` (K-0027)

### K-0026 · unverified

**Applies when:** A field is classed unexplained or label_not_in_docs, but the documents print a categorical word or a numeric window that the extractor maps wrongly or leaves empty.

Run doc_search per printed word and per window. Take the label for each from the stable cases and write a short explicit lookup. Add a rule never to answer empty when the line is present. Skip any word that has a single contradicting case. (Written with an experiment there: accepted, +34.0 cells.)

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- transferred from problem `workorders` (K-0028)

### K-0028 · unverified

**Applies when:** A normalisation such as leading-zero stripping applies to some labels and not others, and the tag itself shows no pattern.

A shape crosstab of asset_tag by site_name found two sites that were mostly in the stripped shape: Aldgate 6 of 7 and Eskdale 5 of 6. Keyed memory rules on those two sites, written in words without example values, fixed 13 cells, broke 0 and gained +3 on unseen cases (an experiment there). Keys of 83–86% purity were therefore enough, because the minority cells at those sites were already wrong or flagged conflicting. The manufacturer crosstab, at 67–88%, was mixed across all values and was rightly passed over. This rests on 1 experiment.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- transferred from problem `workorders` (K-0030)

### K-0033 · candidate

**Applies when:** A card's lookup returns empty for unlisted printed values, and you are extending the table or judging the empty answers left after extending it.

In E-0003, replacing a short priority lookup with an exact table of the values seen in visible cases fixed 17 cells and broke 0. The table kept the "not listed, return empty" line, so the same failure came back for the next unseen value: c0030 and c0096 both cite "Response required within 4 hours" and answer empty in both repeats, label P1. The other 4 of the 6 remaining errors are non-empty answers that disagree with the label, so they are a different problem.

*General form:* An exact table built from visible cases repairs the refusals it lists and keeps refusing every value it does not list. After such a fix, separate the remaining empty answers, which are table gaps, from the remaining wrong answers, which are label conflicts. Only the first group is evidence that the table is incomplete.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0003

### K-0034 · candidate

**Applies when:** Labels drop leading zeros in some cases only, and you are using a shape crosstab to decide which key values follow that convention.

The keyed rule for Aldgate (11 of 13 labels stripped) fixed 9 cells and broke 0 in E-0004. The shape crosstab shows Hollins as only 67% consistent, with two four-digit labels and one three-digit label, but the three-digit one is AT-546, printed AT-00546, so all 3 Hollins labels are stripped. Lowther (13 of 13) and Dunmore (10 of 10) keep five digits. Three cases is thin support for Hollins, and 4 of the 5 remaining asset_tag errors are still pure zero-stripping.

*General form:* A shape crosstab can understate a convention, because one transformation yields several output shapes when inputs carry different amounts of padding. Group labels by whether the transformation was applied, not by the resulting shape, before judging a key inconsistent. A rule limited to a key with strong agreement worked without breakage in the one trial here.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `label_regex`: 17 of 60 labels match (28%, need 25%)
- evidence: E-0004

## How to generalise

### K-0018 · unverified

**Applies when:** You are about to apply a knowledge item transferred from another instance of the same problem, and it quotes specific values, codes or percentages.

Specific value tables have now failed to transfer three times. Two transferred items failed on the other instance. Here, another lesson there's "8 h is mostly P1" was false: several cases of that problem label 8 h as P2. The method in the same items did transfer: a printed-word and window lookup fixed 33 cells and broke 1 in an experiment there.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- transferred from problem `workorders` (K-0019)

## How the trainer should work

### K-0005 · unverified

**Applies when:** You are writing the numeric prediction for a change that applies to a whole field or to several fields at once.

Both predictions this round were low by the same factor of about 1.7: E-0001 predicted 150 and measured 256, and E-0002 predicted 100 and measured 168. The mean of predicted minus measured is -87.0 over 2 experiments. Both were field-wide changes that broke 0 cells. This says nothing yet about narrow single-field edits.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -87.0 cells over 2 experiments (claim <= -50.0)
- evidence: E-0001, E-0002
- transferred from problem `workorders` (K-0005)

### K-0014 · unverified

**Applies when:** You are about to fix or close a field, and your open notes cover fewer cases than its current stable-error list.

In E-0005 the labour_hours step ended with no edit because its single open note (c0015, label equal to the estimated labour) named 0 fixable cells. The error list held 5 cases. Three of the four without an open note (c0039, c0079, c0103) are empty not_found answers in both repeats, a different failure from the wrong number in c0015. Whether those three are fixable was not measured. This rests on one experiment here and one similar early stop on an earlier instance.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- evidence: E-0005
- transferred from problem `workorders` (K-0015)

### K-0021 · unverified

**Applies when:** You are writing the numeric fixed-cell prediction for an experiment and have counted only the wrong cells you can see.

All 4 predictions here were low, by 45.8 cells on average. In the three experiments with an unseen gain on view, most of the shortfall matches the gain on unseen cases: E-0002 predicted 100, gained 54 unseen and measured 168; E-0003 predicted 12, gained 4 and measured 17; E-0004 predicted 5, gained 5 and measured 9. The visible count is therefore a floor when the rule also reaches held-back cases.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -45.8 cells over 4 experiments (claim <= -5.0)
- evidence: E-0001, E-0002, E-0003, E-0004
- transferred from problem `workorders` (K-0023)

### K-0029 · unverified

**Applies when:** You are choosing which field to work on next, and the field with the most listed errors has labels flagged unsupported or conflicting.

In an experiment there the trainer chose total_cost because it had the most stable errors left. Of its 8 listed errors, 6 are hinted label_not_in_docs and 4 of those are marked unsupported or conflicting. Only 1 cell was named as fixable, so code ended the step with no change and the step was spent for nothing. The count that matters is errors minus flagged labels.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `support_rate`: 62% of labels are unexplained (claim: >= 60%)
- transferred from problem `workorders` (K-0031)

## Retired (kept so a failed idea is not re-learned)

- K-0003 (data): The values this item first quoted (8 h mostly P1, Urgent sometimes P2) came from another instance and were contradicted here  …[truncated] — *Superseded by K-0027, which holds the value table and now has local evidence. K-0003 opens by quoting a disowned value (8 h mostly P1), and in E-0003 the trainer marked it false for that value although its text says 8 h is P2. Its list of leftover errors belongs to another instance.*
- K-0030 (fixing): Learn a mapping from the printed key with when="always". Rewrite the card as a procedure: printed code first, then the memory …[truncated] — *Duplicates K-0009, which now carries the E-0002 result. Its extra step, dropping keys with fewer than two agreeing cases, is already done by learn_mapping in code: E-0002 skipped one thin key automatically.*

