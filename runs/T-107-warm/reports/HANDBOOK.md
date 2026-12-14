# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

18 live items, 1 retired.

## What we know about the data

### K-0001 · candidate

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) An identifier field that never appears in the documents can still be a deterministic function of a field that is always printed. Measure the key-to-label consistency before calling such cells underivable. Treat the rare disagreeing cells as label noise rather than a second rule.

- used in 2 experiments, 2 passed the gate
- shown 4 times, opened 0 times
- transferred from problem `invoices-medium` (K-0001)

### K-0002 · unverified

**Applies when:** You are deciding whether a field the documents rarely print can be filled from a supplier-level default, the way a code field was.

(Transferred from another problem as a hypothesis; not yet verified here.) Fields that are often unprinted can be supplier-level defaults, but how strong the default is varies a lot between fields that share a key. Measure the key-to-label consistency for each field. A field near 60% consistency gives no usable default, even when a sibling field on the same key is near 90%.

- used in 0 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- transferred from problem `invoices-medium` (K-0002)

### K-0003 · candidate

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) Labels often use one canonical format that differs from how the documents print the value. Most early errors are then format errors, not finding errors. Check the label shapes first, along with the conventions for ranges, units and revisions, before diagnosing anything as a reading problem.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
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

**Applies when:** You are filling an unprinted site, technician or fault code and need to know which printed field determines it.

site_code, technician_id and fault_code are never printed. They are near-functions of site_name (56/60 agree, 93%), technician_name (54/60, 90%) and fault_class (54/60, 90%). Unconditional mappings on these keys fixed every clean cell of all three fields in E-0002 (57, 56 and 54 cells). The disagreeing cells were relabelled conflicting by code rather than fixed.

*General form:* Unprinted code fields can each be a near-function of a different printed name field. When key consistency is about 90% or higher, an unconditional mapping reaches all clean cells, and the remaining disagreements behave as label noise rather than as a second rule.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `mapping`: 54 of 60 cases agree with their key's majority over 8 keys (90%, need 90%)
- evidence: E-0002

### K-0018 · candidate

**Applies when:** A field's labels are 90% or more "unexplained" by support class, and you are about to treat it as underivable or accept a floor.

No P-code is ever printed, so all 60 priority labels count as "unexplained". Even so, mapping the printed urgency word or response window fixed 51 cells in E-0004. After that, 7 errors remain. One is an 8-hour window the card does not list (c0082, label P2), and it is too few to clear the gate (E-0005). The cause of the other 6 has not been examined.

*General form:* A field that is never printed can still be a near-function of a printed signal, and mapping that signal can fix most of its cells. Do not mistake the field's "unexplained" support class for a lack of signal. Once the mapping is done, sort the leftover errors into two groups before giving up on the field: those with a printed cause, and those with none.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 90%)
- evidence: E-0004, E-0005

## What we know about the extractor

### K-0015 · candidate

**Applies when:** You are writing or editing a card with a "return empty if not found" fallback while other fields on the same bundle are numeric money fields.

In E-0002's first attempt, lookup cards with generic empty fallbacks cost parts_cost 3.5 cells and total_cost 2.0 cells. The gate rejected the run. Rewriting the fallbacks so each one names its own field, and adding a parts_cost card, removed the loss: parts_cost went to +1.0 and the run was accepted. This rests on one run, n=1.

*General form:* Unscoped "leave empty" instructions on one field's card can leak into neighbouring fields that are often blank, especially numeric ones. Naming the field inside each fallback stopped the leak in the one case measured.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0002

## Which fixes work

### K-0004 · candidate

**Applies when:** a field's errors are mostly label_not_in_docs and the extractor correctly returns empty

(Transferred from another problem as a hypothesis; not yet verified here.) When labels are missing from the documents but predictable from a printed key, a learned mapping works. Pick the mode by whether the field is ever printed. Use the mapping unconditionally when the field is never printed, and only as a fallback when it sometimes is. Remove any instruction that tells the model to leave the field empty, since it competes with the mapping.

- used in 2 experiments, 2 passed the gate
- shown 4 times, opened 0 times
- transferred from problem `invoices-medium` (K-0004)

### K-0006 · candidate

**Applies when:** A code field is never printed, the same printed name always has the same label, and a second field is derivable from two printed dates when its text is absent.

(Transferred from another problem as a hypothesis; not yet verified here.) Map unprinted constants from a printed key, derive computed values by a numbered procedure with stated conventions, and verify that misfits have no second source before leaving them as noise.

- used in 1 experiments, 1 passed the gate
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

An acceptance gate with a noise-scaled threshold rejects correct edits that fix fewer cells than the threshold. In E-0005, code closed priority before any edit: only 1 of its 7 errors had a reachable cause, and a fix needed 2. Count the reachable cells before writing notes or edits.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- evidence: E-0005
- transferred from problem `invoices-medium` (K-0011)

### K-0012 · candidate

**Applies when:** An identifier field is never printed and the extractor returns empty because the card says to when no code is found.

For an identifier that is never printed, measure the key with crosstab. If consistency is at least 90%, add an unconditional mapping, rewrite the card to copy the memory value, and remove the leave-empty line and any example codes. In E-0002 this fixed 167 cells with 0 broken. The predicted cap from key-extraction errors on fault_class did not appear: fault_code gained 54 of 54. This rests on 1 run covering 3 fields.

*General form:* Unprinted code fields that follow a printed key at about 90% or higher consistency are fixed by an unconditional mapping. Errors in extracting the key are a possible cap, so check the key field's own stable errors first, but do not discount the prediction unless that field has stable errors left.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `mapping`: 56 of 60 cases agree with their key's majority over 8 keys (93%, need 90%)
- evidence: E-0002

### K-0016 · candidate

**Applies when:** Labels differ from a value that is printed identically in every case, so the printed form cannot explain the difference.

Crosstab the label shape against every approved key before writing a global strip. Write a keyed rule only for a key at about 100% consistency, and leave keys at 75% or below alone. Do not add a card edit that only restates what the keyed rule already overrides. (Written with E-0003: accepted, +8.0 cells.)

*General form:* When a format difference between output and label cannot be seen in the printed value, look for a key that separates the shapes, and do not apply a blanket normalisation.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- evidence: E-0003

### K-0017 · candidate

**Applies when:** A field's card says to return empty unless an explicit code is printed, yet the documents print a word or time window that sits beside the label.

Crosstab the printed word or window against the labels, then replace the "return empty" instruction with a numbered word-to-code mapping. Skip superseded documents. In E-0004 the 4-hour window was mapped to P1 from 3 cases (2 P1, 1 P2), and c0046 (label P2) remains wrong under that line. A printed value whose labels are mixed gets no mapping line.

*General form:* When a card forbids deriving a code but the printed wording maps consistently to the label, rewrite the card as an explicit mapping procedure and remove the prohibition. Map only those printed values whose own consistency is measured high. Leave mixed values unmapped rather than assigning them the majority label.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0004

## How to generalise

### K-0009 · unverified

**Applies when:** You are turning a few case notes into a rule and must judge whether it will carry to cases you did not inspect.

(Transferred from another problem as a hypothesis; not yet verified here.) Rules induced from a key that is measured across the whole dataset generalise. Procedures fitted to a handful of inspected records often fix only those records. Measure the mechanism's coverage across all records before writing it.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- transferred from problem `invoices-medium` (K-0010)

## How the trainer should work

### K-0005 · candidate

**Applies when:** You are about to write prediction_fixed for an edit that applies one mechanism to a whole field or key.

If an edit applies a mechanism to every record that shares a key or format, the fix count is set by the size of that class, not by the examples inspected. Round 1 predictions sized by examples missed by 72 cells on average (E-0001, E-0002). Round 2 predictions sized by class missed by 0 (E-0003: 8 vs 8) and 6 (E-0004: 45 vs 51).

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -37.5 cells over 4 experiments (claim <= -5.0)
- evidence: E-0001, E-0002, E-0003, E-0004
- transferred from problem `invoices-medium` (K-0005)

### K-0019 · candidate

**Applies when:** You are writing a mapping line for a printed value you have seen in only a few cases, and you have not crosstabbed it.

In E-0004 the trainer mapped every printed value without a crosstab, despite round-1 coaching to crosstab first. It assigned the 4-hour window by a majority of 3 cases. 2 of the 7 remaining priority errors are P1 where the label is P2 (c0046, c0087), and c0046 is a 4-hour case. The rule as a whole passed, so the unmeasured line was never isolated by the gate.

*General form:* When one edit bundles a strong mapping with an unmeasured line, the gate accepts the bundle and the weak line's cost is hidden. Measure each mapped value separately, or leave the weak one out, so that its residual errors are not taken for label noise.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0004

## Retired (kept so a failed idea is not re-learned)

- K-0014 (data): All 60 priority labels are unexplained by the documents. They are split almost evenly (P3 22, P1 19, P2 19). site_name does n …[truncated] — *E-0004 contradicts it. Priority is derived from the printed urgency word or response window: a rule fixed 51 of 60 cells with 0 broken and gained +15 on unseen cases. A support class of "unexplained" made a mapping look impossible when it was not. The site-key measurement in K-0014 wa …[truncated]*

