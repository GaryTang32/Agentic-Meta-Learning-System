# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

17 live items, 1 retired.

## What we know about the data

### K-0001 · candidate

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) An identifier field that never appears in the documents can still be a deterministic function of a field that is always printed. Measure the key-to-label consistency before calling such cells underivable. Treat the rare disagreeing cells as label noise rather than a second rule.

- used in 1 experiments, 1 passed the gate
- shown 3 times, opened 0 times
- transferred from problem `invoices-medium` (K-0001)

### K-0002 · unverified

**Applies when:** You are deciding whether a field the documents rarely print can be filled from a supplier-level default, the way a code field was.

(Transferred from another problem as a hypothesis; not yet verified here.) Fields that are often unprinted can be supplier-level defaults, but how strong the default is varies a lot between fields that share a key. Measure the key-to-label consistency for each field. A field near 60% consistency gives no usable default, even when a sibling field on the same key is near 90%.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- transferred from problem `invoices-medium` (K-0002)

### K-0003 · candidate

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) Labels often use one canonical format that differs from how the documents print the value. Most early errors are then format errors, not finding errors. Check the label shapes first, along with the conventions for ranges, units and revisions, before diagnosing anything as a reading problem.

- used in 1 experiments, 1 passed the gate
- shown 3 times, opened 0 times
- transferred from problem `invoices-medium` (K-0003)

### K-0008 · unverified

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) When a field is a near-function of a printed key, check whether its minority labels are other keys' majority values. If they are, the noise comes from labels copied between records. Treat those cells as noise rather than as exceptions, and expect the bad records to carry wrong labels in several fields at once.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- transferred from problem `invoices-medium` (K-0009)

### K-0011 · unverified

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) When most labels of a date field are not supported by the documents and the supplier key splits them almost uniformly, there is no keyed rule to learn. The remaining mismatches should be treated as label noise unless a per-key count of format shapes shows a split.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- transferred from problem `invoices-medium` (K-0012)

### K-0013 · candidate

**Applies when:** A field's labels are codes that never appear literally in the documents, and you are about to give up on reading it or fall back to a key-based guess.

The priority codes P1/P2/P3 never appear literally, so all 60 labels are classed unexplained. They are still derivable from printed text: the word ("High"→P2, "Normal"→P3) or the response window ("2 hours"→P1, "72 hours"→P3), taken from the active document and not a SUPERSEDED one. By contrast, site_name predicts priority only about 53% of the time. A read-and-translate card rule fixed 64 cells in E-0003 (+19 on unseen cases), and 9 stable errors remain.

*General form:* A field whose label codes never appear verbatim can still be a fixed translation of printed words or numbers. Support classing will then call every label unexplained. Before trying a key-based lookup, search the documents for a vocabulary that translates one-to-one into the codes.

- used in 1 experiments, 1 passed the gate
- shown 1 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 90%)
- evidence: E-0003

### K-0014 · candidate

**Applies when:** You are fixing asset_tag errors flagged label_not_in_docs where the extractor returned a zero-padded tag.

In 14 of 16 stable asset_tag errors, the label is the printed tag with the leading zeros of the number removed (printed AT-07538, labelled AT-7538; also c0005, c0010, c0040, and 10 others). In the other 2 (c0036, c0062) the label keeps the padding and has a different number, so these are likely wrong candidates or wrong labels. The 44 correct cells show that labels are not stripped in every case; check whether something visible separates the two shapes before writing a stripping rule.

*General form:* When an identifier's labels differ from the printed form only by leading zeros, this is a formatting convention, not a missing value. Find out which records keep the zeros before applying a stripping rule to all of them.

- used in 1 experiments, 1 passed the gate
- shown 1 times, opened 0 times
- check `label_regex`: 60 of 60 labels match (100%, need 90%)
- evidence: E-0002

## What we know about the extractor

### K-0015 · candidate

**Applies when:** An edit aimed at other fields breaks a computed field (a total built from other values) by a few cells.

In E-0002, total_cost lost 5 cells (noise ±1.2) when only mapping and card edits for other fields were added. The fix was a total_cost card that names its inputs and the arithmetic. Two-thirds of total_cost labels are not printed, so the extractor has to compute them, and that computation is what slipped once the shared prompt grew.

*General form:* When a field's value must be computed rather than read, the small model is sensitive to unrelated growth of the prompt. Give such a field its own instruction that names its inputs and the formula, before or as soon as other edits are added.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 67% of labels are unexplained (claim: >= 50%)
- evidence: E-0002

## Which fixes work

### K-0004 · candidate

**Applies when:** A field fails on most cells because the extractor correctly returns empty (label_not_in_docs), and a printed field might determine the label.

Three unprinted code fields went from 0 correct to 162 cells fixed, 0 broken, +53 on unseen cases (E-0002). The fix was a learned mapping from a printed key (always mode), plus removing the card's "leave empty" instruction. Key consistency on the training split was 88–95%. This is one experiment with three fields.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `mapping`: 57 of 60 cases agree with their key's majority over 8 keys (95%, need 80%)
- evidence: E-0002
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

### K-0016 · candidate

**Applies when:** A label drops or keeps a format feature, such as padding, for only some cases, and a global tool would break the cases that are already correct.

Run a shape crosstab against every approved key. If one key makes the convention nearly 100% consistent, write a keyed rule for that key and leave the card at the default. (Written with E-0003: accepted, +64.0 cells.)

*General form:* A conditional format convention is a keyed rule, not a global post tool. Find the key with a shape crosstab before choosing the form.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- evidence: E-0003

### K-0018 · candidate

**Applies when:** Most error cells of a field are flagged label_not_in_docs and the extractor returns empty, and you must choose between a keyed lookup and a card rule.

The label_not_in_docs hint has been fixed both ways in this run. In E-0002 a mapping filled codes that were never printed. In E-0003 a card rule translated printed text into a code. All experiments using a rule against label_not_in_docs passed the gate. The hint therefore says only that the literal label is absent; it does not say the value cannot be read.

*General form:* A "label not in documents" flag means the literal string is absent, not that the information is absent. Check whether the value can be translated from printed text before treating the field as key-determined or unreachable.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0002, E-0003

## How to generalise

### K-0009 · unverified

**Applies when:** You are turning a few case notes into a rule and must judge whether it will carry to cases you did not inspect.

(Transferred from another problem as a hypothesis; not yet verified here.) Rules induced from a key that is measured across the whole dataset generalise. Procedures fitted to a handful of inspected records often fix only those records. Measure the mechanism's coverage across all records before writing it.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- transferred from problem `invoices-medium` (K-0010)

## How the trainer should work

### K-0005 · candidate

**Applies when:** You are about to write prediction_fixed for an edit that applies one mechanism to every record of a field or key.

The trainer predicted 90 fixes for both experiments; the runs measured 221 and 162, so predicted minus measured averages −101.5. In E-0002 the measured fixes equal the sum of the target fields' clean cells (54 + 57 + 51). Count the cells in the class the mechanism covers; do not scale up from an 8-case test run.

- used in 1 experiments, 1 passed the gate
- shown 1 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -101.5 cells over 2 experiments (claim <= -50.0)
- evidence: E-0001, E-0002
- transferred from problem `invoices-medium` (K-0005)

### K-0017 · candidate

**Applies when:** You are writing prediction_fixed for an edit that applies one mechanism to every error cell of a class.

The trainer underpredicted in all three experiments: 90 predicted against 221 measured, 90 against 162, and 18 against 64, a mean bias of -83 cells. Coaching after round 1 asked for a prediction of class size × key consistency, and it was not applied in E-0003 even though priority alone had 40 empty-output cells. Underprediction this consistent means predictions are anchored on sampled cases instead of being counted from the error board.

*General form:* When predictions are consistently far below the measured fixes, they are being scaled from a few inspected cases. Count the full error class from the board, multiply by the expected hit rate of the mechanism, and write that number.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -83.0 cells over 3 experiments (claim <= -20.0)
- evidence: E-0001, E-0002, E-0003

## Retired (kept so a failed idea is not re-learned)

- K-0012 (fixing): Run crosstab for each key, add learn_mapping with when="always", and rewrite the card so it points to the memory entry instea …[truncated] — *Duplicates the mapping lesson, now revised in K-0004 with evidence and a check. Its general form also says not to withdraw a correct edit over a cross-field break. E-0002 disproves that: the break the trainer called noise was −5 cells against ±1.2 noise, and the gate rejected the edit …[truncated]*

