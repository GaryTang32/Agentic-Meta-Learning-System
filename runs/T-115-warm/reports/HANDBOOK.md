# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

12 live items, 3 retired.

## What we know about the data

### K-0002 · candidate

**Applies when:** You are working on asset_tag errors where the extractor's value differs from the label only by leading zeros.

On this instance, 39 of 60 asset_tag labels are zero-padded to five digits and 21 have the zeros stripped. The earlier instance had 46 and 14. At v002, 18 of the 22 stable asset_tag errors are the extractor printing the padded form where the label is stripped. Only 4 (c0009, c0029, c0048, c0109) are a different tag altogether. The split must be re-measured on each instance before any keyed shape rule is written (see K-0008).

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `label_regex`: 21 of 60 labels match (35%, need 20%)
- evidence: E-0001
- transferred from problem `workorders` (K-0002)

### K-0003 · candidate

**Applies when:** Priority is empty on a case that prints no "Priority:" line but does print a "Response required within N hours" line.

All 60 priority labels are classed unexplained, and the key crosstabs are weak. Even so, the line "Response required within N hours" maps exactly: 2 h and 4 h give P1, 8 h and 24 h give P2, 48 h and 72 h give P3. This holds on the 11 cases noted in an experiment there and the 3 empties in an experiment there (several cases of that problem). Together the two rules fixed 27 cells and broke none. a case of that problem ("Urgent" labelled P2) is a single suspect label and gets no rule.

- used in 2 experiments, 2 passed the gate
- shown 4 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 95%)
- transferred from problem `workorders` (K-0003)

### K-0009 · unverified

**Applies when:** A site_code label disagrees with its site's usual code, or site_code returns empty, and you are deciding whether any edit is possible.

site_name predicts site_code in 52 of 60 labels. Of the 9 stable errors at v006, 6 are empty answers on cases that load no site_code memory entry: several cases of that problem are labelled (a value of that instance), and a case of that problem is labelled (a value of that instance). Both repeats are not_found. The other 3 (several cases of that problem) carry another site's majority code and are copy slips, not a second convention. Corran Bay agrees on (a value of that instance) in only 4 of 7 labels, yet 5 empty cells carry (a value of that instance), so at least one of them is not a Corran case by its site name. This was not resolved in an experiment there.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- check `mapping`: 57 of 59 cases agree with their key's majority over 8 keys (97%, need 85%)
- transferred from problem `workorders` (K-0010)

## What we know about the extractor

### K-0011 · note

**Applies when:** You are deciding whether a format conversion (dates to ISO, h:mm to decimal hours) needs a post tool or whether a card rule in prose will do.

Prose format rules on the cards, with no tools, were enough for the extractor in E-0001. Reported_date gained +55.5, completed_date +51.5 (slash dates read month first) and labour_hours +46.5 (h:mm to two decimals). Afterwards these three fields have 1, 1 and 2 stable errors. The trainer's plan to move these conversions into post tools is therefore not needed for accuracy on this instance. This rests on 1 experiment.

*General form:* On this small extractor, a short written format rule for an unambiguous conversion such as date order or time to decimal brought the field to near-complete accuracy in one step. Hold a code tool back for conversions the prose rule measurably fails on.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- evidence: E-0001

## Which fixes work

### K-0001 · candidate

**Applies when:** A field is empty on nearly every case because its value is never printed, and you are deciding whether a printed key field can supply it.

On this instance, crosstab consistency was 97% for site name to site code, 87% for fault class to fault code and 95% for technician name to technician id. Loading all three as learn_mapping when="always", with a card that says to copy the entry or leave the field empty, fixed 170 cells and broke 0. Per field that was +58, +53 and +59, with +59 on unseen cases (E-0002). The same result came from another instance (+163 there), so this rests on 2 experiments. Minority labels under a key, such as the 2 of 9 under one technician name, were left alone and stayed as suspect labels.

- used in 2 experiments, 2 passed the gate
- shown 4 times, opened 0 times
- check `mapping`: 52 of 60 cases agree with their key's majority over 6 keys (87%, need 80%)
- evidence: E-0002
- transferred from problem `workorders` (K-0001)

### K-0006 · disputed

**Applies when:** A YES/NO field is empty where its source line is missing, and you have checked the full crosstab of every candidate key and found no key value whose cases are 100% one label.

Default to the majority label of the absent-line cases, guarded on the topic word appearing in no document, and leave the minority as not derivable. On the earlier instance the split was 9 NO against 8 YES, and the rule fixed 13 cells with 0 broken. Here it did not apply: Orsini Motori and Tannhauser Pumps carry a key that separates the labels, and their keyed defaults gained +11 (E-0003). A Bexley-keyed default on a mixed split gained +0.0 (E-0004). This rests on one success there and no trial here.

- used in 0 experiments, 0 passed the gate, found false 1 time(s) (E-0003)
- shown 4 times, opened 1 times
- check `experiments`: 1 of 2 matching experiments passed the gate (50%; claim >= 50% over at least 2)
- evidence: E-0003, E-0004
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

### K-0012 · candidate

**Applies when:** A keyed memory rule describes a format convention, such as stripped zeros, and the lint rejects it for containing a training value.

Describe the transformation in words with no example value from the training cases, and keep the key to the sites that carry the convention. (Written with E-0003: accepted, +43.0 cells.)

*General form:* In a keyed rule, state the transformation, never an example taken from a training label.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- evidence: E-0003

### K-0014 · candidate

**Applies when:** You are about to add an if_silent default for a YES/NO field keyed on one entity value, and you are choosing which key values qualify.

Keyed absent-line warranty defaults worked only where the full manufacturer crosstab was 100% one label. Orsini Motori (10/10 YES) and Tannhauser Pumps (8/8 YES) gave warranty +11 with 0 broken in E-0003. Bexley Controls was 3/3 YES in the only_unexplained crosstab but 5 NO and 3 YES overall. Its default measured 2 fixed and 3 broken, for a target gain of +0.0 (E-0004). This rests on one success and one failure. A rival explanation is gate noise of ±1.2 cells, but 3 breaks on a 3-cell target is past that band.

*General form:* A default for cases where the source line is absent should be keyed only on values whose labels are uniform across all their cases, not just across the subset flagged as unexplained. That subset is filtered towards the majority label and hides the minority cases the default will break.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `experiments`: 1 of 2 matching experiments passed the gate (50%; claim >= 50% over at least 2)
- evidence: E-0003, E-0004

## How the trainer should work

### K-0005 · unverified

**Applies when:** You are writing the numeric fixed-cells prediction for a rule, mapping or keyed default.

Broad rules were underpredicted every time: 110 against 248 (E-0001), 80 against 170 (E-0002) and 28 against 42 (E-0003). The mean bias is −60.2 cells over 4 experiments. The one narrow keyed default (E-0004) went the other way: 3 predicted, 2 fixed, and 3 broken that were not predicted. Broad rules reach held-back and unnoted cases; narrow defaults break minority cases you did not count.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -60.2 cells over 4 experiments (claim <= -20.0)
- evidence: E-0001, E-0002, E-0003, E-0004
- transferred from problem `workorders` (K-0005)

### K-0015 · candidate

**Applies when:** You are about to close a field with no edit because each remaining cause has too few cases.

E-0005 closed total_cost on notes for 4 cases (c0018, c0119, c0114, c0042) while the error table listed 6 stable errors. c0033 (label 6.40 vs 109.15) and c0077 (455.05 vs 445.25) were never diagnosed, and the move text gave the count as "4 of 40" instead of 6 of 60. The rule "each cause has fewer than 3 cases" cannot be judged when a third of the errors are unread. More than half of total_cost labels (32 of 60) are not printed, so unread cases could share a derivation cause with the noted ones.

*General form:* A rule that a cause is too thin to fix is only valid after every listed error of the field has been read and assigned a cause. Unread errors may join an existing cause and push it over the bar. Copy the error count from the error table, not from memory, before deciding to stop.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 53% of labels are unexplained (claim: >= 50%)
- evidence: E-0005

## Retired (kept so a failed idea is not re-learned)

- K-0004 (data): Counted directly, the absent-line split on a YES/NO field is not visible in the only_unexplained crosstab, which leans toward …[truncated] — *K-0014 covers the same per-key lesson with measured counts from E-0003 and E-0004, and states the unexplained-subset bias in its general form. K-0004's field-wide wording was contradicted in E-0003, so keeping both only duplicates the lesson.*
- K-0010 (fixing): Run learn_mapping keyed on the printed name or class with when="always". Rewrite the card to say to copy from the memory entr …[truncated] — *Duplicates K-0001, which now carries the same lesson with E-0002 as its local evidence and a re-runnable check. K-0010 had no check of its own.*
- K-0013 (fixing): Check how many of the mixed labels are printed lines. Where all the unexplained cases of a key agree, add an if_silent memory …[truncated] — *Its general form tells the reader to split printed from absent cases with the only_unexplained crosstab and trust a clean subset. E-0004 did exactly that. Bexley was 3 of 3 YES unexplained, 5 NO and 3 YES overall, and the default measured 2 fixed and 3 broken, so it was rejected. The  …[truncated]*

