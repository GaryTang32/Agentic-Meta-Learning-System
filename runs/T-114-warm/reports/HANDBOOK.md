# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

16 live items, 1 retired.

## What we know about the data

### K-0002 · disputed

**Applies when:** You are working on asset_tag errors where the extractor's value differs from the label only by leading zeros.

About three quarters of asset_tag labels keep the zero padding after "AT-" and about a quarter strip it, and the extractor always copies the padded printed form. The convention is chosen by site, not at random. In the shape crosstab of E-0005, Hollins Feed Mill was stripped in 10 of 11 cases and Kirkstead Sawmill in 9 of 10, while every other site with at least 3 cases was 100% padded. Manufacturer and technician separated the two forms only 50–86% of the time. The keyed rule on those two sites fixed 20 cells, broke 0, and gained +8 on unseen cases.

- used in 0 experiments, 0 passed the gate, found false 1 time(s) (E-0005)
- shown 2 times, opened 0 times
- check `label_regex`: 60 of 60 labels match (100%, need 95%)
- evidence: E-0005
- transferred from problem `workorders` (K-0002)

### K-0003 · candidate

**Applies when:** Priority is empty on a case that prints no "Priority:" line but does print a "Response required within N hours" line.

All 60 priority labels are classed unexplained, and the key crosstabs are weak. Even so, the line "Response required within N hours" maps exactly: 2 h and 4 h give P1, 8 h and 24 h give P2, 48 h and 72 h give P3. This holds on the 11 cases noted in an experiment there and the 3 empties in an experiment there (several cases of that problem). Together the two rules fixed 27 cells and broke none. a case of that problem ("Urgent" labelled P2) is a single suspect label and gets no rule.

- used in 2 experiments, 2 passed the gate
- shown 3 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 95%)
- transferred from problem `workorders` (K-0003)

### K-0004 · candidate

**Applies when:** You are about to read an only_unexplained crosstab, or a label split, on a YES/NO field whose source line is sometimes missing.

Counted directly, the 17 warranty cases with no warranty line split 9 NO and 8 YES, and no key separates them (an experiment there). The only_unexplained subset reads 100% YES because the classifier counts a NO label as direct support whenever the token appears anywhere. The round-1 YES default drawn from that subset was wrong. The default that worked is recorded in another lesson there.

- used in 1 experiments, 1 passed the gate
- shown 6 times, opened 0 times
- check `support_rate`: 75% of labels are direct (claim: >= 75%)
- transferred from problem `workorders` (K-0004)

### K-0009 · unverified

**Applies when:** A site_code label disagrees with its site's usual code, or site_code returns empty, and you are deciding whether any edit is possible.

site_name predicts site_code in 52 of 60 labels. Of the 9 stable errors at v006, 6 are empty answers on cases that load no site_code memory entry: several cases of that problem are labelled (a value of that instance), and a case of that problem is labelled (a value of that instance). Both repeats are not_found. The other 3 (several cases of that problem) carry another site's majority code and are copy slips, not a second convention. Corran Bay agrees on (a value of that instance) in only 4 of 7 labels, yet 5 empty cells carry (a value of that instance), so at least one of them is not a Corran case by its site name. This was not resolved in an experiment there.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- check `mapping`: 51 of 59 cases agree with their key's majority over 8 keys (86%, need 85%)
- transferred from problem `workorders` (K-0010)

### K-0016 · candidate

**Applies when:** A total_cost label is lower than hours × rate + parts total, and you are deciding whether to treat it as a suspect label.

In 3 of the 7 stable total_cost errors (c0015, c0048, c0078), the label equals the printed parts total alone, with labour dropped. In c0015 the extractor cited "Rate: 110.00 per hour; Parts total: 23.60" and added labour, and the label is 23.60. E-0006 showed that time format does not select these cases: c0001, c0009, c0021 and c0006 use the same formats and include labour. No key that could make labour zero has been tested yet (for example warranty, or the response line, whose search came back truncated at 6 of 17 hits).

*General form:* A computed total label can sometimes omit one component. Before calling those labels suspect, crosstab the omission against keys that could make that component zero, using the full set of cases.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 43% of labels are direct (claim: >= 40%)
- evidence: E-0006

## What we know about the extractor

### K-0011 · candidate

**Applies when:** A date or number field is wrong because the documents print several formats and the labels use one canonical format, and you are choosing between a card rule and a post-processing tool.

One format line per card was enough for the extractor to convert MM/DD/YYYY, DD.MM.YYYY and "7 August 2026" to ISO dates. The measured gains were +56 on reported_date and +57 on completed_date. The same approach gave +52 on labour_hours at two decimals. Both date fields now have 0 stable errors, with no tool in the bundle (E-0001, one experiment).

*General form:* This small extractor reliably follows a stated output format on a field card, including converting between several source formats. Try the card format line before building a normalisation tool.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `label_regex`: 60 of 60 labels match (100%, need 90%)
- evidence: E-0001

## Which fixes work

### K-0001 · candidate

**Applies when:** A field is empty on every case because its value is never printed, and you are deciding whether a printed key field can supply it.

The three code fields (site code, fault code, technician id) had key consistency of 85–87% on crosstab, from site name, fault class and technician name. Loading the mappings into memory with learn_mapping when="always" fixed 163 cells, broke 0, and gained +54 on unseen cases (an experiment there, 1 experiment). Minority labels under a key, such as a case of that problem (a value of that instance) under Kirkstead Sawmill, stayed wrong; treat them as suspect labels, not as exceptions to encode. The claim that card rewrites disturb unrelated fields was not measured: the rewrites were withdrawn before the run.

- used in 1 experiments, 1 passed the gate
- shown 3 times, opened 0 times
- check `mapping`: 51 of 59 cases agree with their key's majority over 8 keys (86%, need 80%)
- transferred from problem `workorders` (K-0001)

### K-0006 · unverified

**Applies when:** A YES/NO field is empty where its source line is missing, and the labels of those cases split between both values with nothing printed separating them.

Default to the majority label of the absent-line cases, guarded on the topic word appearing in no document, and leave the minority as not derivable. In an experiment there the split was only 9 NO against 8 YES. The rule still fixed 13 cells with 0 broken and +5.0 unseen gain. This rests on one experiment.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- check `support_rate`: 75% of labels are direct (claim: >= 75%)
- transferred from problem `workorders` (K-0006)

### K-0007 · candidate

**Applies when:** A lookup-driven or seemingly underivable field is mostly wrong because the extractor returns empty answers.

Read the documents of the empty cases for a differently worded printed line. Turn it into a short lookup, and when new keys turn up, extend the table and re-check any guard step that forbids the new outputs. In an experiment there the table plus guard fixed 20 cells. In an experiment there the empties were all unseen keys (4 h, 72 h) plus a P1 guard that blocked them, and extending both fixed 7. Rule fixes for label_not_in_docs passed the gate in 3 of 3 experiments.

- used in 1 experiments, 1 passed the gate
- shown 6 times, opened 0 times
- transferred from problem `workorders` (K-0007)

### K-0010 · candidate

**Applies when:** Several fields are empty on almost every case because the value is never printed, but a printed field in the same documents could determine each one.

site_code, fault_code and technician_id were fixed in one experiment by learn_mapping (when="always") from site_name, fault_class and technician_name: 163 cells fixed, 0 broken, 0 stable errors left on all three. Key-to-label agreement was only 87%, 88% and 88% (crosstab, 60 cases each). The 7–8 minority labels per field were set aside by code as conflicting, so no exceptions were needed. fault_class had to be read from the non-superseded document. Evidence: one experiment covering three fields.

*General form:* When an unprinted field agrees with a printed key in about 85% or more of cases, an always-on key-to-value lookup fixes nearly every empty answer at once without breaking other fields. Leave the minority labels under each key as suspect, and do not write exceptions for them.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0002

### K-0012 · candidate

**Applies when:** A YES/NO field is empty when its source line is absent, and some keys look like they predict the silent label.

Write a card default for the majority silent label. Add keyed if_silent values only for keys whose silent-only cases agree and number at least 2. State in the card that a keyed value beats the default. Do not use learn_mapping from a crosstab whose unexplained subset is biased by how support is classified. (Written with E-0003: accepted, +20.0 cells.)

*General form:* When a missing source line leaves a binary field empty, use a card default plus explicit keyed overrides for the few reliable keys. Verify each key on silent cases counted by hand, not on classifier-filtered subsets.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- evidence: E-0003

### K-0013 · candidate

**Applies when:** A coded field comes back empty although the source line is found and cited, because the printed value is a word and not a code.

Read the notes, tabulate each printed word against its label, and put a word-to-code table first in the card. Ignore superseded documents in the same rule. (Written with E-0004: accepted, +22.0 cells.)

*General form:* If the extractor cites the correct source line and still returns empty, first test whether the printed vocabulary differs from the output vocabulary. Do this by tabulating printed value against label. When one printed value always maps to one label, put an explicit table as the first step, and guard it against outdated or superseded documents. In one trial this recovered every such empty cell and broke none.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0004

### K-0014 · candidate

**Applies when:** A field's errors are mostly or entirely hinted label_not_in_docs and you are about to set it aside as underivable.

In E-0004 all 16 priority hints were label_not_in_docs. A card rule (word table High→P2, Urgent→P1) fixed 22 cells and broke none, because the source line was printed and cited, only in different words. In E-0003, 7 of the 15 warranty hints were label_not_in_docs, and a default rule plus keyed values fixed 20. Rule fixes on label_not_in_docs cells passed the gate 2 of 2 times.

*General form:* The label-not-in-documents hint means the label string does not appear verbatim. It does not mean the label cannot be derived. Before treating such cells as unfixable, check whether a printed line maps consistently to the label through a vocabulary or default rule. In two trials, rule fixes on such cells recovered 20 or more cells each.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0003, E-0004

### K-0015 · candidate

**Applies when:** Part of a field's labels use a different format from the printed value, the extractor copies the page faithfully, and you are about to write a global transform.

Run a shape crosstab on each approved key first. In E-0005, two site keys were about 90% one shape (10/11 and 9/10). A keyed rule for those keys alone was accepted with +20 fixed and 0 broken. The minority cells were later reclassed as conflicting, so they did not need to fit the rule. The rule text had to describe the transformation in words: a version that quoted an example tag was rejected by the lint because the tag was a training label.

*General form:* When a label's format varies but the extraction is faithful, find the visible key that predicts the format and write a rule keyed on it rather than a global transform. About 90% purity per key was enough, and the impure remainder behaved as label noise. State the transformation without example values taken from labels.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 3 of 3 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0005

## How the trainer should work

### K-0005 · unverified

**Applies when:** You are writing the numeric prediction for a card rule, default or keyed value that applies to every case sharing a cause.

In E-0001 to E-0004, predictions covered only the inspected cases and came out at 40–60% of the measured fixes (150/241, 90/163, 8/20, 11/22). In E-0005 the trainer added the roughly 9 held-back cells of the same pattern and predicted 17 against a measured 20, or 85%. Over 5 experiments the mean bias is still −38 cells, but it is driven by the first four.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -38.0 cells over 5 experiments (claim <= -20.0)
- evidence: E-0001, E-0002, E-0003, E-0004, E-0005
- transferred from problem `workorders` (K-0005)

### K-0017 · candidate

**Applies when:** You are about to close a field with no edit and call its errors suspect labels or one-offs.

E-0006 closed total_cost after accounting for 5 errors while the board listed 7. It did not group c0015, whose label also drops labour, with c0048 and c0078, and it did not mention c0059. It set a full count of the response-line hits as its reopen test, then read a search that returned 6 of 17 hits as "condition not met". Meanwhile, rules on fields hinted label_not_in_docs passed the gate in 3 of 3 experiments.

*General form:* Before closing a field as underivable, reconcile your diagnosis against the complete error list. A test whose tool returned truncated results has not been run, so record it as untested, not as failed.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 3 of 3 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0006, E-0004, E-0005

## Retired (kept so a failed idea is not re-learned)

- K-0008 (fixing): Run shape crosstabs on every approved key. Write a keyed rule only for keys that are 100% one shape, and describe the transfo …[truncated] — *This item duplicates K-0015, which now carries this run's evidence (E-0005, +20). K-0008 also demanded 100% key purity, which E-0005 showed is too strict: keys at about 90% purity worked with 0 broken.*

