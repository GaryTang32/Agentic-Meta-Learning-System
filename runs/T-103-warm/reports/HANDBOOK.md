# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

20 live items, 1 retired.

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
- shown 2 times, opened 0 times
- transferred from problem `invoices-medium` (K-0003)

### K-0008 · unverified

**Applies when:** A mapping from a printed key leaves residual cells whose labels disagree with the key's majority, and you are tempted to add exceptions for them.

In all three mapped code fields, almost every minority label is another key's majority value. For site_code these are S-4110 under Fenwick and Garrow. For fault_code, F-17 and F-63 appear under other classes. For technician_id, T-642, T-907, T-697 and T-363 appear under other names. Only S-6790 and S-9776 are not some key's majority. The residuals are therefore copied labels, not real exceptions, and exceptions should not be written for them.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `mapping`: 54 of 60 cases agree with their key's majority over 8 keys (90%, need 85%)
- evidence: E-0002
- transferred from problem `invoices-medium` (K-0009)

### K-0011 · unverified

**Applies when:** A date field's leftover errors are label_not_in_docs and you are deciding whether a keyed or offset rule could still fix them.

Verified here on reported_date. 59 of 60 labels (98%) are unexplained by the documents. site_name predicts the label in only 10 of 60 cases (17% over 8 sites). The three inspected residuals (c0095, c0097, c0116) fall 33, 40 and 70 days after completed_date, so there is no constant offset. Treat the residuals as label noise. The exception is c0003, which is off by one day and has a normalised label, so it is a reading error and not noise.

- used in 1 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- check `support_rate`: 98% of labels are unexplained (claim: >= 95%)
- evidence: E-0006
- transferred from problem `invoices-medium` (K-0012)

### K-0013 · candidate

**Applies when:** You are about to touch asset_tag formatting, or are deciding whether its remaining few errors are worth another edit.

The documents print zero-padded tags and the extractor copies them, while about 42% of labels strip the zeros. Label shape follows site_name: Inverloch Distillery 7 of 7 unpadded, Fenwick Cold Store 15 of 18 unpadded, Garrow Hill Quarry 12 of 12 padded, Juniper Lane Bakery 9 of 10 padded. Keyed rules on those two sites fixed 24 cells with 0 broken, and 6 of 7 unseen error cells (E-0003). The remaining 3 errors are different tag values or off-pattern sites, not padding, so treat them as suspect labels.

*General form:* When labels of one field follow two formats and the documents print only one, a format rule alone cannot pass the share of the larger group. A printed key that sorts records by format can lift that ceiling. Leave the few records the key does not explain alone.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `label_regex`: 25 of 60 labels match (42%, need 40%)
- evidence: E-0001, E-0003

### K-0014 · candidate

**Applies when:** You are considering another edit to priority after the response-window rule, with about 11 stable errors left.

All 60 priority labels are unexplained by the documents. A printed window of 4 hours or less reliably gives P1 (E-0004, +10). Windows longer than 4 hours are mixed. About 5 of 19 are P2 and the rest P3, and the same window value splits both ways (8h: 2 P2 and 1 P3; 72h: 1 P2 and 2 P3). site_name, manufacturer and fault_class each predict at most 60%. No further priority edit is justified. c0014 (Normal→P2) and c0097 are suspect labels.

*General form:* When a printed trigger sets a label only over part of its range, encode that part and stop. Over the rest of the range, if the same trigger value carries different labels and no key passes about 60%, the remaining errors are not learnable.

- used in 2 experiments, 1 passed the gate
- shown 3 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 95%)
- evidence: E-0004, E-0005

### K-0021 · candidate

**Applies when:** You are considering a keyed default or a format change for labour_hours, or judging whether its residual labels are independent noise.

All 60 labour_hours labels have the shape d.dd, normalised from printed "Time on site: X h". site_name does not predict them: consistency per site is 17–50%, and 17% on Fenwick Cold Store, the largest site with 18 cases, so no keyed default exists. The value 4.00 recurs across at least six sites. Both unsupported residual labels (c0006, c0007) are 4.00, so the two "one-offs" may share one cause. This rests on one experiment.

*General form:* A numeric field copied from a per-record printed line shows no record-level key, so a keyed default will not help it. When several unsupported labels share one exact value, count that value across all labels before treating them as independent noise.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `label_regex`: 60 of 60 labels match (100%, need 100%)
- evidence: E-0008

## Which fixes work

### K-0004 · candidate

**Applies when:** A field's errors are mostly label_not_in_docs, the extractor correctly returns empty, and some printed field might predict the label.

Three never-printed codes (site_code, fault_code, technician_id) were filled by learn_mapping (always) from site_name, fault_class and technician_name. Majority consistency was 87%, 88% and 90% over 60 cases. Together with card text saying "use the memory entry, else empty", the edit fixed 163 cells and broke 1, with +54 on unseen cases (E-0002). This is one experiment, but the gain covers almost every clean cell of the three fields.

- used in 1 experiments, 1 passed the gate
- shown 8 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 90% over at least 1)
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

**Applies when:** A format convention such as zero-padding splits the labels of one field into two shapes, and the printed value is always the long form.

Crosstab the label shape against every approved key and write a keyed rule only for keys with high consistency. Describe the transformation in words with no example values, since the lint rejects rule text containing training answers. (Written with E-0003: accepted, +24.0 cells.)

*General form:* When label shapes are mixed, find the printed key that separates them. Write a keyed rule for the minority shape, describe the transformation without quoting answers, and leave the default as copying the page.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- evidence: E-0003

### K-0016 · candidate

**Applies when:** You have a numeric trigger in the documents (a window, threshold or amount) that appears to set a code, and your evidence is mostly error cells.

The first version of the response-window rule also mapped windows of 8 hours or more to P2. Checking correct cells with the same windows (c0010, c0044 labelled P3; c0072, c0025 labelled P2) showed that half was mixed, and it was dropped (E-0004). The 4-hours-or-less → P1 half fixed 11 cells and generalised to 3 unseen cells. Its one remaining contrary case, c0093 (2 h, labelled P3), was not found before the run; it is a suspect label and not a reason to drop the rule.

*General form:* When a rule is derived from error cells, test it against every record that shares the trigger, including those already answered correctly. Keep the ranges where agreement is near-complete. Drop ranges that split, and treat a lone contrary record inside a clean range as a suspect label.

- used in 1 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- check `experiments`: 3 of 3 matching experiments passed the gate (100%; claim >= 90% over at least 3)
- evidence: E-0004

### K-0019 · candidate

**Applies when:** A yes/no field defaults to NO when its printed line is missing, yet labels say YES for some of those cases.

Follow_up defaults to NO when the "Follow-up required:" line is missing. Remarks saying a return visit is needed (c0014, c0028, c0029, c0096) or "inspect again" (c0027, c0031, c0036) were label YES in 7 of 7 cases and NO in none. The ordered rule (printed line, then Remarks, then NO) was accepted in E-0007: predicted 6, measured 3 fixed and 0 broken, +1 on unseen cases. Two residual YES labels (c0064, c0106) have no signal in the documents and stay as conflicting labels.

*General form:* When a boolean field has a default for a missing source line, tabulate the shared free-text phrases against the label across every record that lacks the line. If no phrase occurrence carries the default label, add an ordered fallback: printed line, then free text, then default. Rest the rule on the phrase meaning, not on a list of the sentences seen. Expect fewer scored fixes than signal cases when some of those cells are excluded from scoring.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 4 of 4 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0007

### K-0020 · candidate

**Applies when:** You are about to skip a field because its remaining errors carry the label_not_in_docs hint.

The label_not_in_docs hint only means the label is not printed verbatim. It does not mean the label cannot be derived. In this run, rule edits aimed at such cells passed the gate 4 of 4 times. Examples: E-0004 inferred priority from a printed response window (+10). E-0007 inferred follow_up=YES from Remarks phrases when the Follow-up line was missing (+3 training, +1 unseen). Each worked because a printed trigger, checked against every record that has it, never co-occurred with the opposite label.

*General form:* A "label not in the documents" hint marks labels that are not copied verbatim. Some of those labels can still be inferred from another printed trigger. Before closing such cells as noise, tabulate candidate triggers against the label across all records. If a trigger never co-occurs with the opposite label, a rule on it can pass the gate. Close the cells only when no trigger separates the labels.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 4 of 4 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0004, E-0007

## How to generalise

### K-0009 · unverified

**Applies when:** You are turning a few case notes into a rule and must judge whether it will carry to cases you have not inspected.

The asset_tag rule was keyed on a site split measured across all 60 labels, and it fixed 6 of 7 unseen error cells (E-0003). The priority window rule was built from 6 inspected cases plus a handful of checks, and it fixed 3 of 7 unseen error cells, with one contrary training case missed (E-0004). This rests on one experiment of each kind, so it is a tendency, not a measured rate.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 3 of 3 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0001, E-0002, E-0003, E-0004
- transferred from problem `invoices-medium` (K-0010)

### K-0017 · candidate

**Applies when:** You need the label distribution of every record sharing a trigger, but have only opened the error cases and a few others.

In E-0005 the trainer opened 9 long-window priority cases (5 P2, 4 P3). The other long-window cases were not on the error list, so their labels must equal the extractor's output (P3). That put P2 at about 5 of 19 and showed that a "window over 4 hours gives P2" rule would be net negative. Checking the 4 opened P3 cases against the error list agreed with this, which supports the method.

*General form:* Cells the current model answers correctly carry labels equal to its output. You can therefore get a trigger class's full label distribution from the error list plus the model's outputs, without opening every record. Use this count, not the inspected sample, to judge whether a rule over that class gains or loses.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 90%)
- evidence: E-0005

## How the trainer should work

### K-0005 · unverified

**Applies when:** You are about to write prediction_fixed for an edit that applies one mechanism to a whole field, format or key class.

The trainer under-predicted fixes in the 4 whole-class edits (150→232, 30→163, 12→24, 6→11). In each it predicted the number of examples inspected, while the edit reached every cell sharing the key. E-0007 went the other way: it predicted 6 from 7 visible signal cases and measured 3, because those cells were label_not_in_docs and not all were scored as clean. The mean bias over 5 is -45.8.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -45.8 cells over 5 experiments (claim <= -5.0)
- evidence: E-0001, E-0002, E-0003, E-0004, E-0007
- transferred from problem `invoices-medium` (K-0005)

### K-0018 · candidate

**Applies when:** You are about to close a field as unfixable label noise and spend no edit on it.

In round 3 the trainer closed priority and reported_date without tabulating a trigger (E-0005, E-0006). In round 5 it tabulated before closing labour_hours (E-0008), but its diagnosis named only 3 of the 5 stable error cells. It skipped c0088, a reading error with label 8.00 against a cited 1.5 h. That label could bear on the very estimate-fallback rule the trainer rejected for lack of a second case. The trainer also counted its trigger over 40 visible cases rather than all 60 labels. A closure is complete only when every stable error cell is accounted for and the denominator is the whole split.

*General form:* Closing a field with no edit is justified only after every remaining error cell has been examined by name and the trigger has been counted over the whole labelled split. An unexamined cell can be the second instance that a rejected rule was waiting for.

- used in 1 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `mapping`: 10 of 60 cases agree with their key's majority over 8 keys (17%, need 5%)
- evidence: E-0005, E-0006, E-0008

## Retired (kept so a failed idea is not re-learned)

- K-0012 (fixing): Run crosstab from each printed key to the label. If consistency is high, add learn_mapping with always, and rewrite the card  …[truncated] — *Duplicates K-0004, which now carries the same evidence (E-0002) and measured consistencies. Its general form also over-reached to universal scope on a single experiment. Its noise remark is weakened by the c0017 transcript: total_cost flipped between not_found and derived across repea …[truncated]*

