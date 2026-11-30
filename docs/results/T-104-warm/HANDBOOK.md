# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

20 live items, 2 retired.

## What we know about the data

### K-0001 · candidate

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) An identifier field that never appears in the documents can still be a deterministic function of a field that is always printed. Measure the key-to-label consistency before calling such cells underivable. Treat the rare disagreeing cells as label noise rather than a second rule.

- used in 1 experiments, 1 passed the gate
- shown 6 times, opened 0 times
- transferred from problem `invoices-medium` (K-0001)

### K-0002 · unverified

**Applies when:** You are deciding whether a field the documents rarely print can be filled from a supplier-level default, the way a code field was.

(Transferred from another problem as a hypothesis; not yet verified here.) Fields that are often unprinted can be supplier-level defaults, but how strong the default is varies a lot between fields that share a key. Measure the key-to-label consistency for each field. A field near 60% consistency gives no usable default, even when a sibling field on the same key is near 90%.

- used in 0 experiments, 0 passed the gate
- shown 6 times, opened 0 times
- transferred from problem `invoices-medium` (K-0002)

### K-0003 · candidate

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) Labels often use one canonical format that differs from how the documents print the value. Most early errors are then format errors, not finding errors. Check the label shapes first, along with the conventions for ranges, units and revisions, before diagnosing anything as a reading problem.

- used in 1 experiments, 1 passed the gate
- shown 3 times, opened 0 times
- transferred from problem `invoices-medium` (K-0003)

### K-0008 · unverified

**Applies when:** A code field is mapped from a printed class, and you must decide whether its residual errors are a hidden rule or label noise.

fault_class predicts the fault_code label in 49 of 60 cases (82%). Every minority label in the crosstab is another class's majority code: for example F-88 under Pneumatic, F-25 under Lubrication, and F-32 under Hydraulic and Mechanical. In E-0006, technician_id, asset_tag and manufacturer grouped none of the residuals (20–50% consistency). That pattern points to labels taken from the wrong class row, not to a second key. One caveat: 3 residuals (c0087, c0095, c0107) share the label F-87 (Mechanical), and the trainer did not open c0095 or c0107. A misread or mislabelled class in those cases has not been ruled out.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `mapping`: 49 of 60 cases agree with their key's majority over 6 keys (82%, need 80%)
- evidence: E-0002, E-0006
- transferred from problem `invoices-medium` (K-0009)

### K-0011 · unverified

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) When most labels of a date field are not supported by the documents and the supplier key splits them almost uniformly, there is no keyed rule to learn. The remaining mismatches should be treated as label noise unless a per-key count of format shapes shows a split.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- transferred from problem `invoices-medium` (K-0012)

### K-0017 · candidate

**Applies when:** A field's support profile says nearly all labels are "unexplained", and you are about to conclude the value is hidden or only learnable from a key.

All 60 priority labels are classed "unexplained" by the support check, both before and after E-0003. Yet a table from the printed priority word ("Urgent") and the response window ("within 48/72 hours") to P1/P2/P3 fixed 28 cells. The support classifier only matches the label text or a format of it. It does not detect a label that is a coded translation of a printed synonym or quantity.

*General form:* An automatic "label not supported by the documents" classification that works by string or format matching misses labels that are codes for a printed synonym, category word or threshold quantity. Before treating such a field as hidden, read a few documents for qualitative words or numeric windows that could translate to the label codes.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 90%)
- evidence: E-0003

### K-0021 · candidate

**Applies when:** A numeric field's label disagrees with the printed value, and you must decide whether the label is wrong or comes from something unprinted.

In E-0006, the printed time on site reproduced the total_cost label (hours × rate + parts) in all 3 labour_hours cases checked (c0013, c0119, c0016), while the labour_hours label did not. That shows the labour_hours labels are wrong, not hidden. The cross-check only works where total_cost and the rate are available: total_cost is printed directly in about 47% of labels. It rests on 3 cases. The other 3 residuals (c0023, c0102, c0107) were not tested. c0102 prints "3 h 30 min" against a label of 4.00, which could also be rounding up to a whole hour.

*General form:* When labelled fields are tied by arithmetic, use the other labels as an independent witness. If the printed value satisfies the identity and the disputed label does not, the label is wrong. Test each residual separately. A different residual may follow a rounding or billing convention instead.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 47% of labels are direct (claim: >= 45%)
- evidence: E-0006

## Which fixes work

### K-0004 · proven

**Applies when:** A field's errors are mostly label_not_in_docs, the extractor correctly returns empty, and a printed field might predict the label.

Verified here with E-0002, one experiment. Three learned mappings with the card changed to "copy the memory entry" fixed 167 cells and broke 0. They were site_name to site_code (97% consistent), technician_name to technician_id (95%) and fault_class to fault_code (82%). Key consistency set the ceiling: the 82% key left 7 stable errors, and its minority labels are other classes' majority codes, which points to label noise rather than a second key.

- used in 4 experiments, 3 passed the gate
- shown 6 times, opened 0 times
- check `mapping`: 58 of 60 cases agree with their key's majority over 8 keys (97%, need 90%)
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

### K-0015 · candidate

**Applies when:** A field returns empty on many cases, and the notes show a printed word or number nearby that the card does not map.

Build a complete table from the printed signals to the labels as an ordered procedure. Do not assume the label is hidden. When a check shows a break in a field the edit does not mention, compare it with the run-to-run noise before changing the edit. (Written with E-0003: accepted, +27.5 cells.)

*General form:* When the extractor returns empty and the documents print a related signal, write the signal-to-label table as an ordered procedure before considering memory or a hidden-label explanation. Judge a side-effect cell against the measured noise first.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- evidence: E-0003

### K-0016 · candidate

**Applies when:** A format convention such as stripped zeros holds in some labels and not others, and a printed key might explain which.

In E-0004 a shape crosstab of asset_tag by site_name showed that zero-stripping of the AT- number happens at exactly two sites, and padded tags are kept at all others. A keyed rule (card text plus one memory entry per stripping site) fixed 20 of 20 predicted cells with 0 broken and +8 on unseen cases. The trainer's earlier note N-0056, claiming the stripping did not depend on site, was false. A global strip rule would have broken the padded sites.

*General form:* When a normalisation applies to only part of the labels, find the printed key that separates them with a shape crosstab and write a keyed rule for it. Keep answer values out of the rule text, because the lint treats them as a list of answers.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 3 of 3 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0004

### K-0018 · candidate

**Applies when:** A field's errors are tagged label_not_in_docs and you are deciding whether to try a card rule, map from a key, or give up.

In this run, 4 of 4 rule experiments aimed at label_not_in_docs cells passed the gate: E-0002 (+165.5), E-0003 (+27.5), E-0004 (+20.0) and E-0005 (+5.0, of which +2.0 on unseen cases). Each time the label could be recovered from a printed key, a printed synonym, a site-keyed format change, or a printed response window. Gains shrink with each round, so the remaining label_not_in_docs cells are increasingly likely to be wrong labels and less likely to be rules nobody has found yet.

*General form:* An error hint saying the label is absent from the documents describes the literal text, not whether the label can be derived. Rules that translate, reformat or key off printed signals often recover those cells. The yield falls as easy classes are used up, so judge the residue by how far it lies from the field's main explanation, not by the hint alone.

- used in 2 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `experiments`: 4 of 4 matching experiments passed the gate (100%; claim >= 80% over at least 4)
- evidence: E-0002, E-0003, E-0004, E-0005

### K-0020 · candidate

**Applies when:** A field is mapped from a printed number through a short lookup table, and the remaining errors are empty answers for numbers the table does not list.

In E-0005, replacing the priority response-hours table (4/8/48/72) with inequality bands fixed 5 cells, with 0 broken and +2.0 on unseen cases. The band edges were set from about 6 of 17 printed windows, because the search output was cut off. Edges between observed values (for example 5–7 or 25–47 hours) are guesses, not measurements. This rests on one experiment.

*General form:* When a lookup over a printed quantity leaves gaps, inequality bands can fill them. Only the observed values are supported. A boundary placed between two observed values is an extrapolation until a case with that value has been checked. List every observed value with its label before setting the edges.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 4 of 4 matching experiments passed the gate (100%; claim >= 80% over at least 4)
- evidence: E-0005

## How to generalise

### K-0009 · unverified

**Applies when:** You are turning a few case notes into a rule and must judge whether it will carry to cases you did not inspect.

(Transferred from another problem as a hypothesis; not yet verified here.) Rules induced from a key that is measured across the whole dataset generalise. Procedures fitted to a handful of inspected records often fix only those records. Measure the mechanism's coverage across all records before writing it.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- transferred from problem `invoices-medium` (K-0010)

## How the trainer should work

### K-0005 · unverified

**Applies when:** You are about to write prediction_fixed for an edit that applies one mechanism to a whole field or key.

Verified here. The trainer predicted 90 and 110 fixes for E-0001 and E-0002 and measured 242 and 167, a mean bias of -104.5 cells over 2 experiments. Both edits applied one mechanism to whole fields: a format card, and a mapping covering every case of a key. The fix count was set by the size of the field, not by the 8 to 12 cases in the notes.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -104.5 cells over 2 experiments (claim <= -50.0)
- evidence: E-0001, E-0002
- transferred from problem `invoices-medium` (K-0005)

### K-0014 · candidate

**Applies when:** A test or gate shows cells lost on a field your edit did not target, and you are inclined to call it noise.

In E-0002 the trainer called a total_cost loss "run-to-run arithmetic noise" and resent the same edits. The gate then measured -5.0 cells across 2 repeats against a noise of ±0.7 and rejected them. A total_cost card in the repair cut the loss to -1.5, and the edit was then accepted. So adding memory entries to other fields did disturb an arithmetic field. This is one trial.

*General form:* Before you dismiss a loss on an untargeted field as noise, compare its size with the gate's measured noise for that field. A loss several times that noise is real interference, even when the edit does not mention the field. Adding context to one field can disturb computed fields elsewhere, so a small edit to the disturbed field may be the right repair.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0002

### K-0019 · candidate

**Applies when:** You are setting prediction_fixed after being told your earlier predictions ran low.

Predicted minus measured fixes averages -44.2 cells over 5 experiments. Every prediction has been low, including after coaching: E-0003 predicted 20 and measured 28, E-0004 predicted 18 and measured 20, E-0005 predicted 3 and measured 5. The gap has narrowed but its sign has never flipped.

*General form:* A forecaster told it underestimates usually narrows the gap without removing the bias. Count every case in the affected class that the edit reaches, including cases not inspected, and round up.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -44.2 cells over 5 experiments (claim <= -1.0)
- evidence: E-0001, E-0002, E-0003, E-0004, E-0005

### K-0022 · note

**Applies when:** You are about to declare a field's remaining errors to be label noise and propose no edit.

In E-0006, the trainer declared labour_hours and fault_code closed after opening 3 of 6 and 4 of 7 stable errors. In both E-0005 and E-0006 it relied on a doc_search cut off at 6 of 17 hits and did not narrow the query. The unopened cases included three fault_code residuals sharing one label (F-87) and a labour_hours case consistent with rounding up. Either could be a pattern rather than noise.

*General form:* A noise verdict covers only the cases actually inspected. Before closing a field, open every remaining error. When a search result is cut off, narrow the query until all hits are visible, instead of reasoning from the visible fraction.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- evidence: E-0005, E-0006

## Retired (kept so a failed idea is not re-learned)

- K-0012 (fixing): Run a crosstab on the key, then use learn_mapping with when=always, and rewrite the card to say: copy the memory entry if sho …[truncated] — *It repeats K-0004, K-0001 and K-0006 on one experiment. Its clause "treat small breaks in unrelated numeric fields as noise / do not withdraw" was contradicted by its own evidence: E-0002's first attempt was rejected for a total_cost loss of 5.0 cells against noise of ±0.7, and accept …[truncated]*
- K-0013 (data): All 60 priority labels are unexplained by the documents, split evenly over P1/P2/P3 (19/20/21). The keys fault_class and site …[truncated] — *Refuted by E-0003. A rule mapping the printed priority word and the response window to P1/P2/P3 fixed 28 cells (+5 on unseen cases). The labels are derivable from the document body. K-0013 tested only the keys fault_class and site_name and read the "unexplained" support class as "not derivable".*

