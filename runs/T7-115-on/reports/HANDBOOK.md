# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

16 live items, 0 retired.

## What we know about the data

### K-0002 · candidate

**Applies when:** A code field (site_code, technician_id, fault_code) is still empty because the code is never printed, and the next step is choosing a key field for a value mapping.

All three code fields are absent from every training document, but each follows one printed field closely:
- site_name decides site_code in 58 of 60 cases (97%).
- technician_name decides technician_id in 57 of 60 (95%).
- fault_class decides fault_code in 52 of 60 (87%).
Lubrication is the weak class for fault_code at 7 of 10. Single minority cells such as Lowther Glassworks → S-8473 and Fenwick Cold Store sharing S-9239 with Aldgate are likely suspect labels, not sub-rules.

*General form:* A field whose code never appears in the documents can still be fully derivable when another printed field maps onto it almost one to one. Measure that mapping's consistency per key before calling the field unsupported. Treat the few minority cells as suspect labels.

- used in 1 experiments, 1 passed the gate
- shown 6 times, opened 0 times
- check `mapping`: 57 of 59 cases agree with their key's majority over 8 keys (97%, need 90%)
- evidence: E-0001

### K-0003 · candidate

**Applies when:** Priority still has stable errors after the bootstrap card, and the trainer is about to extend the printed-word mapping.

No priority label is supported by the documents (60 of 60 unexplained). After E-0001, all 22 stable errors except c0014 and c0044 are P1 labels, which covers all 20 P1 cases. Of those P1 cases, 14 came back empty and 6 came back as P2. The four-case High/Normal and 24h/72h mapping covers P2 and P3 and never reaches P1. The signal that marks P1 has not been identified, and the cases needed to find it are the 20 listed above.

*General form:* A mapping inferred from a handful of cases can cover the frequent values and miss one value entirely. When every error of a field shares one label value, that value has an unfound cause. It is not noise.

- used in 1 experiments, 1 passed the gate
- shown 5 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 90%)
- evidence: E-0001

### K-0014 · candidate

**Applies when:** You are reopening total_cost (or another derived money field) whose labels are one cent below what half-up rounding gives.

c0018 (1.25 × 68.50 = 85.625, label 85.62) and c0119 (51.375 + 28.30 = 79.675, label 79.67) fit truncation. They equally fit language-default rounding: 85.625 is an exact binary tie that half-even sends to 85.62, and the float sum for c0119 may sit just below .675. A float artefact alone cannot explain c0018, because that value is exactly representable. Two cases fit both rivals. The case that separates them is an exact tie with an odd preceding digit (for example x.375) or a third decimal of 6 to 9.

*General form:* When computed money labels sit one cent below half-up rounding, truncation and the default rounding of the generating program (half-even plus float drift) are both live. Compute each rival on each case, including whether the value is an exact binary tie, before naming the convention.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `support_rate`: 53% of labels are unexplained (claim: >= 50%)
- evidence: E-0007

### K-0015 · candidate

**Applies when:** You are considering reopening priority after it was parked, or looking for a key that splits its 4-hour response-window cases.

Priority labels are never printed (60 of 60 unexplained), and site_name does not key them: every site with n≥4 sits at 43–60% consistency. The three 4-hour window cases carry three different labels at three sites (c0014 Hollins P3, c0084 Aldgate P2, c0110 Inverloch P1), and fault_class is mixed as well. After the card, only 4 open cells (8h and 48h windows) can be reached, against a gate threshold of 4.6.

*General form:* When a field's labels are never stated in the documents and no available key reaches about two-thirds consistency, the residual errors left after the dominant rule cannot be reached by any rule. Count the cells that remain reachable and compare that count with the gate threshold before trying again.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 95%)
- evidence: E-0008, E-0010

## What we know about the extractor

### K-0009 · candidate

**Applies when:** You have written a keyed memory entry that asks the extractor to change a printed value (strip, pad or reformat it) instead of copying it, and you are about to trust its predicted fix count.

In E-0006 the site-keyed asset_tag entry ("write the digits without leading zeros") was loaded on every target case, and the extractor still mostly copied the printed tag. On c0018 it ignored the entry on both repeats. On c0055 it followed it on one repeat of two. The step fixed 4 of the 10 predicted cells. The card's copy-exactly instruction wins over a memory note that asks for a transformation.

*General form:* A small extractor follows a memory note that asks it to transform a printed value much less reliably than a note that supplies a value, because a card instruction to copy what is printed competes with the note and usually wins. Expect partial and repeat-unstable compliance. Read the transcripts on both repeats before counting such cells as fixed.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 37% of labels are unexplained (claim: >= 30%)
- evidence: E-0006

### K-0010 · candidate

**Applies when:** A card maps numeric windows or thresholds to categories with a range phrase ("within 24 hours gives X"), and the documents print values the card does not name.

After E-0005, the priority card says that any response within 24 hours (other than 2) gives P2. The extractor does not apply this to unlisted values. In c0015 on v005 it quotes "Response required within 8 hours" as its source and still returns not_found on both repeats. In E-0008, adding explicit 8-hour and 48-hour rows turned all 4 targeted cells right. The extractor applies listed values and does not interpolate a range phrase.

*General form:* A small extractor reliably applies a mapping for a value the instruction names, and unreliably evaluates a range or inequality for values it does not name. It often returns empty or a neighbouring tier, and the answer differs between repeats. Name each printed value that occurs instead of relying on a range bucket.

- used in 1 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 95%)
- evidence: E-0005, E-0008

## Which fixes work

### K-0001 · candidate

**Applies when:** The errors tool marks a label as having "direct" support, but the extractor returned empty and the field's source line seems missing in that case.

For warranty, the "direct" support marking on empty-output NO cases came from a token match on "No" in unrelated text, not from a warranty line. The trainer confirmed this by reading c0005, c0024, c0055 and c0079. Treat such cases as labels the documents do not state unless a key predicts them at 100%.

*General form:* A support marker computed by token matching can credit a short label value to unrelated text. Read a few of the cases before trusting the marker for short values like yes/no.

- used in 0 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0002

### K-0004 · candidate

**Applies when:** A yes/no field is empty because its line is not printed in some cases, and a key field predicts the label perfectly for some key values and only partly for others.

In E-0002, the manufacturer → warranty mapping was applied only when no warranty line was printed, and only for the two makers at 100% (Orsini 10 of 10, Tannhauser 8 of 8). It fixed exactly the 13 cells predicted and broke none. The makers at 62–80% were left out, and the silent NO cases were left unresolved instead of defaulted. This rests on one experiment.

*General form:* A key-based default applied only when the field is silent, and only for key values with perfect consistency, can fix cells precisely without touching printed cases. Leave out keys whose consistency is mixed rather than defaulting to their majority. One trial so far.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0002

### K-0006 · candidate

**Applies when:** A code field is empty because its code is never printed, and a printed key field predicts the code at 85% or more across cases.

A per-key value mapping, keeping values with two or more agreeing cases, fixed all three code fields in E-0003. It gained +170 cells on training and broke 0. On unseen cases it gained +59, which was 59 of 59 unseen error cells, so the mapping transferred completely. The off-majority cells left over, such as the Lubrication and Mechanical stragglers, did not need sub-rules. Code moved them to conflicting.

*General form:* When a target field never appears in the sources but a printed key predicts it at high consistency, a per-key value mapping transfers fully to unseen cases. Skip key values with thin support, and leave the few cells that disagree with the majority as suspect labels instead of writing exceptions for them.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0002, E-0003

### K-0007 · candidate

**Applies when:** A code field's format line lists fewer values than the labels use, so some labels can never be output, and the card's steps do not map a printed signal to the missing value.

Check the format line against the label profile first; in E-0005 the format line forbade P1, which caused the empty answers. Add one explicit step per printed signal value that maps to the missing tier. Do not leave neighbouring values (4-hour, 8-hour) to a range default: the extractor did not apply that default, and E-0005 broke 5 cells while 18 were fixed. Rule fixes on label_not_in_docs errors have passed the gate 3 of 3 times so far.

*General form:* When a categorical field's output format omits a value that the labels use, widen the format and add a step for each printed signal value that maps to it. Also name the adjacent printed values explicitly, instead of relying on a broader range default that the extractor may not evaluate.

- used in 1 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- check `experiments`: 3 of 3 matching experiments passed the gate (100%; claim >= 60% over at least 3)
- evidence: E-0005

### K-0008 · candidate

**Applies when:** A field's errors are a dropped or added leading zero, and the label's digit count is uniform within one key value but differs from the printed form.

Run crosstab with shapes="true" on the candidate key. At Marlow Creek Dairy (10 of 11) and Birchfield Foundry (7 of 7) the asset_tag labels drop the leading zero, while other sites keep it. A site-keyed memory rule was accepted but fixed only 4 of 10 cells. The entry was loaded and ignored on c0018 on both repeats, and followed on c0055 on one repeat of two. The shape finding holds; the keyed-memory delivery covered less than half the cells.

*General form:* A per-key shape crosstab can separate a real key-bound formatting convention from scattered label noise. But a keyed note that asks the extractor to transform a printed value is only partly followed. Treat the acceptance as partial coverage, and confirm compliance in transcripts on several target cases before counting the convention as handled.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `support_rate`: 37% of labels are unexplained (claim: >= 30%)
- evidence: E-0006

### K-0012 · failed

**Applies when:** You are about to add explicit per-value rows to a card that maps printed numeric windows to categories, with two or so agreeing cases per value.

In E-0008, explicit rows for 8 hours (P2, 2 cases) and 48 hours (P3, 2 cases), read from the live document only, fixed all 4 targeted priority cells, with 1 break, exactly as predicted. They still gained -0.5 on 10 unseen priority error cells and were rejected. Their ceiling (net +3) was below the gate threshold of 4.6. Rows backed by two cases per value fit the shown cases but showed no transfer. The superseded-document guard held, so the rows were not the cause of the rejection.

*General form:* Per-value rows built from two agreeing cases each reliably fix the cases they were written from, but in one trial they did not transfer to unseen cases. Treat such rows as fitting, not as a convention, until unseen cases move.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 95%)
- evidence: E-0008

### K-0016 · candidate

**Applies when:** You are choosing a fix for errors marked "label not in docs" and wondering whether a rule can work on them at all.

Rule fixes on label_not_in_docs errors passed the gate in 3 of 4 experiments. The three that passed were broad: E-0001 (+236), E-0003 (+170) and E-0005 (+12.5). The one that failed, E-0008, targeted 4 cells and gained +2.5 against a threshold of 4.6. The fix type is sound; failure came from narrow scope, not from the kind of fix.

*General form:* Rules that encode an unstated labelling convention usually pass when they cover a whole pattern. They fail when they are aimed at a handful of leftover cells whose total gain is below the noise threshold. Judge such a proposal by how many cells it can reach, not by whether the rule is right.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 3 of 4 matching experiments passed the gate (75%; claim >= 60% over at least 2)
- evidence: E-0001, E-0003, E-0005, E-0008

## How the trainer should work

### K-0005 · candidate

**Applies when:** The trainer is writing a predicted-fix count for a fix that applies a rule or mapping across every case of a field, and its notes cover only a sample of those cases.

Over 6 experiments, predictions average 42.5 cells below measured. Almost all of that gap comes from broad mappings: E-0001 predicted 110 and measured 230, and E-0003 predicted 36 and measured 170. Fixes that list their target cases were close or exact: E-0002 13/13, E-0008 4/4 fixed and 1/1 broken, E-0005 11 against 18. E-0006, a transform memory, over-predicted at 10 against 4.

*General form:* Predict from the number of cases sharing the targeted feature, not from the cases in your notes. Then discount that count by the observed compliance of the extractor with that form of instruction. An undercount comes from sampling. An overcount comes from assuming the model will obey a new instruction.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -42.5 cells over 6 experiments (claim <= +0.0)
- evidence: E-0001, E-0002, E-0003, E-0005, E-0006, E-0008

### K-0011 · candidate

**Applies when:** You are assigning cases to a mechanism in a diagnosis, partly from a consultation reply or a search hit rather than from reading the case yourself.

E-0005 listed c0110 as a "within 2 hours" case on the senior's report. The transcript shows its live document prints "within 4 hours". It stayed wrong after the fix and is still a stable error. The trainer had not opened c0110, and in E-0006 it did not check that the memory rule reached c0018 before submitting.

*General form:* Every case you assign to a mechanism should be verified by reading its printed evidence yourself. A secondhand report or a search summary can misfile a case, which inflates the prediction and hides a different mechanism. Before submitting a fix you already have doubts about, confirm it on one visible target case.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -51.0 cells over 5 experiments (claim <= -20.0)
- evidence: E-0005, E-0006

### K-0013 · candidate

**Applies when:** You have a numeric prediction for a narrow fix and are about to spend a run on it.

E-0008 predicted 4 fixed and 1 broken, a net of +3. The gate threshold for priority was 4.6 (noise ±2.3). The run measured exactly the prediction and was rejected, along with a repair turn. Only 4 of priority's 8 errors were in reach of the mechanism, so no outcome could have passed. The rejection was computable before the run.

*General form:* Compare the predicted net (fixes minus breaks) and the ceiling of reachable error cells with the acceptance threshold before running. When the ceiling is below the threshold, widen the fix to more cells or park it; running it only spends budget on a known rejection.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -42.5 cells over 6 experiments (claim <= +0.0)
- evidence: E-0008, E-0010

