# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

40 live items, 4 retired.

## What we know about the data

### K-0002 · unverified

**Applies when:** You are choosing which sites may carry a leading-zero-stripping rule for asset_tag, or reading site names in a transferred item.

In this run the trainer's shape crosstab found stripped labels at Corran Bay Terminal (11 of 12) and Juniper Lane Bakery (6 of 6), with about 40 padded labels at the other sites. Of the 22 stable asset_tag errors, 18 are the extractor's answer with its leading zeros removed; c0027, c0059, c0068 and c0109 differ in their digits. The site-conditional fix is still untested, because E-0011 failed lint before any run. The stripping sites differed on earlier instances, so re-measure them each time.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 37% of labels are unexplained (claim: >= 25%)
- evidence: E-0011
- transferred from problem `workorders` (K-0002)

### K-0003 · candidate

**Applies when:** You are weighing a priority word or hours table carried over from another instance, or deciding what to do with the priority errors left after a lookup is in place.

The values this item first quoted (8 h mostly P1, Urgent sometimes P2) came from another instance and were contradicted here in an experiment there. On this instance 8 h is P2 (several cases of that problem), and the table in another lesson there fixed 33 cells and broke 1. After that lookup, 7 priority errors remain: several cases of that problem. They point in five directions, but three of them (several cases of that problem) share one direction: the label is P1 where the extractor answers P2. Run a crosstab on those three before calling them noise; treat the other four as suspect labels.

- used in 1 experiments, 1 passed the gate
- shown 3 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 90%)
- transferred from problem `workorders` (K-0003)

### K-0004 · unverified

**Applies when:** You are reading label support, or a label split, on a YES/NO field whose source line is missing on some cases, before choosing its default.

Confirmed on this instance by an experiment there. 11 of the 15 label-NO warranty errors are classed "direct", yet five wording searches found no warranty statement, and a case of that problem has none at all. Among the 17 no-line cases of the 40 the trainer could see, labels split 9 NO and 8 YES. Five further NO errors (several cases of that problem) lie outside that count, so the split over all 60 cases is not yet measured.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 75% of labels are direct (claim: >= 65%)
- transferred from problem `workorders` (K-0004)

### K-0008 · unverified

**Applies when:** A site_code label disagrees with its site's usual code, or site_code returns empty, and you are deciding whether any edit is possible.

site_name predicts site_code in 52 of 60 labels. Of the 9 stable errors at v006, 6 are empty answers on cases that load no site_code memory entry: several cases of that problem are labelled (a value of that instance), and a case of that problem is labelled (a value of that instance). Both repeats are not_found. The other 3 (several cases of that problem) carry another site's majority code and are copy slips, not a second convention. Corran Bay agrees on (a value of that instance) in only 4 of 7 labels, yet 5 empty cells carry (a value of that instance), so at least one of them is not a Corran case by its site name. This was not resolved in an experiment there.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `mapping`: 53 of 59 cases agree with their key's majority over 8 keys (90%, need 85%)
- transferred from problem `workorders` (K-0009)

### K-0015 · candidate

**Applies when:** You are treating completed_date (or another date field) errors as underivable because they are hinted label_not_in_docs or classed unexplained.

Code classes most date labels as unexplained (72% on reported_date), yet all 60 labels of both reported_date and completed_date are ISO YYYY-MM-DD. The labels are the printed date converted to that form. Verified here: E-0002's converter plus format card gained +54.5 on reported_date and +49.5 on completed_date, with 0 broken on either. A tally of "unexplained" is not evidence that a date label is underivable.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `label_regex`: 60 of 60 labels match (100%, need 95%)
- evidence: E-0002
- transferred from problem `workorders` (K-0016)

### K-0022 · unverified

**Applies when:** You are deciding whether total_cost's remaining errors are worth a fix step.

The three one-cent total_cost errors are a case of that problem (74.97 against 74.98), a case of that problem ((a value of that instance) against 274.28) and a case of that problem ((a value of that instance) against 176.23). In each, the label is one cent below the extractor's correct sum, and in round 3 code marked all three labels unsupported. several cases of that problem are marked conflicting, and a case of that problem is marked unsupported. That leaves 2 fixable cells, a case of that problem (reading) and a case of that problem (wrong_candidate), among 8 listed errors. an experiment there ended with no change because only 1 cell was named as fixable and a fix needs 2.

- used in 0 experiments, 0 passed the gate
- shown 11 times, opened 0 times
- check `support_rate`: 73% of labels are unexplained (claim: >= 60%)
- transferred from problem `workorders` (K-0024)

### K-0023 · candidate

**Applies when:** A site_code label disagrees with the majority code for its printed site_name, and you are deciding whether it is noise or a second convention.

site_name predicts site_code in 54 of 59 labelled cases (92%). Two of the minority labels are not random. In a case of that problem (Inverloch) the label is (a value of that instance), which is Corran Bay's code. In a case of that problem (Fenwick) the label is (a value of that instance), which is Inverloch's code. That pattern fits the code coming from another site named in the case, for example in a superseded or transferred order, better than it fits random label noise. Read those two cases for a second site name before you write any exception. If neither prints another site, treat them as suspect labels.

- used in 1 experiments, 1 passed the gate
- shown 4 times, opened 0 times
- check `mapping`: 53 of 59 cases agree with their key's majority over 8 keys (90%, need 80%)
- transferred from problem `workorders` (K-0025)

### K-0027 · unverified

**Applies when:** You are writing or extending the priority lookup on this instance, or weighing a transferred priority item against it.

On this instance priority follows Urgent=P1, High=P2, Normal=P3, and response windows 4 h=P1, 8 h=P2, 48 h or more=P3. The cases are several cases of that problem (High=P2), several cases of that problem (8 h=P2), several cases of that problem (Normal=P3). This table fixed 33 cells and broke 1 in an experiment there, even though code classes all 60 labels unexplained. It contradicts another lesson there's sibling-instance claim that 8 h is mostly P1. Low=P3 is inferred and has never been observed.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 90%)
- transferred from problem `workorders` (K-0029)

### K-0032 · candidate

**Applies when:** You are fixing the priority cases left after the printed-word mapping, or considering a single default label for them.

After E-0001, 28 of the 30 priority errors are empty answers where no "Priority:" word is printed. Their labels split 8 P1, 10 P2 and 10 P3, so the best single default would fix at most 10. Those cases need a second printed source, such as the response window. Only two cases disagree with the word mapping: c0027 (Normal, labelled P1) and c0096 (answered P2, labelled P3). Treat these two as suspect labels, not as exceptions to write into the rule.

*General form:* When a categorical field's remaining errors are empty answers and their labels are spread evenly over the classes, a default label fixes little. Look for a second printed source before writing any default.

- used in 1 experiments, 1 passed the gate
- shown 1 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 90%)
- evidence: E-0001

### K-0035 · candidate

**Applies when:** You are about to edit how labour_hours or parts_cost is read (card text, tools) and total_cost is not among your targets.

The extractor derives total_cost rather than copying a printed total. On c0116 both repeats answer how=derived from "8 h x 85.00 = 680.00; parts 345.30". E-0003 changed only the labour_hours and parts_cost cards and tools, yet total_cost lost 6.5 cells against a noise of ±1.7, and the gate rejected the experiment. The flipped total_cost cells were not listed, so which edit moved them is unknown.

*General form:* When the extractor computes a total from component fields, edits to how a component is read can shift the total even though the total is not targeted. Expect the gate to charge that shift to the experiment, and list the moved cells of the total before repairing.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 1 times
- check `experiments`: 0 of 1 matching experiments passed the gate (0%; claim <= 50% over at least 1)
- evidence: E-0003

## What we know about the extractor

### K-0010 · candidate

**Applies when:** A field fails because the extractor copies the printed form (dates, hour formats, decimals), and you are choosing between card prose and a post tool.

Card prose that states the exact label format, with a conversion procedure, is followed by this extractor. In an experiment there, reported_date rose by +54, completed_date by +51 and labour_hours by +53.5 cells with 0 broken. The printed forms were "24.06.2026" or "2 June 2026" for dates, and "4:00" or "0 h 30 min" for hours. This is now 2 experiments across two instances.

- used in 2 experiments, 1 passed the gate
- shown 4 times, opened 0 times
- transferred from problem `workorders` (K-0011)

### K-0020 · candidate

**Applies when:** A card gives a "when nothing is found, answer X" default and a field's errors all equal X.

The extractor answers with a card's not-found default whenever the named line wording is missing. On warranty several cases of that problem it answered how=default with the snippet "No warranty line printed", in both repeats (an experiment there), and an experiment there confirmed this. The extractor is not missing the value in another wording: an experiment there found none, so on these cases the default is the only possible answer, and only its value is in question.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `support_rate`: 25% of labels are unexplained (claim: <= 35%)
- transferred from problem `workorders` (K-0021)

## Which fixes work

### K-0006 · unverified

**Applies when:** A YES/NO field is empty where its source line is missing, and the labels of those cases split between both values with nothing printed separating them.

Default to the majority label of the absent-line cases, guarded on the topic word appearing in no document, and leave the minority as not derivable. In an experiment there the split was only 9 NO against 8 YES. The rule still fixed 13 cells with 0 broken and +5.0 unseen gain. This rests on one experiment.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 75% of labels are direct (claim: >= 75%)
- transferred from problem `workorders` (K-0006)

### K-0007 · unverified

**Applies when:** A lookup-driven or seemingly underivable field is mostly wrong because the extractor returns empty answers.

Read the documents of the empty cases for a differently worded printed line. Turn it into a short lookup, and when new keys turn up, extend the table and re-check any guard step that forbids the new outputs. In an experiment there the table plus guard fixed 20 cells. In an experiment there the empties were all unseen keys (4 h, 72 h) plus a P1 guard that blocked them, and extending both fixed 7. Rule fixes for label_not_in_docs passed the gate in 3 of 3 experiments.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- transferred from problem `workorders` (K-0007)

### K-0009 · unverified

**Applies when:** A field is empty on nearly every case because its value is never printed, and a printed key field predicts it with high crosstab consistency.

The fix has two parts. Add learn_mapping with when="always" from the printed key, and remove the card text telling the extractor to return empty. Here an experiment there fixed 162 cells (site_code +53, technician_id +53, fault_code +56) with 0 broken, at key consistency of 80–100% per technician and 86% overall for site. Minority labels under a key were left unencoded. This now rests on 2 experiments on two instances of this problem.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `mapping`: 53 of 59 cases agree with their key's majority over 8 keys (90%, need 80%)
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

- used in 1 experiments, 0 passed the gate
- shown 10 times, opened 0 times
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

### K-0019 · candidate

**Applies when:** A code field is empty on every case because its value is never printed, and a printed name or class predicts it in roughly 80% or more of cases.

A mapping with when="always" from the printed key, plus card text that copies the memory value, has passed the gate here in both experiments that used it on never-printed codes: E-0004 (site_code and technician_id, +108.0) and E-0010 (fault_code, +47.0, 0 broken). The fault_class key was only 82% consistent here, against 88% on the earlier instance. That lower figure changes the expected gain and does not contradict the method.

- used in 1 experiments, 1 passed the gate, found false 1 time(s) (E-0010)
- shown 3 times, opened 0 times
- check `mapping`: 49 of 60 cases agree with their key's majority over 6 keys (82%, need 80%)
- evidence: E-0004, E-0010
- transferred from problem `workorders` (K-0020)

### K-0024 · unverified

**Applies when:** A large fix is rejected because a field it did not target lost a few cells, and you plan to repair it by adding a tool or card text to that field in the same experiment.

In the an experiment there repair turn, a pre tool giving total_cost a deterministic sum, plus a how_to_get rewrite, cut the collateral loss only from 3.0 cells to 1.8. The allowance was 1.3, so the experiment stayed rejected. The trainer called the loss arithmetic noise but did not identify which total_cost cells had flipped before writing the repair. Before repairing, identify the flipped cells; if they are the existing cent-off or large-mismatch errors, a sum tool is not the right target. This rests on 1 trial.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- transferred from problem `workorders` (K-0026)

### K-0025 · unverified

**Applies when:** A fix with a large, clean gain on its targets was rejected only because an untargeted field lost a few cells beyond the allowance, and you are choosing between resubmitting and repairing.

This has now happened twice with total_cost as the casualty. On the other instance a minimal resubmission was accepted and a repair tool was not. In E-0003 here (target +50.5, total_cost -6.5) the trainer again built a same-turn repair, a compute_total_cost pre tool. It failed lint on c0116, a case the extractor already answers correctly, and the experiment stayed rejected. In neither case did the trainer list the flipped cells first. This rests on 2 rejections and 1 resubmission.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 0 of 1 matching experiments passed the gate (0%; claim <= 50% over at least 1)
- evidence: E-0003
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

- used in 1 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- transferred from problem `workorders` (K-0030)

### K-0030 · candidate

**Applies when:** A date field's labels are ISO, but the extractor returns the date as printed in the documents, and the printed form varies (long month names, dotted day-first dates, slash dates, unpadded days).

Check label_profile first: here, 60 of 60 date labels were ISO. A post tool converted the printed date forms, read slash dates only when one number exceeded 12, and left other values unchanged; the card named the source line. Together they gained +104 and broke 0 cells on the targeted fields (E-0002). The one bug was a swapped day and month in the month-first branch, which a hand test caught before submission. This rests on a single experiment.

*General form:* When an extracted value is right but its written form differs from the label's, a deterministic post converter that leaves ambiguous values unchanged fixes the field without breaking it. Test each branch of the converter on one known example before running it.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `label_regex`: 60 of 60 labels match (100%, need 95%)
- evidence: E-0002

### K-0033 · failed

**Applies when:** A numeric field's value is right but the extractor drops decimal places the label keeps, and you are deciding what to bundle with the fix.

In E-0003, guarded post tools padding to two decimals fixed labour_hours by +40 and parts_cost by +10.5 (unseen +16.5) with 2 cells broken. All 60 labels of both fields are two-decimal. The experiment was rejected only because total_cost lost 6.5 cells. The same experiment also rewrote the labour_hours and parts_cost cards, so the pad tools are not shown to cause the loss. Resubmit the tools without card edits before judging them. This rests on 1 trial.

*General form:* A guarded post tool that restores a label's fixed decimal count fixed most format-hinted cells in one step. Its rejection came from a side effect in another field, so test the tool alone, without accompanying prompt edits, before recording it as a failure. No comparison against prose-only fixes has been run.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `label_regex`: 60 of 60 labels match (100%, need 95%)
- evidence: E-0003

### K-0037 · candidate

**Applies when:** A coded field is empty where its own line is missing, the labels of those cases are spread over several classes, and another printed line carries a number.

Where no "Priority:" line is printed, the live "Response required within N hours" line gives the label: 2 and 4 h are P1, 8 and 24 h are P2, 48 and 72 h are P3, in 11 of 11 cited cases. A pre tool that skips SUPERSEDED documents and stays silent when the word is printed, plus a card edit to use its note, fixed 29 cells and broke 0, with +11 on 12 unseen error cells (E-0006). Skipping superseded copies mattered in c0018 and c0031, where the old copy gives a different class. Band edges between the observed windows are inferred.

*General form:* When a code's own line is missing and labels are spread over classes, look for a second printed number whose ranges separate the labels. Compute the range in a pre tool that ignores superseded copies and stays silent when the direct value is printed. Record which range edges were observed and which were inferred.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0006

### K-0038 · candidate

**Applies when:** A numeric field has the right value with the wrong number of decimals, and you are choosing between a post tool alone and a post tool plus card edits, or resubmitting after collateral loss.

All 60 labour_hours labels have two decimals. The padding post tool alone gained 37.5 cells with 0 broken and no movement in total_cost (E-0007). The same tool bundled with a parts_cost money tool and card edits to both fields gained 50.5 but lost 6.5 total_cost cells and was rejected (E-0003). The two runs differ in both the card edits and the money tool, so the cause of the loss is not isolated. This rests on one run of each form.

*General form:* For a pure output-format error, submit a guarded post-processing tool alone, for one field at a time. In one paired comparison this kept the gain and avoided the side effect of a larger bundle. Which part of the bundle caused the side effect was not isolated.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `experiments`: 1 of 2 matching experiments passed the gate (50%; claim >= 50% over at least 2)
- evidence: E-0003, E-0007

### K-0039 · candidate

**Applies when:** A yes/no field is filled from a remark, and the errors are blanks, "No ..." sentences or copied remarks whose meaning already matches the label.

A card with a NO default and YES triggers, plus a post tool mapping blank, "None" and "No ..." to NO and trigger sentences to YES, gained 30.5 cells on follow_up with 2 broken (+11.5 on unseen cases, E-0008). Card and tool were not isolated. The cost is one-sided: 10 of the 11 remaining errors are label YES answered NO, 8 of them marked conflicting. The tool also turns any blank into NO, so a missed remark no longer shows as an empty answer.

*General form:* When a two-valued field fails by form, state the default and the triggers in the card and map only empty, negated and copied forms in a guarded post step. Remaining errors will then gather on the non-default value. Because blanks are converted, later reading failures look like confident default answers, so check the transcript before calling them label noise.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `label_regex`: 60 of 60 labels match (100%, need 90%)
- evidence: E-0008

### K-0040 · candidate

**Applies when:** A field is often silent, you are considering a default that depends on a visible key, and you have counted every silent case per key by topic absence rather than by label support.

E-0009 combined a site-keyed warranty default with a NO fallback and gained 21 cells, but the two parts were not isolated. Hollins' default (NO) equals the fallback. Eskdale's YES default is right on 4 silent cases and wrong on 4, and Marlow's is right on 2 and wrong on 1. By that count the key adds about one training cell over a flat NO, which was never run alone. Key a default only where it clearly beats the flat one.

*General form:* Judge a key-dependent default by its gain over the best flat default, not over empty answers. Entries equal to the fallback add nothing, and entries whose silent cases split evenly add only risk. An accepted run that introduces both parts together does not show that the key helped.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0009

### K-0042 · candidate

**Applies when:** You are keying a never-printed code on a printed category, and some category values are weak or skipped for thin evidence, or you are considering a finer phrase key.

E-0010 mapped fault_class to fault_code with a card that copies the memory value: 47 fixed, 0 broken, +18.0 on unseen cases, at 82% key consistency (49 of 60). Of the 13 errors left, 8 are minority labels inside mapped classes. The other 5 are empty answers that by elimination belong to Lubrication, the class skipped for thin evidence (majority F-47 in 4 of 7), and 4 of those 5 have the label F-47. The three fault phrases examined each fell inside one class and agreed with its majority, so they were dropped before the run and never tested.

*General form:* When a never-printed code is filled from a printed category, separate the remaining errors into minority labels under mapped keys and blanks under skipped keys. If the field is never legitimately blank, a skipped key gives up its majority cases, so count that loss before accepting the skip. A finer key can add cells only where it splits a category.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `mapping`: 49 of 60 cases agree with their key's majority over 6 keys (82%, need 80%)
- evidence: E-0010

### K-0043 · note

**Applies when:** You are about to remove a tool, note or memory entry because it looks irrelevant to the field you are fixing.

The first attempt of E-0010 removed the tool response_window_band because no fault_code error traced to it. The priority card relied on that tool's output, and priority fell from 57 to 28 correct cells (-29.0) while fault_code gained 47.0. Rewriting the priority card in the repair turn removed the loss, and the final run was accepted. This is one trial.

*General form:* A shared component can be useless to the target and essential to another output. Before removing one, search every instruction for references to it. Either keep it or update its dependants in the same edit, since removal alone can cost as much as the fix gains.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- evidence: E-0010

## How to generalise

### K-0018 · unverified

**Applies when:** You are about to apply a knowledge item transferred from another instance of the same problem, and it quotes specific values, codes or percentages.

Specific value tables have now failed to transfer three times. Two transferred items failed on the other instance. Here, another lesson there's "8 h is mostly P1" was false: several cases of that problem label 8 h as P2. The method in the same items did transfer: a printed-word and window lookup fixed 33 cells and broke 1 in an experiment there.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- transferred from problem `workorders` (K-0019)

### K-0041 · candidate

**Applies when:** You are about to key a default on a crosstab restricted to unexplained cases, and the label is a short common word such as YES or NO.

The only_unexplained crosstab showed Eskdale warranty as 4 of 4 YES, so E-0009 wrote a YES default there. Four more Eskdale cases (c0027, c0055, c0064, c0078) also state no warranty but are labelled NO. They were left out because their labels are classed "direct", although the extractor reports no warranty statement in any of them. The true silent split was 4 YES to 4 NO. Select silent cases by the absence of a warranty statement, not by label support.

*General form:* A filter that keeps cases whose label text is absent from the source is not a filter for cases where the source is silent. A short, common label can match unrelated text, so silent cases with that label drop out and the rest look falsely consistent. Select silent cases by whether the topic is mentioned, then count labels per key.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 75% of labels are direct (claim: >= 70%)
- evidence: E-0009

## How the trainer should work

### K-0005 · unverified

**Applies when:** You are writing the numeric prediction for any rule, mapping or keyed rule, including small single-field edits.

Predictions run low on this instance. The mean of predicted minus measured fixes is -126.5 over 2 experiments: an experiment there predicted 150 and measured 268, and an experiment there predicted 30 and measured 165. Both under-predictions were on field-wide rules or mappings, where the trainer counted the cases in its notes rather than the erroring cells the change reaches.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- transferred from problem `workorders` (K-0005)

### K-0014 · unverified

**Applies when:** You are about to close a field with no edit and your diagnosis names fewer cases than the field's stable-error list.

an experiment there stopped completed_date with no edit, claiming 4 stable errors when the errors list held 8. several cases of that problem, which show the same report-versus-label date disagreement, and a case of that problem, an empty answer like a case of that problem, were never read. The stopping test the trainer wrote ("planned wins in 3 or more cases, or a fallback fixes 2 or more") was therefore never run, and the unread cases could have met it. The decision may still be right, but it was not measured. This rests on one experiment.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- transferred from problem `workorders` (K-0015)

### K-0029 · unverified

**Applies when:** You are choosing which field to work on next, and the field with the most listed errors has labels flagged unsupported or conflicting.

In an experiment there the trainer chose total_cost because it had the most stable errors left. Of its 8 listed errors, 6 are hinted label_not_in_docs and 4 of those are marked unsupported or conflicting. Only 1 cell was named as fixable, so code ended the step with no change and the step was spent for nothing. The count that matters is errors minus flagged labels.

- used in 0 experiments, 0 passed the gate
- shown 8 times, opened 0 times
- check `support_rate`: 73% of labels are unexplained (claim: >= 60%)
- transferred from problem `workorders` (K-0031)

### K-0031 · candidate

**Applies when:** You are writing a fixed-cell prediction and must decide whether to scale your count up for cases you cannot see.

Total gain divided by visible gain was 1.61 (E-0006), 1.56 (E-0007), 1.61 (E-0008), 1.62 (E-0009) and 1.62 (E-0010: 47 total, 18 unseen). Scale by about 1.6 only when counting from listed visible errors. E-0010 instead counted from a crosstab over all 60 labelled cases, predicted 45 unscaled and measured 47, its count already covering the hidden cases.

*General form:* Before scaling a prediction, ask which cases the count came from. A count from visible errors needs the measured total-to-visible ratio applied once. A count from a table over all labelled cases needs no scaling.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -12.4 cells over 8 experiments (claim <= -5.0)
- evidence: E-0006, E-0007, E-0008, E-0009, E-0010

### K-0044 · note

**Applies when:** You are writing a tool in code and have not yet run it in the sandbox that the gate uses.

E-0011 was stopped at lint because its tool called next(), which the tool sandbox does not define; the listed tests on c0005, c0035, c0053 and c0076 all raised the same NameError. The asset_tag idea was never measured, so this result says nothing for or against it. This is one trial, and only next() is shown to be missing.

*General form:* A restricted tool sandbox may lack common built-in functions. Write tools with plain loops and conditionals, and test them there before submitting. Record a lint failure as an untested idea, not a failed one.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- evidence: E-0011

## Retired (kept so a failed idea is not re-learned)

- K-0001 (fixing): The code fields site_code and technician_id are never printed, yet site_name and technician_name fix their labels in 53 of 59 …[truncated] — *Duplicates K-0019, which gives the same always-on key-to-value mapping fix and has been used and passed here. The E-0004 dispute concerned this item's earlier 90% bar (measured 89.8%), not the method, which gained 108 cells with 0 broken.*
- K-0021 (behaviour): Transferred from the other instance, where predictions averaged 29.2 cells below the measured fixes. On this instance the gat …[truncated] — *It states that the gate sums fixed cells over 2 repeats, which the per-field scores in E-0003 contradict. Low predictions are explained by held-back cases, as K-0031 now says.*
- K-0034 (fixing): Run crosstab on the name against the code over all labelled cases, not just the error cells. If each name agrees in most of i …[truncated] — *Duplicates K-0001, K-0009 and K-0019 (name-keyed learn_mapping for a never-printed code field). E-0004 is now cited on K-0001, so one item holds the evidence from both instances.*
- K-0036 (behaviour): After the repeat multiplier was adopted, E-0003 overshot: 64 predicted against 50 measured, because the fix reached fewer lis …[truncated] — *Its main advice, to multiply reached cells by the repeat count, is wrong. The E-0003 per-field scores are bounded by the number of clean cells, so counts are not summed over repeats. The 64 against 50 overshoot came from that doubling. The corrected rule is in K-0031.*

