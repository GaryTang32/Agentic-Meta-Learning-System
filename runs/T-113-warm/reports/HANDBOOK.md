# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

13 live items, 1 retired.

## What we know about the data

### K-0002 · unverified

**Applies when:** You are working on asset_tag errors where the extractor's value differs from the label only by leading zeros.

46 of 60 asset_tag labels are zero-padded to 5 digits ((a value of that instance)). The other 14 have the zeros stripped ((values of that instance)). The extractor always writes the padded form. Those 14 cases account for 14 of the 19 stable errors (several cases of that problem). The other 5 errors are a different value altogether; two of those cases (several cases of that problem) carry the same label, (a value of that instance), which makes their labels suspect. Nothing has yet been found that predicts which padding convention a label uses.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- transferred from problem `workorders` (K-0002)

### K-0003 · candidate

**Applies when:** Priority is wrong or empty and you are checking whether the response-hours line, rather than a printed priority, is its source.

All 60 priority labels are classed unexplained, yet the bootstrap card (E-0002), which derived priority from the "Response required within N hours" line, left only 10 of 60 stable errors. The hours-line derivation therefore holds for about 50 of 60 cases here. E-0002 changed every field at once, so this measures the rule's coverage, not its isolated gain.

- used in 1 experiments, 1 passed the gate
- shown 4 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 90%)
- evidence: E-0002
- transferred from problem `workorders` (K-0003)

### K-0009 · unverified

**Applies when:** A site_code label disagrees with its site's usual code, or site_code returns empty, and you are deciding whether any edit is possible.

site_name predicts site_code in 52 of 60 labels. Of the 9 stable errors at v006, 6 are empty answers on cases that load no site_code memory entry: several cases of that problem are labelled (a value of that instance), and a case of that problem is labelled (a value of that instance). Both repeats are not_found. The other 3 (several cases of that problem) carry another site's majority code and are copy slips, not a second convention. Corran Bay agrees on (a value of that instance) in only 4 of 7 labels, yet 5 empty cells carry (a value of that instance), so at least one of them is not a Corran case by its site name. This was not resolved in an experiment there.

- used in 0 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- check `mapping`: 50 of 59 cases agree with their key's majority over 8 keys (85%, need 85%)
- transferred from problem `workorders` (K-0010)

### K-0013 · candidate

**Applies when:** You are considering a rule for the remaining total_cost errors.

8 of the 10 total_cost errors are on labels code marked unsupported or conflicting. Examples are 0.00 on a costed job (c0028) and labels where the extractor returned empty (c0039, c0079, c0103). Some labels equal the parts subtotal alone (c0004, c0008, c0069). The follow-up box does not predict this, because c0008 and c0069 have no box ticked (E-0005). About 62% of total_cost labels are unexplained, so no printed key has been found for these cases.

*General form:* When most residual errors of a computed field sit on labels the support classifier calls unsupported, and the obvious marker fails on counter-cases, treat them as underivable labels rather than writing a rule.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 62% of labels are unexplained (claim: >= 50%)
- evidence: E-0005

## Which fixes work

### K-0001 · candidate

**Applies when:** A field is empty on every case because its value is never printed, and you are deciding whether a printed key field can supply it.

The three code fields (site code, fault code, technician id) had key consistency of 85–87% on crosstab, from site name, fault class and technician name. Loading the mappings into memory with learn_mapping when="always" fixed 163 cells, broke 0, and gained +54 on unseen cases (an experiment there, 1 experiment). Minority labels under a key, such as a case of that problem (a value of that instance) under Kirkstead Sawmill, stayed wrong; treat them as suspect labels, not as exceptions to encode. The claim that card rewrites disturb unrelated fields was not measured: the rewrites were withdrawn before the run.

- used in 1 experiments, 1 passed the gate
- shown 5 times, opened 0 times
- check `mapping`: 50 of 59 cases agree with their key's majority over 8 keys (85%, need 80%)
- transferred from problem `workorders` (K-0001)

### K-0006 · unverified

**Applies when:** A YES/NO field is empty where its source line is missing, and the labels of those cases split between both values with nothing printed separating them.

Default to the majority label of the absent-line cases, guarded on the topic word appearing in no document, and leave the minority as not derivable. In an experiment there the split was only 9 NO against 8 YES. The rule still fixed 13 cells with 0 broken and +5.0 unseen gain. This rests on one experiment.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- check `support_rate`: 72% of labels are direct (claim: >= 75%)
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
- shown 2 times, opened 0 times
- transferred from problem `workorders` (K-0008)

### K-0010 · candidate

**Applies when:** A code field is never printed, the extractor leaves it empty, and you are deciding whether a printed name or class field can supply it.

Three never-printed code fields were each 37–40 stable errors until a crosstab-checked mapping from their printed key was loaded into memory with a card line to copy it. E-0003 then fixed 165 cells, broke 0, and brought all three fields to 0 errors. The keys were 85% or more consistent, and the minority labels were left unexplained rather than patched.

*General form:* When a field is absent from the text but a visible key predicts it at 85% or more on crosstab, a memory lookup from that key plus a card line deferring to it fixes nearly all cells with no breakage; below that consistency the lookup should not be treated as authoritative, and the minority labels should be left as underivable.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `mapping`: 50 of 59 cases agree with their key's majority over 8 keys (85%, need 80%)
- evidence: E-0003

### K-0011 · candidate

**Applies when:** A YES/NO field is empty on cases where its source line is missing, and an only-unexplained crosstab suggests the opposite default from what the error notes show.

Count the labels of the no-line cases directly from the notes and documents. Write the default the counts support into the card as a numbered step, and say never to leave the field empty. Leave the minority-label cases alone unless a printed key separates them. (Written with E-0004: accepted, +16.0 cells.)

*General form:* When a binary field's source is sometimes absent, derive the silent default from a direct count of the absent-line cases, not from a classifier-built subset that may count one label as direct support. State the default as an explicit step, and forbid empty output.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- evidence: E-0004

### K-0012 · candidate

**Applies when:** A label convention (for example stripped leading zeros) appears in only some cases, and you are choosing between a global transform and a rule keyed on one printed value.

Aldgate Bottling Plant has 11 of 13 asset_tag labels unpadded, while every other site with at least 7 cases is 86–100% padded. A memory rule keyed on that site alone gained +7 on asset_tag with 0 broken, plus +5 on unseen cases across the experiment (E-0005). A global strip would have broken about 43 correct labels. This duplicates K-0008's lesson from the other instance and now confirms it.

*General form:* A convention held by one key value at 80% or more is a keyed rule for that value only, never a global transform. Confirm that the error cases carry the key, and judge the rule on the full run, not on a one-repeat sample.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `label_regex`: 60 of 60 labels match (100%, need 95%)
- evidence: E-0005

## How the trainer should work

### K-0005 · unverified

**Applies when:** You are writing the numeric prediction for a rule or mapping whose condition reaches past the cases you noted.

Every prediction on this problem has undercounted: E-0002 predicted 90 and measured 246, E-0003 110 and 165, E-0004 15 and 16, E-0005 6 and 10. The mean bias is -54 cells over 4 experiments. The gap shrank as the rules became narrower, so the undercount comes from rules firing on cases nobody noted, not from misjudging the noted cases.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -54.0 cells over 4 experiments (claim <= -10.0)
- evidence: E-0002, E-0003, E-0004, E-0005
- transferred from problem `workorders` (K-0005)

### K-0014 · candidate

**Applies when:** You have opened only one or two error notes on a field, every one says no fix is possible, and code needs a minimum number of fixable cells to continue.

In E-0006 the trainer opened 2 of the 11 stable errors on follow_up and labour_hours, and both were the hardest kind. c0008 has an ambiguous Remarks line and no follow-up line. c0015 has a label equal to the estimate the card tells the extractor to ignore. Both notes were marked fix=none, so code ended the step with 0 fixable cells, while 5 empty_output errors and 4 reading or wrong_candidate errors were never opened, even though 37 of 60 follow_up labels are directly printed.

*General form:* When a step needs a minimum number of fixable cells, sampling only the ambiguous or label-conflicting errors can end it even though easier errors remain. Open at least one error of every hint type present, starting with empty outputs, before concluding that nothing on a field can be fixed.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 62% of labels are direct (claim: >= 60%)
- evidence: E-0006

## Retired (kept so a failed idea is not re-learned)

- K-0004 (data): On this instance the 11 noted warranty cases with no warranty line were all labelled NO (c0008…c0106). Defaulting to NO on ab …[truncated] — *The trainer recorded it as contradicted in E-0004, the warranty experiment that defaulted absent-line cases to NO and was accepted (+16 fixed, 2 broken). K-0011 already states the method that held up here, which is to count the no-line labels directly and write the supported default.  …[truncated]*

