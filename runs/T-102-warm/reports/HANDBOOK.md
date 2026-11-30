# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

19 live items, 1 retired.

## What we know about the data

### K-0001 · candidate

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) An identifier field that never appears in the documents can still be a deterministic function of a field that is always printed. Measure the key-to-label consistency before calling such cells underivable. Treat the rare disagreeing cells as label noise rather than a second rule.

- used in 3 experiments, 2 passed the gate
- shown 5 times, opened 0 times
- transferred from problem `invoices-medium` (K-0001)

### K-0002 · candidate

**Applies when:** You are deciding whether a field the documents rarely print can be filled from a supplier-level default, the way a code field was.

(Transferred from another problem as a hypothesis; not yet verified here.) Fields that are often unprinted can be supplier-level defaults, but how strong the default is varies a lot between fields that share a key. Measure the key-to-label consistency for each field. A field near 60% consistency gives no usable default, even when a sibling field on the same key is near 90%.

- used in 1 experiments, 1 passed the gate
- shown 6 times, opened 0 times
- transferred from problem `invoices-medium` (K-0002)

### K-0003 · candidate

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) Labels often use one canonical format that differs from how the documents print the value. Most early errors are then format errors, not finding errors. Check the label shapes first, along with the conventions for ranges, units and revisions, before diagnosing anything as a reading problem.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- transferred from problem `invoices-medium` (K-0003)

### K-0008 · unverified

**Applies when:** A field mapped from a printed key has a few residual errors and you are deciding whether to chase them or call them label noise.

technician_id follows technician_name in 52 of 60 cases. All 8 minority labels are other technicians' majority IDs, for example Tariq Haddad → T-943 and T-143, and Goran Petrovic → T-217 and T-871. A search for the second technician's name found no cue in c0007 or c0077 (E-0006). The residue reads as labels taken from the wrong record, so the field is at its ceiling.

- used in 1 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `mapping`: 52 of 60 cases agree with their key's majority over 8 keys (87%, need 80%)
- evidence: E-0002, E-0006
- transferred from problem `invoices-medium` (K-0009)

### K-0011 · unverified

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) When most labels of a date field are not supported by the documents and the supplier key splits them almost uniformly, there is no keyed rule to learn. The remaining mismatches should be treated as label noise unless a per-key count of format shapes shows a split.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- transferred from problem `invoices-medium` (K-0012)

### K-0013 · candidate

**Applies when:** A site-level code field is still wrong in every cell, the extractor returns empty, and no mapping has targeted it yet.

site_code is never printed, but site_name determines it in 58 of 60 training cases across 8 sites (seven sites at 100%, Juniper Lane Bakery 92%, Lowther Glassworks 83%). After round 1, site_code is still 58 of 58 stable errors, all empty answers, because E-0002 mapped fault_code and technician_id but left site_code out. The 2 off-majority labels are other sites' majority codes (S-3305, S-4849), so they are likely swapped labels.

*General form:* A code field that is never printed can be almost fully determined by a printed name field, yet stay at zero accuracy only because no mapping was ever aimed at it. Measure each unprinted code against the printed keys before assuming it is hard.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `mapping`: 58 of 60 cases agree with their key's majority over 8 keys (97%, need 90%)
- evidence: E-0001, E-0002

### K-0014 · candidate

**Applies when:** A field's errors are all hinted label_not_in_docs, yet the extractor's answer is the printed value with a small format difference.

asset_tag labels copy the printed tag (36 direct), except at Juniper Lane Bakery and Fenwick Cold Store, where the leading zeros are dropped (20 derived). The stripping follows the site, not the layout (E-0005). The remaining 4 unexplained labels (for example c0014, c0023, c0042) appear nowhere in the documents and should be treated as suspect labels.

*General form:* A label hinted as missing from the documents may be the printed value with a key-dependent transformation. Find the key that decides the transformation before calling the cells unreachable. The few cells the key does not explain are suspect labels.

- used in 1 experiments, 1 passed the gate
- shown 3 times, opened 0 times
- check `support_rate`: 60% of labels are direct (claim: >= 55%)
- evidence: E-0004, E-0005

## What we know about the extractor

### K-0017 · candidate

**Applies when:** A pre tool emits a note that the card text then limits to certain layouts or conditions.

In E-0004 the asset_tag pre tool emitted its "label form: AT-&lt;no zeros&gt;" note on every AT-0 value, because the code had no layout condition. The card said to keep the zeros under MAINTENANCE WORK ORDER. The extractor followed the tool note and cited it, for example in c0007. This produced 15 of the 17 broken asset_tag cells. When a tool note and the card conflict, the extractor takes the tool note.

*General form:* When a deterministic hint from a tool conflicts with a condition written only in the prose instructions, the small extractor follows the tool hint. A guard stated only in prose does not stop a tool hint that fires without it. Put the condition in the tool's code, so that the hint never appears where it does not apply.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 50% over at least 1)
- evidence: E-0004

## Which fixes work

### K-0004 · proven

**Applies when:** a field's errors are mostly label_not_in_docs and the extractor correctly returns empty

Verified here. In E-0002, mappings for fields that are never printed (technician_name to technician_id, fault_class to fault_code) fixed 55 and 52 cells with 0 broken, and +56 on unseen cases. When labels are missing from the documents but predictable from a printed key, a learned mapping works. Choose the mapping mode by whether the field is ever printed. This rests on 1 experiment covering 2 fields.

- used in 4 experiments, 3 passed the gate
- shown 6 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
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

### K-0012 · candidate

**Applies when:** An identifier or code field is never printed but a printed name or class is consistently paired with it.

In E-0002 the two parts of this lesson worked together. Mappings on the high-consistency keys fixed fault_code (+55) and technician_id (+52). For priority, no approved key was consistent (fault_class 40 to 75%), and a stepwise card rule on the printed response hours fixed 54 cells with 0 broken. This rests on 1 experiment; whether the hour bands between observed values hold has not been tested separately.

*General form:* Unprinted codes are often functions of a printed key; measure consistency first, map where it is high, and use printed cues in a numbered rule where no key fits.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0002

### K-0015 · candidate

**Applies when:** A test run shows a neighbouring field losing one cell after an edit whose card text never mentions that field, while the run's noise level is already several cells.

Treat it as likely noise. Resend the same edits with that explanation and let the gate measure it on every case, rather than withdrawing a correct fix. (Written with E-0003: accepted, +57.0 cells.)

*General form:* A single broken cell in a small sample, in a field the edit does not mention, is within run-to-run noise. Do not delete a correct edit for it.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- evidence: E-0003

### K-0019 · candidate

**Applies when:** A label transformation such as dropped zeros applies to only some cases, and a guard built on a visible correlation misfired on many cells.

Before writing the guard, open a few cases on each side of it and compare the printed string with the label. Then crosstab the label shapes against the candidate keys and choose the key with the highest consistency. Keep the tool silent everywhere else. (Written with E-0005: accepted, +18.5 cells.)

*General form:* Verify against printed-versus-label pairs which key really separates transformed from untouched labels before building a guard, and make the tool act only under that key.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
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

Verified here over 2 experiments. The trainer predicted 100 and 90 fixes, and the runs measured 199 and 159, a mean shortfall of 84 cells. Both edits applied one mechanism to whole fields of about 55 to 60 cells each. If an edit applies a mechanism to every record that shares a key or format, the fix count is set by the size of that class, not by the examples inspected. Predict from the class size minus suspected noisy labels.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -84.0 cells over 2 experiments (claim <= -50.0)
- evidence: E-0001, E-0002
- transferred from problem `invoices-medium` (K-0005)

### K-0018 · candidate

**Applies when:** You are writing prediction_fixed and prediction_broken for an edit that applies a mechanism across a whole key or format class.

Over 5 experiments, predicted minus measured fixes averages -39.6 cells. Every one was an undercount, including E-0005, which predicted 11 fixed and 2 broken and measured 17 fixed and 0 broken. The predictions counted the cases inspected, not the size of the class the mechanism fires on.

*General form:* Predict fixes as the number of records in the class the mechanism touches, minus the tabulated records where the label disagrees. A count of the examples you read systematically undershoots.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -39.6 cells over 5 experiments (claim <= -10.0)
- evidence: E-0001, E-0002, E-0003, E-0004, E-0005

### K-0020 · candidate

**Applies when:** You are about to judge whether a key is consistent enough to carry a mapping or memory value, using cases you have opened.

In E-0006 the trainer judged the Tariq Haddad key at 3 of 4 from the cases it could see. The code-run count over all training cases was 4 of 7, below the agreement bar, and the planned memory edit had to be withdrawn. The full crosstab also showed which labels the minority cases carried, and that settled the noise question.

*General form:* Take a key's agreement rate from a code-run count over the full training split, never from the subset you inspected. Small visible subsets overstate agreement and hide where the minority labels come from.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `mapping`: 52 of 60 cases agree with their key's majority over 8 keys (87%, need 80%)
- evidence: E-0006

## Retired (kept so a failed idea is not re-learned)

- K-0016 (fixing): Tabulate stripped against kept cases by layout header (JOB CARD or Work request strip the zeros, MAINTENANCE WORK ORDER keeps …[truncated] — *Found false by E-0005: the layout header does not separate stripped from kept labels. 12 cases on JOB CARD and Work request layouts keep their zeros (N-0073 to N-0084). Site_name separates them instead, and the site-keyed guard gained +18.5 cells with 0 broken. The method survives in revised K-0019.*

