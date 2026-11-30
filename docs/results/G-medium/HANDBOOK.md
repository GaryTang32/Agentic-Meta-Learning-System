# Handbook: invoices-medium

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

10 live items, 1 retired.

## What we know about the data

### K-0001 · unverified

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) An identifier field that never appears in the documents can still be a deterministic function of a field that is always printed. Measure the key-to-label consistency before calling such cells underivable. Treat the rare disagreeing cells as label noise rather than a second rule.

- used in 0 experiments, 0 passed the gate
- shown 8 times, opened 0 times
- transferred from problem `quotes` (K-0001)

### K-0002 · unverified

**Applies when:** You are deciding whether an often-unprinted field is a per-supplier default that a mapping can supply.

On unexplained cases, vendor_name predicts vendor_code with 88% consistency (52 of 59 cases over 8 keys), so a mapping works for vendor_code. Vendor_name predicts payment_terms with only 33% to 86% consistency per vendor (for example Meridian 3 of 9, Halvorsen 6 of 12). It does not predict due_date on unexplained cases either, at 8% to 50%. A vendor mapping would misfire on those two fields, so measure each field separately before reusing a key.

- used in 1 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- check `mapping`: 52 of 59 cases agree with their key's majority over 8 keys (88%, need 85%)
- evidence: E-0002, E-0005
- transferred from problem `quotes` (K-0002)

### K-0003 · candidate

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) Labels often use one canonical format that differs from how the documents print the value. Most early errors are then format errors, not finding errors. Check the label shapes first, along with the conventions for ranges, units and revisions, before diagnosing anything as a reading problem.

- used in 1 experiments, 1 passed the gate
- shown 6 times, opened 0 times
- transferred from problem `quotes` (K-0003)

### K-0009 · candidate

**Applies when:** You are deciding whether the remaining invoice_date errors can be fixed by a date-format rule.

7 of the 11 stable invoice_date errors are exact day–month swaps of the extractor's value: c0024, c0045, c0063, c0074, c0078, c0095 and c0111. They occur in slash, dotted and spelled-month dates, and the label swaps in both directions. In c0111 the document prints "6 May 2026" and the label is 2026-06-05, so the swap is in the labels, not in how the extractor reads the dates. Treat these cells as label noise; no format rule can fix them without breaking correct cells such as c0009.

*General form:* When many residual date errors are the extractor's value with day and month exchanged, check whether the exchange also appears where the printed date cannot be misread (month spelled out) and in both directions. If it does, the labels are noisy, and a format rule will only trade correct cells for wrong ones.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 70% of labels are unexplained (claim: >= 60%)
- evidence: E-0005, E-0006

## What we know about the extractor

### K-0008 · candidate

**Applies when:** A label is a difference between two printed values, such as a day gap between two dates, and you are choosing between a card procedure and a tool.

In E-0002, the trainer doubted whether the small extractor could compute the gap between the due date and the invoice date from a numbered card procedure, and wrote it as a card procedure anyway, with no tool. Measured: payment_terms gained 13 cells with 0 broken. The trainer had counted only 5 usable cases. This rests on one trial and was measured together with other edits.

*General form:* A small extractor can perform simple arithmetic between two values it extracts, such as a day difference, when a card gives it a numbered procedure. Try the card procedure before building a tool, and limit the expected gain by how many cases have both source values already correct.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0002

## Which fixes work

### K-0004 · candidate

**Applies when:** A field's errors are mostly label_not_in_docs, the extractor correctly returns empty, and a printed field repeats across cases.

A vendor_name-keyed mapping fixed unprinted vendor_code in E-0002, where vendor_code gained 50 cells with 0 broken. The same experiment used an if_silent mapping for currency, which is sometimes printed, and currency gained 17. Use mode "always" when the field is never printed and "if_silent" when it is sometimes printed. This rests on one accepted trial.

- used in 2 experiments, 1 passed the gate
- shown 8 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0002
- transferred from problem `quotes` (K-0004)

### K-0007 · candidate

**Applies when:** An identifier field has one vendor that records it bare while others keep a prefix, and some errors are lookalike letters inside the digits.

Check the shape crosstab by vendor, write a keyed rule only for the vendor with 100% consistency, widen the letter-to-digit step in the card, and doc_search unsupported labels before dismissing them. (Written with E-0003: accepted, +13.0 cells.)

*General form:* When a convention holds for one key only, write a keyed rule for that key and leave the card default for the rest; before calling a label noise, search every document for its value.

- used in 0 experiments, 0 passed the gate
- shown 5 times, opened 0 times
- evidence: E-0003

## How to generalise

### K-0010 · candidate

**Applies when:** You are about to label one residual error a one-off with its own cause and leave it out of a pattern you have already found.

In E-0006 the trainer gave c0111 its own cause ("label equals due date"). Its label is in fact the extractor's value with day and month swapped, the same transformation as 6 other residuals. Comparing every residual against the dominant transformation first would have put 7 of 11 cells under one explanation, and the unambiguous c0111 is the case that shows that explanation is label noise.

*General form:* Before giving a residual error its own cause, test whether the label is the model's output under the transformation shared by the other residuals. The one case where that transformation cannot come from misreading is often the case that settles whether the pattern is a convention or noise.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 70% of labels are unexplained (claim: >= 60%)
- evidence: E-0006

## How the trainer should work

### K-0005 · unverified

**Applies when:** You are writing predicted fixed cells for an edit whose diagnosis covers a whole error class.

Over E-0001 to E-0003, predicted fixed cells were 70, 25 and 7 against measured 200, 79 and 13, a mean bias of −63 cells. All three forecasts counted the inspected examples instead of the class. Forecast the size of the class minus the labels you judge suspect.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -63.3 cells over 3 experiments (claim <= -10.0)
- evidence: E-0001, E-0002, E-0003
- transferred from problem `quotes` (K-0005)

### K-0011 · candidate

**Applies when:** You are declaring a field at its ceiling from the error list you can see.

In round 2 the trainer closed invoice_date from 6 of 40 cells and payment_terms from 4 of 38. The brief listed 11 of 60 and 8 of 56. The ceiling verdicts therefore rested on about half the stable errors, and the visible half led to one misdiagnosis (c0111). Four of the last five experiments, E-0004 and E-0006 to E-0008, ended in no_change with no edits.

*General form:* A no-edit verdict made on a subset of a field's errors cannot be checked against the full set. Reconcile your count with the run's reported count, and say which cases you did not see, before closing a field.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 85% of labels are unexplained (claim: >= 50%)
- evidence: E-0006, E-0007, E-0008

## Retired (kept so a failed idea is not re-learned)

- K-0006 (fixing): Add a keyed mapping and a card step to copy it. For derived fields, first count the cases where the source fields are already …[truncated] — *Its mapping half duplicates K-0004, which is now backed by E-0002 with a check. Its derived-field half is now covered by the extractor item on card arithmetic, which has measured gain. Keeping K-0006 would split one lesson across two items.*

