# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

11 live items, 1 retired.

## What we know about the data

### K-0002 · candidate

**Applies when:** You are working on asset_tag errors where the extractor's value differs from the label only by leading zeros.

40 of 60 asset_tag labels are padded (all match AT-0dddd); the rest are stripped. site_name selects the convention: Kirkstead 11/11 and Inverloch 6/6 stripped; Northgate, Marlow, Hollins and Juniper 100% padded; Birchfield 9/10 and Fenwick 3/5 padded get no rule. Keyed rules on the two stripping sites fixed 18 asset_tag cells in E-0003 with 0 broken. The three AT-229 labels and c0102 remain suspect labels.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `label_regex`: 40 of 60 labels match (67%, need 60%)
- evidence: E-0001, E-0003
- transferred from problem `workorders` (K-0002)

### K-0003 · candidate

**Applies when:** Priority is empty or wrong on a case whose current document prints a priority word or a response-time line instead of a P-code.

All 60 priority labels are unexplained and spread P2 23 / P1 20 / P3 17. A current-document "Priority: Normal" is labelled P3 in 5 of 7 cases; c0004 (P1) and c0012 (P2) are suspect. The rule gained 9 priority cells in E-0003. The response-hours mapping still holds. One case (c0071) has a label following a superseded document, too few to act on.

- used in 2 experiments, 2 passed the gate
- shown 2 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 90%)
- evidence: E-0002, E-0003
- transferred from problem `workorders` (K-0003)

### K-0004 · unverified

**Applies when:** You are about to read an only_unexplained crosstab, or a label split, on a YES/NO field whose source line is sometimes missing.

Counted directly, the 17 warranty cases with no warranty line split 9 NO and 8 YES, and no key separates them (an experiment there). The only_unexplained subset reads 100% YES because the classifier counts a NO label as direct support whenever the token appears anywhere. The round-1 YES default drawn from that subset was wrong. The default that worked is recorded in another lesson there.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- check `support_rate`: 70% of labels are direct (claim: >= 75%)
- transferred from problem `workorders` (K-0004)

### K-0009 · unverified

**Applies when:** A site_code label disagrees with its site's usual code, or site_code returns empty, and you are deciding whether any edit is possible.

site_name predicts site_code in 52 of 60 labels. Of the 9 stable errors at v006, 6 are empty answers on cases that load no site_code memory entry: several cases of that problem are labelled (a value of that instance), and a case of that problem is labelled (a value of that instance). Both repeats are not_found. The other 3 (several cases of that problem) carry another site's majority code and are copy slips, not a second convention. Corran Bay agrees on (a value of that instance) in only 4 of 7 labels, yet 5 empty cells carry (a value of that instance), so at least one of them is not a Corran case by its site name. This was not resolved in an experiment there.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `mapping`: 52 of 60 cases agree with their key's majority over 8 keys (87%, need 85%)
- transferred from problem `workorders` (K-0010)

## Which fixes work

### K-0001 · candidate

**Applies when:** A field is empty on every case because its value is never printed, and you are deciding whether a printed key field can supply it.

The fault, technician and site codes are never printed. They follow fault_class, technician_name and site_name with 83%, 93% and 87% key consistency on this instance. E-0002 loaded the three tables with learn_mapping when="always" and fixed 163 cells, broke 0, and gained +53 on unseen cases. The earlier instance measured the same result. Minority labels under a key (for example c0027) remain wrong and are treated as suspect labels.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `mapping`: 56 of 60 cases agree with their key's majority over 8 keys (93%, need 80%)
- evidence: E-0002
- transferred from problem `workorders` (K-0001)

### K-0006 · candidate

**Applies when:** A YES/NO field is empty where its source line is missing, and the labels of those cases split between both values with nothing printed separating them.

Default to the majority label of the absent-line cases, guarded on the topic word appearing in no document, and leave the minority as not derivable. In an experiment there the split was only 9 NO against 8 YES. The rule still fixed 13 cells with 0 broken and +5.0 unseen gain. This rests on one experiment.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `support_rate`: 70% of labels are direct (claim: >= 75%)
- transferred from problem `workorders` (K-0006)

### K-0007 · unverified

**Applies when:** A lookup-driven or seemingly underivable field is mostly wrong because the extractor returns empty answers.

Read the documents of the empty cases for a differently worded printed line. Turn it into a short lookup, and when new keys turn up, extend the table and re-check any guard step that forbids the new outputs. In an experiment there the table plus guard fixed 20 cells. In an experiment there the empties were all unseen keys (4 h, 72 h) plus a P1 guard that blocked them, and extending both fixed 7. Rule fixes for label_not_in_docs passed the gate in 3 of 3 experiments.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- transferred from problem `workorders` (K-0007)

### K-0008 · unverified

**Applies when:** You are reading a shape crosstab to decide which key values get a zero-strip or zero-pad rule.

Judge each key value by padded vs unpadded, not by raw shape. Stripped tags vary in digit count. Kirkstead reads 73% one shape (8 four-digit, 3 three-digit) yet is 11/11 stripped, and a 100%-shape threshold would have skipped it. Keyed rules for the unanimous sites were accepted in E-0003 (+18 asset_tag cells, 0 broken). One trial on this instance, one on the earlier one.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0003
- transferred from problem `workorders` (K-0008)

### K-0011 · candidate

**Applies when:** You are rewriting the card of a field that already scores near-perfectly, as part of a broad multi-field edit.

In E-0001 the bootstrap rewrote all 18 cards. total_cost was at 56/56 and lost 33 cells because its new card named a source line that the documents do not print. The repair turn fixed it by pointing the card back at the line actually seen in the case text. No other field that already scored well was harmed. This is one experiment, but the loss was large and was caught only by the gate.

*General form:* In a broad first pass, editing the instructions of a field the extractor already gets right is the main source of breakage. A single invented source label cost more than half of one field's cells. Keep correct fields' instructions minimal and quote only wording confirmed in the documents.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0001

### K-0012 · candidate

**Applies when:** You are about to ship a rule keyed on printed text, and some cases that print that text are not on the error list.

In E-0003 the one case printing "Priority: Normal" that already passed (c0062) printed it only in a SUPERSEDED document. Its current document said High. Opening it turned an apparent dissenter into a current-document clause, and the rule shipped with 0 broken. This rests on one experiment.

*General form:* Before shipping a rule keyed on printed text, open the passing cases that contain the trigger. A trigger that appears only in an outdated or superseded document is not a counter-example. The rule must say that only the current document counts, or it will break those cases.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0003

## How the trainer should work

### K-0005 · unverified

**Applies when:** You are writing the numeric prediction for a rule or mapping whose condition reaches past the cases you noted.

Both scored predictions here undershot. E-0002 predicted 100 and measured 163. E-0003 predicted 20 and measured 27, after sizing by every case at the keyed sites. Counting all cases that meet the condition cut the gap from 63 to 7 cells. Mean bias is -35 over 2 runs.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -35.0 cells over 2 experiments (claim <= +0.0)
- evidence: E-0002, E-0003
- transferred from problem `workorders` (K-0005)

## Retired (kept so a failed idea is not re-learned)

- K-0010 (fixing): Use learn_mapping on the printed key with when="always", check key consistency first, and leave minority labels alone. (Writt …[truncated] — *Duplicates K-0001, which now carries the same E-0002 evidence with measured numbers; one item is enough.*

