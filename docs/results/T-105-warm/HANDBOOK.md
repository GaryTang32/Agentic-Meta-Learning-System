# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

21 live items, 0 retired.

## What we know about the data

### K-0001 · candidate

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) An identifier field that never appears in the documents can still be a deterministic function of a field that is always printed. Measure the key-to-label consistency before calling such cells underivable. Treat the rare disagreeing cells as label noise rather than a second rule.

- used in 4 experiments, 2 passed the gate
- shown 6 times, opened 0 times
- transferred from problem `invoices-medium` (K-0001)

### K-0002 · unverified

**Applies when:** You are deciding whether a field the documents rarely print can be filled from a supplier-level default, the way a code field was.

(Transferred from another problem as a hypothesis; not yet verified here.) Fields that are often unprinted can be supplier-level defaults, but how strong the default is varies a lot between fields that share a key. Measure the key-to-label consistency for each field. A field near 60% consistency gives no usable default, even when a sibling field on the same key is near 90%.

- used in 0 experiments, 0 passed the gate
- shown 6 times, opened 0 times
- transferred from problem `invoices-medium` (K-0002)

### K-0003 · candidate

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) Labels often use one canonical format that differs from how the documents print the value. Most early errors are then format errors, not finding errors. Check the label shapes first, along with the conventions for ranges, units and revisions, before diagnosing anything as a reading problem.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- transferred from problem `invoices-medium` (K-0003)

### K-0008 · unverified

**Applies when:** A field follows a printed key in most cases, and you are deciding whether its minority labels need their own rule.

For technician_id keyed on technician_name (E-0006), 7 of the 10 minority labels are another name's majority id. That pattern fits mislabelling, ids swapped between technicians, better than a second rule. A rival explanation is that technicians share ids at some sites. It is ruled out because site_name predicts the id at only 0.41.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `mapping`: 50 of 60 cases agree with their key's majority over 8 keys (83%, need 80%)
- evidence: E-0006
- transferred from problem `invoices-medium` (K-0009)

### K-0011 · unverified

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) When most labels of a date field are not supported by the documents and the supplier key splits them almost uniformly, there is no keyed rule to learn. The remaining mismatches should be treated as label noise unless a per-key count of format shapes shows a split.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- transferred from problem `invoices-medium` (K-0012)

### K-0013 · candidate

**Applies when:** You are tempted to target technician_id again, or to count it among the fields an edit will fix.

technician_id is never printed. It follows the printed technician_name in 50 of 60 cases (0.83, 11 names), but technician_name is not an approved key. The approved keys are much weaker: site_name 0.41, fault_class 0.29. Of the 10 minority labels, 7 are another name's majority id, which points to label noise rather than a second rule. Under the current key rules this field cannot be reached. It was a named target in E-0002, E-0003 and E-0004 and moved 0 cells each time.

*General form:* An unprinted identifier can be a strong function of a printed key that the rules do not allow you to use. If every allowed key is weak, the field cannot be reached, however clean the relationship looks. Record it once as closed and stop re-targeting it.

- used in 1 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- check `mapping`: 50 of 60 cases agree with their key's majority over 8 keys (83%, need 80%)
- evidence: E-0002, E-0003, E-0004, E-0006

### K-0014 · candidate

**Applies when:** You are working on priority, or on any unprinted field whose labels are spread evenly over a few classes.

priority is never printed as a label: all 60 labels are unexplained, split 20/20/20 across P1, P2 and P3, and fault_class and site do not predict it. It is the Priority line when one is present, and otherwise a function of the current document's response hours: 4 h gives P1, 8 and 24 h give P2, and 48 h or more gives P3. Superseded documents must be ignored. This rule fixed 32 cells in E-0003 (+13 on unseen cases) and left 0 of 60 errors.

*General form:* An unprinted class label that no categorical key predicts may be a banded function of a printed numeric quantity. Tabulate the numeric lines against the label before concluding that the label cannot be derived.

- used in 1 experiments, 1 passed the gate
- shown 3 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 90%)
- evidence: E-0003

## What we know about the extractor

### K-0015 · candidate

**Applies when:** You are writing a shared rule such as "return empty if not printed" while some fields are computed from other printed values.

In E-0001 the first try lost 3.5 cells on total_cost and the gate rejected it. The shared rule "empty if the value is not printed" overrode the cost fields, whose cards said nothing about how to compute them. Adding explicit step-by-step arithmetic to the parts_cost and total_cost cards repaired it, and the edit was accepted. This rests on one experiment.

*General form:* A small extractor applies a global default-empty rule literally. It overrides any field whose card does not spell out a derivation. Derived fields need an explicit numbered computation on their own card, or a stated exception in the shared rule, before a default-empty rule is introduced.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0001

## Which fixes work

### K-0004 · candidate

**Applies when:** a field's errors are mostly label_not_in_docs and the extractor correctly returns empty

(Transferred from another problem as a hypothesis; not yet verified here.) When labels are missing from the documents but predictable from a printed key, a learned mapping works. Pick the mode by whether the field is ever printed. Use the mapping unconditionally when the field is never printed, and only as a fallback when it sometimes is. Remove any instruction that tells the model to leave the field empty, since it competes with the mapping.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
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

**Applies when:** A code field is never printed, the extractor returns empty, and a printed key (a name or class) maps to it with 80% or more consistency.

Run crosstab on the key, then use learn_mapping on an approved key, and make the card say to copy the shown memory entry or return empty. In E-0002 the yield equalled the key's majority-share count almost exactly: site_code fixed 51 cells and fault_code 55, against a prediction of about 45 each. The cells left over are the minority labels, which a single-key mapping cannot fix. Check which key types are approved before writing any edit.

*General form:* When an identifier is absent from the documents but predictable from a printed key, a learned mapping recovers about the key's majority-share count. Predict with that count, and treat what is left as the mapping's ceiling, not as a reason for exceptions. If the key is not allowed as a lookup key, leave the field for later instead of embedding the table elsewhere.

- used in 1 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0002

### K-0016 · candidate

**Applies when:** An unprinted label maps from a printed numeric line, but one input value seems to lead to two labels.

In E-0003 the apparent split in priority for one response-hours value disappeared once cases that read the hours from a superseded document were excluded. The resulting map fixed 32 cells. This rests on one experiment.

*General form:* When a derived label seems to split for one input value, check first whether the odd cases took the input from a stale or superseded source, before adding a second key or calling the split noise. This is a single trial so far.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0003

### K-0017 · candidate

**Applies when:** A label drops leading zeros in some cases but not in others, and a global strip would break many correct cells.

List the wrong cases and read their key values. Run a shape crosstab on each approved key. If all the wrong cases share a few key values, write a keyed rule for those values only. (Written with E-0004: accepted, +12.0 cells.)

*General form:* When a normalisation convention is mixed overall, find the visible key whose values contain all the nonstandard cases, and scope the rule to those values.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- evidence: E-0004

### K-0018 · candidate

**Applies when:** A field's errors are all hinted label_not_in_docs and you are deciding whether the field can be fixed at all.

The label_not_in_docs hint and the "unexplained" support class mean only that the label string is not printed. They do not mean the label cannot be derived. Three experiments on fields with this hint were all accepted: E-0002 (a mapping), E-0003 (priority derived from response hours, with all 60 labels unexplained) and E-0004 (asset_tag zero-stripping at two sites). The field that stayed unfixed, technician_id, was blocked by key approval, not by a missing derivation.

*General form:* "The label is not in the documents" is a statement about string matching, not about whether the label can be derived. Search for a printed source the label is computed from, such as a key, a number or a reformatting, before treating such errors as a ceiling.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `experiments`: 3 of 3 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0002, E-0003, E-0004

### K-0019 · candidate

**Applies when:** You are about to reject a memory or mapping entry because its key is only about 50% consistent.

All four Juniper Lane Bakery site_code cells (c0031, c0032, c0070, c0112) are currently empty, so all are wrong. A plurality entry (S-1179) would fix 2 and break 0. Yet E-0005 dropped it as "right only half the time". This is computed from the crosstab and error list, not run. Whether 2 cells clear the gate's noise threshold (7 cells of noise) is still untested.

*General form:* When the extractor returns empty on every case of a key, mapping that key to its plurality label costs nothing: breakage is measured against cells that are currently correct, and there are none. Judge a low-consistency key by the plurality count it would fix minus the currently-correct cells it would overwrite, not by its consistency alone. Then compare that net count with the acceptance gate's threshold before building or discarding the edit.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `mapping`: 49 of 59 cases agree with their key's majority over 8 keys (83%, need 80%)
- evidence: E-0005

## How to generalise

### K-0009 · unverified

**Applies when:** You are turning a few case notes into a rule and must judge whether it will carry to cases you did not inspect.

(Transferred from another problem as a hypothesis; not yet verified here.) Rules induced from a key that is measured across the whole dataset generalise. Procedures fitted to a handful of inspected records often fix only those records. Measure the mechanism's coverage across all records before writing it.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- transferred from problem `invoices-medium` (K-0010)

## How the trainer should work

### K-0005 · unverified

**Applies when:** You are about to write prediction_fixed for an edit that applies one mechanism to a whole class of records.

Predictions have run far below measured results. E-0003 predicted 12 and fixed 32. E-0004 predicted 9 and fixed 12. The mean of predicted minus measured over 4 experiments is -45. Predictions were counted from inspected example notes instead of from the size of the class the mechanism covers.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -45.0 cells over 4 experiments (claim <= -5.0)
- evidence: E-0001, E-0002, E-0003, E-0004
- transferred from problem `invoices-medium` (K-0005)

### K-0020 · candidate

**Applies when:** You are about to declare a field closed and list the residual errors you are leaving alone.

E-0005 closed site_code citing 8 residual errors in two causes. The errors tool listed 9, and the missed case (c0031) was a fixable one, a Juniper case labelled with the plurality code. The no-fix decision was argued from the 8 noted cases, not from the full list.

*General form:* Before closing a field, reconcile your notes one-for-one against the full current error list. A case missing from your notes is most often one that does not fit the story you are telling, and those are the cases that can overturn a no-fix decision. One observed instance so far.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 15% of labels are unexplained (claim: <= 20%)
- evidence: E-0005

### K-0021 · candidate

**Applies when:** You are reading an accepted multi-field experiment as evidence that a fix worked on one of its target fields.

E-0002, E-0003 and E-0004 were all accepted, with gains of +106, +32.5 and +12, and all listed technician_id as a target. On that field, each one fixed 0 cells and broke 0. The gains came from site_code, fault_code, priority and asset_tag. The overall verdict therefore hid three null results on the same field. This helped keep technician_id on the target list into round 4 (E-0006).

*General form:* An acceptance verdict scores the whole edit, not each field it touches. Before you credit a fix kind or keep a field on the target list, read the per-field fixed and broken counts. A field that moves 0 cells inside an accepted bundle is an unrecorded failure.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0002, E-0003, E-0004, E-0006

