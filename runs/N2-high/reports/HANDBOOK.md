# Handbook: invoices-high

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

12 live items, 0 retired.

## What we know about the data

### K-0001 · candidate

**Applies when:** A field is never printed in the documents, and a crosstab of a reliably read field against it shows 75% consistency or more. If consistency is lower, this item does not apply.

vendor_code is never printed in the documents. After E-0002 and E-0004, 53 of its 60 labels are explained by a mapping from vendor_name, and stable errors fell to 7. The remaining 7 do not follow the vendor's usual code, so they are suspect labels and need no exceptions.

- used in 1 experiments, 1 passed the gate, found false 1 time(s) (E-0010)
- shown 10 times, opened 0 times
- check `mapping`: 46 of 58 cases agree with their key's majority over 8 keys (79%, need 75%)
- evidence: E-0002, E-0004, E-0010
- transferred from problem `quotes` (K-0001)

### K-0002 · unverified

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) Fields that are often unprinted can be supplier-level defaults, but the strength of the default differs a lot between fields. Measure consistency per field on the unprinted cases only. Do not assume one supplier-default story fits every silent field equally well.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- transferred from problem `quotes` (K-0002)

### K-0003 · candidate

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) Labels often use one canonical format that differs from how the documents print the value. Most early errors are then format errors, not finding errors. Check the label shapes first, along with the conventions for ranges, units and revisions, before diagnosing anything as a reading problem.

- used in 1 experiments, 1 passed the gate
- shown 7 times, opened 0 times
- transferred from problem `quotes` (K-0003)

### K-0010 · candidate

**Applies when:** Currency is not printed on a case and you must decide whether to return empty.

About 37 of 60 currency labels have no printed source, yet after E-0002 currency has 0 stable errors out of 49. The labels follow the number format and the issuer's country (for example, c0045: a Norwegian company printing 1.234,56 is labelled EUR). Rival explanation: the currency is set per vendor. A vendor-keyed account would predict the same labels whenever the vendor's country and format agree, so the two have not been separated.

*General form:* An unprinted currency can be inferred from the number formatting and the issuer's address, and doing so removed all errors on the field. Check whether a per-vendor default explains the labels equally well before choosing between the two.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `support_rate`: 62% of labels are unexplained (claim: >= 50%)
- evidence: E-0002

### K-0011 · candidate

**Applies when:** You are looking at invoice_date or due_date errors where the label and the extractor's output share the same digits in a different order.

12 of the 29 stable invoice_date errors are an exact day/month swap of the extractor's reading: c0007, c0009, c0012, c0024, c0033, c0037, c0045, c0048, c0068, c0078, c0101, c0111. Every one is ambiguous, with both parts 12 or less. The swap runs both ways: in slashed dates (c0007, c0068) the label reads day-first, and in a dotted date (c0101) the label reads month-first. In all six cases the trainer checked, invoice date plus terms equals the printed due date only under the extractor's reading, so these labels are suspect. No format flip can fix them. This rests on diagnosis in E-0008 and three transcripts, not on a gate run.

*General form:* When many errors are exact day/month swaps of ambiguous dates and the swap goes in both directions across printed formats, the labels were produced by an inconsistent reading, and no single date-order rule will gain cells. Decide which side is right with arithmetic inside the document, such as date plus terms against the printed due date. Only revisit if the swap direction follows a key, consistently across at least three cases including correct ones.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 63% of labels are unexplained (claim: >= 55%)
- evidence: E-0006, E-0008

## Which fixes work

### K-0004 · candidate

**Applies when:** a field's errors are mostly label_not_in_docs and the extractor correctly returns empty

(Transferred from another problem as a hypothesis; not yet verified here.) When labels are missing from the documents but predictable from a printed key, a learned mapping works. Pick the mode by whether the field is ever printed. Use the mapping unconditionally when the field is never printed, and only as a fallback when it sometimes is. Remove any instruction that tells the model to leave the field empty, since it competes with the mapping.

- used in 1 experiments, 1 passed the gate
- shown 8 times, opened 0 times
- transferred from problem `quotes` (K-0004)

### K-0006 · candidate

**Applies when:** A field is rarely printed in the documents, and a crosstab shows its labels follow a visible key at 75% consistency or more.

Measure the cue-to-label consistency with crosstab before building anything. Use a learned mapping for high-consistency name keys (vendor_code, E-0002 and E-0004, accepted). Use a card procedure with a printed-first order for cues the documents compute. po_number is a counterexample. Per-vendor consistency is 11–50% on vendors with three or more cases, and same-vendor pairs c0061/c0071 and c0093/c0095 carry different labels (E-0010). Unprinted PO labels are therefore not derivable from vendor, and a mapping would fit noise.

*General form:* When labels are absent from the documents, look for a visible cue that predicts them. Encode it as a mapping only if the key's consistency is high, or as an ordered fallback procedure if the cue is a calculation. Per-transaction identifiers usually fail the consistency test even when supplier-level fields pass it.

- used in 2 experiments, 2 passed the gate, found false 1 time(s) (E-0010)
- shown 8 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 50% over at least 1)
- evidence: E-0002, E-0004, E-0010

### K-0007 · candidate

**Applies when:** An identifier field is extracted correctly but the label drops or keeps a prefix, and the crosstab on label shape shows one vendor is mostly one shape.

Write a rule-type memory entry for that vendor only. Use a post tool for deterministic OCR letter-to-digit repairs. (Written with E-0003: accepted, +14.0 cells.)

*General form:* When a format convention holds for one key and is mixed for the others, key the rule on that key only and leave the card default for everyone else. Put mechanical character repairs in a tool.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- evidence: E-0003

### K-0008 · candidate

**Applies when:** Memory entries for a field load on a case, yet the extractor still returns empty or ignores them.

When the vendor_code card said "return empty unless printed", the extractor ignored a loaded memory value (c0039, N-0061). Rewriting the card as "printed value, then memory value, then empty" and adding a name-standardising pre tool fixed 31 cells and broke 1 (E-0004). The rule-plus-memory approach passed the gate in 2 of 2 experiments on errors where the label is not in the documents.

*General form:* When a card's default answer competes with a value supplied by memory, this extractor follows the card. Order the sources explicitly in the card and name memory as one step of that order. Normalise key variants first so the memory loads at all. The two parts were changed together, so their separate effects are not measured.

- used in 0 experiments, 0 passed the gate
- shown 5 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0002, E-0004

## How to generalise

### K-0009 · candidate

**Applies when:** One explanation covers most labels of a field, and the remaining errors are labels that contradict it or have no visible source.

For net_amount, tax_amount and gross_amount, one explanation covers the large majority of labels: the printed amount, normalised. For example, 54 of 60 net_amount labels are explained this way. The remaining errors are labels that disagree with each other (gross given where net is expected, and the reverse) or that imply a VAT rate no document states (c0095). The trainer proposed no edits (E-0005), and code then marked 22 cells of these fields conflicting and 4 unsupported.

*General form:* When one explanation covers 90% of a field's labels, the residue is usually label noise. Proposing no edit is then the correct result and costs no budget. A rule that fits the residue is likely to break cases the main explanation already gets right. Go back to the field only if one key cleanly separates the residue.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `support_rate`: 90% of labels are normalised (claim: >= 85%)
- evidence: E-0005

## How the trainer should work

### K-0005 · unverified

**Applies when:** You are about to state how many cells an experiment will fix, and you have inspected only a few of the errors it targets.

The trainer predicted fewer fixed cells than measured in 4 of 4 experiments this round, by 38 cells on average: 45 vs 167, 25 vs 27, 7 vs 14 and 10 vs 31. Without the bootstrap the shortfall is still about 10 cells. The biggest misses came when it predicted only the inspected examples, although its own diagnosis named one mechanism behind the whole error class.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -38.0 cells over 4 experiments (claim <= -5.0)
- evidence: E-0001, E-0002, E-0003, E-0004
- transferred from problem `quotes` (K-0005)

### K-0012 · candidate

**Applies when:** A field you are about to target already had an experiment end with "no edits: the remaining errors are labels not in the documents".

In round 2 the trainer targeted invoice_date and due_date four times in a row (E-0006 to E-0009). Each attempt reached the same no-edit verdict, and the bundle stayed at 86.1% clean. due_date labels are 90% unexplained, which already marked it as near its ceiling before the first attempt. Re-diagnosing a field without any new evidence used most of the round's steps and produced zero runs.

*General form:* Once a field has been diagnosed as having no document-visible cause left, re-targeting it without a new piece of evidence (a new key, a new crosstab, a new tool) repeats the same verdict. Record the ceiling and move to the next field that has not yet been diagnosed.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 90% of labels are unexplained (claim: >= 80%)
- evidence: E-0006, E-0007, E-0008, E-0009

