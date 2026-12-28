# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

13 live items, 2 retired.

## What we know about the data

### K-0002 · disputed

**Applies when:** An asset_tag answer differs from its label only by leading zeros, and you need to know whether the site decides the format.

39 of 60 asset_tag labels keep five digits and 21 are stripped of leading zeros. Marlow Creek Dairy (11 of 11) and Birchfield Foundry (7 of 7) are always stripped, and the 3 stripped labels at other sites are unexplained. A site-conditioned card rule in E-0001 gained 18.0 cells, and the field now has 0 stable errors on 56 clean cells. The contradiction logged in E-0001 was against the claim that nothing predicts the padding, which this item does not make.

- used in 0 experiments, 0 passed the gate, found false 1 time(s) (E-0001)
- shown 1 times, opened 0 times
- check `label_regex`: 39 of 60 labels match (65%, need 60%)
- evidence: E-0001
- transferred from problem `workorders` (K-0002)

### K-0003 · candidate

**Applies when:** Priority is empty on a case that prints no "Priority:" line but does print a "Response required within N hours" line.

All 60 priority labels are classed unexplained, and the key crosstabs are weak. Even so, the line "Response required within N hours" maps exactly: 2 h and 4 h give P1, 8 h and 24 h give P2, 48 h and 72 h give P3. This holds on the 11 cases noted in an experiment there and the 3 empties in an experiment there (several cases of that problem). Together the two rules fixed 27 cells and broke none. a case of that problem ("Urgent" labelled P2) is a single suspect label and gets no rule.

- used in 1 experiments, 1 passed the gate
- shown 5 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 95%)
- transferred from problem `workorders` (K-0003)

### K-0004 · unverified

**Applies when:** You are about to choose a default for a YES/NO field from an only_unexplained crosstab or from the support classes.

For warranty, 24 of 60 labels are unexplained, and the only_unexplained crosstab is almost entirely YES. On another instance that skew was an artefact: a NO label counted as direct support whenever the token appeared anywhere, and a direct count of silent cases gave 9 NO and 8 YES. In E-0004 the trainer recognised this risk and made no edit, but the silent NO count was still not obtained. The subset therefore cannot show how many correct NO answers a YES default would break.

- used in 2 experiments, 0 passed the gate
- shown 6 times, opened 0 times
- check `support_rate`: 40% of labels are unexplained (claim: >= 35%)
- evidence: E-0004
- transferred from problem `workorders` (K-0004)

### K-0011 · candidate

**Applies when:** Warranty is answered NO by default on a case with no Warranty line, and you are deciding whether manufacturer is a usable key or was ruled out by E-0003.

Orsini Motori (10 of 10) and Tannhauser Pumps (8 of 8) are always labelled YES, and 14 of those 18 labels are unexplained by the documents. The other four makers are mixed, at 31 NO and 11 YES. E-0003 tried entries for the two consistent makers and fixed 0 cells, but it broke none and exposed no contrary label, so it did not disprove the key. The number of silent NO cases among the mixed makers is still uncounted.

*General form:* A moderate average consistency can combine a few key values that are fully consistent with others that are mixed. Only the consistent ones carry a usable signal. A failed run that changed no answers leaves that signal untested, because it is disproved only by contrary labels or by broken cells.

- used in 3 experiments, 1 passed the gate
- shown 4 times, opened 0 times
- check `mapping`: 49 of 60 cases agree with their key's majority over 6 keys (82%, need 80%)
- evidence: E-0001, E-0003, E-0004

## Which fixes work

### K-0001 · candidate

**Applies when:** A field is empty on every case because its value is never printed, and you are deciding whether a printed key field can supply it.

The three code fields (site code, fault code, technician id) had key consistency of 85–87% on crosstab, from site name, fault class and technician name. Loading the mappings into memory with learn_mapping when="always" fixed 163 cells, broke 0, and gained +54 on unseen cases (an experiment there, 1 experiment). Minority labels under a key, such as a case of that problem (a value of that instance) under (a value of that instance), stayed wrong; treat them as suspect labels, not as exceptions to encode. The claim that card rewrites disturb unrelated fields was not measured: the rewrites were withdrawn before the run.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `mapping`: 57 of 59 cases agree with their key's majority over 8 keys (97%, need 80%)
- transferred from problem `workorders` (K-0001)

### K-0006 · unverified

**Applies when:** A YES/NO field has no source line on some cases, and you are choosing a default from the labels of those cases.

On another instance, a NO default chosen from a full count of absent-line cases (9 NO, 8 YES) fixed 13 cells and broke none. Here the trainer chose NO from five sampled cases (3 NO, 2 YES). E-0001 gained 13.0 warranty cells with none broken, but 21 errors remain and every one is a YES label answered NO. The full absent-line split has not been counted here, so it is not known whether NO is the majority.

- used in 1 experiments, 0 passed the gate
- shown 4 times, opened 1 times
- check `support_rate`: 60% of labels are direct (claim: >= 55%)
- evidence: E-0001
- transferred from problem `workorders` (K-0006)

### K-0007 · candidate

**Applies when:** A lookup-driven or seemingly underivable field is mostly wrong because the extractor returns empty answers.

Read the documents of the empty cases for a differently worded printed line. Turn it into a short lookup, and when new keys turn up, extend the table and re-check any guard step that forbids the new outputs. In an experiment there the table plus guard fixed 20 cells. In an experiment there the empties were all unseen keys (4 h, 72 h) plus a P1 guard that blocked them, and extending both fixed 7. Rule fixes for label_not_in_docs passed the gate in 3 of 3 experiments.

- used in 1 experiments, 1 passed the gate
- shown 6 times, opened 0 times
- transferred from problem `workorders` (K-0007)

### K-0008 · candidate

**Applies when:** One field has two label conventions (zero-padded vs stripped) and the extractor copies the printed form, so a global rule would break the majority.

Run shape crosstabs on every approved key. Write a keyed rule only for keys that are 100% one shape, and describe the transformation without quoting example values. (Written with an experiment there: accepted, +9.0 cells.)

- used in 1 experiments, 1 passed the gate
- shown 1 times, opened 0 times
- transferred from problem `workorders` (K-0008)

### K-0010 · candidate

**Applies when:** An error note says a key value has only one training case, and that claim would decide whether a mapping is possible.

The trainer's error notes called several site, technician and fault-class keys single-case, but the crosstabs in E-0002 showed 4 to 15 cases for them. Fenwick Cold Store was the one site key that really had a single case. Correcting the counts let these keys into the mappings; the 170-cell gain belongs to the mappings as a whole, not to this check alone.

*General form:* A note written while looking at one case cannot establish that its key is unique. Such claims were repeatedly wrong when counted across all cases, though one was true. Count the key over the full training set before ruling a mapping out for thin evidence.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `mapping`: 57 of 59 cases agree with their key's majority over 8 keys (97%, need 90%)
- evidence: E-0002

### K-0014 · candidate

**Applies when:** You are about to add value entries to a field whose card already states a default for the silent case, or such entries have just measured zero cells fixed.

In E-0003, two manufacturer entries for warranty (YES when silent) fixed 0 of 8 predicted cells, although both makers are YES on 18 of 18 labels. The warranty card says to answer NO when no line is printed and never mentions loaded entries. In E-0002, the three code cards told the extractor to return the loaded mapping, and 170 of 170 cells turned right. The two runs also differ in load condition (if_silent against always), and no transcript from E-0003 was read, so non-loading and card override both remain possible. This rests on one failed run.

*General form:* Consistent labels for a key do not show that a value entry will change the answer. Entries added beside a card that states a contrary default, and does not mention loaded entries, changed nothing in one run; entries whose card told the extractor to use them worked fully in another. A result of zero cells fixed questions delivery before it questions the key: find out whether the entry loaded, then whether another instruction overrode it.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `experiments`: 0 of 1 matching experiments passed the gate (0%; claim <= 0% over at least 1)
- evidence: E-0002, E-0003

### K-0015 · candidate

**Applies when:** A YES/NO field has a card default for the case with no printed line, and a value entry for a key that is 100% one label measures zero fixed cells.

Check whether the entry is loaded on the affected cases. If it loads, the card's default is overriding it, so the card's precedence must name the entry as the step that comes first. Limit the entries to keys whose labels are consistent, and leave mixed keys alone until their silent split is counted. (Written with E-0005: accepted, +12.0 cells.)

*General form:* When a card default conflicts with a loaded value, the card's precedence decides the answer. State the precedence in the card, naming no key and no answer, and restrict value entries to consistent keys.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- evidence: E-0005

## How to generalise

### K-0012 · candidate

**Applies when:** A key predicts a never-printed code in roughly 85-97% of labels, and you are deciding whether the off-majority labels need exceptions.

Majority mappings for site_code, technician_id and fault_code fixed all 170 clean error cells in E-0002 and broke none, including all 59 error cells on unseen cases. Raw key consistency was only 87% for fault_class to fault_code (52 of 60), yet that field now has 0 stable errors on 53 clean cells. No exceptions were written for off-majority labels. This rests on one experiment covering three fields.

*General form:* For a code looked up from a printed key, raw consistency of 85-97% was compatible with a mapping that made no errors on clean labels. The off-majority labels behaved as label noise, not as a second convention. A plain majority mapping with no exceptions carried over fully to unseen cases.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `mapping`: 52 of 60 cases agree with their key's majority over 6 keys (87%, need 85%)
- evidence: E-0002

## How the trainer should work

### K-0005 · unverified

**Applies when:** You are writing the numeric prediction for a rule or mapping, especially one that covers several fields or many uninspected cases.

Both round-1 predictions here were too low: 170 against 284 measured in E-0001 (40% low) and 130 against 170 in E-0002 (24% low). In E-0002 the trainer already had full crosstab counts, then discounted them for misread keys and off-majority labels; neither cost a clean cell. On another instance, four early predictions were also 25-45% low, and counting every case that met the condition cut the misses to 1-2 cells.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -77.0 cells over 2 experiments (claim <= -30.0)
- evidence: E-0001, E-0002
- transferred from problem `workorders` (K-0005)

## Retired (kept so a failed idea is not re-learned)

- K-0009 (data): site_name predicts site_code in 52 of 60 labels. Of the 9 stable errors at v006, 6 are empty answers on cases that load no si …[truncated] — *Its counts belong to another instance and are false here: Corran Bay agrees on 6 of 7 labels, not 4 of 7, and site_code has 0 stable errors on 58 clean cells after E-0002. K-0012 already carries the lesson about off-majority labels, with evidence from this problem.*
- K-0013 (fixing): Check the key's split over all cases before writing a value entry. If the split holds, write the value with a silent-only con …[truncated] — *It recommends the procedure that E-0003 followed when it fixed 0 of 8 predicted cells. It treats label consistency as sufficient and says nothing about whether the entry loads or is overridden. The new item on entries beside a contrary card default replaces it, and K-0011 keeps the maker counts.*

