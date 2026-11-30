# Handbook: invoices-low

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

10 live items, 0 retired.

## What we know about the data

### K-0001 · candidate

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) An identifier field that never appears in the documents can still be a deterministic function of a field that is always printed. Measure the key-to-label consistency before calling such cells underivable. Treat the rare disagreeing cells as label noise rather than a second rule.

- used in 1 experiments, 1 passed the gate
- shown 5 times, opened 0 times
- transferred from problem `quotes` (K-0001)

### K-0002 · unverified

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) Fields that are often unprinted can be supplier-level defaults, but the strength of the default differs a lot between fields. Measure consistency per field on the unprinted cases only. Do not assume one supplier-default story fits every silent field equally well.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- transferred from problem `quotes` (K-0002)

### K-0003 · unverified

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) Labels often use one canonical format that differs from how the documents print the value. Most early errors are then format errors, not finding errors. Check the label shapes first, along with the conventions for ranges, units and revisions, before diagnosing anything as a reading problem.

- used in 0 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- transferred from problem `quotes` (K-0003)

### K-0009 · candidate

**Applies when:** Considering a fix for total_quantity, or seeing its labels classed as unexplained.

58 of 60 total_quantity labels are never printed as a single value, yet the field has 0 stable errors under v003. The label is a derived sum of line-item quantities, and the extractor computes it correctly. "Unexplained" support here does not mean the label is unreachable.

*General form:* A field can be labelled with a value computed from several printed values rather than copied. Low direct support then reflects aggregation, not missing information. Check the error count before treating such a field as unfixable or adding a mapping.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 97% of labels are unexplained (claim: >= 90%)
- evidence: E-0001

## Which fixes work

### K-0004 · candidate

**Applies when:** a field's errors are mostly label_not_in_docs and the extractor correctly returns empty

(Transferred from another problem as a hypothesis; not yet verified here.) When labels are missing from the documents but predictable from a printed key, a learned mapping works. Pick the mode by whether the field is ever printed. Use the mapping unconditionally when the field is never printed, and only as a fallback when it sometimes is. Remove any instruction that tells the model to leave the field empty, since it competes with the mapping.

- used in 1 experiments, 1 passed the gate
- shown 5 times, opened 0 times
- transferred from problem `quotes` (K-0004)

### K-0006 · candidate

**Applies when:** A field's errors are mostly label_not_in_docs, the extractor returns empty, and a supplier identity is always printed.

vendor_code is never printed (57/57 cells are mapped) and is fully determined by vendor_name. currency is printed in about half the cases and is a vendor default otherwise. A vendor_name mapping (always for vendor_code, if_silent for currency), plus a card order of printed value, then memory, then empty, fixed 71 cells with 0 broken in E-0002. Country and number format are not reliable: a Norway-addressed supplier is labelled EUR (c0009).

*General form:* When a label is absent from the documents but constant per printed entity, a learned key-to-label mapping fixes the whole error class in one step. Use the always mode for fields that are never printed and the if-silent mode for fields that are sometimes printed. Heuristic inference from geography or formatting is contradicted by real labels and should not replace the mapping.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- check `mapping`: 58 of 60 cases agree with their key's majority over 8 keys (97%, need 90%)
- evidence: E-0002

### K-0007 · candidate

**Applies when:** An identifier's label sometimes matches the printed form and sometimes drops a prefix, and a global strip/keep rule would break the currently correct cells.

The invoice_number prefix convention is per vendor. Meridian Fasteners GmbH labels are digits-only (9/9), and other vendors keep INV-. One keyed memory entry fixed 9 cells with 0 broken (E-0004). The trainer first stalled (E-0003, no edits) because it looked only at error cells, not at how correct cells were labelled.

*General form:* When a label's format diverges from the printed value in only some cases, cross-tabulate the label shape against a visible entity key before writing a normalisation. If one entity owns the divergent shape, a rule keyed on it fixes the errors without touching other entities. A global rule inferred from error cells alone would break the correct ones.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0003, E-0004

### K-0010 · candidate

**Applies when:** A field's remaining errors are all label_not_in_docs or conflicting cells after a mapping or format fix has already cleared the bulk.

After v003, most fields' residual errors are 0 to 2 cells, and their hints are label_not_in_docs. Code has marked 5 po_number cells unsupported this round. In E-0005 the trainer proposed no edits for po_number on these grounds, which is the correct call. The residual is suspect labels, not a bundle defect.

*General form:* Once one explanation covers nearly all of a field's cases, the remaining unsupported cells are suspect labels. Writing exceptions to fit them risks overfitting. Declining to edit is a valid outcome and costs nothing.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0005, E-0002

## How the trainer should work

### K-0005 · unverified

**Applies when:** stating a predicted number of fixed cells for an experiment

(Transferred from another problem as a hypothesis; not yet verified here.) When the diagnosis says one mechanism explains a whole error class, predict the whole class minus the suspect labels. Do not predict only the examples inspected. Persistent under-prediction means the diagnosis was more complete than the forecast admitted.

- used in 0 experiments, 0 passed the gate
- shown 5 times, opened 0 times
- transferred from problem `quotes` (K-0005)

### K-0008 · candidate

**Applies when:** Stating a predicted fixed-cell count for a fix whose diagnosis says one mechanism explains a whole error class.

In both accepted targeted fixes this round, the prediction counted only the inspected examples. Measured gains exceeded predictions: 35 predicted vs 71 measured (E-0002), and 7 vs 9 (E-0004). The mean bias is −19 over 2 trials. That is thin, but both trials point the same way.

*General form:* When a diagnosis attributes an error class to a single mechanism, predict the size of the whole class minus suspected bad labels, not the number of cases inspected. Under-prediction that is consistent in direction is a sign of scoping the prediction to the sample instead of the mechanism.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -19.0 cells over 2 experiments (claim <= -5.0)
- evidence: E-0002, E-0004

