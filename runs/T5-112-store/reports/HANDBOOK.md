# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

30 live items, 4 retired.

## What we know about the data

### K-0002 · disputed

**Applies when:** asset_tag errors remain where the answer and label share digits but differ in leading zeros, and you need to know what has been measured about where that happens.

Of the 18 asset_tag errors, 14 are the extracted tag without its leading zeros and 4 (c0001, c0003, c0031, c0120) are different numbers. E-0004's shape crosstab puts short labels at Inverloch Distillery (8 of 9) and Corran Bay Terminal (6 of 6), against 1 of 9 at Garrow Hill Quarry and 0 of 36 elsewhere. E-0004 predicted 9 fixes but submitted no edit, so the site split is observed and its effect as a fix is untested.

- used in 0 experiments, 0 passed the gate, found false 1 time(s) (E-0004)
- shown 1 times, opened 0 times
- check `label_regex`: 45 of 60 labels match (75%, need 70%)
- evidence: E-0004
- transferred from problem `workorders` (K-0002)

### K-0004 · unverified

**Applies when:** You are reading label support, or a label split, on a YES/NO field whose source line is missing on some cases, before choosing its default.

Confirmed on this instance by an experiment there. 11 of the 15 label-NO warranty errors are classed "direct", yet five wording searches found no warranty statement, and a case of that problem has none at all. Among the 17 no-line cases of the 40 the trainer could see, labels split 9 NO and 8 YES. Five further NO errors (several cases of that problem) lie outside that count, so the split over all 60 cases is not yet measured.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 68% of labels are direct (claim: >= 65%)
- transferred from problem `workorders` (K-0004)

### K-0008 · unverified

**Applies when:** A site_code label disagrees with its site's usual code, or site_code returns empty, and you are deciding whether any edit is possible.

site_name predicts site_code in 52 of 60 labels. Of the 9 stable errors at v006, 6 are empty answers on cases that load no site_code memory entry: several cases of that problem are labelled (a value of that instance), and a case of that problem is labelled (a value of that instance). Both repeats are not_found. The other 3 (several cases of that problem) carry another site's majority code and are copy slips, not a second convention. Corran Bay agrees on (a value of that instance) in only 4 of 7 labels, yet 5 empty cells carry (a value of that instance), so at least one of them is not a Corran case by its site name. This was not resolved in an experiment there.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `mapping`: 51 of 59 cases agree with their key's majority over 7 keys (86%, need 85%)
- transferred from problem `workorders` (K-0009)

### K-0015 · unverified

**Applies when:** You are treating completed_date (or another date field) errors as underivable because they are hinted label_not_in_docs or classed unexplained.

Code classes most date labels as unexplained, yet the labels are the printed date in ISO form. On this instance a format card in an experiment there gained +55.0 on completed_date and +52.5 on reported_date, and completed_date now has 0 of 57 stable errors. reported_date keeps 6 of 60 errors, 2 of them hinted wrong_candidate. The class "unexplained" means a format conversion code does not recognise. It does not mean the date cannot be derived.

- used in 0 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- check `support_rate`: 52% of labels are unexplained (claim: >= 50%)
- transferred from problem `workorders` (K-0016)

### K-0022 · unverified

**Applies when:** You are deciding whether total_cost's remaining errors are worth a fix step.

The three one-cent total_cost errors are a case of that problem (74.97 against 74.98), a case of that problem ((a value of that instance) against 274.28) and a case of that problem ((a value of that instance) against 176.23). In each, the label is one cent below the extractor's correct sum, and in round 3 code marked all three labels unsupported. several cases of that problem are marked conflicting, and a case of that problem is marked unsupported. That leaves 2 fixable cells, a case of that problem (reading) and a case of that problem (wrong_candidate), among 8 listed errors. an experiment there ended with no change because only 1 cell was named as fixable and a fix needs 2.

- used in 0 experiments, 0 passed the gate
- shown 6 times, opened 0 times
- check `support_rate`: 63% of labels are unexplained (claim: >= 60%)
- transferred from problem `workorders` (K-0024)

### K-0023 · candidate

**Applies when:** site_code is empty or disagrees with the usual code for its printed site_name, and you are deciding whether the cause is noise, a second convention or a missing memory entry.

site_name predicts site_code in 51 of 59 cases, but Inverloch Distillery agrees in only 5 of 9, and the lint refused a memory entry for it in E-0006. Of the 13 remaining errors, 10 are empty answers and 3 (c0053, c0054, c0115) are off-majority labels at mapped sites. A search for Northgate, the site whose usual code is S-8260, matched none of c0031, c0083 or c0104. No other second site was searched, so the Inverloch split is unexplained, not proven noise.

- used in 2 experiments, 1 passed the gate
- shown 4 times, opened 0 times
- check `mapping`: 51 of 59 cases agree with their key's majority over 7 keys (86%, need 80%)
- evidence: E-0002, E-0006
- transferred from problem `workorders` (K-0025)

### K-0027 · unverified

**Applies when:** You are reading or changing the priority table on this instance, or judging a priority label that disagrees with it.

Here priority follows Urgent=P1, High=P2, Normal or Routine=P3. Without a "Priority:" line it follows the current order's window: up to 4 h=P1, 8 h and 24 h=P2, 72 h=P3. The word card (E-0001) and window tool (E-0005) leave 0 of 57 clean cells wrong, with 3 labels set aside as unsupported. The weak point is 4 h: c0013 and c0037 are P1, but c0007 is P2 and c0045 is P3.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `label_regex`: 60 of 60 labels match (100%, need 90%)
- evidence: E-0001, E-0005
- transferred from problem `workorders` (K-0029)

## What we know about the extractor

### K-0010 · unverified

**Applies when:** A field fails because the extractor copies the printed form (dates, hour formats, decimals), and you are choosing between card prose and a post tool.

Card prose that states the exact label format, with a conversion procedure, is followed by this extractor. In an experiment there, reported_date rose by +54, completed_date by +51 and labour_hours by +53.5 cells with 0 broken. The printed forms were "24.06.2026" or "2 June 2026" for dates, and "4:00" or "0 h 30 min" for hours. This is now 2 experiments across two instances.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- transferred from problem `workorders` (K-0011)

### K-0020 · unverified

**Applies when:** A card gives a "when nothing is found, answer X" default and a field's errors all equal X.

The extractor answers with a card's not-found default whenever the named line wording is missing. On warranty several cases of that problem it answered how=default with the snippet "No warranty line printed", in both repeats (an experiment there), and an experiment there confirmed this. The extractor is not missing the value in another wording: an experiment there found none, so on these cases the default is the only possible answer, and only its value is in question.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `support_rate`: 32% of labels are unexplained (claim: <= 35%)
- transferred from problem `workorders` (K-0021)

## Which fixes work

### K-0006 · unverified

**Applies when:** A YES/NO field is empty where its source line is missing, and the labels of those cases split between both values with nothing printed separating them.

Default to the majority label of the absent-line cases, guarded on the topic word appearing in no document, and leave the minority as not derivable. In an experiment there the split was only 9 NO against 8 YES. The rule still fixed 13 cells with 0 broken and +5.0 unseen gain. This rests on one experiment.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 68% of labels are direct (claim: >= 75%)
- transferred from problem `workorders` (K-0006)

### K-0007 · unverified

**Applies when:** A lookup-driven or seemingly underivable field is mostly wrong because the extractor returns empty answers.

Read the documents of the empty cases for a differently worded printed line. Turn it into a short lookup, and when new keys turn up, extend the table and re-check any guard step that forbids the new outputs. In an experiment there the table plus guard fixed 20 cells. In an experiment there the empties were all unseen keys (4 h, 72 h) plus a P1 guard that blocked them, and extending both fixed 7. Rule fixes for label_not_in_docs passed the gate in 3 of 3 experiments.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- transferred from problem `workorders` (K-0007)

### K-0009 · candidate

**Applies when:** A field is empty on nearly every case because its value is never printed, a printed key field predicts it on crosstab, and the card tells the extractor not to build the value.

Add learn_mapping with when="always" from the printed key, and in the same edit replace the card text that forbids building the value or asks for an empty answer. On this instance this passed the gate 2 of 2 times: E-0002 (site_code, 47 fixed) and E-0003 (technician_id +54, fault_code +52), with 0 broken and +17 and +35 on unseen cases. Key consistency was 85-90% overall. The mapping and the card rewrite were always applied together, so whether either is enough alone has not been measured.

- used in 1 experiments, 1 passed the gate
- shown 1 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0002, E-0003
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

### K-0013 · candidate

**Applies when:** A field's errors are all hinted label_not_in_docs and you are deciding whether to write a rule or leave them as underivable.

The label_not_in_docs hint was attached to the targets of 3 rule experiments (experiments there), and all 3 passed the gate. an experiment there alone fixed 17 of a hinted 12. In each, the label came from a printed line the card did not use, or from a convention keyed on a printed field. Only cells whose digits appear in no document were truly underivable: 4 asset_tag cases.

- used in 1 experiments, 1 passed the gate
- shown 5 times, opened 0 times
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

### K-0030 · candidate

**Applies when:** A coded field is empty on every case, a printed key predicts the code, and you are deciding whether to include key values with weak or thin agreement in the mapping.

E-0003 mapped all 6 fault classes, including Mechanical at only 8 of 11 (73%), and fixed 52 fault_code cells with 0 broken. E-0002 skipped two sites as thin evidence, and 10 of the 13 site_code errors left were empty answers at those sites, against 3 minority labels under mapped sites. One of the skipped sites, Inverloch Distillery, has a majority code on only 5 of its 9 cases. An entry that weak has not been tested here.

*General form:* When every answer under a key is already empty and wrong, a mapping entry with a majority of roughly 70% can add correct answers without breaking any. Key values left out of the mapping can account for more remaining errors than the minority labels under included ones. Entries near 50% agreement are untested, so weigh the cost of a wrong answer against an empty one.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `mapping`: 51 of 60 cases agree with their key's majority over 6 keys (85%, need 80%)
- evidence: E-0002, E-0003

### K-0031 · candidate

**Applies when:** A word-to-code rule fixed part of a field, and you are deciding whether the remaining errors need a different table, a default answer or a new trigger.

After the E-0001 priority card, all 30 listed errors were empty answers and none was a wrong code. Their labels were spread P2 13, P1 10 and P3 7, so no single default could fix even half. E-0005 left the word table unchanged and added a second source for cases with no "Priority:" line. It fixed 28 cells and broke 0, confirming that the gap was the trigger and not the table.

*General form:* After a conversion rule, separate the remaining errors into wrong values and empty answers. If all are empty, keep the table and look for a second printed source in those cases. Count their labels before considering a default, because an even spread rules it out.

- used in 1 experiments, 1 passed the gate
- shown 1 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0001, E-0005

### K-0034 · candidate

**Applies when:** A word-to-code card is in place, the remaining errors are mostly empty answers, and those cases print a number (such as a time window) that may set the code.

In E-0005 a pre tool read the response window, skipped superseded orders, and stayed silent if a "Priority:" line existed or if several windows remained. The card copied the tool's code. It fixed 28 priority cells and broke 0, with +11.0 on unseen cases. This is one trial. Skipping superseded orders rests mainly on c0037, and the 4-hour boundary fits only 2 of the 4 noted cases.

*General form:* When a code's usual source line is missing but a printed number sets it through a range, a deterministic tool that speaks only in that situation can fill the gap without disturbing answers that already work. Keep it silent when the current sources give conflicting numbers. Report how many cases support each boundary, because a good total can hide a weak one.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0005

## How to generalise

### K-0018 · unverified

**Applies when:** You are about to apply a knowledge item transferred from another instance of the same problem, and it quotes specific values, codes or percentages.

Specific value tables have now failed to transfer three times. Two transferred items failed on the other instance. Here, another lesson there's "8 h is mostly P1" was false: several cases of that problem label 8 h as P2. The method in the same items did transfer: a printed-word and window lookup fixed 33 cells and broke 1 in an experiment there.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- transferred from problem `workorders` (K-0019)

### K-0032 · note

**Applies when:** You are writing an instruction that states how a printed number was produced, after reading only a few cases.

The first try of E-0001 was written from four cases, and its parts_cost card said each printed amount was already quantity times unit price. The documents contradict this: the amounts are unit prices. parts_cost lost 6.0 cells against an allowance of 2.5, which blocked a change worth +232.5. Rewriting that one card got it accepted at +246.0. This is one trial.

*General form:* A claim about how a printed number was derived, generalised from a handful of cases, can break answers that were already right and block an otherwise good change. Test such a claim on cases outside the ones it was written from. When one field causes the rejection, repairing that field's instruction alone can be enough.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- evidence: E-0001

## How the trainer should work

### K-0005 · unverified

**Applies when:** You are writing a numeric prediction, or judging from a matching total whether a multi-field change worked as you claimed.

Over 3 experiments predictions were never above the measured fixes: 241 against 244, 45 against 47, and 86 against 106. The E-0003 miss came from predicting 42 technician_id and 44 fault_code cells where 54 and 52 were fixed, which is every cell now counted as clean in both fields. A likely reason is discounting for minority labels that the clean count already leaves out; site_code differs, since its minority labels still count as errors. In E-0001 a close total hid a shortfall on priority, predicted at 55 with about 29 fixed.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -8.3 cells over 3 experiments (claim <= +0.0)
- evidence: E-0001, E-0002, E-0003
- transferred from problem `workorders` (K-0005)

### K-0014 · unverified

**Applies when:** You are about to close a field with no edit and your diagnosis names fewer cases than the field's stable-error list.

an experiment there stopped completed_date with no edit, claiming 4 stable errors when the errors list held 8. several cases of that problem, which show the same report-versus-label date disagreement, and a case of that problem, an empty answer like a case of that problem, were never read. The stopping test the trainer wrote ("planned wins in 3 or more cases, or a fallback fixes 2 or more") was therefore never run, and the unread cases could have met it. The decision may still be right, but it was not measured. This rests on one experiment.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- transferred from problem `workorders` (K-0015)

### K-0021 · unverified

**Applies when:** You are writing the numeric fixed-cell prediction for an experiment.

Over 5 experiments, predictions averaged 29.2 cells below the measured fixes. The pairs were an experiment there 150 against 235, an experiment there 140 against 162, an experiment there 150 against 162, an experiment there 9 against 33, and an experiment there 10 against 13. In an experiment there the trainer predicted from the 11 stable errors that the rule's trigger reaches, as coached, and was off by only 3. Those 3 extra fixes were flaky cells. In an experiment there the trainer counted inspected cases and was off by 24.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- transferred from problem `workorders` (K-0023)

### K-0029 · unverified

**Applies when:** You are choosing which field to work on next, and the field with the most listed errors has labels flagged unsupported or conflicting.

In an experiment there the trainer chose total_cost because it had the most stable errors left. Of its 8 listed errors, 6 are hinted label_not_in_docs and 4 of those are marked unsupported or conflicting. Only 1 cell was named as fixable, so code ended the step with no change and the step was spent for nothing. The count that matters is errors minus flagged labels.

- used in 0 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- check `support_rate`: 63% of labels are unexplained (claim: >= 60%)
- transferred from problem `workorders` (K-0031)

## Retired (kept so a failed idea is not re-learned)

- K-0001 (fixing): The three code fields (site code, fault code, technician id) had key consistency of 85–87% on crosstab, from site name, fault …[truncated] — *Its check fails here (86% against a 90% bar), yet the mapping fix it describes worked in E-0002 and E-0003. K-0009 carries the same lesson with a check based on gate outcomes.*
- K-0003 (data): The values this item first quoted (8 h mostly P1, Urgent sometimes P2) came from another instance and were contradicted here  …[truncated] — *E-0005 contradicted its original 8 h to P1 value. Its account of 7 leftover priority errors describes another instance, since none of the 57 clean cells is wrong here. Its check (at least 90% unexplained) no longer describes the field, which is at 32 of 60. K-0027 holds the table measured here.*
- K-0019 (fixing): learn_mapping with when="always" from the printed key, plus card text telling the extractor to copy the memory value instead  …[truncated] — *Duplicates K-0009: same fix, same trigger and same check field. K-0009 has the broader scope, and K-0030 now carries this instance's measurements from E-0002.*
- K-0033 (fixing): Add a learn_mapping from the key with when="always", and rewrite the card so it uses the memory value and no longer forbids b …[truncated] — *Duplicates K-0009, which now cites E-0003. Its general form also drops the consistency condition and presents the card rewrite as a proven separate requirement, which no run has isolated.*

