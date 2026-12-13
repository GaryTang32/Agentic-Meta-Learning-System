# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

18 live items, 1 retired.

## What we know about the data

### K-0001 · proven

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) An identifier field that never appears in the documents can still be a deterministic function of a field that is always printed. Measure the key-to-label consistency before calling such cells underivable. Treat the rare disagreeing cells as label noise rather than a second rule.

- used in 4 experiments, 3 passed the gate
- shown 6 times, opened 0 times
- transferred from problem `invoices-medium` (K-0001)

### K-0002 · unverified

**Applies when:** You are deciding whether a field the documents rarely print can be filled from a supplier-level default, the way a code field was.

(Transferred from another problem as a hypothesis; not yet verified here.) Fields that are often unprinted can be supplier-level defaults, but how strong the default is varies a lot between fields that share a key. Measure the key-to-label consistency for each field. A field near 60% consistency gives no usable default, even when a sibling field on the same key is near 90%.

- used in 1 experiments, 0 passed the gate
- shown 6 times, opened 0 times
- transferred from problem `invoices-medium` (K-0002)

### K-0003 · candidate

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) Labels often use one canonical format that differs from how the documents print the value. Most early errors are then format errors, not finding errors. Check the label shapes first, along with the conventions for ranges, units and revisions, before diagnosing anything as a reading problem.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- transferred from problem `invoices-medium` (K-0003)

### K-0008 · unverified

**Applies when:** A field is a near-function of a printed key and you must decide whether its minority labels are a second rule or noise.

In the site_name→site_code crosstab, 6 of 7 minority labels are other sites' majority codes. For example, Lowther Glassworks has S-4031 (the Garrow Hill code) and S-7643 (the Kirkstead code), and Corran Bay has S-5391 (Birchfield) and S-5044 (Aldgate). This pattern points to labels copied from the wrong row, not to a hidden sub-rule. A majority mapping ignored these cells and still fixed 51 cells with 0 broken.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `mapping`: 52 of 60 cases agree with their key's majority over 8 keys (87%, need 80%)
- evidence: E-0002
- transferred from problem `invoices-medium` (K-0009)

### K-0011 · unverified

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) When most labels of a date field are not supported by the documents and the supplier key splits them almost uniformly, there is no keyed rule to learn. The remaining mismatches should be treated as label noise unless a per-key count of format shapes shows a split.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- transferred from problem `invoices-medium` (K-0012)

### K-0013 · candidate

**Applies when:** You are working on priority errors where the extractor returns empty and the hint is label_not_in_docs.

All 60 priority labels count as unexplained, because they are P-codes and the documents print words. The word-to-code card fixed 26 cells in E-0001. The 30 remaining stable errors are almost all empty outputs, which means no priority word is printed in those cases. Whether a printed key such as site or fault class predicts these labels has not been measured yet.

*General form:* A coded field can be "unexplained" for two reasons: the documents print a word that must be translated into the code, or nothing is printed at all. Translation rules fix only the first kind. The second kind needs a measured key, or it must stay empty.

- used in 1 experiments, 1 passed the gate
- shown 4 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 90%)
- evidence: E-0001

### K-0017 · candidate

**Applies when:** You are working on site_code errors after the site_name mapping is in place and deciding which remaining labels to chase.

site_name→site_code is consistent in 52 of 60 cases (87%). Seven of the 8 sites are 78–100% consistent, and their minority labels are other sites' majority codes. Neither asset_tag nor technician_id separates the strays (c0026, c0041, c0110; E-0005), so they are treated as row-level label mixing. Corran Bay is only 57% consistent (4 of 7 labelled S-5433). The memory lint refuses that value, and its crosstab sums to 6 of 7, so one label is unread. The 9 remaining stable site_code errors are not reachable by any key measured so far (E-0006).

*General form:* When the minority labels under a printed key are other keys' majority values, and no second visible key separates them, treat them as mixed labels and close the field. A key whose majority label is near 57% stays empty, even though that leaves a few cells unrecovered.

- used in 2 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `mapping`: 52 of 60 cases agree with their key's majority over 8 keys (87%, need 85%)
- evidence: E-0002, E-0005, E-0006

## What we know about the extractor

### K-0019 · candidate

**Applies when:** The extractor cites the right line for a field but still returns empty, and the card has a lookup table plus an instruction to stay silent when unsure.

In E-0005 the extractor quoted "Response required within 4 hours" in c0079 and c0090, and "72 hours" in c0065, and returned empty each time. The card's table listed only 2, 8, 24 and 48 hours, and its "do not guess" line overrode the evidence the extractor had just cited. Once the table was replaced with bands and the silence line removed, 7 cells were fixed with 0 broken. Another possible cause, that the extractor skipped the line because of layout, is ruled out because it cited the line. This rests on one experiment that touched 3 visible cases.

*General form:* A small extractor obeys an explicit "do not guess" instruction even after it has quoted the evidence it needs. When it cites the right line and still answers empty, look for a gap in a discrete lookup table combined with a silence instruction, not a reading failure. The finding would be wrong if, after the table gap is closed, outputs stay empty while the extractor keeps citing the right line.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 3 of 3 matching experiments passed the gate (100%; claim >= 80% over at least 3)
- evidence: E-0005

## Which fixes work

### K-0004 · candidate

**Applies when:** a field's errors are mostly label_not_in_docs and the extractor correctly returns empty

(Transferred from another problem as a hypothesis; not yet verified here.) When labels are missing from the documents but predictable from a printed key, a learned mapping works. Pick the mode by whether the field is ever printed. Use the mapping unconditionally when the field is never printed, and only as a fallback when it sometimes is. Remove any instruction that tells the model to leave the field empty, since it competes with the mapping.

- used in 2 experiments, 2 passed the gate
- shown 4 times, opened 0 times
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

### K-0012 · candidate

**Applies when:** An identifier field is never printed, the extractor returns empty on every case, and a printed name looks like it determines the label.

In E-0002, three unprinted code fields each got two edits: a learn_mapping (when="always") from a printed name, and a card that defers to the memory entry. Together they fixed 163 cells and broke 0: site_code +51, fault_code +56, technician_id +56. Key-to-label consistency was only 87%, 85% and 87%, so a perfect function is not needed. Most minority labels had already been marked conflicting. The two edits were made together, so this run cannot say how much the card rewrite contributed on its own.

*General form:* An unprinted field whose label follows a printed key at roughly 85% or more can be filled by an unconditional key-to-label mapping. This works when the minority labels are noise rather than a second rule. Mapping plus removing a "return empty" instruction succeeded together; their separate effects have not been measured.

- used in 0 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- check `mapping`: 52 of 60 cases agree with their key's majority over 8 keys (87%, need 80%)
- evidence: E-0002

### K-0015 · candidate

**Applies when:** A field's labels mix two shapes, such as zero-padded and stripped, and a keyed rule is needed for one printed key.

Crosstab by shape against each printed key. Write a keyed rule only for a key with 100% shape consistency and at least 3 cases. Describe the transformation with placeholders, never with values from training cases. (Written with E-0004: accepted, +9.0 cells.)

*General form:* A convention that holds for one value of a printed key is written as a keyed rule in placeholder form. Leave the default for everyone else. The lint counts any case value in the rule text as a leaked answer.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- evidence: E-0004

### K-0018 · candidate

**Applies when:** A code field is derived from a printed number, and the card's lookup table lists only some of the values seen. The extractor returns empty for the unlisted ones.

When a code field is derived from a printed number and the card's lookup table lists only some of the values, replace the table with ordered bands. Keep every listed pair and remove the conflicting "do not guess" line. In E-0005 this fixed 7 cells, including held-back ones the 3 visible cases did not show, with 0 broken. Bands are safe only because the hours-to-code relation was monotonic in every listed pair. One accepted experiment supports this so far.

*General form:* A discrete lookup table in a card turns every unlisted input into an empty answer. If the known pairs are monotonic in the input, rewrite the table as bands that keep every known pair, and drop any silence instruction that contradicts the bands. Check monotonicity before banding. A non-monotonic table needs an explicit list instead.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 3 of 3 matching experiments passed the gate (100%; claim >= 80% over at least 3)
- evidence: E-0005

## How to generalise

### K-0009 · unverified

**Applies when:** You are turning a few case notes into a rule and must judge whether it will carry to cases you have not seen.

The mapping in E-0002 was learned from keys measured over the whole training set. On unseen cases it gained 54 of 60 unseen error cells (90%). The format and candidate rules in E-0001 were written from 4 inspected cases and gained 66.5 of 184 unseen error cells (36%). The comparison rests on two runs aimed at different error kinds, so it is suggestive rather than conclusive.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0001, E-0002
- transferred from problem `invoices-medium` (K-0010)

## How the trainer should work

### K-0005 · candidate

**Applies when:** You are about to write prediction_fixed for an edit that applies one mechanism to a whole field or key.

Over 5 experiments, predicted minus measured fixes averages −29.6 cells, and every prediction was low. The gap is largest on whole-field edits in round 1. The prediction gap fell to −2 in E-0005 (5 predicted, 7 measured), after the estimate began counting held-back cases. Even then the banded edit reached more cases than were inspected, so it still came in low.

- used in 1 experiments, 1 passed the gate
- shown 1 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -29.6 cells over 5 experiments (claim <= -1.0)
- evidence: E-0001, E-0002, E-0003, E-0004, E-0005
- transferred from problem `invoices-medium` (K-0005)

### K-0016 · candidate

**Applies when:** A sample run shows a field you did not edit gaining or losing one or two cells, and you are about to change wording to stop it.

In E-0003 the trainer blamed a parts_cost and total_cost drop on c0042, seen on a single repeat, on priority-card wording and removed that wording. The cost fields still moved (−1.5 cells). They then moved back (+1.5) in E-0004, which edited only an asset_tag memory entry. The movement was within the 4-cell run noise and had no link to any edit. Rests on 2 experiments.

*General form:* Small movements in fields an edit does not touch can be run noise that reverses in the next run. Compare them with the measured noise and with a run that touched nothing related before you attribute them to wording. Edits made to chase such movements are untested changes.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0003, E-0004

## Retired (kept so a failed idea is not re-learned)

- K-0014 (fixing): Remove the wording that tells the extractor to re-read or search all documents, name the target field in every step, and let  …[truncated] — *Its premise is wrong. In E-0003 the cost fields still moved (−1.5 cells) after the document-scanning wording was removed. In E-0004, which touched no card, they moved back (+1.5). The movement was run noise (4 noise cells), not caused by card wording, so the action it prescribes is not supported.*

