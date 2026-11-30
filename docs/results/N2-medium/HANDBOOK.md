# Handbook: invoices-medium

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

11 live items, 0 retired.

## What we know about the data

### K-0001 · candidate

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) An identifier field that never appears in the documents can still be a deterministic function of a field that is always printed. Measure the key-to-label consistency before calling such cells underivable. Treat the rare disagreeing cells as label noise rather than a second rule.

- used in 1 experiments, 1 passed the gate
- shown 11 times, opened 0 times
- transferred from problem `quotes` (K-0001)

### K-0002 · unverified

**Applies when:** You are considering a vendor-keyed mapping or default for payment terms, or for a similar often-unprinted field, where the label is not stated in the documents.

The vendor default is weak for payment_terms. Over all 60 cells it is about 65% consistent (Halvorsen 50%, Meridian 33%, Quillon 50%). Restricted to the 50 cases where the documents do not state terms, it is 70% (35 of 50), measured in round 2 after E-0008–E-0010 deferred this test. Only 3 of the 12 stable errors have an empty extractor output (c0032, c0055, c0088), and their labels split NET60, NET60, NET14. Neither a vendor mapping nor a blanket default is supported. Currency (92%) and vendor_code (88%) are the fields where mappings paid off, with +67 in E-0002.

- used in 1 experiments, 0 passed the gate
- shown 9 times, opened 0 times
- check `mapping`: 35 of 50 cases agree with their key's majority over 8 keys (70%, need 65%)
- evidence: E-0002, E-0008, E-0009, E-0010
- transferred from problem `quotes` (K-0002)

### K-0003 · candidate

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) Labels often use one canonical format that differs from how the documents print the value. Most early errors are then format errors, not finding errors. Check the label shapes first, along with the conventions for ranges, units and revisions, before diagnosing anything as a reading problem.

- used in 1 experiments, 1 passed the gate
- shown 5 times, opened 0 times
- transferred from problem `quotes` (K-0003)

### K-0008 · candidate

**Applies when:** A key-to-label mapping is mostly consistent and you are deciding whether the off-majority cells need exceptions

In the vendor_name → vendor_code crosstab, 52 of 59 cells follow the vendor's majority (88%). Nearly every off-majority label is exactly another vendor's majority code. Examples: Kestrel has 1×V-69742, which is Brightwater's code. Orchard Valley has 1×V-25093 (Meridian's), Quillon has 1×V-47970 (Ironbridge's), and Halvorsen has 1×V-82936 (Lumen's). invoice_number shows the same signature: the c0045 label equals the c0013 label (N-0028). These look like labels copied from another record, not real exceptions. The E-0002 mapping took the majority only and gained +67 with 0 broken.

*General form:* When an off-majority label equals the majority value of a different key, it is most likely a label copied from another record. Count it as a suspect label and do not write a keyed exception for it. A single majority mapping then captures everything that can be fixed.

- used in 2 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- check `mapping`: 52 of 59 cases agree with their key's majority over 8 keys (88%, need 85%)
- evidence: E-0002, E-0003

### K-0009 · candidate

**Applies when:** You are working on remaining invoice_date errors where the label and the extractor's date share the same two day/month numbers.

7 of the 11 stable invoice_date errors are exact day/month transpositions of the extractor's answer: c0024, c0045, c0063, c0074, c0078, c0095 and c0111. c0101 (label 02-07, extractor 07-08) is not a transposition; it was miscounted earlier. The extractor parses day-first dotted dates consistently and agrees with the email dates (N-0037). Most dotted dates are labelled correctly, so there is no dataset-wide month-first convention. A vendor_name → invoice_date crosstab cannot test whether the swaps come from one vendor, because dates are nearly unique and every vendor shows 8–33% consistency. That test needs the swap cases counted per vendor. The swaps include both Halvorsen and Meridian, which weakens the one-vendor explanation.

*General form:* A minority of label cells can transpose day and month relative to an unambiguous day-first printed date while the extractor parses consistently. To test whether such swaps cluster on one source, count the error cases per source key. A key-to-value crosstab is uninformative when values are unique per case. If the swaps do not cluster, treat them as label noise.

- used in 2 experiments, 0 passed the gate
- shown 4 times, opened 1 times
- check `support_rate`: 70% of labels are unexplained (claim: >= 60%)
- evidence: E-0004, E-0006, E-0007

### K-0011 · candidate

**Applies when:** You are deciding whether the remaining po_number errors can be fixed by any edit, or whether they are label problems.

43 of 46 non-empty po_number labels are PO-#####. In 3 of the 8 stable errors (c0023, c0107, c0112) the label is the AC- customer-account number, while the extractor returned and cited a printed PO-number. Treat these as wrong labels. In 4 more errors (c0021, c0024, c0043, c0111) the label PO is printed nowhere, and the vendor crosstab gives 11–50% consistency per vendor, so no mapping can recover them. Only c0074, a PO that appears only in an email and came back empty, is a real extraction miss, which puts the field's ceiling at about 1 cell.

*General form:* When an identifier field's labels follow one prefix pattern above 90%, the off-pattern labels that equal a different printed identifier are labelling slips, not a rule to learn. A per-document identifier that is missing from the documents and inconsistent per entity cannot be recovered by any edit. Subtract both groups before estimating what a field can still gain.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `label_regex`: 43 of 46 labels match (93%, need 90%)
- evidence: E-0012

## Which fixes work

### K-0004 · candidate

**Applies when:** a field's errors are mostly label_not_in_docs and the extractor correctly returns empty

(Transferred from another problem as a hypothesis; not yet verified here.) When labels are missing from the documents but predictable from a printed key, a learned mapping works. Pick the mode by whether the field is ever printed. Use the mapping unconditionally when the field is never printed, and only as a fallback when it sometimes is. Remove any instruction that tells the model to leave the field empty, since it competes with the mapping.

- used in 1 experiments, 1 passed the gate
- shown 9 times, opened 0 times
- transferred from problem `quotes` (K-0004)

### K-0006 · candidate

**Applies when:** A field is never printed in the documents, the extractor returns empty, and a printed field like the vendor name identifies the entity.

Use learn_mapping keyed on the printed name (when="always" for codes, "if_silent" for fields sometimes printed) and rewrite the card to say: printed value first, then memory, then a format-based fallback. (Written with E-0002: accepted, +67.0 cells.)

*General form:* When a label is absent from the documents but constant per visible entity, learn a mapping from the entity key and tell the card to prefer printed values, then the mapping, then a cheap heuristic.

- used in 0 experiments, 0 passed the gate
- shown 6 times, opened 0 times
- evidence: E-0002

### K-0007 · candidate

**Applies when:** The extractor copies the printed identifier correctly but the label drops or adds a prefix, and the crosstab by shape shows one key with 100% consistency while the others differ.

Write a keyed rule only for a key whose label shape is uniform, and leave the general card unchanged. In E-0003, Meridian (9 of 9 digits-only) got a keyed memory rule, which gained +6.5 cells with 0 broken against a prediction of 5. Ironbridge (2 of 3) was left out, and E-0011 kept it out. One Meridian cell, c0022, stays wrong on both repeats with the rule loaded, possibly because card step 2 says to copy the prefix as printed. The keyed rule therefore took most cells but not all, and this rests on one accepted experiment.

*General form:* When a format convention holds for one printed key and not the rest, put it in a keyed memory rule and not in the general instructions. Expect a residual cell or two where the general instruction still wins over the keyed note, and do not chase that residual with a new rule built on one case.

- used in 1 experiments, 0 passed the gate
- shown 9 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0003, E-0011

## How the trainer should work

### K-0005 · unverified

**Applies when:** You are stating a predicted number of fixed cells for an experiment whose diagnosis covers a whole error class.

The trainer's fix predictions ran 25.3 cells below the measured result on average over the 3 accepted experiments, E-0001 to E-0003. E-0001 alone measured +235.5. The predictions counted the inspected examples, not the whole error class the mechanism covered.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -25.3 cells over 3 experiments (claim <= -10.0)
- evidence: E-0001, E-0002, E-0003
- transferred from problem `quotes` (K-0005)

### K-0010 · candidate

**Applies when:** Your last note on a field says "next time, run X", and you are about to propose on that field again.

In round 2 the trainer filed three no_change proposals on payment_terms (E-0008, E-0009, E-0010) and two on invoice_date (E-0006, E-0007), each naming a deciding test it did not run. In round 3, after coaching against exactly this, E-0011 again filed without rerunning the crosstab its own note named. The threshold that note set (at least 4 Ironbridge cases) also exceeds Ironbridge's training population of 3 cases, so the test could never have passed. That makes 6 of 7 no_change experiments where the named test was not run.

*General form:* When a previous attempt names the test that would decide the question, run it first on the next attempt. Before writing such a test, confirm that the population can reach its threshold; a test that can never pass postpones the decision indefinitely. Re-filing a conclusion without its named test is the costliest failure in a loop where each attempt has a price.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `mapping`: 35 of 50 cases agree with their key's majority over 8 keys (70%, need 65%)
- evidence: E-0006, E-0007, E-0008, E-0009, E-0010, E-0011

