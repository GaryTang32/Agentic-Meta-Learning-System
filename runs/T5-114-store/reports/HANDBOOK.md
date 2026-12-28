# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

34 live items, 4 retired.

## What we know about the data

### K-0002 · unverified

**Applies when:** You are choosing which site, if any, may carry a leading-zero-stripping rule for asset_tag.

On this instance 15 of 60 asset_tag labels are stripped. The stripped sites are (a value of that instance) (8 of 10) and (a value of that instance) (5 of 6). Inverloch Distillery has a single case. On the other instance it was the reverse: Inverloch was 10 of 10 stripped and Northgate was 1 of 9. A rule keyed on Northgate and Juniper fixed 15 cells and broke 0 (an experiment there). The selecting site must therefore be re-measured with a shape crosstab on each instance and never copied from a prior one.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 1 times
- check `support_rate`: 38% of labels are unexplained (claim: >= 25%)
- transferred from problem `workorders` (K-0002)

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
- shown 1 times, opened 0 times
- check `mapping`: 51 of 59 cases agree with their key's majority over 8 keys (86%, need 85%)
- transferred from problem `workorders` (K-0009)

### K-0015 · candidate

**Applies when:** You are treating completed_date (or another date field) errors as underivable because they are hinted label_not_in_docs or classed unexplained.

Code classes most date labels as unexplained, yet the labels are the printed date in ISO form. On this instance a format card in an experiment there gained +55.0 on completed_date and +52.5 on reported_date, and completed_date now has 0 of 57 stable errors. reported_date keeps 6 of 60 errors, 2 of them hinted wrong_candidate. The class "unexplained" means a format conversion code does not recognise. It does not mean the date cannot be derived.

- used in 1 experiments, 1 passed the gate
- shown 4 times, opened 0 times
- check `support_rate`: 75% of labels are unexplained (claim: >= 50%)
- transferred from problem `workorders` (K-0016)

### K-0022 · unverified

**Applies when:** You are considering a fix step on total_cost because some of its remaining errors are hinted "reading".

E-0007 spent a step on total_cost partly because of its reading hints, and ended with 0 fixable cells in 5 open notes. The three reading errors (c0015, c0048, c0078) are not misreadings: the extractor added labour and parts correctly, and the label equals the parts total alone. Short jobs do not explain this, since c0043 (0.75 h) has labour in its label. Of the other four, c0043 is one cent off, c0050 and c0059 contradict a printed total, and c0095 was noted as not derivable.

- used in 0 experiments, 0 passed the gate
- shown 6 times, opened 0 times
- check `support_rate`: 57% of labels are unexplained (claim: >= 50%)
- evidence: E-0007
- transferred from problem `workorders` (K-0024)

### K-0023 · candidate

**Applies when:** A site_code label disagrees with the majority code for its printed site_name, and you are deciding whether it is noise or a second convention.

site_name predicts site_code in 54 of 59 labelled cases (92%). Two of the minority labels are not random. In a case of that problem (Inverloch) the label is (a value of that instance), which is Corran Bay's code. In a case of that problem (Fenwick) the label is (a value of that instance), which is Inverloch's code. That pattern fits the code coming from another site named in the case, for example in a superseded or transferred order, better than it fits random label noise. Read those two cases for a second site name before you write any exception. If neither prints another site, treat them as suspect labels.

- used in 1 experiments, 1 passed the gate
- shown 3 times, opened 0 times
- check `mapping`: 51 of 59 cases agree with their key's majority over 8 keys (86%, need 80%)
- transferred from problem `workorders` (K-0025)

### K-0027 · unverified

**Applies when:** You are weighing the transferred priority word or response-window table against what this instance's labels show.

The word part of the transferred table holds here: High is P2 and Normal is P3 in the 10 cases the trainer verified for E-0004, and Urgent is P1 in both live cases seen (c0032, c0056). The window part holds only partly. 72 hours is P3 in 4 cases (c0014, c0021, c0057, c0066) and 2 hours is P1 in one (c0016). 8 hours is mixed: P2 in c0035, c0043, c0045 and c0046, but P1 in c0029 and c0058. No window entry has been tested by an experiment in this run.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 90%)
- evidence: E-0004
- transferred from problem `workorders` (K-0029)

### K-0035 · candidate

**Applies when:** You are starting on asset_tag, whose remaining errors are all hinted label_not_in_docs.

The hint hides two different groups. In 20 of the 23 stable errors the label is the extractor's own answer with the leading zero removed (AT-04264 against AT-4264). In the other 3 (c0056, c0059, c0109) the label is a different tag altogether. About two thirds of labels keep the five-digit form, so stripping is a minority convention. A crosstab of raw tags by site_name shows only 9-17% agreement on the larger sites because tags are nearly unique, so it cannot show whether stripping depends on the site.

*General form:* A "label not in the documents" hint can cover a pure formatting difference, so compare the label with the extractor's answer before calling the errors underivable. For near-unique identifiers, agreement between a key and the raw value is uninformative; only the value's shape can be compared across keys.

- used in 1 experiments, 1 passed the gate
- shown 1 times, opened 0 times
- check `label_regex`: 40 of 60 labels match (67%, need 60%)
- evidence: E-0001

## What we know about the extractor

### K-0010 · unverified

**Applies when:** A field fails because the extractor copies the printed form (dates, hour formats, decimals), and you are choosing between card prose and a post-processing tool.

Card prose that names the exact output format was enough here. On the first try of E-0001, reported_date rose from 0 to 50 cells, completed_date from 0 to 50.5 and labour_hours from 6 to 58, with no tool. At v002 these fields have 0, 0 and 1 stable errors. Many of these labels are classed unexplained, but that was a format gap and not a missing value.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `label_regex`: 60 of 60 labels match (100%, need 90%)
- evidence: E-0001
- transferred from problem `workorders` (K-0011)

### K-0020 · unverified

**Applies when:** A card gives a "when nothing is found, answer X" default and a field's errors all equal X.

The extractor answers with a card's not-found default whenever the named line wording is missing. On warranty several cases of that problem it answered how=default with the snippet "No warranty line printed", in both repeats (an experiment there), and an experiment there confirmed this. The extractor is not missing the value in another wording: an experiment there found none, so on these cases the default is the only possible answer, and only its value is in question.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `support_rate`: 25% of labels are unexplained (claim: <= 35%)
- transferred from problem `workorders` (K-0021)

### K-0031 · candidate

**Applies when:** You are writing or rewriting the card of an amount that is sometimes printed and sometimes has to be computed from other printed figures.

In E-0001 the first total_cost card lost 21 cells against an allowance of 4.3. The repaired card passed the gate: copy a stated total if there is one, otherwise compute hours × rate + parts, and leave blank only if the inputs are missing. The trainer put the loss down to treating the field as copied when it is derived. 7 of 60 cells are still stable errors, so the written arithmetic works on most cases but not all.

*General form:* A new instruction can break a computed field that the extractor was already handling. For an amount that is only sometimes printed, write both routes in order: copy the stated figure, otherwise compute it from named inputs with the formula spelled out. This rests on one failed attempt and one repair.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 57% of labels are unexplained (claim: >= 50%)
- evidence: E-0001

### K-0032 · candidate

**Applies when:** A field's label is a short code, the documents print a word or another cue instead, and you are about to write a card before you have confirmed the word-to-code table.

The same field was measured with and without a table. In E-0001 the priority card listed the codes P1, P2 and P3 but gave no word-to-code table: it gained 7.5 cells and left 52 of 60 as stable errors. In E-0004 the card stated two word-to-code pairs and gained 21.5 cells with 0 broken. All 30 errors now listed are empty answers, and the earlier wrong P1 guesses are gone.

*General form:* Listing the allowed output codes without saying which printed cue leads to which code leaves this extractor mostly empty, with some wrong guesses. Stating the explicit pairs fixes the covered cues and stops the guessing, while uncovered cues stay empty. This was measured on one field, before and after.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 90%)
- evidence: E-0001, E-0004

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
- shown 1 times, opened 0 times
- transferred from problem `workorders` (K-0007)

### K-0009 · unverified

**Applies when:** A field is empty on nearly every case because its value is never printed, a printed key predicts it, and you are writing the mapping and the card text that goes with it.

Add learn_mapping with when="always" from the printed key, and have the card read the key, copy the memory value exactly, and return empty only if no entry applies. In E-0002 this fixed 54 site_code cells with 0 broken, although the card kept its "otherwise return empty" line. This corrects the earlier claim that all return-empty text must go: only an unconditional instruction conflicts with the mapping. Three thin keys were skipped.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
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

### K-0013 · candidate

**Applies when:** A field's errors are all hinted label_not_in_docs and you are deciding whether to write a rule or leave them as underivable.

The label_not_in_docs hint was attached to the targets of 3 rule experiments (experiments there), and all 3 passed the gate. an experiment there alone fixed 17 of a hinted 12. In each, the label came from a printed line the card did not use, or from a convention keyed on a printed field. Only cells whose digits appear in no document were truly underivable: 4 asset_tag cases.

- used in 1 experiments, 1 passed the gate
- shown 6 times, opened 1 times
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

**Applies when:** You are building a mapping for a value that is never printed, and some training cases break the key's majority because the key field's own label may differ from what the documents print.

site_code follows the site name printed in the documents, not the site_name label. In the three minority cases the trainer opened (c0001, c0031, c0043), the printed site was Garrow Hill and the code was Garrow Hill's S-8390, while the site_name label named another site. Mapping the printed name in E-0002 fixed 54 cells and broke 0, 20 of them unseen. The other minority cases, including the Eskdale case with S-8390, were not explained, so do not assume the same cause there.

*General form:* When a mapped value disagrees with its key's majority, compare the key's label with the key as printed before calling the value noise. If the value fits the printed key, the key's label is the suspect one, and the lookup should use the printed text. This was seen in three opened cases of one field, so open the minority cases each time.

- used in 0 experiments, 0 passed the gate
- shown 5 times, opened 0 times
- check `mapping`: 51 of 59 cases agree with their key's majority over 8 keys (86%, need 80%)
- evidence: E-0002

### K-0033 · candidate

**Applies when:** A code field is empty on every case because its value is never printed, a printed class or name predicts it, and some cases also carry superseded copies that print a different key.

In E-0003 an always-on learned mapping, plus a card that names the live document and says to copy the memory value, fixed 109 cells and broke 0 across fault_code and technician_id. In c0001, c0022 and c0031 several fault_code entries were loaded at once, and the extractor chose the live class's code in all 6 repeats, so no split was needed. Keys that appeared once in the trainer's 12 notes were not rare in training: all 14 keys were built and none was skipped. Keys with only 67% (Callum Reyes) and 78% (Lubrication) agreement were also kept, and neither field has a stable error left on clean cells.

*General form:* When a value is never printed but a printed key predicts it, a code-built mapping plus a card that names the current document and says to copy the mapped value works even when entries for outdated keys load alongside. Judge whether a key is rare from the full key table, not from the handful of cases in the notes. This rests on two fields in one experiment, with three outdated-copy cases read.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `mapping`: 53 of 60 cases agree with their key's majority over 6 keys (88%, need 80%)
- evidence: E-0003

### K-0034 · candidate

**Applies when:** You are writing or repairing a lookup card that covers only some of the printed values, and must decide what the card says about the values it does not list.

The E-0004 card mapped High and Normal and told the extractor to answer any other word "as you would without this card"; live Urgent cases (c0032, c0056, c0079) then came back blank. E-0008 mapped Urgent to P1 and sent other words to the response-window step, which fixed 7 cells and broke 1. Both changes were in one edit, so their separate effects are not measured. The new fallback did not end blanks: 6 of the 8 remaining priority errors are empty, and the 4 opened cite or carry no listed window.

*General form:* Telling this extractor to behave as if the card were absent does not preserve its earlier answers; uncovered values often come back empty. Mapping the missing value explicitly and naming a next step repaired this in one experiment. A named next step only moves the gap if that step has its own unlisted values, so check coverage at every step of the chain.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 5 of 5 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0004, E-0008

### K-0036 · candidate

**Applies when:** A lookup from a secondary printed line (such as a response window) is already in the card, and the field's remaining errors are mostly empty answers.

The E-0005 window table (2 or 4 h P1, 8 h P2, 72 h P3) fixed 19 priority cells and broke 1, but it says to leave any other window blank, and E-0008 kept that clause. In transcripts at v007 the extractor cites "24 hours" in c0012 and c0097 (both labelled P2) and "48 hours" in c0015 and c0080 (both P3), then answers not_found. Two more blanks, c0087 and c0102 (both P3), were not opened. The 8 h window has exceptions: c0029 is labelled P1 and c0077 P3.

*General form:* A lookup from a related printed line works, but an instruction to leave unlisted values blank is obeyed literally: the extractor cites the right line and still returns nothing. A not-found answer that cites a line is therefore evidence of a table gap, not of missing information. Repairing one step of a card leaves the gaps in its other steps untouched, so group the remaining blanks by the line they cite.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 5 of 5 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0005, E-0008

### K-0037 · candidate

**Applies when:** Several cases of one field differ from their labels by the same small edit, such as a dropped leading zero, and you are about to call them suspect labels or key a rule on one visible field.

The trainer first marked the zero-drop asset tags as suspect labels. A shape crosstab by site_name then showed four-digit labels in 10 of 11 Hollins Feed Mill cases and 9 of 10 Kirkstead Sawmill cases. The keyed rule in E-0006 fixed 11 cells and broke 2, exactly as predicted, and gained 5.0 on unseen cases. Slash-style dates also appeared in all the zero-drop cases the trainer could see, and it did not test date style as the real key, so the site key is supported but not isolated.

*General form:* The same small edit repeated across cases is a convention until a table of label shape against each visible key says otherwise. A rule limited to the key values that are about 90% consistent can gain far more than it breaks, and the minority cases under those keys are its expected cost. A second attribute that travels with the key stays an open rival until cases having one without the other are compared.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `label_regex`: 40 of 60 labels match (67%, need 60%)
- evidence: E-0006

## How to generalise

### K-0018 · unverified

**Applies when:** You are about to apply a knowledge item transferred from another instance of the same problem, and it quotes specific values, codes or percentages.

Specific value tables have now failed to transfer three times. Two transferred items failed on the other instance. Here, another lesson there's "8 h is mostly P1" was false: several cases of that problem label 8 h as P2. The method in the same items did transfer: a printed-word and window lookup fixed 33 cells and broke 1 in an experiment there.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- transferred from problem `workorders` (K-0019)

## How the trainer should work

### K-0005 · unverified

**Applies when:** You are writing the predicted number of fixed cells and must choose between counting the cases in your notes and counting every case the edit reaches.

Predictions built from noted or sampled cases were too low: 8 against 24 in E-0004 and 13 against 19 in E-0005. E-0003 estimated over all erroring cells but discounted for single-case keys, and was also low, 89 against 109. E-0006 took its counts from a full crosstab and the full error list, and matched exactly at 11 fixed and 2 broken. That is one exact match against three misses, so the method is promising but not proven.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -39.5 cells over 6 experiments (claim <= -10.0)
- evidence: E-0003, E-0004, E-0005, E-0006
- transferred from problem `workorders` (K-0005)

### K-0014 · unverified

**Applies when:** You are about to close a field with no edit and your diagnosis names fewer cases than the field's stable-error list.

an experiment there stopped completed_date with no edit, claiming 4 stable errors when the errors list held 8. several cases of that problem, which show the same report-versus-label date disagreement, and a case of that problem, an empty answer like a case of that problem, were never read. The stopping test the trainer wrote ("planned wins in 3 or more cases, or a fallback fixes 2 or more") was therefore never run, and the unread cases could have met it. The decision may still be right, but it was not measured. This rests on one experiment.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- transferred from problem `workorders` (K-0015)

### K-0021 · unverified

**Applies when:** You are writing the numeric fixed-cell prediction for an experiment and your count comes from the cases in your notes.

In this run, predicted minus measured fixes averages -34.4 cells over 7 experiments. Recent pairs are 13 against 19 (E-0005), 11 against 11 (E-0006) and 3 against 7 (E-0008). In E-0008 the trainer counted exactly its three noted cases and wrote that the real figure might be higher, but did not raise the number; the gain on unseen cases was +4.0.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -34.4 cells over 7 experiments (claim <= -1.0)
- evidence: E-0005, E-0006, E-0008
- transferred from problem `workorders` (K-0023)

### K-0029 · unverified

**Applies when:** You are choosing which field to work on next, and the field with the most listed errors has labels flagged unsupported or conflicting.

In an experiment there the trainer chose total_cost because it had the most stable errors left. Of its 8 listed errors, 6 are hinted label_not_in_docs and 4 of those are marked unsupported or conflicting. Only 1 cell was named as fixable, so code ended the step with no change and the step was spent for nothing. The count that matters is errors minus flagged labels.

- used in 0 experiments, 0 passed the gate
- shown 5 times, opened 0 times
- check `support_rate`: 57% of labels are unexplained (claim: >= 60%)
- transferred from problem `workorders` (K-0031)

## Retired (kept so a failed idea is not re-learned)

- K-0001 (fixing): The three code fields (site code, fault code, technician id) had key consistency of 85–87% on crosstab, from site name, fault …[truncated] — *Duplicates K-0019, which now carries the method with the 85% bar and local evidence from E-0003. This item's own check demands 90% and fails here at 86%.*
- K-0003 (data): The values this item first quoted (8 h mostly P1, Urgent sometimes P2) came from another instance and were contradicted here  …[truncated] — *Its statement mixes values and leftover-error counts from other instances, and E-0004 recorded it as contradicted. The window values measured here, including the 8 h exceptions, are now in K-0036.*
- K-0019 (fixing): In E-0003 always-on mappings from fault_class to fault_code and from technician_name to technician_id, plus cards saying to c …[truncated] — *Disputed in E-0003 over the agreement threshold, not the method. K-0033 records the same always-on mapping result from the same experiment (109 fixed, 0 broken), so this item is a duplicate.*
- K-0038 (fixing): List every distinct printed value across the cases first, map each one explicitly, and replace the fallback with a named next …[truncated] — *Duplicates K-0034, which now carries the E-0008 result. Its claim that a named next step means no blank can come from an unmapped word over-reaches: after E-0008, 6 of 8 remaining errors are still blanks.*

