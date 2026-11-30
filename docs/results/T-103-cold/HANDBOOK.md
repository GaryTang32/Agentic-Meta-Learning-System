# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

10 live items, 0 retired.

## What we know about the data

### K-0002 · candidate

**Applies when:** You are about to fill a site or technician code field from a printed name, or you are judging whether a cell that disagrees with the mapping is the extractor's fault.

The site name decides the site code in 52 of 60 training cases (87%, 8 keys). The technician name decides the technician id in 54 of 60 (90%). The minority labels are scattered over other keys' codes, for example Fenwick Cold Store has 15 cases of S-8302 plus one each of S-4110 and S-9776. That scatter fits label noise, not a second rule. Corran Bay Terminal (n=2, split 1/1) has no usable majority, and learn_mapping rightly skipped it.

*General form:* When a hidden code follows a printed name, measure per-key consistency first. If it sits near 85–90% and the off-majority labels are other keys' codes spread thinly, treat the remainder as label noise and write no exceptions. Leave keys with two cases and no agreement unmapped.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- check `mapping`: 54 of 60 cases agree with their key's majority over 8 keys (90%, need 80%)
- evidence: E-0002

### K-0007 · candidate

**Applies when:** You are about to write another mapping or keyed rule for priority, or deciding whether its remaining errors can be fixed at all.

No priority label matches the documents as printed (60 of 60 unexplained). Two printed signals drive it. The first is the Priority word: Urgent = P1 in 6 cases (E-0003). The second is the "Response required within N hours" line. Windows of 4 hours or less give P1 in all 6 cases, at 2 and 4 hours (E-0003, E-0004). Windows of 8, 24, 48 and 72 hours contradict each other: 72 hours is P2 in c0025 but P3 in c0047. Visible keys do not help. site_name agrees with its majority label in only 48% of cases (29 of 60, 8 keys). fault_class agrees in only 42–57% per class. Treat the roughly 9 remaining stable errors as contradictory or unrecoverable labels, not as a rule still to be found.

*General form:* A code field can be set by a printed signal for some of its values and be inconsistent for the rest. Once the consistent part is captured and every visible key sits near chance, the remaining errors are label noise. Further rules will only fit individual cases.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 95%)
- evidence: E-0003, E-0004

### K-0009 · candidate

**Applies when:** You are deciding whether to keep working reported_date, or another date field whose remaining errors are labelled label_not_in_docs.

Five of reported_date's 6 stable errors are label noise and cannot be fixed. They are c0095, c0097, c0113, c0116 and c0117, with offsets of −39, −40, −73, +150 and +12 days and no constant shift. Two of these labels equal another case's printed date at the same site, but the shifted-row idea was tested and failed. In c0095, none of the 3 other mismatching labels matched the neighbour case (C-0001 predicted at least 2), and c0116 had no other mismatch. The extractor's converted printed date is correct on all 5, so the field stays at about 54/60 whatever the bundle says.

*General form:* When wrong date labels sometimes equal a date printed on a different record, test before believing a row shift. Check whether that record's other mismatching values also match it. If only the date coincides and the offsets vary, the labels are isolated noise, and no edit can recover them.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 98% of labels are unexplained (claim: >= 90%)
- evidence: E-0005

## What we know about the extractor

### K-0003 · candidate

**Applies when:** A field comes back empty on every case, and its card says the value is normally not printed or tells the extractor to return empty when nothing is found.

The extractor follows a "not printed → empty" card instruction literally. It returned "" on all 163 clean cells of site_code, fault_code and technician_id. With memory entries loaded and a card saying "use memory entry first, then a printed code, then empty", it used the entries on essentially all of them: fault_code +55, site_code +52 and technician_id +56, against 3 broken (E-0002). This rests on one experiment, but every cell of three fields moved. The rival explanation is that the card rewrite alone fixed them, which is ruled out because the code values appear in no document.

*General form:* A small extractor obeys an explicit empty-fallback instruction even when it holds knowledge that could answer. It does use loaded memory if the instruction names memory as the first source. An all-empty field with a not-printed instruction should be read as an instruction problem plus missing knowledge, not as a reading failure.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0002

## Which fixes work

### K-0001 · candidate

**Applies when:** A code field is empty on every case, its label is in no document, and crosstab shows a printed name field leads to one code in at least about 80% of cases.

Use learn_mapping keyed on the visible name, with at least two agreeing cases per key. Rewrite the card so the memory entry comes first, a printed code second and empty last. In E-0002 this fixed 163 of 163 error cells across three code fields, with 3 broken. Key consistency was 87% for site and 90% for technician, and the minority labels were left as noise.

*General form:* When an identifier is never printed but a printed name maps to it consistently (about 80% or more), learn it as a keyed mapping with a minimum-agreement threshold. Have the instructions name memory as the first source. Confirm the consistency with a count before mapping; do not assume it from a few examples.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `mapping`: 52 of 60 cases agree with their key's majority over 8 keys (87%, need 80%)
- evidence: E-0002

### K-0005 · candidate

**Applies when:** A label drops formatting such as leading zeros that the page prints, and some cases keep it.

Asset_tag zero-stripping depends on the site, not on the global layout. Inverloch Distillery stripped 7 of 7 tags, while Fenwick Cold Store stripped 13 of 18. c0005 keeps its zeros, which rules out a global strip. A keyed rule written in words for the two sites gained +19 on asset_tag (E-0003). The lint rejects rule text that contains a worked value from a training case. Afterwards code re-marked 7 asset_tag cells as conflicting, which fits the Fenwick minority being label noise rather than a second convention.

*General form:* When labels change the printed form in only some cases, look for a visible key that splits the cases by label shape and write the rule per key. Use a global normaliser only when no case keeps the printed form. Expect the minority shape under a mostly consistent key to stay wrong.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `experiments`: 3 of 3 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0003

### K-0006 · candidate

**Applies when:** A code field is derived from a printed numeric window on documents with no explicit code line, and some values of the window have contradictory labels.

Write a rule only for the window values whose labels agree across at least 3 cases, and leave the contradictory values on the default. In E-0004 the agreeing part was 2 hours = P1 in 3 of 3 cases, and it gained +4.5 on priority. The original advice to treat a break in an untouched field as noise was wrong. In E-0004 the pre-gate check flagged asset_tag and the trainer dismissed it. The gate then measured asset_tag −2.0 and follow_up −1.5, against a target noise of 0.87. Net gain fell to +0.5 overall and +0.5 on unseen cases.

*General form:* When a numeric value maps to a code, pool the cases by value and write rules only for the values that agree. Do not dismiss a reported change in a field the edit did not target. Rewording one field's instructions can shift the extractor's output on other fields. Compare the size of the off-target loss to the measured noise before calling it noise.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `experiments`: 3 of 3 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0004

## How to generalise

### K-0010 · candidate

**Applies when:** A few wrong labels look as if they were copied from a neighbouring record, and you are tempted to write a rule or a lookup for it.

In E-0005 the trainer named a falsifiable prediction before editing: if c0095's labels came from c0010, then at least 2 of its other wrong cells would match c0010. It checked this by reading the two cases and made no edits. The prediction failed (0 of 3), so no rule was written, and the 54 correct cells were not put at risk. The test cost four case reads and no gate run.

*General form:* Before encoding a "copied from another record" explanation, predict a second consequence that has to hold if the explanation is true, such as other fields matching the same record. Check it by reading the records, without editing anything. A single coincident value is not enough to justify a rule.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -47.8 cells over 4 experiments (claim <= -10.0)
- evidence: E-0005

## How the trainer should work

### K-0004 · candidate

**Applies when:** You are writing the predicted-fixed number for a proposal that addresses one systematic cause across whole fields.

Over 4 experiments the trainer under-predicted fixes by 47.8 cells on average. The error is concentrated in whole-field fixes: E-0001 predicted 120 and measured 217, and E-0002 predicted 90 and measured 163. Those predictions were scaled from sampled notes instead of the fields' error counts. Narrow fixes came closer. E-0004 predicted 3 and measured 4. E-0003 predicted 14 and measured 34, mostly because asset_tag gained +19 when about 11 cells were expected.

*General form:* Predict from the target fields' total error counts times an expected hit rate, not from the examples inspected. The gap between prediction and result grows with how many cases one cause explains, so sample-based predictions fail worst on fixes that cover whole fields.

- used in 2 experiments, 2 passed the gate
- shown 2 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -47.8 cells over 4 experiments (claim <= -10.0)
- evidence: E-0001, E-0002, E-0003, E-0004

### K-0008 · candidate

**Applies when:** The pre-gate check reports a break in a field your edit did not target, and you are about to resend the edit unchanged.

In E-0004 the trainer argued that its edit could not touch asset_tag, called the reported break a run-to-run flip, and resent the edit unchanged. The gate measured −3.5 cells across two non-target fields, which cancelled most of the +4.5 target gain. The edit passed only because the gate scores target gain. This rests on one trial, but it is the only time a check warning was overridden, and the warning turned out to be correct. Rival explanation: noise alone. The off-target loss was four times the target noise of 0.87, which rules this out.

*General form:* Reasoning that an edit "cannot affect" another field is not evidence against a measured change in that field. For a prompted extractor, any instruction text can shift other outputs. Treat a check-reported off-target break as real until a repeat run shows otherwise.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `experiments`: 3 of 3 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0004

