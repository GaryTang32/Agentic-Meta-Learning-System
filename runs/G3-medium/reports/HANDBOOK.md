# Handbook: invoices-medium

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

12 live items, 0 retired.

## What we know about the data

### K-0001 · candidate

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) An identifier field that never appears in the documents can still be a deterministic function of a field that is always printed. Measure the key-to-label consistency before calling such cells underivable. Treat the rare disagreeing cells as label noise rather than a second rule.

- used in 2 experiments, 1 passed the gate
- shown 7 times, opened 0 times
- transferred from problem `quotes` (K-0001)

### K-0002 · unverified

**Applies when:** You are deciding whether a field the documents rarely print can be filled from a supplier-level default, the way a code field was.

Verified here. Vendor name predicts payment_terms in only 64% of cases (38 of 59). Halvorsen is at 50% and Meridian at 33%. The same key predicts vendor_code in 88%. A mapping that works for one unprinted field does not carry to the next unprinted field from the same supplier. Measure each field before reusing the mapping, and treat a field near 60% as having no usable default.

- used in 0 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- check `mapping`: 38 of 59 cases agree with their key's majority over 8 keys (64%, need 60%)
- evidence: E-0002, E-0007
- transferred from problem `quotes` (K-0002)

### K-0003 · unverified

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) Labels often use one canonical format that differs from how the documents print the value. Most early errors are then format errors, not finding errors. Check the label shapes first, along with the conventions for ranges, units and revisions, before diagnosing anything as a reading problem.

- used in 0 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- transferred from problem `quotes` (K-0003)

### K-0009 · candidate

**Applies when:** You are deciding whether a vendor_code label that disagrees with the vendor_name mapping is a real exception or a bad label.

vendor_code follows vendor_name in 52 of 59 cases (88%). Brightwater (11) and Meridian (9) are 100% consistent. Every minority label is another vendor's majority code: V-69742 appears under Kestrel, V-25093 under Orchard Valley, and V-26114 under Ironbridge. So the misfits are codes copied from the wrong case, not second codes, and they should not get rules. The same pattern shows elsewhere: c0045's invoice_number label equals c0013's, and c0045 and c0060 each have several wrong fields.

*General form:* When a field is a near-function of a printed key, check whether its minority labels are other keys' majority values. If they are, the noise comes from labels copied between records. Treat those cells as noise rather than as exceptions, and expect the bad records to carry wrong labels in several fields at once.

- used in 1 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `mapping`: 52 of 59 cases agree with their key's majority over 8 keys (88%, need 85%)
- evidence: E-0002, E-0003

### K-0012 · candidate

**Applies when:** You are considering a vendor-keyed rule or mapping for invoice_date or another free date field.

invoice_date labels carry no vendor key. Per-vendor consistency is 8% to 33% across 9 vendors, and 42 of 60 labels (70%) are not supported by the documents. Any rule keyed on vendor_name for this field fits noise. The only separating evidence would be a per-vendor count of swapped against correct label shapes, and E-0006 found one shape per vendor.

*General form:* When most labels of a date field are not supported by the documents and the supplier key splits them almost uniformly, there is no keyed rule to learn. The remaining mismatches should be treated as label noise unless a per-key count of format shapes shows a split.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 70% of labels are unexplained (claim: >= 60%)
- evidence: E-0006

## Which fixes work

### K-0004 · candidate

**Applies when:** a field's errors are mostly label_not_in_docs and the extractor correctly returns empty

(Transferred from another problem as a hypothesis; not yet verified here.) When labels are missing from the documents but predictable from a printed key, a learned mapping works. Pick the mode by whether the field is ever printed. Use the mapping unconditionally when the field is never printed, and only as a fallback when it sometimes is. Remove any instruction that tells the model to leave the field empty, since it competes with the mapping.

- used in 1 experiments, 1 passed the gate
- shown 6 times, opened 0 times
- transferred from problem `quotes` (K-0004)

### K-0006 · candidate

**Applies when:** A code field is never printed, the same printed name always has the same label, and a second field is derivable from two printed dates when its text is absent.

Use learn_mapping from the printed name. For the derived field, write a numbered procedure with an explicit date-format convention. Before calling misfit labels noise, open each misfit case and look for a second source. Exclude cases flagged conflicting from rule support. (Written with E-0002: accepted, +64.0 cells.)

*General form:* Map unprinted constants from a printed key, derive computed values by a numbered procedure with stated conventions, and verify that misfits have no second source before leaving them as noise.

- used in 1 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- evidence: E-0002

### K-0007 · candidate

**Applies when:** A printed identifier carries a prefix, but some labels drop it, and all the error cells are "answer is the label with a prefix in front".

Open two error cases to confirm the documents print the prefix. Run crosstab with shapes="true" against the vendor name. If one vendor gives a consistent shape, write a keyed rule for that vendor only, name the field in the rule, and put no value in its text. (Written with E-0003: accepted, +7.0 cells.)

*General form:* When labels differ from the printed form only by a prefix, check that the prefix is printed, then check whether a visible key separates the shapes. If it does, write a keyed rule for that key that names its field, and do not change the global card rule.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- evidence: E-0003

### K-0008 · failed

**Applies when:** A date field has errors where day and month are exchanged, the extractor's reading follows the stated convention, and no visible key separates those cases from the correct ones.

Of the 11 stable invoice_date errors, 7 are day/month swaps, not 6: c0024, c0045, c0063, c0074, c0078, c0095 and c0111. The other 4 are offsets of 6 to 188 days that no reading of the documents produces. 70% of invoice_date labels are not supported by the documents. Each vendor has a single label shape, and c0111 (month name) and c0063 (email date) contradict their own labels. The swaps are noise and were correctly left alone in E-0006. The due_date procedure fitted to 3 cases failed the gate in E-0004.

*General form:* Day/month swaps that contradict the document's convention and have no visible separating key are treated as noisy labels. A sibling derived-field procedure fitted to three records did not pass the gate, so it is not a valid follow-on.

- used in 1 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `support_rate`: 70% of labels are unexplained (claim: >= 50%)
- evidence: E-0004, E-0006

### K-0011 · candidate

**Applies when:** The field you plan to fix has fewer reachable error cells than the gate's acceptance threshold.

E-0004 fixed all 3 cells it predicted and broke none, yet was rejected. Its target gain of +3 was below the threshold of 6, which is set by noise of ±3 cells. Rule-type fixes on label_not_in_docs errors passed the gate 1 of 2 times. Edits whose whole reachable class is smaller than the threshold cannot be accepted, however correct they are.

*General form:* An acceptance gate with a noise-scaled threshold rejects correct edits that fix fewer cells than the threshold. Before building such an edit, compare its maximum reachable gain to the threshold. If it is too small, bundle it with a larger fix or skip it.

- used in 1 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `experiments`: 1 of 2 matching experiments passed the gate (50%; claim <= 70% over at least 2)
- evidence: E-0004

## How to generalise

### K-0010 · candidate

**Applies when:** You are turning a few case notes into a rule and must judge whether it will carry to cases you did not inspect.

The vendor_code mapping was learned from every vendor with at least two agreeing cases. It gained 22 cells on unseen cases, with 30 unseen error cells available. The due_date procedure was written from 3 notes (c0032, c0055, c0022) and gained 0 of 7 unseen error cells. A mechanism checked against the whole key population carried over; a procedure fitted to three cases did not. This rests on 2 experiments only.

*General form:* Rules induced from a key that is measured across the whole dataset generalise. Procedures fitted to a handful of inspected records often fix only those records. Measure the mechanism's coverage across all records before writing it.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0002, E-0004

## How the trainer should work

### K-0005 · unverified

**Applies when:** You are about to write prediction_fixed for an edit that applies one mechanism to a whole field or key.

The trainer's predictions averaged 42.2 cells below the measured result over 4 experiments. E-0001 predicted 90 and fixed 209. E-0002 predicted 15 and fixed 64, because it counted only the 12 inspected vendor_code cases while the mapping fixed 50 vendor_code cells. When the edit acts on every cell that shares a key or format, predict the whole error class minus the suspect labels, not just the cases you inspected.

- used in 1 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -42.2 cells over 4 experiments (claim <= -5.0)
- evidence: E-0001, E-0002
- transferred from problem `quotes` (K-0005)

