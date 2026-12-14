# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

19 live items, 0 retired.

## What we know about the data

### K-0001 · candidate

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) An identifier field that never appears in the documents can still be a deterministic function of a field that is always printed. Measure the key-to-label consistency before calling such cells underivable. Treat the rare disagreeing cells as label noise rather than a second rule.

- used in 2 experiments, 2 passed the gate
- shown 5 times, opened 0 times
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
- shown 3 times, opened 0 times
- transferred from problem `invoices-medium` (K-0003)

### K-0008 · unverified

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) When a field is a near-function of a printed key, check whether its minority labels are other keys' majority values. If they are, the noise comes from labels copied between records. Treat those cells as noise rather than as exceptions, and expect the bad records to carry wrong labels in several fields at once.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- transferred from problem `invoices-medium` (K-0009)

### K-0011 · unverified

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) When most labels of a date field are not supported by the documents and the supplier key splits them almost uniformly, there is no keyed rule to learn. The remaining mismatches should be treated as label noise unless a per-key count of format shapes shows a split.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- transferred from problem `invoices-medium` (K-0012)

### K-0013 · candidate

**Applies when:** You see a code field that disagrees with its printed key's usual value and are tempted to look for a second key or write an exception.

The crosstab tables for site_code, technician_id and fault_code show about 22 minority labels out of 25. Each of these 22 is exactly the majority code of a different key, for example Garrow Hill Quarry → S-5769, which is Birchfield's code. All 7 technician minorities and all 10 fault minorities fit this pattern. The exception is S-9511 (3 cells), which is no key's majority. The disagreements look like codes swapped between records, not a hidden second key. Code status changes confirm that some of these cells (1–2 per field) are conflicting. This rests on reading the crosstab tables, not on a dedicated check.

*General form:* When minority labels of a keyed field are mostly the majority values of other keys, the disagreements are probably swapped-record label noise. Keep the majority mapping and do not add exceptions or look for a second key. A minority value that is no key's majority deserves a separate look.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `mapping`: 50 of 60 cases agree with their key's majority over 6 keys (83%, need 80%)
- evidence: E-0002

### K-0017 · candidate

**Applies when:** You are about to spend an experiment on the remaining priority errors after the cue mapping is in the card.

After E-0004, the 8 stable priority errors (c0021, c0028, c0048, c0049, c0063, c0064, c0066, c0113) are labels that disagree with their cue's majority or sit on the 8h cue, which is a 1-to-1 tie among current documents. E-0005 found no visible separating feature and made no edit. That makes about 52/60 the likely ceiling for cue-based rules. Only one lead is untested: a crosstab of the planned-completion gap against the raised date. If that crosstab does not split these 8 cases from their cue-mates at 80% or more, treat them as suspect labels.

*General form:* When a field's residual errors are minority labels on their own cue, or ties, and no other visible feature separates them, the field has reached its rule ceiling. Name the one untested feature that could still separate them, and measure it with a single crosstab before stopping. Do not write exceptions to fit them.

- used in 1 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 95%)
- evidence: E-0004, E-0005

### K-0019 · candidate

**Applies when:** You are tabulating a cue or key against labels on cases where one case holds several versions of the same document.

In E-0005, the 8h priority cue first looked like it had a majority label. The extra 8h occurrences came from superseded document copies. Counting only current documents turned the cue into a 1-to-1 tie. The extractor already ignored the superseded copies, so a rule built from the inflated count would have targeted cells it never reads. This rests on one experiment, so treat it as a candidate.

*General form:* When a case contains superseded or revised copies of a document, count a cue once per case and only from its current version. Counting stale copies can make a tie look like a majority and lead you to a rule with no real support.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 95%)
- evidence: E-0005

## Which fixes work

### K-0004 · proven

**Applies when:** a field's errors are mostly label_not_in_docs and the extractor correctly returns empty

(Transferred from another problem as a hypothesis; not yet verified here.) When labels are missing from the documents but predictable from a printed key, a learned mapping works. Pick the mode by whether the field is ever printed. Use the mapping unconditionally when the field is never printed, and only as a fallback when it sometimes is. Remove any instruction that tells the model to leave the field empty, since it competes with the mapping.

- used in 3 experiments, 3 passed the gate
- shown 5 times, opened 0 times
- check `experiments`: 3 of 3 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0002, E-0003, E-0004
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
- shown 0 times, opened 0 times
- transferred from problem `invoices-medium` (K-0007)

### K-0010 · unverified

**Applies when:** The field you plan to fix has fewer reachable error cells than the gate's acceptance threshold.

(Transferred from another problem as a hypothesis; not yet verified here.) An acceptance gate with a noise-scaled threshold rejects correct edits that fix fewer cells than the threshold. Before building such an edit, compare its maximum reachable gain to the threshold. If it is too small, bundle it with a larger fix or skip it.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- transferred from problem `invoices-medium` (K-0011)

### K-0012 · candidate

**Applies when:** An internal code field is never printed, the extractor returns empty on every cell, and a printed name or class field is present on every record.

In E-0002, three unprinted code fields were filled in one edit. Each edit was a learned mapping from a printed key, with 83–88% overall consistency measured by crosstab, plus a card rewritten to copy the memory value instead of returning empty. All three fields went from 0 correct to every clean cell correct (site_code 53, technician_id 53, fault_code 56). Nothing broke, and the edit gained +57 on unseen cases. Keys with only 60–65% consistency (Fenwick Cold Store, Electrical) did not stop acceptance, because their minority cells were the ones code flagged as conflicting.

*General form:* An identifier that is never printed but follows a printed key at about 80% or more overall is fixed fully by a learned key-to-value mapping. The instruction telling the model to leave the field empty must also be removed. Keys with weaker consistency can stay in the mapping when their minority labels look like label noise. This rests on 3 fields in 1 experiment.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `mapping`: 53 of 60 cases agree with their key's majority over 8 keys (88%, need 80%)
- evidence: E-0002

### K-0015 · candidate

**Applies when:** A field is never printed, no key crosstab exceeds about 70%, its labels are never empty, and the documents print a related cue (a window, a word).

Priority labels are 60/60 unexplained but follow the printed urgency cue: response window or priority word. E-0003 mapped only the cues with clear evidence (+33, unseen +12 of 20 error cells). It left Urgent, High and 48h empty, and those cells stayed wrong because priority labels are never empty. E-0004 mapped each of those cues to its 60–75% majority code (3/4, 4/6, 2/3 cases) and gained +19 more on priority, with no priority cell broken.

*General form:* When a derived field's labels are never empty, returning empty for an ambiguous cue is wrong on every cell. Mapping that cue to its majority label is right at the majority rate. Tabulate every cue against its label, map each cue with at least 3 cases to its majority, and leave empty only cues with a tied or single case.

- used in 1 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 90%)
- evidence: E-0003, E-0004

### K-0016 · candidate

**Applies when:** A format-convention error, such as stripped zeros, looks like unexplained noise overall, but only some keys show it.

Crosstab with shapes="true" against each printed key and write keyed rules, without example values in the text, only for the keys with high consistency. (Written with E-0004: accepted, +34.0 cells.)

*General form:* Overall noise in a label's shape can hide a per-key convention. Measure shape consistency per key before calling it noise, and keep answer values out of rule text.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- evidence: E-0004

## How to generalise

### K-0009 · unverified

**Applies when:** You are turning a few case notes into a rule and must judge whether it will carry to cases you did not inspect.

(Transferred from another problem as a hypothesis; not yet verified here.) Rules induced from a key that is measured across the whole dataset generalise. Procedures fitted to a handful of inspected records often fix only those records. Measure the mechanism's coverage across all records before writing it.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- transferred from problem `invoices-medium` (K-0010)

### K-0018 · candidate

**Applies when:** You are deciding whether a rule induced from a handful of inspected cases will hold on cases it was not written from.

Three of the trainer's rule edits for unprinted labels passed the gate: E-0001, E-0003 and E-0004. The two round-2 rules were stated as cue classes ("this window or word gives this code"), not as case lists. They kept 12 of 20 (60%) and 13 of 16 (81%) unseen error cells. Rules stated over a printed class carried to unseen cases at about the same rate as on training cases.

*General form:* A rule written as a mapping over a printed category carries to unseen records about as well as to the training records it came from. Write the category, never the example values, and expect the unseen gain to track the share of unseen errors in that category.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 3 of 3 matching experiments passed the gate (100%; claim >= 60% over at least 3)
- evidence: E-0001, E-0003, E-0004

## How the trainer should work

### K-0005 · candidate

**Applies when:** You are about to write prediction_fixed for an edit that applies one mechanism to a whole field or key.

(Transferred from another problem as a hypothesis; not yet verified here.) If an edit applies a mechanism to every record that shares a key or format, the fix count is set by the size of that class, not by the examples inspected. Predict from the class size minus suspected noisy labels.

- used in 1 experiments, 1 passed the gate
- shown 1 times, opened 0 times
- transferred from problem `invoices-medium` (K-0005)

### K-0014 · candidate

**Applies when:** You are writing prediction_fixed for an edit that applies one rule or mapping to every record of a field.

All 4 workorders experiments predicted too few fixes: 90→213, 90→162, 8→33, 18→34, a mean of −59 cells. The round-2 shortfalls (−25, −16) came after explicit coaching to count reachable cells. Each time, the prediction equalled the number of cases the trainer had read for each cue, not the number of cells sharing that cue. In E-0003, 8 inspected window and word cases became 33 fixes because many unread cases print the same cues.

*General form:* When an edit applies one mechanism to a class of records, predict from the size of the class in the error list, not from the examples you read. Being told about this bias, or citing a lesson that warns of it, did not change the count. Only changing the counting step itself would.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -59.0 cells over 4 experiments (claim <= -10.0)
- evidence: E-0001, E-0002, E-0003, E-0004

