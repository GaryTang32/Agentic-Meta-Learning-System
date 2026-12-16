# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

16 live items, 0 retired.

## What we know about the data

### K-0002 · disputed

**Applies when:** You are choosing which printed key, if any, may carry a leading-zero rule for asset_tag, after E-0004's site-keyed rule.

asset_tag labels mix the printed five-digit tag and the same tag with its leading zero stripped. All 60 labels match AT- followed by 4 or 5 digits. site_name selects the stripped form only for Inverloch Distillery, which is 10 of 10 four-digit. Kirkstead Sawmill is mixed (6 of 8), Northgate Press Shop is 1 of 9, and no manufacturer or fault_class key reaches 90%. A rule keyed on Inverloch alone fixed 8 cells and broke 1 (E-0004). About 7 stripped labels at other sites have no printed selector.

- used in 0 experiments, 0 passed the gate, found false 1 time(s) (E-0004)
- shown 2 times, opened 0 times
- check `label_regex`: 60 of 60 labels match (100%, need 95%)
- evidence: E-0004
- transferred from problem `workorders` (K-0002)

### K-0003 · candidate

**Applies when:** Priority is empty or wrong on a case that prints a "Priority:" word, an hours line, or both.

All 60 priority labels are classed unexplained by code, yet they are derivable. The printed word decides first: Urgent gives P1 and High gives P2 in 11 of 11 cases. c0062 prints Urgent with an 8 h line and is labelled P1. The "Response required within N hours" line decides only when no word is printed. Adding the two words to the card fixed 17 cells and broke 0 (E-0003). c0046 (4 h, labelled P2) is a lone suspect label.

- used in 1 experiments, 1 passed the gate
- shown 3 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 90%)
- evidence: E-0003
- transferred from problem `workorders` (K-0003)

### K-0004 · unverified

**Applies when:** You are about to read an only_unexplained crosstab, or a label split, on a YES/NO field whose source line is sometimes missing.

Counted directly, the 17 warranty cases with no warranty line split 9 NO and 8 YES, and no key separates them (an experiment there). The only_unexplained subset reads 100% YES because the classifier counts a NO label as direct support whenever the token appears anywhere. The round-1 YES default drawn from that subset was wrong. The default that worked is recorded in another lesson there.

- used in 0 experiments, 0 passed the gate
- shown 5 times, opened 0 times
- check `support_rate`: 68% of labels are direct (claim: >= 75%)
- transferred from problem `workorders` (K-0004)

### K-0009 · unverified

**Applies when:** A site_code label disagrees with its site's usual code, or site_code returns empty, and you are deciding whether any edit is possible.

site_name predicts site_code in 52 of 60 labels. Of the 9 stable errors at v006, 6 are empty answers on cases that load no site_code memory entry: several cases of that problem are labelled (a value of that instance), and a case of that problem is labelled (a value of that instance). Both repeats are not_found. The other 3 (several cases of that problem) carry another site's majority code and are copy slips, not a second convention. Corran Bay agrees on (a value of that instance) in only 4 of 7 labels, yet 5 empty cells carry (a value of that instance), so at least one of them is not a Corran case by its site name. This was not resolved in an experiment there.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `mapping`: 56 of 60 cases agree with their key's majority over 8 keys (93%, need 85%)
- transferred from problem `workorders` (K-0010)

### K-0016 · candidate

**Applies when:** You are treating completed_date (or another date field) errors as underivable because they are hinted label_not_in_docs or classed unexplained.

Code classes 44 of 60 completed_date labels as unexplained, yet v004 gets 52 of 60 clean cells right. The "unexplained" class therefore mostly marks reformatted dates, not missing ones. All 8 stable errors carry the label_not_in_docs hint, but in at least one of them (c0082, N-0062) the date is printed in an email in another format. On this field, the hint and the support class are not evidence that a label cannot be derived.

*General form:* An automatic "label not found in documents" class can be dominated by values that are printed in a different format. Measure the field's actual accuracy against the share in that class before treating the class as unreachable. Read the cases before calling them noise.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 73% of labels are unexplained (claim: >= 70%)
- evidence: E-0001, E-0005

## What we know about the extractor

### K-0011 · candidate

**Applies when:** A field fails because the extractor copies the printed form (dates, hour formats, decimals), and you are choosing between card prose and a post tool.

In E-0001, numbered conversion steps written into the card prose were followed well enough to lift reported_date by +54.5 cells, completed_date by +51 and labour_hours by +48, all from 0 or near 0. Post tools were not needed for these conversions. This rests on one bootstrap experiment.

*General form:* This extractor applies explicit, numbered format-conversion procedures written in the field instructions. Try card prose for normalisation errors before building a post-processing tool.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0001

## Which fixes work

### K-0001 · candidate

**Applies when:** A field is empty on every case because its value is never printed, and you are deciding whether a printed key field can supply it.

The three code fields (site code, fault code, technician id) had key consistency of 85–87% on crosstab, from site name, fault class and technician name. Loading the mappings into memory with learn_mapping when="always" fixed 163 cells, broke 0, and gained +54 on unseen cases (an experiment there, 1 experiment). Minority labels under a key, such as a case of that problem (a value of that instance) under Kirkstead Sawmill, stayed wrong; treat them as suspect labels, not as exceptions to encode. The claim that card rewrites disturb unrelated fields was not measured: the rewrites were withdrawn before the run.

- used in 1 experiments, 1 passed the gate
- shown 3 times, opened 0 times
- check `mapping`: 56 of 60 cases agree with their key's majority over 8 keys (93%, need 90%)
- evidence: E-0002
- transferred from problem `workorders` (K-0001)

### K-0006 · unverified

**Applies when:** A YES/NO field is empty where its source line is missing, and the labels of those cases split between both values with nothing printed separating them.

Default to the majority label of the absent-line cases, guarded on the topic word appearing in no document, and leave the minority as not derivable. In an experiment there the split was only 9 NO against 8 YES. The rule still fixed 13 cells with 0 broken and +5.0 unseen gain. This rests on one experiment.

- used in 0 experiments, 0 passed the gate
- shown 5 times, opened 0 times
- check `support_rate`: 68% of labels are direct (claim: >= 75%)
- transferred from problem `workorders` (K-0006)

### K-0007 · candidate

**Applies when:** A lookup-driven or seemingly underivable field is mostly wrong because the extractor returns empty answers.

Read the documents of the empty cases for a differently worded printed line. Turn it into a short lookup, and when new keys turn up, extend the table and re-check any guard step that forbids the new outputs. In an experiment there the table plus guard fixed 20 cells. In an experiment there the empties were all unseen keys (4 h, 72 h) plus a P1 guard that blocked them, and extending both fixed 7. Rule fixes for label_not_in_docs passed the gate in 3 of 3 experiments.

- used in 1 experiments, 1 passed the gate
- shown 5 times, opened 0 times
- transferred from problem `workorders` (K-0007)

### K-0008 · unverified

**Applies when:** One field has two label conventions (zero-padded vs stripped) and the extractor copies the printed form, so a global rule would break the majority.

Run shape crosstabs on every approved key. Write a keyed rule only for keys that are 100% one shape, and describe the transformation without quoting example values. (Written with an experiment there: accepted, +9.0 cells.)

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- transferred from problem `workorders` (K-0008)

### K-0010 · candidate

**Applies when:** A field is empty on nearly every case because its value is never printed, and a printed key field predicts it with high crosstab consistency.

The fix has two parts. Add learn_mapping with when="always" from the printed key, and remove the card text telling the extractor to return empty. In E-0002 this fixed 167 cells across site_code, fault_code and technician_id with 3 broken. Key consistency there was about 93%, and the residual minority labels were left unencoded. This rests on 1 experiment covering 3 fields.

*General form:* When a field's value is never printed but follows a printed key, load the key-to-value table into memory, and delete any instruction that tells the extractor to leave the field empty; both parts are needed. Leave minority labels under a key unencoded rather than writing exceptions for them.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0002

### K-0012 · candidate

**Applies when:** A coded field is empty where the documents print a categorical word that the card does not map, and a first rewrite broke a case that was already right.

Extend the existing lookup with the missing words and keep the original order of the steps that already worked. In E-0003 (+18.0, 0 broken), a first draft with "word wins" and "never empty" lines flipped c0020 from P3 to P2, and the draft without them passed. The trainer did not open c0020, so it is unverified that those lines caused the flip rather than run noise. This rests on 1 experiment.

*General form:* When extending a working lookup, add only the new entries and the fallback condition. Avoid blanket override or never-empty instructions. Evidence is one experiment, and the cause of the regression it avoided was not confirmed.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 3 of 3 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0003

### K-0013 · candidate

**Applies when:** A format-convention error (such as zero padding) affects only part of a field, and only one value of a visible key separates the affected cases cleanly.

Write a keyed rule for the clean key value only, cite only cases the rule reaches, and leave mixed keys alone. In E-0004 a rule keyed on the one site with 10 of 10 stripped labels fixed 8 cells and broke 1. The same edit also replaced a card example that contradicted the rule, so the two changes' effects are not separated. Unseen gain was only +1.0, and the item rests on 1 experiment.

*General form:* When a convention holds for one key value and is mixed elsewhere, key the rule on that value only, and remove any card example that contradicts it. Expect the gain to stay within the training cases that key reaches. This is supported by one experiment.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `label_regex`: 60 of 60 labels match (100%, need 95%)
- evidence: E-0004

### K-0014 · candidate

**Applies when:** A field's errors are all hinted label_not_in_docs and you are deciding whether to write a rule or leave them as underivable.

The label_not_in_docs hint was attached to the targets of 3 rule experiments (E-0001, E-0003, E-0004), and all 3 passed the gate. E-0003 alone fixed 17 of a hinted 12. In each, the label came from a printed line the card did not use, or from a convention keyed on a printed field. Only cells whose digits appear in no document were truly underivable: 4 asset_tag cases.

*General form:* An automatic "label not in the documents" hint marks cells the current card cannot reach, not cells that are underivable. Before giving up on such cells, search the documents of the hinted cases for alternative wordings and for a key that selects a convention. Treat only cells whose content appears nowhere as truly absent.

- used in 1 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `experiments`: 3 of 3 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0001, E-0003, E-0004

## How the trainer should work

### K-0005 · unverified

**Applies when:** You are writing the numeric prediction for any rule, mapping or keyed rule, including small single-field fixes.

All 4 predictions on this problem were low, with a mean bias of −50.5 cells. The large round 1 fixes predicted 120 and 100 and measured 245 and 167. The small round 2 fixes predicted 10 and 5 and measured 17 and 8, still about 40% low. Both round 2 predictions counted only the cited cases. Measured fixes include all cases the condition reaches and both repeats.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -50.5 cells over 4 experiments (claim <= -1.0)
- evidence: E-0001, E-0002, E-0003, E-0004
- transferred from problem `workorders` (K-0005)

### K-0015 · candidate

**Applies when:** You are about to close a field with no edit and your diagnosis names fewer cases than the field's stable-error list.

E-0005 stopped completed_date with no edit, claiming 4 stable errors when the errors list held 8. c0033, c0067 and c0097, which show the same report-versus-label date disagreement, and c0087, an empty answer like c0082, were never read. The stopping test the trainer wrote ("planned wins in 3 or more cases, or a fallback fixes 2 or more") was therefore never run, and the unread cases could have met it. The decision may still be right, but it was not measured. This rests on one experiment.

*General form:* A decision to stop rests on the cases it accounts for. Before closing a target, reconcile the cases you diagnosed against the full current error list. Run any count your own disproof condition names, because the unread remainder can be exactly what crosses the threshold.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 3 of 3 matching experiments passed the gate (100%; claim >= 60% over at least 3)
- evidence: E-0005

