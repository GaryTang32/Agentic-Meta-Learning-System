# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

41 live items, 3 retired.

## What we know about the data

### K-0003 · candidate

**Applies when:** You are considering more work on priority, or see that code classes every priority label as unexplained.

All 60 priority labels are classed unexplained, yet the field is now at 0 stable errors in 56 clean cells using the printed response window, then the Priority word. This took a card rule in E-0001 and corrected bands in E-0008. Four cells are set aside as unsupported, so the zero does not mean every label is explained. Known oddities are single cases, such as c0044 (Urgent, labelled P2) and c0014 (4 h, labelled P3), and do not justify a rule.

- used in 1 experiments, 1 passed the gate
- shown 1 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 90%)
- evidence: E-0001, E-0008
- transferred from problem `workorders` (K-0003)

### K-0004 · disputed

**Applies when:** The errors left on a YES/NO field carry a "reading" or "label_not_in_docs" hint, and you are about to choose a fix from the hint.

For warranty, the error hint does not separate misread lines from silent cases. E-0009 opened the documents of c0015, c0030, c0037 (hint reading) and c0119 (hint label_not_in_docs): none prints a Warranty line, and all four are NO labels answered by the YES default. c0044, also hinted label_not_in_docs, does print "Warranty: No" against a YES label. This item makes no claim about how silent cases split between YES and NO.

- used in 0 experiments, 0 passed the gate, found false 2 time(s) (E-0005, E-0009)
- shown 5 times, opened 0 times
- check `support_rate`: 60% of labels are direct (claim: >= 55%)
- evidence: E-0007, E-0009
- transferred from problem `workorders` (K-0004)

### K-0008 · unverified

**Applies when:** A site_code label disagrees with its site's usual code, or site_code returns empty, and you are deciding whether any edit is possible.

site_name predicts site_code in 52 of 60 labels. Of the 9 stable errors at v006, 6 are empty answers on cases that load no site_code memory entry: several cases of that problem are labelled (a value of that instance), and a case of that problem is labelled (a value of that instance). Both repeats are not_found. The other 3 (several cases of that problem) carry another site's majority code and are copy slips, not a second convention. Corran Bay agrees on (a value of that instance) in only 4 of 7 labels, yet 5 empty cells carry (a value of that instance), so at least one of them is not a Corran case by its site name. This was not resolved in an experiment there.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `mapping`: 57 of 59 cases agree with their key's majority over 8 keys (97%, need 85%)
- transferred from problem `workorders` (K-0009)

### K-0015 · candidate

**Applies when:** You are treating completed_date (or another date field) errors as underivable because they are hinted label_not_in_docs or classed unexplained.

Code classes most date labels as unexplained, yet the labels are the printed date in ISO form. On this instance a format card in an experiment there gained +55.0 on completed_date and +52.5 on reported_date, and completed_date now has 0 of 57 stable errors. reported_date keeps 6 of 60 errors, 2 of them hinted wrong_candidate. The class "unexplained" means a format conversion code does not recognise. It does not mean the date cannot be derived.

- used in 1 experiments, 1 passed the gate
- shown 12 times, opened 0 times
- check `support_rate`: 53% of labels are unexplained (claim: >= 50%)
- transferred from problem `workorders` (K-0016)

### K-0022 · disputed

**Applies when:** total_cost errors differ from the label by exactly one cent, and you are considering another rounding rule or tool for them.

All three one-cent errors shown (c0018, c0079, c0119) are exact half-cent sums with the lower cent as label. Sending half-cent labour down fixed 3 of 3 in E-0011 but broke one cell and scored -1.0 on unseen cases, so it is not established as the convention. The broken case was not identified: it may be a tie whose label is the upper cent, or a fault in the tool. Rounding the final sum once in binary floating point also fits all three by hand, but it is untested because E-0012 stopped at lint.

- used in 0 experiments, 0 passed the gate, found false 1 time(s) (E-0010)
- shown 6 times, opened 0 times
- check `support_rate`: 53% of labels are unexplained (claim: >= 50%)
- evidence: E-0010, E-0011, E-0012
- transferred from problem `workorders` (K-0024)

### K-0023 · candidate

**Applies when:** A site_code label disagrees with the majority code for its printed site_name, and you are deciding whether it is noise or a second convention.

site_name predicts site_code in 54 of 59 labelled cases (92%). Two of the minority labels are not random. In a case of that problem (Inverloch) the label is (a value of that instance), which is Corran Bay's code. In a case of that problem (Fenwick) the label is (a value of that instance), which is Inverloch's code. That pattern fits the code coming from another site named in the case, for example in a superseded or transferred order, better than it fits random label noise. Read those two cases for a second site name before you write any exception. If neither prints another site, treat them as suspect labels.

- used in 1 experiments, 1 passed the gate
- shown 3 times, opened 0 times
- check `mapping`: 57 of 59 cases agree with their key's majority over 8 keys (97%, need 80%)
- transferred from problem `workorders` (K-0025)

### K-0027 · unverified

**Applies when:** You are writing or extending the priority lookup on this instance, or weighing a transferred priority item against it.

On this instance priority follows Urgent=P1, High=P2, Normal=P3, and response windows 4 h=P1, 8 h=P2, 48 h or more=P3. The cases are several cases of that problem (High=P2), several cases of that problem (8 h=P2), several cases of that problem (Normal=P3). This table fixed 33 cells and broke 1 in an experiment there, even though code classes all 60 labels unexplained. It contradicts another lesson there's sibling-instance claim that 8 h is mostly P1. Low=P3 is inferred and has never been observed.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 90%)
- transferred from problem `workorders` (K-0029)

### K-0032 · candidate

**Applies when:** You are considering more work on asset_tag, or weighing a transferred item that names the sites whose tags lose their leading zero.

On this instance the stripped sites are Marlow Creek Dairy (10 of 11 labels four-digit) and Birchfield Foundry (7 of 7); no five-digit label appears at either. Keyed rules on those two sites fixed 18 cells and broke 0 in E-0004, including 7 of the 9 error cells the trainer had not seen. The 4 errors left (c0009, c0029, c0048, c0109) have labels with a different number from the printed tag and are marked conflicting, so they are suspect labels, not a format problem.

*General form:* When a normalisation applies to only part of a field, separate pure format differences from errors where the value itself differs, since one rule cannot fix both. Re-measure which groups follow the normalisation on each dataset, because a group list from a sibling dataset may not hold. Once the format differences are fixed, a remainder made only of unrelated values is a reason to stop.

- used in 2 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `label_regex`: 39 of 60 labels match (65%, need 60%)
- evidence: E-0001, E-0004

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
- shown 2 times, opened 0 times
- check `support_rate`: 40% of labels are unexplained (claim: <= 35%)
- transferred from problem `workorders` (K-0021)

### K-0034 · candidate

**Applies when:** You are writing a card for a name that is printed next to other tokens, such as a model or part number, on a field that is already mostly right.

The first try of E-0001 lost 23.5 manufacturer cells against an allowance of 3.3. The trainer traced this to a card that said where the name starts but not where it ends, with a cut rule that caught only tokens containing a digit. After the manufacturer card was rewritten in the repair turn, the bundle passed and the field has 0 stable errors in 58 clean cells. This rests on one repair.

*General form:* Rewriting the instruction for an already-correct copied field can break it if the text does not say where the value ends. State the end boundary explicitly, and test any cut rule against neighbouring tokens that lack the feature it looks for.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 97% of labels are direct (claim: >= 90%)
- evidence: E-0001

## Which fixes work

### K-0001 · candidate

**Applies when:** A field is empty on every case because its value is never printed, and you are deciding whether a printed key field can supply it.

The three code fields (site code, fault code, technician id) had key consistency of 85–87% on crosstab, from site name, fault class and technician name. Loading the mappings into memory with learn_mapping when="always" fixed 163 cells, broke 0, and gained +54 on unseen cases (an experiment there, 1 experiment). Minority labels under a key, such as a case of that problem (a value of that instance) under (a value of that instance), stayed wrong; treat them as suspect labels, not as exceptions to encode. The claim that card rewrites disturb unrelated fields was not measured: the rewrites were withdrawn before the run.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `mapping`: 57 of 59 cases agree with their key's majority over 8 keys (97%, need 90%)
- transferred from problem `workorders` (K-0001)

### K-0006 · unverified

**Applies when:** A YES/NO field is empty where its source line is missing, and the labels of those cases split between both values with nothing printed separating them.

Default to the majority label of the absent-line cases, guarded on the topic word appearing in no document, and leave the minority as not derivable. In an experiment there the split was only 9 NO against 8 YES. The rule still fixed 13 cells with 0 broken and +5.0 unseen gain. This rests on one experiment.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 60% of labels are direct (claim: >= 75%)
- transferred from problem `workorders` (K-0006)

### K-0007 · unverified

**Applies when:** A lookup-driven or seemingly underivable field is mostly wrong because the extractor returns empty answers.

Read the documents of the empty cases for a differently worded printed line. Turn it into a short lookup, and when new keys turn up, extend the table and re-check any guard step that forbids the new outputs. In an experiment there the table plus guard fixed 20 cells. In an experiment there the empties were all unseen keys (4 h, 72 h) plus a P1 guard that blocked them, and extending both fixed 7. Rule fixes for label_not_in_docs passed the gate in 3 of 3 experiments.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- transferred from problem `workorders` (K-0007)

### K-0009 · unverified

**Applies when:** A field is empty on nearly every case because its value is never printed, and a printed key field predicts it with high crosstab consistency.

The fix has two parts. Add learn_mapping with when="always" from the printed key, and remove the card text telling the extractor to return empty. Here an experiment there fixed 162 cells (site_code +53, technician_id +53, fault_code +56) with 0 broken, at key consistency of 80–100% per technician and 86% overall for site. Minority labels under a key were left unencoded. This now rests on 2 experiments on two instances of this problem.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `mapping`: 57 of 59 cases agree with their key's majority over 8 keys (97%, need 80%)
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

**Applies when:** A field's errors are all hinted label_not_in_docs, its cards have not yet been given a mapping, keyed rule or default, and you are deciding whether to write a rule or leave the errors as underivable.

The hint marks cells the current card cannot reach, and early in a field's work these are often fixable: E-0002 (site_code, technician_id) and E-0006 (fault_code) filled such fields from a printed key and gained +117 and +53 cells. It says less once a default and keyed rules are in place. On warranty, after E-0005 and E-0007, E-0009 found only silent cases on the minority side and a printed-line conflict among the errors it examined, and proposed no edit.

- used in 2 experiments, 1 passed the gate, found false 1 time(s) (E-0009)
- shown 9 times, opened 0 times
- evidence: E-0002, E-0006, E-0009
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

**Applies when:** A code field is empty on every case, its cards say to return empty, and a printed key field (name, class) predicts it with about 90% agreement.

learn_mapping with when="always" from the printed key, plus card text telling the extractor to copy the memory value instead of returning empty, filled three never-printed code fields at once. Measured in an experiment there: 165 fixed, 0 broken, +55.0 on unseen cases. The key consistencies were 88% (fault_class→fault_code), 87% (technician_name→technician_id) and 90% (site_name→site_code). Minority labels, such as the Lubrication exceptions several cases of that problem, were left wrong rather than ruled. This rests on one experiment covering three fields.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `mapping`: 57 of 59 cases agree with their key's majority over 8 keys (97%, need 85%)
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
- shown 2 times, opened 0 times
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

**Applies when:** A code field is empty on every case because it is never printed, and a crosstab shows a printed name field leading to one code in about 90% or more of cases.

In E-0002, learned mappings from site_name to site_code and technician_name to technician_id, plus cards saying to copy the memory value unless a code is printed, fixed 117 cells and broke 0 (+40 on unseen cases). Key consistency was 97% and 95%. The mapping and the card change were made together, so the run does not show that the old "do not build from the name" wording alone was the blocker. Weaker keys were not tested here.

*General form:* When a value is never printed but a printed key leads to one value in about 90% or more of labelled cases, a learned lookup plus an instruction to copy it can fill the whole field without breakage. Measure key consistency first, let a printed value win, and leave minority labels unencoded. Success at high consistency is not evidence for weak keys.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `mapping`: 57 of 59 cases agree with their key's majority over 8 keys (97%, need 90%)
- evidence: E-0002

### K-0035 · candidate

**Applies when:** The extractor copies a printed code correctly, but some labels show it in a different width or shape, and you are choosing between a tool, a card line and a keyed rule.

Run the site_name crosstab with shapes on: the plain crosstab of asset_tag looked useless (8-25% consistency at every site with more than one label), while the shape version split the sites cleanly. Rules keyed on the two clean sites, plus a card step saying the site rule overrides "copy as printed", gained 18 cells with 0 broken in E-0004. This rests on one measured experiment here.

*General form:* When a format convention holds for only some records, cross-tabulate the shape of the label, not its value, against candidate keys; near-unique values hide the pattern. If a key separates the shapes, write the transform as a rule on the clean key values and state in the general instruction that it takes precedence. A tool that cannot see the key would also change values that should stay as they are.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0004

### K-0038 · candidate

**Applies when:** You are about to set a not-found default for a yes/no field from an only_unexplained crosstab, or from any count filtered by label support.

The only_unexplained crosstab is not a count of silent cases. For warranty it showed 21 YES of 24, so E-0005 predicted 3 breaks, but 13 were measured (17 fixed, net +4). Ten of the 13 broken NO cases are classed "direct", so the filter had removed them; the four of these opened (c0001, c0005, c0015, c0024) were all answered by default with no source line. The real silent split is about 17-21 YES to 13 NO, so a flat default of either value leaves many errors.

*General form:* Choose a default from the labels of cases where the source line itself is absent. A filter that asks whether the label's text occurs somewhere in the documents is not a substitute: a short common token such as "no" matches by accident, which hides one side of the split. If the true split is near even, a flat default only trades one set of errors for another.

- used in 1 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- check `support_rate`: 60% of labels are direct (claim: >= 55%)
- evidence: E-0005

### K-0039 · candidate

**Applies when:** A code field is empty on every case because its card forbids deriving it, and a crosstab shows a printed category leading to one code in most cases.

In E-0006 a fault_class mapping plus a card allowing its use fixed 53 fault_code cells and broke 0, with +19 on unseen cases; the crosstab majority was 52 of 60 (87%). No stable errors remain on the 53 clean cells. In c0001 and c0005 two fault codes were loaded from memory, yet neither case is a stable error. The card named the active order as the source of the class, but no run tested that wording separately.

*General form:* When a never-printed code follows a printed category in roughly 85% or more of cases, a learned mapping plus an instruction permitting its use can fix nearly the whole field at once. If a case may load several mapped values, the instruction should say which document's category decides. That last part is a precaution, not a separately measured effect.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `mapping`: 52 of 60 cases agree with their key's majority over 6 keys (87%, need 85%)
- evidence: E-0006, E-0002

### K-0041 · candidate

**Applies when:** A yes/no field has a not-found default, its silent cases seem to split by a printed key, and you are deciding which key values get their own default.

In E-0007, NO defaults keyed on Sumida Pneumatics and Hartwell Dynamics fixed 5 warranty cells and broke 2, against 7 and 1 predicted, with +1.0 on unseen cases. All 7 silent cases cited as evidence were NO, but they came from the error list, which cannot show silent YES cases that the old default already got right; c0099 (Hartwell, silent, YES) is one and is now wrong. The maker is therefore a tendency and not a clean key. Overall NO shares are 11 of 14 for Sumida and 8 of 10 for Hartwell, counting printed and silent cases together.

*General form:* When a default is changed for one group, cases drawn from the error list all agree by construction and say nothing about the cases the old default got right. Count the currently correct silent cases in the group as well, and key the rule only where the errors clearly outnumber them.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `mapping`: 49 of 60 cases agree with their key's majority over 6 keys (82%, need 70%)
- evidence: E-0005, E-0007

### K-0042 · candidate

**Applies when:** You are writing or repairing a rule that turns a printed number into a category, and some numbers fall between the values you already know.

The nearest-of-2/24/72-hours rule from E-0001 caused most of the priority errors left after it. E-0008 replaced it with bands (up to 2 h P1, up to 24 h P2, up to 72 h P3) and a guard to ignore superseded documents, fixing 7 and breaking 2, with +1.0 on unseen cases. The 8 h and 48 h readings are supported by several cases. The 4 h reading is not settled: c0110, c0084 and c0014 are labelled P1, P2 and P3. No case prints 1, 3, 6, 12 or 36 h, so the bands are untested there.

*General form:* Do not fill gaps between known numbers by nearest value without testing it. List every distinct printed number with its labels, choose the cut-offs that fit them, and mark unseen or conflicting numbers as untested. Before counting, exclude sources that declare themselves void, because they can make a correct cut-off look wrong.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 5 of 5 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0001, E-0008

### K-0043 · failed

**Applies when:** You have a rule that repairs every error you were shown for a computed field, those errors number about three, and a rival rule fits them equally well.

E-0011 chose half-down rounding from three total_cost cells while noting that truncation fitted them too. It predicted 3 fixed and 0 broken, and measured 3 fixed and 1 broken, with -1.0 on unseen cases, so it was rejected. The fit on the three cells had no value as a test because the rule was written from them. This rests on one gated trial.

*General form:* A rule written from about three errors will repair those errors whether or not it is the true convention. Before submitting, list the currently correct cases the rule would also touch and compute its answer for each. If no such case can be found, record the choice between rival rules as unresolved and expect breaks on unseen cases.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 0 of 1 matching experiments passed the gate (0%; claim <= 0% over at least 1)
- evidence: E-0011

### K-0044 · candidate

**Applies when:** You are writing a pre tool that parses numbers from the documents and formats a computed result.

Two of the three total_cost tool proposals stopped at lint and never tested their idea. In E-0010 the tool called format, which is not defined in the tool sandbox (NameError on all three test cases). In E-0012 the tool returned 51.38, the labour alone, on c0079: its parts pattern had been written without seeing the printed parts line, and the tool gave a partial sum instead of nothing.

*General form:* Tool code runs in a restricted sandbox where some ordinary built-in functions are missing, and the format function is one of them. Copy the exact printed line for every input from each test case before writing its pattern. If any input is not found, return nothing, because a partial total looks like a valid answer.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 0 of 1 matching experiments passed the gate (0%; claim <= 0% over at least 1)
- evidence: E-0010, E-0012

## How to generalise

### K-0018 · unverified

**Applies when:** You are about to apply a knowledge item transferred from another instance of the same problem, and it quotes specific values, codes or percentages.

Specific value tables have now failed to transfer three times. Two transferred items failed on the other instance. Here, another lesson there's "8 h is mostly P1" was false: several cases of that problem label 8 h as P2. The method in the same items did transfer: a printed-word and window lookup fixed 33 cells and broke 1 in an experiment there.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- transferred from problem `workorders` (K-0019)

### K-0036 · candidate

**Applies when:** One or two labels seem to contradict a rule that fits nearly every other case in its group, and you are about to widen the rule or investigate them.

Two odd asset_tag labels drove the doubts in E-0003 and E-0004: AT-417 at Marlow Creek Dairy and AT-7335 at Juniper Lane Bakery. Neither was an exception to the zero rule: their cases (c0048, c0029) print AT-08316 and AT-09196, and AT-7335 is the correct label of another case, c0080. The trainer ran seven document searches on these two values, yet comparing each label with the tag printed in its own case settles both.

*General form:* Before treating an odd label as an exception to a rule, compare it with the source value in its own record. If the rule's transform could not produce it from that value, it is not evidence about the rule, and it may be a label belonging to another record. Keep the rule as the clean cases support it.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `label_regex`: 58 of 60 labels match (97%, need 90%)
- evidence: E-0003, E-0004

### K-0040 · candidate

**Applies when:** You rejected a key for a field because a filtered crosstab showed the same majority under every key value.

E-0005 dismissed manufacturer as a rival for warranty because the only_unexplained crosstab showed YES majorities almost everywhere. Over all 60 cases the values separate: Orsini Motori is 10 of 10 YES and Tannhauser Pumps 8 of 8 YES, while the other four are 62-80% NO. The per-key majority agrees with 49 of 60 labels (82%), against 31 of 60 for the commoner label alone. No experiment has tested this key, so it is an association and not a proven cause.

*General form:* A filter correlated with the label can erase the difference between key values and make a useful key look redundant. Compare the filtered and unfiltered tables before ruling a key out. If they disagree, find out which cases the filter removed; the rival stays open until then.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `mapping`: 49 of 60 cases agree with their key's majority over 6 keys (82%, need 80%)
- evidence: E-0005

## How the trainer should work

### K-0005 · unverified

**Applies when:** You are writing the predicted fixed and broken counts, and are tempted to adjust them by your average prediction bias.

The average bias of -29.7 cells over 7 experiments should not be used to raise a small prediction. The last four fix predictions were close: 21 against 17 (E-0005), 48 against 53 (E-0006), 7 against 5 (E-0007) and 5 against 7 (E-0008). Breaks are the weaker estimate: the three rule edits that changed existing answers predicted 3, 1 and 1 breaks and measured 13, 2 and 2.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -29.7 cells over 7 experiments (claim <= -10.0)
- evidence: E-0005, E-0006, E-0007, E-0008
- transferred from problem `workorders` (K-0005)

### K-0014 · unverified

**Applies when:** You are about to close a field with no edit and your diagnosis names fewer cases than the field's stable-error list.

an experiment there stopped completed_date with no edit, claiming 4 stable errors when the errors list held 8. several cases of that problem, which show the same report-versus-label date disagreement, and a case of that problem, an empty answer like a case of that problem, were never read. The stopping test the trainer wrote ("planned wins in 3 or more cases, or a fallback fixes 2 or more") was therefore never run, and the unread cases could have met it. The decision may still be right, but it was not measured. This rests on one experiment.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- transferred from problem `workorders` (K-0015)

### K-0021 · unverified

**Applies when:** You are writing the predicted fixed and broken counts for an experiment, especially one that replaces one default answer with another.

Fix predictions average 41.6 cells too low over 5 experiments, mostly from E-0001 (140 against 253) and E-0002 (30 against 117). The two round 3 predictions, taken from crosstab counts, were close: 21 against 17 (E-0005) and 48 against 53 (E-0006). The large miss moved to breaks: E-0005 predicted 3 and measured 13, which cut the gain to +4.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -41.6 cells over 5 experiments (claim <= -5.0)
- evidence: E-0001, E-0002, E-0004, E-0005, E-0006
- transferred from problem `workorders` (K-0023)

### K-0029 · unverified

**Applies when:** You are choosing which field to work on next, and the field with the most listed errors has labels flagged unsupported or conflicting.

In an experiment there the trainer chose total_cost because it had the most stable errors left. Of its 8 listed errors, 6 are hinted label_not_in_docs and 4 of those are marked unsupported or conflicting. Only 1 cell was named as fixable, so code ended the step with no change and the step was spent for nothing. The count that matters is errors minus flagged labels.

- used in 0 experiments, 0 passed the gate
- shown 6 times, opened 0 times
- check `support_rate`: 53% of labels are unexplained (claim: >= 60%)
- transferred from problem `workorders` (K-0031)

### K-0037 · candidate

**Applies when:** You are choosing the next field to fix and one field is wrong on every case with a hint that its label is not in the documents.

Round 2 went to asset_tag on the stated ground that it had the most stable errors (22 of 60), while fault_code was wrong on all 55 of its clean cells. The fault_class crosstab gives one majority fault_code in 52 of 60 cases (87%), and the same kind of never-printed code gained 117 cells in E-0002. The asset_tag fix gained 18.

*General form:* Rank candidate targets by erroring cells multiplied by the share a measured key explains, and include fields that are wrong everywhere. Total failure with a not-in-documents hint can mean an unlearned lookup and not an impossible field, so run the key crosstab before passing over it.

- used in 1 experiments, 1 passed the gate
- shown 4 times, opened 0 times
- check `mapping`: 52 of 60 cases agree with their key's majority over 6 keys (87%, need 80%)
- evidence: E-0002, E-0004

## Retired (kept so a failed idea is not re-learned)

- K-0002 (data): On this instance 15 of 60 asset_tag labels are stripped. The stripped sites are (a value of that instance) (8 of 10) and Juni …[truncated] — *Its site list is contradicted here. It names Juniper Lane Bakery as a stripped site, but 4 of 5 Juniper labels on this instance keep five digits, and the fifth (c0029) is an unrelated number. The stripped sites measured in E-0004 are Marlow Creek Dairy and Birchfield Foundry, now recorded in K-0032.*
- K-0031 (generalising): The E-0001 priority card told the extractor to take the nearest of 2, 24 and 72 hours for any other window. Of the 9 stable e …[truncated] — *Merged into K-0042. E-0008 tested its warning about the nearest-value rule, and the errors it lists are no longer the current state of the field.*
- K-0033 (fixing): The E-0001 warranty card answers NO when no warranty line is printed, a default the trainer called a guess. All 21 stable err …[truncated] — *Its open question, how many missing-line cases are labelled NO, was answered by E-0005: 13 broke when the default was reversed. The revised K-0038 carries the lesson with the measured split and the counting error to avoid.*

