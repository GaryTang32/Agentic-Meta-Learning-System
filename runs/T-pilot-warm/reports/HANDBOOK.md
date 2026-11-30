# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

22 live items, 0 retired.

## What we know about the data

### K-0001 · candidate

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) An identifier field that never appears in the documents can still be a deterministic function of a field that is always printed. Measure the key-to-label consistency before calling such cells underivable. Treat the rare disagreeing cells as label noise rather than a second rule.

- used in 2 experiments, 1 passed the gate
- shown 7 times, opened 0 times
- transferred from problem `invoices-medium` (K-0001)

### K-0002 · unverified

**Applies when:** You are deciding whether a field the documents rarely print can be filled from a supplier-level default, the way a code field was.

(Transferred from another problem as a hypothesis; not yet verified here.) Fields that are often unprinted can be supplier-level defaults, but how strong the default is varies a lot between fields that share a key. Measure the key-to-label consistency for each field. A field near 60% consistency gives no usable default, even when a sibling field on the same key is near 90%.

- used in 0 experiments, 0 passed the gate
- shown 7 times, opened 0 times
- transferred from problem `invoices-medium` (K-0002)

### K-0003 · unverified

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) Labels often use one canonical format that differs from how the documents print the value. Most early errors are then format errors, not finding errors. Check the label shapes first, along with the conventions for ranges, units and revisions, before diagnosing anything as a reading problem.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- transferred from problem `invoices-medium` (K-0003)

### K-0008 · candidate

**Applies when:** A field mostly follows a printed key, and you must decide whether its minority labels need rules.

Confirmed again in round 4. All 10 minority fault_code labels, and all 7 stable fault_code errors, are another fault_class's majority code. Two examples: c0095 is Pneumatic with F-56 (the Controls code), and c0093 is Mechanical with F-39 (the Lubrication code). c0041 shows that these are copied records. Its page prints Hydraulic, but both its fault_class and fault_code labels follow Pneumatic. The class mapping's ceiling is 50 of 60 cases (83%), and no edit beyond the mapping is warranted.

- used in 2 experiments, 1 passed the gate
- shown 3 times, opened 0 times
- check `mapping`: 50 of 60 cases agree with their key's majority over 6 keys (83%, need 80%)
- evidence: E-0002, E-0003, E-0007
- transferred from problem `invoices-medium` (K-0009)

### K-0011 · unverified

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) When most labels of a date field are not supported by the documents and the supplier key splits them almost uniformly, there is no keyed rule to learn. The remaining mismatches should be treated as label noise unless a per-key count of format shapes shows a split.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- transferred from problem `invoices-medium` (K-0012)

### K-0014 · candidate

**Applies when:** Any edit to this bundle, because total_cost is the field most likely to break the gate.

Most total_cost labels are computed, not printed. 36 of 60 are unexplained by the documents, and the label equals hours × rate + parts. The field is the most fragile in the bundle. It lost 33 cells in E-0001's first try and 2.5 to 10 cells in E-0002, an edit that never touched it. Before you submit any edit, expect total_cost to move. The rival cause is run noise, which is ruled out because noise was ±0.9 against a 10-cell loss.

*General form:* A field whose label is arithmetic the extractor performs itself is unstable under unrelated prompt changes. Treat it as the first collateral risk for any edit and watch it explicitly.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- check `support_rate`: 60% of labels are unexplained (claim: >= 50%)
- evidence: E-0001, E-0002

### K-0017 · candidate

**Applies when:** You are about to write a rule or mapping for priority cells whose label the documents do not give.

All 60 priority labels are unexplained by the documents. site_name predicts them for only 40–64% of cases at 7 of 8 sites, so no site mapping exists. The label follows the printed "Response required within N hours" line by band: N ≤ 4 gives P1, 5–24 gives P2, and above 24 gives P3. A printed "Normal" gives P3. In E-0005 this fixed 22 cells and broke 2, on 16 cited cases (5 P1, 6 P2, 5 Normal). c0004, c0012 and c0019 fit no visible key and are suspect labels.

*General form:* An ordinal code that is never printed can be a banded function of a printed number. A categorical key that looks plausible may only reach 40–60% consistency. Tabulate the label against the printed quantity before mapping it from an entity key.

- used in 1 experiments, 1 passed the gate
- shown 3 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 90%)
- evidence: E-0005

## Which fixes work

### K-0004 · unverified

**Applies when:** a field's errors are mostly label_not_in_docs and the extractor correctly returns empty

(Transferred from another problem as a hypothesis; not yet verified here.) When labels are missing from the documents but predictable from a printed key, a learned mapping works. Pick the mode by whether the field is ever printed. Use the mapping unconditionally when the field is never printed, and only as a fallback when it sometimes is. Remove any instruction that tells the model to leave the field empty, since it competes with the mapping.

- used in 1 experiments, 0 passed the gate
- shown 3 times, opened 0 times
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

### K-0012 · failed

**Applies when:** An identifier field is never printed, and a printed name predicts its label for at least 80% of cases.

Learned mappings fill unprinted code fields up to the key's consistency ceiling, and on their own they cause no collateral damage. E-0002 bundled mappings with a rule and a tool: it fixed 163 cells, broke 9 and was rejected for total_cost. E-0003 submitted the same three mappings alone: 163 fixed, 0 broken, +53 on unseen cases, accepted. The rival explanation, that the mapping itself disturbs total_cost, is ruled out by E-0003, because total_cost did not move.

*General form:* A learned lookup from a printed key recovers unprinted codes up to the key's majority consistency and does not touch unrelated fields. When a bundle containing one is rejected for collateral loss, the other edit kinds in the bundle are the cause. Two trials support this (same lookup, bundled vs alone).

- used in 1 experiments, 1 passed the gate
- shown 1 times, opened 0 times
- check `experiments`: 1 of 2 matching experiments passed the gate (50%; claim >= 50% over at least 2)
- evidence: E-0002, E-0003

### K-0013 · candidate

**Applies when:** A gate rejects your edit because a field you did not target lost a few cells, and you get a repair turn.

In E-0002 the repair added a new pre tool for arithmetic on total_cost, the field that had lost cells. The loss grew from 2.5 to 10 cells, and the edit stayed rejected. In E-0001 the repair was a narrow rewrite of the collateral card, and it was accepted. This rests on only 2 repairs. Even so, adding a new mechanism to a field you did not target, in a single shot, has 0 successes in 1 try. The disproof would be a tool-based repair that is accepted.

*General form:* When repairing collateral damage, prefer reverting or narrowing the edit that caused it over adding a new mechanism to the damaged field. A new, untested mechanism added during a repair can enlarge the loss it was meant to stop.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `experiments`: 0 of 1 matching experiments passed the gate (0%; claim <= 0% over at least 1)
- evidence: E-0001, E-0002

### K-0015 · candidate

**Applies when:** A rejected proposal bundled mappings with rules or tools, and a different field lost cells.

List every edit kind the rejected proposal carried before blaming the mapping, then resubmit the mapping alone with no card text. (Written with E-0003: accepted, +163.0 cells.)

*General form:* When a proposal that bundles several edit kinds fails on collateral loss, list its edits by kind and resubmit the core mechanism alone, without adding new text to the damaged field. In its one trial, this kept the full fix count and removed all breakage.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 1 of 2 matching experiments passed the gate (50%; claim >= 50% over at least 2)
- evidence: E-0002, E-0003

### K-0016 · candidate

**Applies when:** You are writing a keyed rule for a field whose labels are unique per record, such as serial numbers or asset tags.

asset_tag labels are nearly unique per case: site_name consistency is only 7–25% across 8 sites. All 60 labels have the shape AT- followed by 3 to 5 digits. E-0004 wrote site-keyed rules for Kirkstead and Inverloch that quoted example tags, and the lint rejected them as lists of answers. That rejection also blocked the unrelated priority card step in the same experiment. The site pattern the trainer found (Northgate keeps leading zeros, Kirkstead and Inverloch strip them) can only pass the lint if it is written as a format transformation with no literal tag values.

*General form:* When a field's values are unique per record, a keyed rule can only carry a transformation of the printed value (strip, pad, reformat). Any literal value in it matches a single training record and is rejected as memorisation. Write the rule as an operation, and keep it out of experiments that carry fixes for other fields.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `label_regex`: 60 of 60 labels match (100%, need 95%)
- evidence: E-0004

### K-0018 · candidate

**Applies when:** A fallback rule maps every value of a printed number to one label, and many cells are wrong.

Tabulate the label by printed value, keep only the bands the cases support, and leave the rest on the old default. (Written with E-0005: accepted, +20.0 cells.)

*General form:* When a blanket default covers a class of printed values, check the label by value and split into bands only where cases support them.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- evidence: E-0005

### K-0019 · candidate

**Applies when:** A keyed rule for one field shows breakage in unrelated fields of a single case during a small test run.

Check whether the rule text mentions the broken fields and whether the target cell on that case changed. If neither, the edit may still go to the full gate. But the full runs of both E-0005 and E-0006 lost 1–2 cells each in the same three mapped fields: fault_code, site_code and technician_id. Neither edit mentioned those fields. That repeats across two edits, so it is not one-case noise. Read each full run's per-field losses against the previous run's before dismissing them.

*General form:* A small loss in untargeted fields can come from any edit to a shared prompt, not from its content. If the same untargeted fields lose cells after two unrelated edits, treat that as an emerging pattern and not as noise. Track it across runs. It is based on 2 trials only.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `experiments`: 1 of 2 matching experiments passed the gate (50%; claim >= 50% over at least 2)
- evidence: E-0005, E-0006

### K-0020 · candidate

**Applies when:** A field's labels are a per-key transformation of a printed value that is unique per record, and you are writing the keyed rule.

For asset_tag, a keyed rule listing label values per site failed lint, and E-0004 was discarded. The same mechanism written as "strip the leading zeros of the printed tag" for two sites passed. In E-0006 it fixed 12 cells with 0 broken in the target (+15), and gained +7 on unseen cases. All 60 labels have the shape AT- followed by 3–5 digits, so only the zero padding varies by site.

*General form:* When a per-key difference is a transformation of a printed value that is unique per record, write the keyed rule as the operation on the printed value. Do not enumerate the resulting values. An enumerated version looks like memorised answers, and it does not carry to unseen records. The operation version passed and generalised in its one trial.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `label_regex`: 60 of 60 labels match (100%, need 90%)
- evidence: E-0004, E-0006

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

Across 5 scored experiments, predictions under-shot measured fixes every time, by -46.4 cells on average. The ratio of measured to predicted fixes was 0.43, 0.61, 0.92, 0.68 and 0.50 for E-0001, E-0002, E-0003, E-0005 and E-0006. The two most recent were still about half, even after coaching. Predictions are anchored on inspected notes or test-run cases rather than on the class size.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -46.4 cells over 5 experiments (claim <= +0.0)
- evidence: E-0001, E-0002, E-0003, E-0005, E-0006
- transferred from problem `invoices-medium` (K-0005)

### K-0021 · candidate

**Applies when:** You are about to bundle fixes for two fields with unrelated mechanisms into one experiment.

E-0004 combined priority and asset_tag, and the asset_tag lint failure discarded both. Split into E-0005 and E-0006, both were accepted, at +20 and +15 target gain. Neither mechanism changed between the two attempts. Only the bundling did.

*General form:* When one experiment combines unrelated mechanisms, a validation failure on either one discards both. Separate submissions turned a total loss into two accepts in the one trial observed.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 1 of 2 matching experiments passed the gate (50%; claim >= 50% over at least 2)
- evidence: E-0004, E-0005, E-0006

### K-0022 · candidate

**Applies when:** You are about to close a field with "no edit, residual is noise" based on notes gathered in an earlier round.

In E-0007 the trainer closed fault_code using a count of 5 errors on 40 clean cells. The errors tool at that point showed 7 on 60, and two cases (c0093, c0095) had never been examined. The conclusion happened to hold, because both cases are other classes' majority codes. But the argument covered only 5 of the 7 cells it claimed to explain.

*General form:* Before declaring a field's remaining errors unfixable noise, re-pull the current error list and confirm that your explanation covers every cell on it. Counts from an earlier round go stale as bundles and cleaning change. Unexamined cells are where a hidden key would show up.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `mapping`: 50 of 60 cases agree with their key's majority over 6 keys (83%, need 78%)
- evidence: E-0007

