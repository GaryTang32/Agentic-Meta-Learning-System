# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

16 live items, 1 retired.

## What we know about the data

### K-0001 · candidate

**Applies when:** You see an identifier field that is never printed and are tempted to call its cells underivable.

In work orders, the site, fault and technician codes are never printed, but each is a near-function of a printed name. Measured consistency is 90%, 88% and 87%, with 52–53 of about 60 cases agreeing with their key's majority. The weakest keys were Marlow Creek Dairy (60%, n=5) and Lubrication (79%, n=14). Mapping them anyway still gave large accepted gains (E-0002).

- used in 1 experiments, 1 passed the gate
- shown 3 times, opened 0 times
- check `mapping`: 52 of 58 cases agree with their key's majority over 8 keys (90%, need 85%)
- evidence: E-0002
- transferred from problem `invoices-medium` (K-0001)

### K-0002 · unverified

**Applies when:** You are deciding whether a field the documents rarely print can be filled from a supplier-level default, the way a code field was.

(Transferred from another problem as a hypothesis; not yet verified here.) Fields that are often unprinted can be supplier-level defaults, but how strong the default is varies a lot between fields that share a key. Measure the key-to-label consistency for each field. A field near 60% consistency gives no usable default, even when a sibling field on the same key is near 90%.

- used in 0 experiments, 0 passed the gate
- shown 5 times, opened 0 times
- transferred from problem `invoices-medium` (K-0002)

### K-0003 · candidate

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) Labels often use one canonical format that differs from how the documents print the value. Most early errors are then format errors, not finding errors. Check the label shapes first, along with the conventions for ranges, units and revisions, before diagnosing anything as a reading problem.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- transferred from problem `invoices-medium` (K-0003)

### K-0008 · unverified

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) When a field is a near-function of a printed key, check whether its minority labels are other keys' majority values. If they are, the noise comes from labels copied between records. Treat those cells as noise rather than as exceptions, and expect the bad records to carry wrong labels in several fields at once.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- transferred from problem `invoices-medium` (K-0009)

### K-0011 · unverified

**Applies when:** You are about to spend a step on the remaining reported_date errors.

Site_name does not predict reported_date: each site's majority label holds in only 7–33% of its cases, and most label values occur once. The 6 remaining errors are scattered from -63 to +11 days. Only c0028 and c0094 are near the completion date or one other printed date, which is too few for a rule. In E-0006 code ended the step because no open note named a cell a fix could turn. Treat this field as closed unless a new printed source appears for the 48 unexplained labels.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `support_rate`: 80% of labels are unexplained (claim: >= 75%)
- evidence: E-0006
- transferred from problem `invoices-medium` (K-0012)

### K-0013 · candidate

**Applies when:** You are working on the warranty errors that remain after the YES/NO card rule.

After E-0001, the unexplained warranty labels were reported as 17 of 19 YES. That ratio is an artefact: silent NO cells are misclassed as directly supported (transcripts of c0033 and c0110 after E-0003), so they were left out of the count. At least 9 silent NO cells remain wrong after E-0003. The true silent split is far less one-sided and is not separated by fault_class.

*General form:* A lopsided value ratio among "unsupported" cells can come from the support test hiding one value's silent cells. Confirm the ratio on cells read by hand before building a default on it.

- used in 2 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `support_rate`: 5% of labels are unexplained (claim: <= 35%)
- evidence: E-0001, E-0003, E-0004

### K-0014 · candidate

**Applies when:** You are working on priority cells with no Priority line and are deciding whether they can be derived at all.

All 60 priority labels are classed `unexplained`, but that class does not mean they cannot be derived. Of the cells with no Priority line, 8 inspected in E-0005 (c0006, c0022, c0032, c0052, c0091, c0099, c0100, c0112) follow the printed "Response required within N hours" line: 2 or 4 hours give P1, 8 or 24 hours give P2, and 48 hours gives P3. A threshold rule built on this fixed 13 cells and broke 1, a gain of +13.5, with +6 on unseen cases. The label is a code converted from a printed quantity, so it never appears as a literal string, and the support classifier cannot see it.

*General form:* A field whose every label is classed "not found in documents" can still be fully derivable when the label is a code converted from a printed quantity. Before treating such cells as underivable, tabulate each printed secondary quantity against the labels.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 95%)
- evidence: E-0001, E-0005

### K-0016 · candidate

**Applies when:** You are choosing a key or default for a yes/no field's silent cells and relying on the only_unexplained crosstab or the support class.

Warranty labels are classed `direct` in 68% of cells. Yet transcripts for c0033 and c0110, and notes N-0046, N-0049 and N-0052, show no warranty wording in the documents: the NO label is counted as supported because the word "NO" appears somewhere. As a result the only_unexplained crosstab drops most silent NO cells and shows fault_class at 100% YES, while the unfiltered crosstab gives 50–58% for three classes. At least 9 silent NO cells are among the 11 remaining errors.

*General form:* For short categorical labels that are also common words, code's "label found in documents" test is inflated: one value's silent cells look supported and drop out of any "unexplained only" filter. Measure the silent split on cells confirmed silent by reading a few transcripts, not through the support filter, before choosing a key or default.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `support_rate`: 68% of labels are direct (claim: >= 60%)
- evidence: E-0003, E-0004

## Which fixes work

### K-0004 · candidate

**Applies when:** A field's errors are mostly label_not_in_docs, the extractor returns empty, and you are choosing between a card rule and a learned mapping.

For codes that are never printed, a learned mapping from the printed key, used always, together with deleting the card's "leave empty" text, fixed close to the whole field: 165 fixed and 1 broken across three fields in E-0002, plus 55 cells on unseen cases. Key consistency was 87–90% over the whole field, and the rare disagreeing cells did not block the gain.

- used in 2 experiments, 2 passed the gate
- shown 5 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 90% over at least 1)
- evidence: E-0002
- transferred from problem `invoices-medium` (K-0004)

### K-0006 · unverified

**Applies when:** A code field is never printed, the same printed name always has the same label, and a second field is derivable from two printed dates when its text is absent.

(Transferred from another problem as a hypothesis; not yet verified here.) Map unprinted constants from a printed key, derive computed values by a numbered procedure with stated conventions, and verify that misfits have no second source before leaving them as noise.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- transferred from problem `invoices-medium` (K-0006)

### K-0007 · unverified

**Applies when:** A printed identifier carries a prefix, but some labels drop it, and all the error cells are "answer is the label with a prefix in front".

(Transferred from another problem as a hypothesis; not yet verified here.) When labels differ from the printed form only by a prefix, check that the prefix is printed, then check whether a visible key separates the shapes. If it does, write a keyed rule for that key that names its field, and do not change the global card rule.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- transferred from problem `invoices-medium` (K-0007)

### K-0010 · unverified

**Applies when:** The field you plan to fix has fewer reachable error cells than the gate's acceptance threshold.

(Transferred from another problem as a hypothesis; not yet verified here.) An acceptance gate with a noise-scaled threshold rejects correct edits that fix fewer cells than the threshold. Before building such an edit, compare its maximum reachable gain to the threshold. If it is too small, bundle it with a larger fix or skip it.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- transferred from problem `invoices-medium` (K-0011)

### K-0015 · candidate

**Applies when:** A yes/no field comes back empty when its line is absent, and the silent labels are mixed between the two values.

Replacing "leave empty" with printed value, then a fault_class memory, then a default fixed 20 warranty cells (+9 on unseen cases) in E-0003. The key was chosen from a crosstab that hid silent NO cells, so the measured gain comes from filling empties, not from a strong key. At least 9 silent NO cells are now answered YES by that key.

*General form:* When a field is often unprinted, an ordered fallback (printed value, then keyed memory, then a default) removes empty-output errors reliably. Judge the key on all silent cells, though: a key chosen on a biased subset can still produce a gain while leaving many silent cells wrong.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 90% over at least 2)
- evidence: E-0003, E-0004

### K-0017 · candidate

**Applies when:** A field falls back to a catch-all value when its main line is absent, and the error cells all carry the same fallback while their labels differ.

For priority, the fallback "no line gives P3" was replaced with an ordered window rule: 4 hours or less gives P1, up to 24 hours gives P2, and longer gives P3. The rule was written from 8 inspected cells. It fixed 13 cells, broke 1, and gained +6 on unseen cases (E-0005). Because the rule was ordered by thresholds rather than listing the seen values, it covered windows absent from the notes. This rests on a single accepted experiment. Other rules on label_not_in_docs cells have passed the gate in 3 of 3 cases.

*General form:* When a fallback fires on cells whose labels differ, look for another printed quantity that orders those labels. Write the rule as ordered thresholds rather than a list of the values you saw, so that it covers values you did not inspect.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 3 of 3 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0005

## How to generalise

### K-0009 · unverified

**Applies when:** You are turning a few case notes into a rule and must judge whether it will carry to cases you did not inspect.

(Transferred from another problem as a hypothesis; not yet verified here.) Rules induced from a key that is measured across the whole dataset generalise. Procedures fitted to a handful of inspected records often fix only those records. Measure the mechanism's coverage across all records before writing it.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- transferred from problem `invoices-medium` (K-0010)

## How the trainer should work

### K-0005 · candidate

**Applies when:** You are about to write prediction_fixed for an edit that applies one mechanism to a whole field or key.

Over 4 accepted experiments the trainer underpredicted every time: 150 predicted against 246 measured, 100 against 165, 7 against 20, and 11 against 13 (mean -44 cells). The only near-hit was E-0005. There the prediction (11) was larger than the number of inspected cells (8), because it counted the whole no-line class. Predictions built from inspected examples land at a third to two thirds of the measured result.

- used in 1 experiments, 1 passed the gate
- shown 3 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -44.0 cells over 4 experiments (claim <= -1.0)
- evidence: E-0001, E-0002, E-0003, E-0005
- transferred from problem `invoices-medium` (K-0005)

## Retired (kept so a failed idea is not re-learned)

- K-0012 (fixing): Run a crosstab from each printed key to the field. Where consistency is high, add a learn_mapping with when="always" and rewr …[truncated] — *It duplicates K-0004, which now carries the same evidence (E-0002) and the measured consistency range.*

