# Handbook: invoices-low

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

9 live items, 0 retired.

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
- shown 3 times, opened 0 times
- transferred from problem `quotes` (K-0002)

### K-0003 · unverified

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) Labels often use one canonical format that differs from how the documents print the value. Most early errors are then format errors, not finding errors. Check the label shapes first, along with the conventions for ranges, units and revisions, before diagnosing anything as a reading problem.

- used in 0 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- transferred from problem `quotes` (K-0003)

### K-0008 · candidate

**Applies when:** Writing or testing any invoice_number rule, or wondering why exact copies of the printed number are marked wrong.

The documents always print the invoice number as "INV-NNNNN". 49 of 60 labels keep that form. The other 11 labels are bare digits, and they are exactly the 9 Meridian Fasteners GmbH cases plus the 2 Ironbridge Castings plc cases (for example c0013, c0080, c0107, c0016, c0111). The convention is per vendor, not global. The 2 remaining errors are single-case label oddities: c0037, where "2049O" is printed with a letter O and the label is "20490", and c0023, where the label matches neither printed number. Do not write rules for them.

*General form:* A format convention in the labels can depend on which party issued the document. A minority of labels may drop a decoration that the documents always print. Before choosing between "keep" and "strip", tabulate label shape against the issuing party.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `label_regex`: 11 of 60 labels match (18%, need 15%)
- evidence: E-0003, E-0004

## Which fixes work

### K-0004 · candidate

**Applies when:** a field's errors are mostly label_not_in_docs and the extractor correctly returns empty

(Transferred from another problem as a hypothesis; not yet verified here.) When labels are missing from the documents but predictable from a printed key, a learned mapping works. Pick the mode by whether the field is ever printed. Use the mapping unconditionally when the field is never printed, and only as a fallback when it sometimes is. Remove any instruction that tells the model to leave the field empty, since it competes with the mapping.

- used in 1 experiments, 1 passed the gate
- shown 5 times, opened 0 times
- transferred from problem `quotes` (K-0004)

### K-0006 · candidate

**Applies when:** A field's labels are never printed, but a printed vendor name or a visible pair of dates determines them.

Use learn_mapping keyed on the printed vendor name for vendor-level constants. Write a numbered subtraction procedure in the card for values derived from dates. Put country-from-address rules before language and number-style cues. (Written with E-0002: accepted, +79.0 cells.)

*General form:* When a label is missing from the documents, ask whether a printed key or a computation from printed values produces it. Use a mapping for the first and a numbered procedure or tool for the second.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- check `mapping`: 58 of 60 cases agree with their key's majority over 8 keys (97%, need 90%)
- evidence: E-0002

### K-0007 · failed

**Applies when:** The extractor's output equals the label plus a fixed prefix in every error case, and you are considering a global strip rule or post tool.

FAILED (1 trial). In E-0003 a global card rule plus a post tool stripped "INV-" from every case. It fixed 11 cells and broke 47, because 49 of 60 labels keep the prefix. All 8 errors the trainer inspected showed the pattern, but the error list does not show the cases where the prefix is correct. Do not apply a decoration strip globally without measuring the label shape over all cases.

*General form:* A deterministic post-processing tool applies to every case. When the pattern was inferred from error cases alone, it can break far more cells than it fixes. Measure the share of all labels with the target shape. Apply the transformation only where that share is near 100% or where a key predicts it.

- used in 1 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `experiments`: 0 of 1 matching experiments passed the gate (0%; claim <= 0% over at least 1)
- evidence: E-0003

## How the trainer should work

### K-0005 · unverified

**Applies when:** stating a predicted number of fixed cells for an experiment

(Transferred from another problem as a hypothesis; not yet verified here.) When the diagnosis says one mechanism explains a whole error class, predict the whole class minus the suspect labels. Do not predict only the examples inspected. Persistent under-prediction means the diagnosis was more complete than the forecast admitted.

- used in 0 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- transferred from problem `quotes` (K-0005)

### K-0009 · candidate

**Applies when:** Filling in predicted fixed and broken counts for a proposal.

Over 3 measured experiments, predicted fixes were 35 cells below measured fixes on average. E-0001 was 150 predicted against 211 measured, and E-0002 was 35 against 79. The broken count is the bigger miss: E-0003 predicted 0 broken and measured 47. The trainer under-predicts fixes on broad format fixes and does not estimate breakage on cases outside the error list.

*General form:* Predict breakage explicitly. Count how many currently correct cases the change touches and how many of those would change value. Do not write zero by default. When a single mechanism covers an error class, predict the whole class rather than only the inspected examples.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -35.0 cells over 3 experiments (claim <= -10.0)
- evidence: E-0001, E-0002, E-0003

