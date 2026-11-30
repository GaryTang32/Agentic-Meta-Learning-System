# Handbook: invoices-high

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

15 live items, 2 retired.

## What we know about the data

### K-0002 · unverified

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) Fields that are often unprinted can be supplier-level defaults, but the strength of the default differs a lot between fields. Measure consistency per field on the unprinted cases only. Do not assume one supplier-default story fits every silent field equally well.

- used in 0 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- transferred from problem `quotes` (K-0002)

### K-0003 · candidate

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) Labels often use one canonical format that differs from how the documents print the value. Most early errors are then format errors, not finding errors. Check the label shapes first, along with the conventions for ranges, units and revisions, before diagnosing anything as a reading problem.

- used in 1 experiments, 1 passed the gate
- shown 7 times, opened 0 times
- transferred from problem `quotes` (K-0003)

### K-0008 · candidate

**Applies when:** You are deciding which vendor-keyed fields to map and how to treat the cells that disagree with the vendor's usual value

The vendor_name→vendor_code mapping holds in 48 of 60 cells (80%). Per vendor it ranges from 60% (Quillon, n=5) to 88% (Orchard, n=8). The off-majority labels are almost always another vendor's code, such as V-22537 or V-69742, which looks like labels swapped between cases rather than a second rule. For currency, the vendor default holds strongly for Meridian (10/10) and Halvorsen (9/9) but weakly for Orchard (62%) and Brightwater (75%). Map currency only for the strong vendors.

*General form:* A party-keyed constant can carry about 20% off-majority labels that turn out to be other parties' values, a sign of swapped labels rather than a sub-rule. How strong a party default is differs a lot from field to field, so gate each mapping entry on that party's own consistency.

- used in 1 experiments, 1 passed the gate
- shown 1 times, opened 0 times
- check `mapping`: 46 of 58 cases agree with their key's majority over 8 keys (79%, need 75%)
- evidence: E-0002, E-0005

### K-0009 · candidate

**Applies when:** You are considering a rule or tool that adds or strips the INV- prefix on invoice numbers

48 of 60 invoice_number labels have the shape INV-99999 and 12 are bare digits. The documents print the prefix in both groups (N-0021, c0029), and no visible cue separates them. Stripping or adding the prefix would trade one group's cells for the other's. These roughly 12 cells are a label inconsistency, not something the extractor can fix.

*General form:* When a minority of labels drop an affix that the documents print, and nothing visible predicts which labels drop it, keep the majority form. Count the minority as the error floor, and do not write a transform for it.

- used in 2 experiments, 1 passed the gate
- shown 9 times, opened 0 times
- check `label_regex`: 48 of 60 labels match (80%, need 75%)
- evidence: E-0003

### K-0013 · candidate

**Applies when:** You are considering any edit to invoice_date, or deciding whether its 29 stable errors are reachable.

38 of 60 invoice_date labels are not explained by the documents, and 20 of the 29 errors carry the hint label_not_in_docs. The trainer counted 6 underivable labels, 5 day/month swaps going both ways, and 2 email-only cases (notes N-0064, N-0067, N-0070, N-0061). The rival explanation, a per-vendor date-order convention, has not been tested. A vendor_name crosstab on the swapped cells with a majority of 75% or more would show the swaps are fixable, not noise.

*General form:* When a date field's errors swap day and month in both directions and other dates in the same case support the extracted value, treat the errors as label noise. Before ruling out a source-level convention, measure it.

- used in 0 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- check `support_rate`: 63% of labels are unexplained (claim: >= 50%)
- evidence: E-0006, E-0009

### K-0015 · candidate

**Applies when:** You are about to choose due_date, po_number or net_amount for another fix step.

The residual errors of these three fields have no printed cue. due_date: payment_terms predicts the label in 5 of 60 cases (8%), and some labels come before the invoice date (c0022) (E-0011). po_number: vendor_name predicts the unexplained labels in 12 of 19 cases (63%) (E-0013). net_amount: 4 of 54 cells hold the gross total with nothing visible separating them from the 50 correct ones (E-0014). Rival explanation: an unprobed key such as document layout. Ruling it in would need a shared layout feature across the failing cells, and none was found.

*General form:* After the main conventions are captured, the remaining errors of several fields can be labels with no printed cue and no predictive key, even when date arithmetic or a key mapping is tried. Measure this once per field, then treat those fields as at their ceiling rather than revisiting them.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 90% of labels are unexplained (claim: >= 80%)
- evidence: E-0011, E-0013, E-0014

## Which fixes work

### K-0004 · candidate

**Applies when:** A field's stable errors are mostly label_not_in_docs and you are deciding whether a memory mapping from a printed key can recover them.

2 of 2 mapping experiments were accepted where the per-key majority was strong. vendor_name→vendor_code gave +51 (E-0002) and vendor_name→currency in if_silent mode gave +12.5 (E-0005). Where the crosstab was weak, the trainer correctly proposed no mapping: vendor_name→po_number among unexplained cells agrees in 12 of 19 (63%) (E-0013). A printed field with no predictive key (vendor_name, E-0004) is outside this item. The threshold rests on 2 accepts and 2 correct refusals. A mapping accepted at a crosstab below 70% would disprove it.

- used in 4 experiments, 3 passed the gate, found false 1 time(s) (E-0004)
- shown 12 times, opened 0 times
- check `mapping`: 46 of 58 cases agree with their key's majority over 8 keys (79%, need 75%)
- evidence: E-0002, E-0005, E-0004, E-0013
- transferred from problem `quotes` (K-0004)

### K-0007 · candidate

**Applies when:** A terms-like field is empty because no terms text is printed, but its labels might be computed from other printed fields

In E-0005, a numbered card procedure for payment_terms (due date minus invoice date, rounded to the NETxx form) fixed 14 cells with 0 broken. It held in 7 of 8 date cases. The procedure named the date formats and covered dates sitting in different documents. A post tool was rejected because it cannot see the dates. The two contradicting cells (c0045, c0064) were left alone as suspect labels.

*General form:* When an unprinted field equals arithmetic on other printed fields, write the computation as a numbered card procedure rather than a post tool, because a post tool sees only the field's own value. Use a key-based default only for what the computation leaves unexplained.

- used in 0 experiments, 0 passed the gate
- shown 7 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0005

### K-0010 · candidate

**Applies when:** An identifier field has errors where the extractor copied a lookalike letter inside a digit run, mixed with labels that drop a prefix with no visible cue.

Fix only the deterministic letter-to-digit cells with a post tool that fires only when every character becomes a digit. Leave the prefix variation alone after a crosstab shows no consistent key. (Written with E-0007: accepted, +4.0 cells.)

*General form:* Separate deterministic corruption from unexplained label variation. Tool the first, skip the second, and guard the tool so it returns unchanged input whenever it does not fully recognise the value.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- evidence: E-0007

### K-0011 · candidate

**Applies when:** Most errors in a name field are labels that are absent from the documents, but a few cells show a short or abbreviated printed form of the label's name.

Ignore the absent-label cells. For the abbreviated cells, add a pre tool that writes the standard name into its note. Then point the name card and any memory keyed on that name at the note, so the memory key becomes visible. (Written with E-0008: accepted, +10.0 cells.)

*General form:* When a field has a large unfixable block of labels, still look for the small subset with a visible cause. A pre tool that normalises the printed form can fix that subset and also unlock memory keyed on it in other fields.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- evidence: E-0008

### K-0014 · candidate

**Applies when:** A field's errors mix a small deterministic corruption or variant-form subset with a larger block of unexplained labels.

Two narrow tools aimed only at the deterministic subset were both accepted. E-0007 was a guarded post tool converting letters to digits. E-0008 was a pre tool writing the standard name. Together they fixed 14 cells with 0 broken, plus 6 on unseen cases, about 1.7 times the predicted gain. The guard was to return the value unchanged unless it is fully recognised. This rests on only 2 trials. A tool of this kind that breaks cells would disprove it.

*General form:* Deterministic, guarded transformations that fire only on fully recognised inputs give gains with no regressions, and they generalise to unseen cases. Leave the unexplained remainder alone rather than writing exceptions for it.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0007, E-0008

## How to generalise

### K-0016 · candidate

**Applies when:** You are reading a field's label-support mix and are tempted to treat a high unexplained share as a sign that the field cannot be improved.

The unexplained share of labels does not measure how many errors are reachable. total_quantity labels are 95% unexplained, yet only 9 of 60 cells are wrong, because the card computes the sum of the Qty column. due_date is 90% unexplained with 12 of 59 wrong (E-0011, E-0012). Reachability is shown by the hints on the stable errors (label_not_in_docs) together with a failed crosstab, not by the support class.

*General form:* A label that is not literally printed may still be computable from the documents, such as a sum, a date difference or a normalised form. Judge whether a field is at its ceiling from the stable errors and their causes, not from the share of labels without a literal match in the text.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 95% of labels are unexplained (claim: >= 80%)
- evidence: E-0011, E-0012

### K-0017 · candidate

**Applies when:** You plan to crosstab a key against a field whose value is unique per document (an amount, an order number) to test whether a convention depends on that key.

A crosstab of vendor_name against net_amount values gives 8–33% consistency, with nearly every value occurring once. It fails by construction, so it cannot test the trainer's hypothesis that some vendors are labelled gross instead of net (E-0014 note). The testable form crosstabs the key against the class of the label (does it equal the printed net or the printed gross). With only 4 off-class cells, even that test would be weak.

*General form:* To test whether a labelling convention depends on a key, crosstab the key against the convention class each label falls into, not against the raw values. Raw values that are unique per document never agree across documents, so the raw crosstab fails whatever the truth is and proves nothing.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 90% of labels are normalised (claim: >= 85%)
- evidence: E-0014

## How the trainer should work

### K-0005 · unverified

**Applies when:** You are about to state how many cells a proposal will fix, and you have only inspected the shown examples of the error class.

Predictions keep landing below the measured result. Over 5 experiments, predicted minus measured averages -25.2 cells. This round alone was 2 against 4 (E-0007) and 6 against 10 (E-0008), because the edits also fixed held-back cells of the same mechanism. Predict the whole hint class, including held-back cells, minus the cells judged to be bad labels. One result would show this is wrong: a run that measures fewer fixes than the shown examples alone.

- used in 0 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -25.2 cells over 5 experiments (claim <= +0.0)
- evidence: E-0007, E-0008, E-0005
- transferred from problem `quotes` (K-0005)

### K-0012 · candidate

**Applies when:** You are choosing the next field, and your last step on a field ended with no edits proposed.

In round 2, 3 of 5 steps were no_change (E-0006, E-0009, E-0010). E-0009 repeated E-0006's diagnosis word for word with no new measurement in between, so the step bought nothing. Four fields with 9 to 12 stable errors each (due_date, po_number, payment_terms, total_quantity) were never targeted. Rival explanation: those fields might also be label-limited. Nobody measured them, so that is unknown rather than ruled out.

*General form:* A no-edit result on a target is a measurement only once. Repeating the same target without a new probe in between spends budget for nothing. Move to the largest untried error pool instead.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- check `support_rate`: 63% of labels are unexplained (claim: >= 50%)
- evidence: E-0006, E-0009, E-0010

## Retired (kept so a failed idea is not re-learned)

- K-0001 (data): (Transferred from another problem as a hypothesis; not yet verified here.) An identifier field that never appears in the docu …[truncated] — *It is contradicted in E-0004, where the field was printed and had no predictive key. What remains of it is covered by K-0004 (when a key mapping fixes absent labels) and K-0008 (the measured vendor_name→vendor_code convention). Keeping both items only splits the evidence.*
- K-0006 (fixing): Add a learn_mapping keyed on the printed party name. Rewrite the card as a short procedure: use the printed value if there is …[truncated] — *It duplicates K-0004, which now carries the same mapping-plus-card-step lesson with the measured evidence from E-0002 and E-0005 and the E-0004 failure case.*

