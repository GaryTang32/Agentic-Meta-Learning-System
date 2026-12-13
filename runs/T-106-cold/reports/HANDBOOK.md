# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

9 live items, 1 retired.

## What we know about the data

### K-0002 · candidate

**Applies when:** You are working on asset_tag errors where the extractor's value differs from the label only by leading zeros.

46 of 60 asset_tag labels are zero-padded to 5 digits (AT-07034). The other 14 have the zeros stripped (AT-8266, AT-699). The extractor always writes the padded form. Those 14 cases account for 14 of the 19 stable errors (c0006, c0015, c0041 and others). The other 5 errors are a different value altogether; two of those cases (c0035, c0105) carry the same label, AT-07034, which makes their labels suspect. Nothing has yet been found that predicts which padding convention a label uses.

*General form:* A code field can use two padding conventions across its labels, roughly three quarters padded and one quarter stripped. Before writing a format rule, find what selects the convention. Otherwise any rule moves errors from one group to the other.

- used in 1 experiments, 1 passed the gate
- shown 3 times, opened 0 times
- check `label_regex`: 60 of 60 labels match (100%, need 90%)
- evidence: E-0001, E-0002

### K-0003 · candidate

**Applies when:** Priority is empty on a case that prints no "Priority:" line but does print a "Response required within N hours" line.

All 60 priority labels are classed unexplained, and the key crosstabs are weak. Even so, the line "Response required within N hours" maps exactly: 2 h and 4 h give P1, 8 h and 24 h give P2, 48 h and 72 h give P3. This holds on the 11 cases noted in E-0004 and the 3 empties in E-0006 (c0065, c0079, c0090). Together the two rules fixed 27 cells and broke none. c0048 ("Urgent" labelled P2) is a single suspect label and gets no rule.

*General form:* A field that is never printed under its own name can still be derived exactly from a differently worded line. A support classifier or key crosstab that marks every label unexplained has only tested the obvious sources. It does not show the field is underivable. The round-1 claim that this field was underivable was refuted by E-0004 (20 fixed, 0 broken).

- used in 1 experiments, 1 passed the gate, found false 1 time(s) (E-0004)
- shown 4 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 95%)
- evidence: E-0004, E-0006

### K-0004 · disputed

**Applies when:** You are about to read an only_unexplained crosstab, or a label split, on a YES/NO field whose source line is sometimes missing.

Counted directly, the 17 warranty cases with no warranty line split 9 NO and 8 YES, and no key separates them (E-0003). The only_unexplained subset reads 100% YES because the classifier counts a NO label as direct support whenever the token appears anywhere. The round-1 YES default drawn from that subset was wrong. The default that worked is recorded in K-0006.

*General form:* On a YES/NO field, the support classifier can mark the negative value as supported just because the token occurs somewhere. The unexplained subset is then skewed toward the positive value by construction. Count the label split on cases where the source line is absent, not on the unexplained subset.

- used in 0 experiments, 0 passed the gate, found false 1 time(s) (E-0003)
- shown 3 times, opened 0 times
- check `support_rate`: 78% of labels are direct (claim: >= 75%)
- evidence: E-0003

### K-0010 · candidate

**Applies when:** A site_code label disagrees with its site's usual code, or site_code returns empty, and you are deciding whether any edit is possible.

site_name predicts site_code in 52 of 60 labels. Of the 9 stable errors at v006, 6 are empty answers on cases that load no site_code memory entry: c0006, c0058, c0086, c0105 and c0112 are labelled S-5433, and c0041 is labelled S-5044. Both repeats are not_found. The other 3 (c0026, c0077, c0110) carry another site's majority code and are copy slips, not a second convention. Corran Bay agrees on S-5433 in only 4 of 7 labels, yet 5 empty cells carry S-5433, so at least one of them is not a Corran case by its site name. This was not resolved in E-0007.

*General form:* When off-majority labels of a keyed field are mostly another key's majority value, treat them as copy slips and write no keyed exceptions. Count separately the cells that are empty because the key has no lookup entry. Those cells are already wrong, so a change confined to them carries no breakage risk, whatever the key's consistency.

- used in 1 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `mapping`: 52 of 60 cases agree with their key's majority over 8 keys (87%, need 85%)
- evidence: E-0002, E-0006, E-0007

## Which fixes work

### K-0001 · candidate

**Applies when:** A field is empty on every case because its value is never printed, and you are deciding whether a printed key field can supply it.

The three code fields (site code, fault code, technician id) had key consistency of 85–87% on crosstab, from site name, fault class and technician name. Loading the mappings into memory with learn_mapping when="always" fixed 163 cells, broke 0, and gained +54 on unseen cases (E-0002, 1 experiment). Minority labels under a key, such as c0110 S-5433 under Kirkstead Sawmill, stayed wrong; treat them as suspect labels, not as exceptions to encode. The claim that card rewrites disturb unrelated fields was not measured: the rewrites were withdrawn before the run.

*General form:* When a field is never printed but a printed field fixes its value in about 85% or more of cases, a key-to-value lookup held in memory recovers nearly all of the consistent cases in one step. Cases that disagree with their key's majority are more likely label noise than rules to add.

- used in 0 experiments, 0 passed the gate
- shown 5 times, opened 0 times
- check `mapping`: 52 of 60 cases agree with their key's majority over 8 keys (87%, need 80%)
- evidence: E-0002

### K-0006 · candidate

**Applies when:** A YES/NO field is empty where its source line is missing, and the labels of those cases split between both values with nothing printed separating them.

Default to the majority label of the absent-line cases, guarded on the topic word appearing in no document, and leave the minority as not derivable. In E-0003 the split was only 9 NO against 8 YES. The rule still fixed 13 cells with 0 broken and +5.0 unseen gain. This rests on one experiment.

*General form:* When a field's source line is missing and no visible key separates the labels, a majority default guarded on the topic being absent gains cells without breaking printed cases. Take the majority from the absent-line cases, not from a code-defined "unexplained" subset.

- used in 0 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- check `support_rate`: 78% of labels are direct (claim: >= 75%)
- evidence: E-0003

### K-0007 · candidate

**Applies when:** A lookup-driven or seemingly underivable field is mostly wrong because the extractor returns empty answers.

Read the documents of the empty cases for a differently worded printed line. Turn it into a short lookup, and when new keys turn up, extend the table and re-check any guard step that forbids the new outputs. In E-0004 the table plus guard fixed 20 cells. In E-0006 the empties were all unseen keys (4 h, 72 h) plus a P1 guard that blocked them, and extending both fixed 7. Rule fixes for label_not_in_docs passed the gate in 3 of 3 experiments.

*General form:* When a derived field stays empty, look for printed source values the lookup table lacks, and for guard steps that block their outputs. Extending the table and relaxing the guard fixed every such empty in two trials with nothing broken.

- used in 1 experiments, 1 passed the gate
- shown 3 times, opened 0 times
- check `experiments`: 3 of 3 matching experiments passed the gate (100%; claim >= 80% over at least 3)
- evidence: E-0004, E-0006

### K-0008 · candidate

**Applies when:** One field has two label conventions (zero-padded vs stripped) and the extractor copies the printed form, so a global rule would break the majority.

Run shape crosstabs on every approved key. Write a keyed rule only for keys that are 100% one shape, and describe the transformation without quoting example values. (Written with E-0005: accepted, +9.0 cells.)

*General form:* When labels follow one of two formats, find keys that predict the format perfectly, put the convention in a keyed rule for those keys only, and keep example values out of the rule text.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- evidence: E-0005

## How the trainer should work

### K-0005 · candidate

**Applies when:** You are writing the numeric prediction for a rule or mapping whose condition reaches past the cases you noted.

In rounds 1 and 2, all 4 predictions were 25–45% too low (150→200, 90→163, 9→13, 14→20) because they counted only the noted cases. In round 3, after the trainer was coached to count every case that meets the fix's condition, the misses shrank to 8→9 (E-0005) and 5→7 (E-0006). The mean bias over 6 experiments is still -22.7, and almost all of it comes from round 1. The method works; the shortfall that remains is unseen training cases.

*General form:* Predictions sized only on the inspected cases run 25–45% low. Counting every case that meets the fix's condition, including uninspected ones, cut the miss to 1–2 cells per experiment.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -22.7 cells over 6 experiments (claim <= -1.0)
- evidence: E-0001, E-0002, E-0003, E-0004, E-0005, E-0006

## Retired (kept so a failed idea is not re-learned)

- K-0009 (fixing): Search the empty cases for the source line, extend the table with the unseen keys, and relax the guard to allow them. Size th …[truncated] — *This duplicates K-0007, which now carries the table-extension and guard-relaxation lesson with the E-0006 evidence.*

