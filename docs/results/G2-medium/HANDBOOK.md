# Handbook: invoices-medium

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

11 live items, 1 retired.

## What we know about the data

### K-0001 · candidate

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) An identifier field that never appears in the documents can still be a deterministic function of a field that is always printed. Measure the key-to-label consistency before calling such cells underivable. Treat the rare disagreeing cells as label noise rather than a second rule.

- used in 1 experiments, 1 passed the gate
- shown 9 times, opened 0 times
- transferred from problem `quotes` (K-0001)

### K-0002 · unverified

**Applies when:** A field is often unstated in the documents, and you are deciding whether a source-level default or fallback can fill it.

Supplier defaults differ sharply in strength between fields. Vendor predicts vendor_code almost deterministically (the mapping in E-0004). Vendor predicts payment_terms in only 38 of 59 cases (64%), or 70% when restricted to cases where the documents do not state the terms. Only Orchard (86%), Brightwater (82%) and Kestrel (78%) exceed 75%; Meridian is at 33% and Halvorsen at 50%. A vendor fallback for payment_terms would break about as many cells as it fixes.

- used in 0 experiments, 0 passed the gate
- shown 6 times, opened 0 times
- check `mapping`: 35 of 50 cases agree with their key's majority over 8 keys (70%, need 60%)
- evidence: E-0004, E-0007
- transferred from problem `quotes` (K-0002)

### K-0003 · candidate

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) Labels often use one canonical format that differs from how the documents print the value. Most early errors are then format errors, not finding errors. Check the label shapes first, along with the conventions for ranges, units and revisions, before diagnosing anything as a reading problem.

- used in 3 experiments, 1 passed the gate
- shown 5 times, opened 0 times
- transferred from problem `quotes` (K-0003)

### K-0008 · candidate

**Applies when:** A learned mapping leaves a few cases whose label disagrees with the key's majority, and you are considering per-case exceptions.

All 7 off-majority vendor_code labels are the majority code of a different vendor, for example Kestrel → V-69742 (Brightwater's code) and Orchard → V-25093 (Meridian's code). These look like labels swapped between vendors, not real second codes, so they should not get exceptions. The mapping covers 52 of 59 cases (88%), which is the practical ceiling for this field.

*General form:* When the minority labels of a key-to-label mapping are each another key's majority value, they are most likely cross-record label errors. Treat the majority mapping as the field's explanation, and do not add exceptions for those cells.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `mapping`: 52 of 59 cases agree with their key's majority over 8 keys (88%, need 85%)
- evidence: E-0004

### K-0009 · candidate

**Applies when:** Residual date errors look like day/month swaps of the label, and you must decide between a reading convention and label noise.

By round 3, 7 of the 11 stable invoice_date errors are day/month swaps of the label: c0045, c0095, c0063, c0074, c0111, c0024 and c0078. They run in both directions. In c0024 the slashed date "03/12/2026" was read month-first and labelled day-first. In c0078 the dotted date "04.08.2026" was read day-first and labelled month-first. c0111 is swapped on "6 May 2026", which no format ambiguity can produce. This is label noise, not a convention; the vendors of c0024 and c0078 were not checked.

*General form:* When residual date errors are swaps of the label, test for a convention before writing a rule. Look for swaps concentrated in one source and in one direction, and for swaps on unambiguous written-month dates. Swaps spread across sources and directions, or present on written months, are label noise. A second independent date in the case (such as a send date) can decide which reading is right.

- used in 2 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- check `label_regex`: 60 of 60 labels match (100%, need 90%)
- evidence: E-0003, E-0004, E-0006, E-0009

### K-0010 · candidate

**Applies when:** You have shown one label in a case to be wrong and are about to diagnose that case's errors in other fields one by one.

Wrong labels cluster by case. c0045 is wrong in invoice_date, payment_terms and invoice_number, and its invoice_number label is c0013's printed number. c0032 is wrong in vendor_code, payment_terms and invoice_number. All 4 invoice_number label_not_in_docs cases (c0027, c0029, c0032, c0045) also carry a flagged cell in another field. This rests on 4 to 6 cases, so treat it as a lead.

*General form:* Label noise often comes from corrupted records, not independent cell errors: a whole row is mistyped, or values are pasted in from another record. Once one cell of a record is proven wrong, check that record's other residual errors as suspect first. Also test whether its labels match another record's printed values.

- used in 1 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `support_rate`: 8% of labels are unexplained (claim: <= 10%)
- evidence: E-0006, E-0007, E-0008

### K-0011 · candidate

**Applies when:** You are considering another experiment on payment_terms after the vendor-keyed fallback is already in the bundle.

payment_terms is unexplained by the documents in 85% of labels. Where the documents are silent, the vendor's majority label agrees in only 35 of 50 cases (70%). Halvorsen agrees 6 of 12 and Meridian 3 of 9. All 12 remaining stable errors are label_not_in_docs and 4 are marked conflicting, so the vendor default from E-0004 is close to its ceiling. Untested rival: some other printed key decides the terms; testing that key is what would reopen this field.

*General form:* When a field is mostly absent from the documents and is filled by a key-based default, measure the key's consistency on the silent cases only. Below about 80%, the remaining errors are cases where the key's value varies, and no rule on that key will fix them. Before spending more effort on the field, look for a different key or accept the ceiling.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 85% of labels are unexplained (claim: >= 80%)
- evidence: E-0004, E-0007

## Which fixes work

### K-0004 · candidate

**Applies when:** A field's stable errors are mostly label_not_in_docs with empty extractor output, and an always-printed field might predict the label.

vendor_code is never printed, but vendor_name predicts it on 52 of 59 cases. E-0004 added a learn_mapping from vendor_name and changed the card from "only if printed" to "printed, else the memory value". It fixed 50 vendor_code cells, broke none, and gained 22 cells on unseen cases. The mapping only paid off once the card permitted the memory fallback.

- used in 1 experiments, 1 passed the gate
- shown 8 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0004
- transferred from problem `quotes` (K-0004)

### K-0007 · candidate

**Applies when:** An identifier is copied correctly from the page, but for some sources the label drops a printed prefix.

Meridian drops the INV- prefix in every labelled case. A keyed rule plus a post-processing tool fixed 10 cells and broke 0 (E-0005). For Ironbridge, only c0016 is a credible stripped-prefix case, because c0111's labels are wrong in three other fields. One case is below the evidence bar, so the trainer correctly wrote no Ironbridge rule (E-0009).

*General form:* Label-side formatting conventions can be per-source. Write a keyed rule only for sources whose labels follow the convention in every case. Leave mixed sources unruled until a visible attribute separates their cases.

- used in 1 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- evidence: E-0005, E-0009

## How the trainer should work

### K-0005 · unverified

**Applies when:** You are about to write prediction_fixed for an experiment whose diagnosis names one mechanism for a whole error class.

Over 5 experiments in round 1, the trainer's predictions were on average 91.6 cells below the measured fixes. E-0001 predicted 60 and measured 207, E-0003 predicted 100 and measured 222, and E-0004 predicted 14 and measured 64. In each case the forecast counted only the cases the trainer inspected, while the cards and the mapping acted on every case of the class. Predict the size of the class from the error board, minus the labels already marked conflicting or unsupported.

- used in 0 experiments, 0 passed the gate
- shown 8 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -91.6 cells over 5 experiments (claim <= -30.0)
- evidence: E-0001, E-0002, E-0003, E-0004, E-0005
- transferred from problem `quotes` (K-0005)

### K-0012 · note

**Applies when:** You are about to open a field whose remaining errors are mostly label_not_in_docs or single-case mechanisms.

Four investigations in a row (E-0006 to E-0009, with invoice_number opened twice) ended with no edits. Each predicted 0 and measured 0. In every case the outcome was visible before the field was opened: the hint mix was dominated by label_not_in_docs, or the only actionable mechanism had one case. The withdrawals were correct, but the investigations themselves could have been skipped.

*General form:* Once the remaining errors are mostly unsupported labels, decide from the summary statistics whether a field can be fixed at all before investigating it. Do not reopen a field whose last investigation ended below the evidence bar unless new cases have appeared that meet the trigger recorded for reopening it.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- evidence: E-0006, E-0007, E-0008, E-0009

## Retired (kept so a failed idea is not re-learned)

- K-0006 (fixing): Add a learn_mapping from the vendor name and change the card from "only if printed" to "printed, else memory value". (Written …[truncated] — *Duplicates the revised K-0004, which now carries the same action, its evidence (E-0004) and a check.*

