# Handbook: invoices-medium

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

10 live items, 0 retired.

## What we know about the data

### K-0001 · candidate

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) An identifier field that never appears in the documents can still be a deterministic function of a field that is always printed. Measure the key-to-label consistency before calling such cells underivable. Treat the rare disagreeing cells as label noise rather than a second rule.

- used in 2 experiments, 1 passed the gate
- shown 4 times, opened 0 times
- transferred from problem `quotes` (K-0001)

### K-0002 · unverified

**Applies when:** Several fields are often unprinted and you are deciding which of them to fill from a supplier-keyed mapping.

Agreement between vendor_name and the label is 88% for vendor_code and 92% for currency, but only 64% for payment_terms (Halvorsen 50%, Meridian 33%). The first two were fixed by a vendor mapping in E-0002. payment_terms was fixed instead by deriving it as the due-date minus invoice-date gap, which fixed 14 cells. Measure agreement per field before choosing a mapping.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- check `mapping`: 52 of 59 cases agree with their key's majority over 8 keys (88%, need 80%)
- evidence: E-0002
- transferred from problem `quotes` (K-0002)

### K-0003 · candidate

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) Labels often use one canonical format that differs from how the documents print the value. Most early errors are then format errors, not finding errors. Check the label shapes first, along with the conventions for ranges, units and revisions, before diagnosing anything as a reading problem.

- used in 1 experiments, 1 passed the gate
- shown 3 times, opened 0 times
- transferred from problem `quotes` (K-0003)

### K-0008 · candidate

**Applies when:** You see invoice_date errors where the label and the extractor's date differ only by having day and month exchanged.

6 of the 11 stable invoice_date errors are day/month exchanges. In all 5 that were checked (c0045, c0095, c0074, c0063, c0111), the extractor's reading agrees with due_date minus the NETnn terms, or with the email's Sent date, and the label does not. No vendor or print format separates the swapped labels: Halvorsen's c0009 is labelled day-first, so a Halvorsen month-first rule fits 2 of 3. Treat these labels as injected swaps, not as a convention to learn.

*General form:* When date labels differ from correctly read prints only by a day/month exchange, and no visible key such as the sender or the print format separates them, they are corrupted labels and not a convention. Fitting them breaks correct cells.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 70% of labels are unexplained (claim: >= 60%)
- evidence: E-0004

### K-0009 · candidate

**Applies when:** You are choosing payment_terms as the next field to fix.

85% of payment_terms labels are unexplained by the documents, and all 8 remaining stable errors carry the label_not_in_docs hint. In E-0005, code found 0 cells a fix could turn right among the 6 open notes. What remains after the E-0002 mapping is label residue, not something the extractor misses.

*General form:* Once a keyed mapping has absorbed a field's predictable defaults, the remaining errors that are not printed in the documents are usually residue in the labels. Move on rather than write exceptions for them.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 85% of labels are unexplained (claim: >= 80%)
- evidence: E-0005, E-0002

## Which fixes work

### K-0004 · candidate

**Applies when:** A field's errors are mostly label_not_in_docs, the extractor correctly returns empty, and a printed key predicts the label.

Verified once here: in E-0002 a mapping keyed on vendor_name, needing at least 2 agreeing cases per key, gained +50 cells on vendor_code and +13 on currency, with 1 cell broken. That is a single accepted experiment (1 of 1), so the success rate is not yet established.

- used in 1 experiments, 1 passed the gate
- shown 4 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0002
- transferred from problem `quotes` (K-0004)

### K-0006 · candidate

**Applies when:** A field is never printed, the extractor returns empty, and you plan both a mapping and a card rewrite in the same experiment.

E-0002 applied the vendor_name mapping and removed the card's "return empty" line in one experiment. Both were accepted together, so nothing has measured whether the card rewrite was needed. For payment_terms, a rule computing the due-date minus invoice-date gap fixed 14 cells. Evidence is 1 experiment.

*General form:* When a label is absent but determined by a visible key, a mapping fixes it. When the label is computable from other printed values, a derivation rule fixes it. If a card instruction to return empty is removed in the same change, its contribution is unmeasured until it is tested alone.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0002

### K-0007 · candidate

**Applies when:** An identifier is copied correctly but the labels drop or add an affix for some suppliers and not for others.

In E-0003, rules keyed on vendor_name for Meridian (9 of 9 cases without the prefix) and Ironbridge (2 of 3) removed the INV- prefix. It fixed 9 cells and broke 1 cell in another field (po_number). The Ironbridge key rests on 3 cases, one of which disagrees, so its unseen behaviour is the open risk.

*General form:* When a label convention holds for some key values and not others, write per-key rules only for the keys with strong, unanimous or near-unanimous support, and keep the global default for the rest. Keys resting on 3 or fewer cases are hypotheses; watch them on unseen cases.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- evidence: E-0003

## How the trainer should work

### K-0005 · unverified

**Applies when:** You are writing the predicted-fixed number for an experiment whose diagnosis names one mechanism for a whole error class.

Verified here on 3 of 3 experiments: the trainer under-predicted every time, and predicted minus measured averaged −46.3 cells. In E-0002 it predicted 26 fixed. That is roughly the 29 cases it inspected, while the class held 71 label_not_in_docs cells, and 78 were fixed. Predict from the size of the hinted class minus the suspect labels, not from the number of cases read.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -46.3 cells over 3 experiments (claim <= -10.0)
- evidence: E-0001, E-0002, E-0003
- transferred from problem `quotes` (K-0005)

### K-0010 · note

**Applies when:** You are about to declare a field closed because its errors are suspect labels.

In E-0004 the trainer closed invoice_date after writing notes on 6 of its 11 stable errors. The 5 left unread include a `reading` hint (c0024), another swap (c0078) and three large date differences (c0033, c0046, c0101). Four notes also recorded fix = "memory" while the experiment proposed no edit. That left the notes inconsistent with the decision.

*General form:* Before closing a field as label noise, account for every stable error the code lists, not only a sample. Keep each note's proposed fix consistent with the decision actually taken.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- evidence: E-0004

