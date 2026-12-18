# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

21 live items, 1 retired.

## What we know about the data

### K-0002 · unverified

**Applies when:** You are choosing which site, if any, may carry a leading-zero-stripping rule for asset_tag.

On this instance 15 of 60 asset_tag labels are stripped. The stripped sites are Northgate Press Shop (8 of 10) and Juniper Lane Bakery (5 of 6). Inverloch Distillery has a single case. On the other instance it was the reverse: Inverloch was 10 of 10 stripped and Northgate was 1 of 9. A rule keyed on Northgate and Juniper fixed 15 cells and broke 0 (an experiment there). The selecting site must therefore be re-measured with a shape crosstab on each instance and never copied from a prior one.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 25% of labels are unexplained (claim: >= 25%)
- transferred from problem `workorders` (K-0002)

### K-0003 · unverified

**Applies when:** Priority is empty or wrong on a case that prints a "Priority:" word, a "Response required within N hours" line, or both.

All 60 priority labels are classed unexplained by code, yet a card lookup from the printed word or the response window fixed 53 cells with 0 broken (an experiment there, +20 on unseen cases). On this instance the word is not absolute. a case of that problem prints Urgent and is labelled P2, the 8 h window is P1 in 5 of 6 visible cases, and High is roughly half P2. The 7 remaining errors (several cases of that problem) scatter in five directions with no visible key. Treat them as suspect labels unless a second key is found. A hidden per-site key is not yet ruled out, because no site crosstab was run on these 7.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 90%)
- transferred from problem `workorders` (K-0003)

### K-0004 · unverified

**Applies when:** You are reading label support, or a label split, on a YES/NO field whose source line is missing on some cases, before choosing its default.

Confirmed on this instance by E-0003. 11 of the 15 label-NO warranty errors are classed "direct", yet five wording searches found no warranty statement, and c0005 has none at all. Among the 17 no-line cases of the 40 the trainer could see, labels split 9 NO and 8 YES. Five further NO errors (c0019, c0044, c0061, c0097, c0103) lie outside that count, so the split over all 60 cases is not yet measured.

- used in 1 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `support_rate`: 68% of labels are direct (claim: >= 65%)
- evidence: E-0003
- transferred from problem `workorders` (K-0004)

### K-0009 · unverified

**Applies when:** A site_code label disagrees with its site's usual code, or site_code returns empty, and you are deciding whether any edit is possible.

site_name predicts site_code in 52 of 60 labels. Of the 9 stable errors at v006, 6 are empty answers on cases that load no site_code memory entry: several cases of that problem are labelled (a value of that instance), and a case of that problem is labelled (a value of that instance). Both repeats are not_found. The other 3 (several cases of that problem) carry another site's majority code and are copy slips, not a second convention. Corran Bay agrees on (a value of that instance) in only 4 of 7 labels, yet 5 empty cells carry (a value of that instance), so at least one of them is not a Corran case by its site name. This was not resolved in an experiment there.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `mapping`: 52 of 58 cases agree with their key's majority over 8 keys (90%, need 85%)
- transferred from problem `workorders` (K-0009)

### K-0016 · candidate

**Applies when:** You are treating completed_date (or another date field) errors as underivable because they are hinted label_not_in_docs or classed unexplained.

Code classes most date labels as unexplained, yet the labels are the printed date in ISO form. On this instance a format card in E-0001 gained +55.0 on completed_date and +52.5 on reported_date, and completed_date now has 0 of 57 stable errors. reported_date keeps 6 of 60 errors, 2 of them hinted wrong_candidate. The class "unexplained" means a format conversion code does not recognise. It does not mean the date cannot be derived.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `support_rate`: 83% of labels are unexplained (claim: >= 50%)
- evidence: E-0001
- transferred from problem `workorders` (K-0016)

## What we know about the extractor

### K-0011 · unverified

**Applies when:** A field fails because the extractor copies the printed form (dates, hour formats, decimals), and you are choosing between card prose and a post tool.

Card prose that states the exact label format, with a conversion procedure, is followed by this extractor. In an experiment there, reported_date rose by +54, completed_date by +51 and labour_hours by +53.5 cells with 0 broken. The printed forms were "24.06.2026" or "2 June 2026" for dates, and "4:00" or "0 h 30 min" for hours. This is now 2 experiments across two instances.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- transferred from problem `workorders` (K-0011)

### K-0022 · candidate

**Applies when:** A card gives a "when nothing is found, answer X" default and a field's errors all equal X.

The extractor answers with a card's not-found default whenever the named line wording is missing. On warranty c0005 and c0043 it answered how=default with the snippet "No warranty line printed", in both repeats (E-0001), and E-0003 confirmed this. The extractor is not missing the value in another wording: E-0003 found none, so on these cases the default is the only possible answer, and only its value is in question.

*General form:* A small extractor treats a card's fallback value as the answer as soon as the named source wording is missing. When a field's errors all equal the fallback, first establish whether the value is printed in other wording. If it is not, the question is only which fallback the absent-line cases' labels favour.

- used in 1 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `support_rate`: 32% of labels are unexplained (claim: <= 35%)
- evidence: E-0001, E-0003

## Which fixes work

### K-0001 · candidate

**Applies when:** A field is empty on every case because its value is never printed, and you are deciding whether a printed key field can supply it.

The three code fields (site code, fault code, technician id) had key consistency of 85–87% on crosstab, from site name, fault class and technician name. Loading the mappings into memory with learn_mapping when="always" fixed 163 cells, broke 0, and gained +54 on unseen cases (an experiment there, 1 experiment). Minority labels under a key, such as a case of that problem (a value of that instance) under (a value of that instance), stayed wrong; treat them as suspect labels, not as exceptions to encode. The claim that card rewrites disturb unrelated fields was not measured: the rewrites were withdrawn before the run.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `mapping`: 52 of 58 cases agree with their key's majority over 8 keys (90%, need 90%)
- transferred from problem `workorders` (K-0001)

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

### K-0008 · unverified

**Applies when:** One field has two label conventions (zero-padded vs stripped) and the extractor copies the printed form, so a global rule would break the majority.

Run shape crosstabs on every approved key. Write a keyed rule only for keys that are 100% one shape, and describe the transformation without quoting example values. (Written with an experiment there: accepted, +9.0 cells.)

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- transferred from problem `workorders` (K-0008)

### K-0010 · candidate

**Applies when:** A field is empty on nearly every case because its value is never printed, and a printed key field predicts it with high crosstab consistency.

The fix has two parts. Add learn_mapping with when="always" from the printed key, and remove the card text telling the extractor to return empty. Here an experiment there fixed 162 cells (site_code +53, technician_id +53, fault_code +56) with 0 broken, at key consistency of 80–100% per technician and 86% overall for site. Minority labels under a key were left unencoded. This now rests on 2 experiments on two instances of this problem.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `mapping`: 52 of 58 cases agree with their key's majority over 8 keys (90%, need 80%)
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

### K-0014 · unverified

**Applies when:** A field's errors are all hinted label_not_in_docs and you are deciding whether to write a rule or leave them as underivable.

The label_not_in_docs hint was attached to the targets of 3 rule experiments (experiments there), and all 3 passed the gate. an experiment there alone fixed 17 of a hinted 12. In each, the label came from a printed line the card did not use, or from a convention keyed on a printed field. Only cells whose digits appear in no document were truly underivable: 4 asset_tag cases.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- transferred from problem `workorders` (K-0014)

### K-0017 · candidate

**Applies when:** You are writing a card rule that turns a printed number (hours, counts) into a code, and you are deciding between ranges and an explicit table.

In an experiment there's pre-run check, a range rule ("above 36") sent a case of that problem (72 h) to P1. An explicit value-to-code table for each observed window (2, 4 and 8 h to P1, 24 h to P2, 48 and 72 h to P3) then fixed 53 cells and broke 0. The evidence for the range failure is one case in one pre-check, so this is a preference, not a measured failure rate.

- used in 1 experiments, 1 passed the gate
- shown 1 times, opened 0 times
- transferred from problem `workorders` (K-0018)

### K-0018 · unverified

**Applies when:** A field's errors are the printed value with leading zeros removed, but most labels keep the printed form.

A shape crosstab by site, with keyed rules only on sites that are 80% or more stripped, fixed 15 cells and broke 0 in an experiment there. The trainer had predicted 6 breaks from the minority five-digit cases at those sites, and none broke. The lint refuses rule text that quotes example values, so state the operation only. Five stripped error cases at other sites remain without a selector.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- transferred from problem `workorders` (K-0019)

### K-0020 · candidate

**Applies when:** A code field is empty on every case, its cards say to return empty, and a printed key field (name, class) predicts it with about 90% agreement.

learn_mapping with when="always" from the printed key, plus card text telling the extractor to copy the memory value instead of returning empty, filled three never-printed code fields at once. Measured in E-0002: 165 fixed, 0 broken, +55.0 on unseen cases. The key consistencies were 88% (fault_class→fault_code), 87% (technician_name→technician_id) and 90% (site_name→site_code). Minority labels, such as the Lubrication exceptions c0021 and c0027, were left wrong rather than ruled. This rests on one experiment covering three fields.

*General form:* When a field's value is never printed but a visible key predicts it consistently, load the mapping into memory and remove any "return empty" instruction that would override it.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `mapping`: 52 of 58 cases agree with their key's majority over 8 keys (90%, need 85%)
- evidence: E-0002

## How to generalise

### K-0019 · unverified

**Applies when:** You are about to apply a knowledge item transferred from another instance of the same problem that names specific key values or says "N of N".

Two transferred items were partly false here. another lesson there's "Urgent gives P1 in 11 of 11" failed on a case of that problem, and another lesson there's stripped site Inverloch had a single case, while Northgate and Juniper were the stripped sites. Yet the shape of each lesson held, and both fixes were accepted: an experiment there at +53 and an experiment there at +15. Transfer the mechanism and re-measure every value-level claim.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- transferred from problem `workorders` (K-0020)

## How the trainer should work

### K-0005 · unverified

**Applies when:** You are writing the numeric prediction for any rule, mapping or keyed rule, including small single-field edits.

Predictions run low on this instance. The mean of predicted minus measured fixes is -126.5 over 2 experiments: E-0001 predicted 150 and measured 268, and E-0002 predicted 30 and measured 165. Both under-predictions were on field-wide rules or mappings, where the trainer counted the cases in its notes rather than the erroring cells the change reaches.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -126.5 cells over 2 experiments (claim <= -50.0)
- evidence: E-0001, E-0002
- transferred from problem `workorders` (K-0005)

### K-0015 · unverified

**Applies when:** You are about to close a field with no edit and your diagnosis names fewer cases than the field's stable-error list.

an experiment there stopped completed_date with no edit, claiming 4 stable errors when the errors list held 8. several cases of that problem, which show the same report-versus-label date disagreement, and a case of that problem, an empty answer like a case of that problem, were never read. The stopping test the trainer wrote ("planned wins in 3 or more cases, or a fallback fixes 2 or more") was therefore never run, and the unread cases could have met it. The decision may still be right, but it was not measured. This rests on one experiment.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- transferred from problem `workorders` (K-0015)

## Retired (kept so a failed idea is not re-learned)

- K-0021 (data): At v002 the warranty card defaults to YES when no warranty line is found, and 15 of the 16 stable warranty errors are label N …[truncated] — *Contradicted by E-0003. Five searches for other warranty wordings (guarantee, chargeable, expired, out of cover, under warranty) returned 0 cases. c0005 is classed "direct" yet has no warranty wording. The "NO is derivable" claim rested only on the support classifier, which K-0004 sho …[truncated]*

