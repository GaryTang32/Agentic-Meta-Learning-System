# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

14 live items, 1 retired.

## What we know about the data

### K-0002 · candidate

**Applies when:** You are working on asset_tag errors where the extractor's value differs from the label only by leading zeros.

On this instance 40 of 60 asset_tag labels are padded to five digits and 20 are not. The stripped form follows the site: Kirkstead Sawmill has 11 of 11 stripped and Inverloch Distillery 6 of 6, while the other six sites keep the padded form. A rule keyed on the site fixed 18 cells and broke 0 over two experiments (E-0005 fixed 11, E-0006 fixed 7). The few short labels at the remaining sites, such as AT-229 and AT-272, are not stripped forms of the printed tag and are underivable.

- used in 2 experiments, 2 passed the gate
- shown 3 times, opened 3 times
- check `label_regex`: 40 of 60 labels match (67%, need 60%)
- evidence: E-0005, E-0006
- transferred from problem `workorders` (K-0002)

### K-0003 · candidate

**Applies when:** Priority is empty or wrong on this instance's cases that print a response-hours line, "Priority: High" or "Priority: Urgent". It does not cover any priority mapping taken from another instance (its Urgent→P2 entry is false here, per E-0001) or cases that print "Priority: Normal".

The response-hours table holds here: 8 h gives P2 (c0040) and 48 h gives P3 (c0009), as used in E-0001. Here "Priority: High" also gives P2: E-0004 measured 14 fixed and 0 broken over 8 visible and 8 held-back cells. Here "Urgent" gives P1 (c0001, c0002, E-0001). That contradicts the other instance's suspect "Urgent→P2" label, which therefore does not carry over. "Priority: Normal" gives P3 in 5 of 7 visible cases; c0004 (P1) and c0012 (P2) are single unexplained labels.

- used in 1 experiments, 1 passed the gate, found false 1 time(s) (E-0001)
- shown 4 times, opened 2 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 95%)
- evidence: E-0001, E-0004
- transferred from problem `workorders` (K-0003)

### K-0004 · unverified

**Applies when:** You are about to read an only_unexplained crosstab, or a label split, on a YES/NO field whose source line is sometimes missing.

Counted directly, the 17 warranty cases with no warranty line split 9 NO and 8 YES, and no key separates them (an experiment there). The only_unexplained subset reads 100% YES because the classifier counts a NO label as direct support whenever the token appears anywhere. The round-1 YES default drawn from that subset was wrong. The default that worked is recorded in another lesson there.

- used in 0 experiments, 0 passed the gate
- shown 6 times, opened 2 times
- check `support_rate`: 70% of labels are direct (claim: >= 75%)
- transferred from problem `workorders` (K-0004)

### K-0009 · candidate

**Applies when:** A site_code label disagrees with its site's usual code, or site_code returns empty, and you are deciding whether any edit is possible.

site_name predicts site_code in 52 of 60 labels. Of the 9 stable errors at v006, 6 are empty answers on cases that load no site_code memory entry: several cases of that problem are labelled (a value of that instance), and a case of that problem is labelled (a value of that instance). Both repeats are not_found. The other 3 (several cases of that problem) carry another site's majority code and are copy slips, not a second convention. Corran Bay agrees on (a value of that instance) in only 4 of 7 labels, yet 5 empty cells carry (a value of that instance), so at least one of them is not a Corran case by its site name. This was not resolved in an experiment there.

- used in 1 experiments, 1 passed the gate
- shown 3 times, opened 1 times
- check `mapping`: 52 of 60 cases agree with their key's majority over 8 keys (87%, need 85%)
- transferred from problem `workorders` (K-0010)

### K-0015 · candidate

**Applies when:** You are about to spend a step on fault_code errors that remain after the class mapping is in place.

The class's majority code gives 50 of 60 fault_code labels (crosstab: Pneumatic 10/13, Mechanical 11/12, Hydraulic 10/12, Controls 9/11, Lubrication 7/9, Electrical 3/3). All 8 stable errors at v006 are minority labels. Each minority code occurs at most twice within its class, and some contradict the description wording too: c0095 "Air leak at the actuator" is labelled F-56, although E-0001 found air leak gives F-68. In E-0007 code found 0 fixable cells among 5 notes, so roughly 10 of 60 cells are a label-noise ceiling here.

*General form:* When a keyed majority mapping already holds and the residual errors are scattered minority labels, the residue is a ceiling, not a missing rule. Two signs show it: no minority label repeats more than twice under one key, and the free-text cue in the document points to the majority label. Stop spending steps on that field.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `mapping`: 50 of 60 cases agree with their key's majority over 6 keys (83%, need 80%)
- evidence: E-0003, E-0007

## Which fixes work

### K-0001 · candidate

**Applies when:** A field is never printed, its labels look like codes, and a printed name field might determine them.

Here site_name predicts site_code on 52 of 60 labels (87%, 8 names), and technician_name predicts technician_id on 56 of 60 (93%, 8 names). A majority-per-name mapping, with single stray labels left unencoded, fixed 110 cells, broke 0, and gained +36 on unseen cases (E-0002, 1 trial). Fault code from fault class is untested here: 46/60 stable errors remain. This item would be wrong for fault code if a fault_class mapping gains less than half of those errors.

- used in 2 experiments, 2 passed the gate
- shown 3 times, opened 2 times
- check `mapping`: 56 of 60 cases agree with their key's majority over 8 keys (93%, need 85%)
- evidence: E-0002
- transferred from problem `workorders` (K-0001)

### K-0006 · unverified

**Applies when:** A YES/NO field is empty where its source line is missing, and the labels of those cases split between both values with nothing printed separating them.

Default to the majority label of the absent-line cases, guarded on the topic word appearing in no document, and leave the minority as not derivable. In an experiment there the split was only 9 NO against 8 YES. The rule still fixed 13 cells with 0 broken and +5.0 unseen gain. This rests on one experiment.

- used in 0 experiments, 0 passed the gate
- shown 4 times, opened 2 times
- check `support_rate`: 70% of labels are direct (claim: >= 75%)
- transferred from problem `workorders` (K-0006)

### K-0007 · unverified

**Applies when:** A lookup-driven or seemingly underivable field is mostly wrong because the extractor returns empty answers.

Read the documents of the empty cases for a differently worded printed line. Turn it into a short lookup, and when new keys turn up, extend the table and re-check any guard step that forbids the new outputs. In an experiment there the table plus guard fixed 20 cells. In an experiment there the empties were all unseen keys (4 h, 72 h) plus a P1 guard that blocked them, and extending both fixed 7. Rule fixes for label_not_in_docs passed the gate in 3 of 3 experiments.

- used in 0 experiments, 0 passed the gate
- shown 6 times, opened 1 times
- transferred from problem `workorders` (K-0007)

### K-0008 · unverified

**Applies when:** One field has two label conventions (zero-padded vs stripped) and the extractor copies the printed form, so a global rule would break the majority.

Run shape crosstabs on every approved key. Write a keyed rule only for keys that are 100% one shape, and describe the transformation without quoting example values. (Written with an experiment there: accepted, +9.0 cells.)

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 1 times
- transferred from problem `workorders` (K-0008)

### K-0010 · candidate

**Applies when:** A field stays empty after a memory mapping was built for it, and its key is printed in the documents.

In E-0002 the mapping entries existed, but the card said "return that code if the bundle gives a code", and the extractor got 1 of 8 sample cases right. After the card named the memory entry as an explicit lookup for the exact key, the full run fixed 110 cells, broke 0, and every site_code and technician_id cell became correct. This means memory was loaded for header-only and assigned-to keys as well. This rests on 1 trial.

*General form:* A small extractor does not connect a conditional phrase in its instruction ("if a value is given") to a stored lookup entry. The instruction must name the lookup explicitly and say which key to look up.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 1 times
- check `mapping`: 52 of 60 cases agree with their key's majority over 8 keys (87%, need 80%)
- evidence: E-0002

### K-0011 · candidate

**Applies when:** A field is never printed, the card leaves it empty for unlisted inputs, and a printed sibling field's crosstab majority holds on at least about 80% of labels.

fault_class predicts fault_code on 50 of 60 labels (83%). Per class the agreement ranges from 77% (Pneumatic, 10/13) to 100% (Electrical, 3/3). A class→code mapping that fires only when the answer is empty and no worked example matches gave 38 fixed and 0 broken (E-0003). The 10 off-majority labels were left unfilled and have not yet been checked one by one. This rests on one experiment.

*General form:* A derived field left empty on unlisted inputs can be filled from a printed sibling's majority value. This holds when that majority agrees with at least about four labels in five, and when the fill is limited to empty answers so that existing derived values are never overwritten. With that guard the change broke nothing, even though about one label in six differs from the majority.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 1 times
- check `mapping`: 50 of 60 cases agree with their key's majority over 6 keys (83%, need 80%)
- evidence: E-0003

### K-0012 · candidate

**Applies when:** A field's stable errors are all tagged label_not_in_docs and you are deciding whether they are underivable.

On this problem the label_not_in_docs hint covered labels that turned out to be derivable: fault_code from the printed class (E-0003, +38) and priority from a "Priority: High" line (E-0004, +14). It also covers the 8 fault_code cells left at v006, which are not derivable (E-0007: 0 fixable cells among 5 notes). The hint is therefore uninformative in both directions. What decides is whether two or more of the cells share one printed cue that leads to the same label.

*General form:* An automatic "label not in documents" tag does not separate derivable labels from noise. It fired on both kinds here. Decide by grouping the cells on a shared printed cue: a cue shared by two or more cells with one label is worth a rule, and scattered singletons are not.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 1 times
- check `experiments`: 4 of 4 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0003, E-0004, E-0007

### K-0013 · candidate

**Applies when:** A field's label differs from the printed value only in a formatting detail such as leading zeros, and the label's shape depends on a visible grouping key such as a site name.

Run a crosstab with shapes on the key. Write a keyed transformation rule only for a key whose every training label has the other shape. That full-key consistency, not the number of error notes, is what predicted success. The Inverloch rule rested on 2 notes but 6 of 6 consistent labels, and it fixed 7 with 0 broken, including +5 on 6 unseen error cells (E-0006). Kirkstead had 8 notes and 11 of 11 consistent labels, and fixed 11 with 0 broken (E-0005).

*General form:* When a label's surface form is set by a visible grouping key, key the rule on the group and state it as a transformation. Judge readiness by whether all labels in the group agree on the form, not by how many error cases you annotated. A small group with complete agreement generalised to held-back cases.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 4 of 4 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0005, E-0006

## How the trainer should work

### K-0005 · unverified

**Applies when:** You are writing the numeric prediction for a rule or mapping, and you counted only the visible error cases it reaches.

The measured fixes have exceeded the prediction in all 6 experiments here, with a mean bias of −32.3. In rounds 1–2 the ratio was about 0.5 (for example 20→38 in E-0003 and 8→14 in E-0004). In round 3 the keyed rules came closer, at 8→11 (E-0005) and 5→7 (E-0006). A keyed rule reaches held-back error cells only at its key, so the held-back count to add is the error cells at that key, not all of the field's held-back cells. This would be disproved if a prediction of (visible matches + held-back error cells at the reached keys) × visible hit rate lands more than 30% above the measured fixes.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 2 times
- check `prediction_bias`: mean predicted minus measured fixes is -32.3 cells over 6 experiments (claim <= -1.0)
- evidence: E-0001, E-0002, E-0003, E-0004, E-0005, E-0006
- transferred from problem `workorders` (K-0005)

## Retired (kept so a failed idea is not re-learned)

- K-0014 (fixing): Check the crosstab of label shape by site first. Write a keyed rule for the site only if the labels at that site are consiste …[truncated] — *Duplicates K-0013, which now carries the E-0006 evidence. Its general form states one dataset's site convention as if it were universal.*

