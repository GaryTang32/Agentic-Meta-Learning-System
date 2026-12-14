# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

11 live items, 1 retired.

## What we know about the data

### K-0002 · candidate

**Applies when:** You see asset_tag errors that differ from the label only by leading zeros, or you are about to change the asset_tag format rule.

45 of 60 asset_tag labels are padded to 5 digits and 15 are stripped. The site decides which: Inverloch Distillery has 8 of 9 stripped and Corran Bay Terminal 6 of 6, while the other sites are 38 of 39 padded. A site-keyed strip rule in E-0003 fixed 14 cells with 0 broken and gained +4 on unseen cases. The 3 labels left (c0001, c0003, c0031) appear in no document.

- used in 1 experiments, 1 passed the gate
- shown 3 times, opened 0 times
- check `label_regex`: 45 of 60 labels match (75%, need 70%)
- evidence: E-0001, E-0003
- transferred from problem `workorders` (K-0002)

### K-0003 · candidate

**Applies when:** Priority is empty on a case that prints no "Priority:" line but does print a "Response required within N hours" line.

All 60 priority labels are classed unexplained, and the key crosstabs are weak. Even so, the line "Response required within N hours" maps exactly: 2 h and 4 h give P1, 8 h and 24 h give P2, 48 h and 72 h give P3. This holds on the 11 cases noted in an experiment there and the 3 empties in an experiment there (several cases of that problem). Together the two rules fixed 27 cells and broke none. a case of that problem ("Urgent" labelled P2) is a single suspect label and gets no rule.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 95%)
- transferred from problem `workorders` (K-0003)

### K-0004 · unverified

**Applies when:** You are about to read an only_unexplained crosstab, or a label split, on a YES/NO field whose source line is sometimes missing.

Counted directly, the 17 warranty cases with no warranty line split 9 NO and 8 YES, and no key separates them (an experiment there). The only_unexplained subset reads 100% YES because the classifier counts a NO label as direct support whenever the token appears anywhere. The round-1 YES default drawn from that subset was wrong. The default that worked is recorded in another lesson there.

- used in 0 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- check `support_rate`: 68% of labels are direct (claim: >= 75%)
- transferred from problem `workorders` (K-0004)

### K-0009 · unverified

**Applies when:** A keyed lookup field still has errors after its mapping was loaded, and you are deciding which of them any edit can reach.

The site_code errors are empty answers at Inverloch Distillery, where labels agree 5 of 9 (56%) and the lint refuses a memory value. There are also copy slips (c0053, c0054) and a single-case site (c0046). In E-0004, technician_name (22–50%) and manufacturer (22–43%) did not separate the Inverloch codes, so neither is a better key. Overall, site_name predicts site_code in 51 of 59 cases (86%).

- used in 1 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- check `mapping`: 51 of 59 cases agree with their key's majority over 7 keys (86%, need 85%)
- evidence: E-0002, E-0004
- transferred from problem `workorders` (K-0010)

## What we know about the extractor

### K-0011 · candidate

**Applies when:** The extractor copies a printed value verbatim where the label uses a normalised form (ISO date, fixed decimals, a code for a word).

Card rules that state the conversion were written from only 4 cases in E-0001. They fixed 256 cells with 0 broken: priority +57, both dates +51.5, labour_hours +40.5, follow_up +33. Priority, both dates and follow_up now have 0 stable errors. This extractor applies a written conversion reliably, even a fixed word-to-code table.

*General form:* A small extractor reliably applies format conversions that a field card spells out, including small word-to-code tables. For copy-verbatim format errors, a card rule is a sufficient first fix. A post-processing tool is not needed before the rule has been tried.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0001

## Which fixes work

### K-0001 · candidate

**Applies when:** A field is empty on every case because its value is never printed, and you are deciding whether a printed key field can supply it.

The three code fields (site code, fault code, technician id) had key consistency of 85–87% on crosstab, from site name, fault class and technician name. Loading the mappings into memory with learn_mapping when="always" fixed 163 cells, broke 0, and gained +54 on unseen cases (an experiment there, 1 experiment). Minority labels under a key, such as a case of that problem (a value of that instance) under (a value of that instance), stayed wrong; treat them as suspect labels, not as exceptions to encode. The claim that card rewrites disturb unrelated fields was not measured: the rewrites were withdrawn before the run.

- used in 1 experiments, 1 passed the gate
- shown 3 times, opened 0 times
- check `mapping`: 51 of 59 cases agree with their key's majority over 7 keys (86%, need 80%)
- transferred from problem `workorders` (K-0001)

### K-0006 · unverified

**Applies when:** A YES/NO field is empty where its source line is missing, and the labels of those cases split between both values with nothing printed separating them.

Default to the majority label of the absent-line cases, guarded on the topic word appearing in no document, and leave the minority as not derivable. In an experiment there the split was only 9 NO against 8 YES. The rule still fixed 13 cells with 0 broken and +5.0 unseen gain. This rests on one experiment.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- check `support_rate`: 68% of labels are direct (claim: >= 75%)
- transferred from problem `workorders` (K-0006)

### K-0007 · unverified

**Applies when:** A lookup-driven or seemingly underivable field is mostly wrong because the extractor returns empty answers.

Read the documents of the empty cases for a differently worded printed line. Turn it into a short lookup, and when new keys turn up, extend the table and re-check any guard step that forbids the new outputs. In an experiment there the table plus guard fixed 20 cells. In an experiment there the empties were all unseen keys (4 h, 72 h) plus a P1 guard that blocked them, and extending both fixed 7. Rule fixes for label_not_in_docs passed the gate in 3 of 3 experiments.

- used in 0 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- transferred from problem `workorders` (K-0007)

### K-0008 · unverified

**Applies when:** One field's labels follow two conventions, the extractor copies the printed form, and you are choosing which keys get a convention rule.

A shapes crosstab on each candidate key, followed by a rule keyed only to the minority-convention keys, worked in two instances: +9 there and +14 here (E-0003) with 0 broken. Here a key at 89% one shape (8 of 9) was included next to a 100% key, and nothing broke. That is because its off-shape label was already an underivable error. The global default stays the majority form.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0003
- transferred from problem `workorders` (K-0008)

### K-0010 · candidate

**Applies when:** A coded field is empty on nearly every case because it is never printed, and a printed name or class field repeats with the same label across cases.

In E-0002, learn_mapping with when="always" was keyed on site_name, fault_class and technician_name. It fixed 153 training cells with 0 broken, and 52 of 55 unseen error cells, though it was written from about 12 noted cases per field. The cells it left were mostly keys that were skipped or inconsistent and stayed empty, not keys that gave a wrong value.

*General form:* When a never-printed code is predicted by a visible key in about 85% of labels, a key-to-code memory lookup fixes almost all of the field. It also generalises almost fully to unseen cases (95% here). After loading it, check which keys got no entry, because the remaining errors gather there.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0002

## How the trainer should work

### K-0005 · unverified

**Applies when:** You are about to write the predicted number of fixed cells for an experiment.

Over 3 experiments, predicted minus measured averages −78 cells. Round 1 used the placeholder 90 twice and measured 256 and 153. E-0003 counted the 9 stable error cells and measured 14. The number of labels under the rule's condition (8 + 6 stripped labels at the two keyed sites) was exactly 14. Stable error lists leave out cells that are wrong on only some runs.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -78.0 cells over 3 experiments (claim <= -50.0)
- evidence: E-0001, E-0002, E-0003
- transferred from problem `workorders` (K-0005)

## Retired (kept so a failed idea is not re-learned)

- K-0012 (fixing): Write a keyed memory rule for the keys that strip the zeros. Do not change the global card, because the other keys are consis …[truncated] — *Duplicate of K-0008, which now carries E-0003 as its evidence and states the near-pure-key finding that K-0012's general form left out.*

