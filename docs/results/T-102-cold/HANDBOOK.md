# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

14 live items, 0 retired.

## What we know about the data

### K-0002 · candidate

**Applies when:** The trainer is about to map an unprinted work-order code from a printed name or category, and needs to know which keys are proven.

Three codes are never printed, and each follows a printed key:
- site_code follows site_name, with 58 of 60 cases agreeing with the key's majority (97%).
- technician_id follows technician_name (52/60, 87%).
- fault_code follows fault_class (52/60, 87%).

The cases that disagree are scattered single minority labels such as T-401 under three different names. These are likely label noise, not sub-rules. The E-0002 mappings recovered about as many cells as agree with the majority (+57, +52, +55).

*General form:* Unprinted identifier codes in records like these are often fixed lookups from a printed name or category. The scattered single disagreements with the key's majority behave like label noise, not hidden sub-rules.

- used in 1 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- check `mapping`: 58 of 60 cases agree with their key's majority over 8 keys (97%, need 90%)
- evidence: E-0002

### K-0003 · candidate

**Applies when:** The trainer turns to priority (every label unexplained) and must decide whether the printed cues are worth encoding, or whether the field is at a ceiling.

No P-code is printed, and support is unexplained for all 60 labels. The printed cues do explain the labels when converted. Both cue tables were tried on their own:
- E-0005, a card table, took priority from 4.5 to 48.5 correct.
- E-0006, a tool, took it from 4.5 to 57.
The mappings were High→P2, Urgent→P1, Normal→P3 mostly, and response hours of 2–4 h→P1, 8–24 h→P2, 48–72 h→P3. A few cases are left as suspect labels: c0009, c0024 and c0086. The field is not at a ceiling. The open problem is the collateral damage, not the mapping.

*General form:* A field the support classifier calls entirely unexplained can still be almost fully recoverable from printed cue text. Before concluding a ceiling, measure a cue table on the field alone. Treat the few cases it misses as suspect labels.

- used in 2 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 90%)
- evidence: E-0005, E-0006

### K-0007 · candidate

**Applies when:** The trainer sees asset_tag answers copied exactly as printed while the label is shorter, and must decide whether to strip zeros globally or by key.

Asset tags are printed as AT- plus a zero-padded 5-digit number. 22 of 60 labels drop the zeros after AT-. 20 of those 22 come from two sites: Juniper Lane Bakery has 12 cases, 11 at 4 digits and 1 at 3, and Fenwick Cold Store has 8 of 8. The other two are single cells at Hollins Feed Mill and Lowther Glassworks, sites where every other label keeps the padding. These two are better treated as suspect labels than as a third key. Three further labels share nothing with the printed tag and cannot be derived.

*General form:* A format normalisation in the labels can depend on a visible grouping key rather than apply globally. A shape crosstab by that key separates the groups. Isolated off-pattern cells in the other groups are suspect labels and should not be written as exceptions.

- used in 1 experiments, 1 passed the gate
- shown 4 times, opened 0 times
- check `label_regex`: 22 of 60 labels match (37%, need 30%)
- evidence: E-0004, E-0007

### K-0013 · candidate

**Applies when:** The trainer is about to look for a second key (site, manufacturer) to explain the technician_id cells that the technician-name mapping misses.

technician_id follows technician_name. 52 of 60 cases agree with the name's majority (87%). Site does not key it: per-site consistency is 27–67%, and the largest site spreads over three ids. Most remaining stable errors (c0007, c0076, c0077, plus one minority label each under Meszaros and Thornbury) carry an id that is another technician's majority id. That points to cross-assigned labels, not a hidden key. Tariq Haddad is the only weak name: 4 of 7 cases are T-421 (c0064, c0067, c0072, c0111), and all four are currently empty.

*General form:* When an unprinted code is keyed by a printed name and the residual errors carry codes that are other names' majority codes, treat them as label cross-assignment. Test any candidate second key with a crosstab; a key whose per-value consistency stays near chance does not explain them.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `mapping`: 52 of 60 cases agree with their key's majority over 8 keys (87%, need 85%)
- evidence: E-0002, E-0008

## Which fixes work

### K-0001 · candidate

**Applies when:** A field is empty on every case because its value is never printed, and a crosstab shows a printed key whose majority value agrees well above the base rate of the commonest label.

Check the key with crosstab. If consistency is high, add a learn_mapping from the key and tell the card to use the memory entry or else return empty. If the check shows a break in a field you did not touch, compare it with the known noise before you change the edits. (Written with E-0002: accepted, +164.0 cells.)

*General form:* When a value is not in the documents but a visible key predicts it well above the base rate, use a learned mapping on that key rather than a card rule or extraction. Do not apply it when the key's consistency is near the base rate. Treat a drop in an untouched field as noise only when it is within the measured run-to-run flip level and below the gate threshold.

- used in 2 experiments, 1 passed the gate
- shown 6 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0002

### K-0006 · candidate

**Applies when:** A field comes back empty when its printed line is missing, and the unsupported labels are mixed.

On warranty (E-0003), 8 unexplained cases were keyed by manufacturer: Vossloh-Kern 6/6 YES, Orsini Motori 2/2 NO. The rest split 6 YES to 5 NO and got a NO default (39/60 base rate). The fix measured 17 fixed / 2 broken against 7 predicted, and +3 on unseen cases. Most of the gain came from replacing empty answers, not from the keyed entries. One experiment.

*General form:* When a field is empty because its line is absent, a fallback ending in the commonest label recovers most cells. Key-conditioned overrides add value only where the unexplained subset is consistent for that key. Measured once, so treat the share of gain from each part as unconfirmed.

- used in 0 experiments, 0 passed the gate
- shown 5 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 50% over at least 1)
- evidence: E-0003

### K-0008 · candidate

**Applies when:** The trainer is about to write a key-conditioned memory entry that applies a format transformation, and plans to show an example value in it.

In E-0004, both site-keyed asset_tag entries were rejected by lint. Each contained one literal value that was the answer to a single training case, which the gate reads as a list of answers. The priority card in the same experiment was rejected with it, so neither change was measured. One trial, but the gate reason is deterministic.

*General form:* A keyed instruction that carries a literal answer copied from a training case is rejected as memorisation, even when the rule itself is a transformation. State the operation abstractly, with an invented or placeholder example. Do not bundle an unrelated field's edit with an edit that might fail the gate.

- used in 1 experiments, 1 passed the gate
- shown 1 times, opened 1 times
- check `label_regex`: 38 of 60 labels match (63%, need 60%)
- evidence: E-0004

### K-0009 · failed

**Applies when:** A field is empty because the card forbids writing words and gives no conversion table, while the documents print a word or a number that clearly sorts the labels.

The value-to-code table in the card worked on its target: priority went from 4.5 to 48.5 at the first try of E-0005. The experiment was rejected only because total_cost lost 4.5 cells, against an allowed 3.3 and noise of ±1.3. A one-cell break in the trainer's 8-case test run grew to −5 at the gate. A small test-run sample did not predict collateral damage. The table is sound; the record is "failed" because of the side effect.

*General form:* An explicit conversion table fixes empty answers on a cue-bearing field. A one-cell side effect in a small test run can still grow beyond noise at the full gate, so do not dismiss it as noise before the full run.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `experiments`: 2 of 4 matching experiments passed the gate (50%; claim <= 50% over at least 2)
- evidence: E-0005

### K-0010 · failed

**Applies when:** A conversion that works on its target field was rejected for damaging other fields, and the trainer is considering moving it into a tool or a separate extraction group.

Moving the priority mapping into a pre tool with a one-line card did not stop the cost damage (E-0006): total_cost went −5.5 and parts_cost −3.0 on the first try. Splitting priority into its own group then made the damage worse: total_cost −6.0, parts_cost −4.5, warranty −3.0. Across three delivery forms (card table, tool, separate group), total_cost lost 4.5 to 6 cells each time. The interference therefore does not come from the hour wording in the shared card.

*General form:* If collateral damage persists when an edit is moved from the prompt to code and then to an isolated extraction call, prompt wording is not the cause. Stop relocating the edit and find the mechanism in the damaged cells.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 0 of 1 matching experiments passed the gate (0%; claim <= 0% over at least 1)
- evidence: E-0005, E-0006

### K-0012 · candidate

**Applies when:** A format convention holds only for some values of a visible key, and the trainer is about to write key-conditioned instructions for it.

The same two site-keyed zero-stripping rules failed lint when each carried one literal training answer (E-0004). They were accepted when worded as an abstract operation, with the card's "copy as printed" line changed to defer to memory (E-0007). E-0007 fixed 20 and broke 1 for +20.0, and gained +6.0 on unseen cases. Collateral moves were all within ±1.5 cells. This rests on one measured trial, plus one lint result that is deterministic.

*General form:* When a convention holds only for some keys, write one keyed instruction per key that states the operation in words, with no answer copied from training. Remove any default instruction that contradicts it. One trial so far supports this.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `label_regex`: 22 of 60 labels match (37%, need 30%)
- evidence: E-0004, E-0007

### K-0014 · candidate

**Applies when:** The trainer wants to add a hand-written memory value for one key whose labels are split, believing a few agreeing cases are enough.

In E-0008, the lint judged a manual memory value (Tariq Haddad → T-421) by its share of all training cases with that key, the same bar as learn_mapping. It refused the value at 4 of 7. The trainer's earlier belief that two agreeing cases clear the bar was wrong. Rewording the entry, or moving the value into a tool or keyed rule, would only get around the same evidence bar, so the trainer withdrew the edit. The fields where this bar holds still show 13% or less unexplained support.

*General form:* Hand-entered key→value memory is held to the same agreement share over all cases with the key as an automatic mapping. A key below the share cannot be rescued by rewording or relocating the value. Either find a key that splits the cases, or leave them.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 13% of labels are unexplained (claim: <= 15%)
- evidence: E-0008

## How to generalise

### K-0004 · candidate

**Applies when:** The trainer has a crosstab of a printed key against an unprinted field and must decide whether a mapping is worth it and how many cells it will fix.

In E-0002, each mapping recovered close to the number of cases whose label matched the key's majority value: 57 vs 58, 52 vs 52, and 55 vs 52. Keys with 77–100% consistency per value all worked. A key below 60% was skipped for thin evidence, and its cases stayed empty. This rests on one experiment covering three fields.

*General form:* The gain from a key-to-value mapping is roughly the count of cases agreeing with each key's majority value. Read that count off the crosstab before the run and use it both as the go/no-go test and as the predicted fix count.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0002

## How the trainer should work

### K-0005 · candidate

**Applies when:** The trainer is writing the predicted fixed count for an experiment.

All 6 proposals under-predicted their fixes: 100 vs 203, 100 vs 164, 7 vs 17, 30 vs 40, 36 vs 38 and 14 vs 20. The mean bias is −32.5 cells. In E-0007 the prediction of 14 equalled the number of noted cases. The measured 20 equalled every training case at the two keyed sites (12 + 8), which is the count of all cases matching the rule's condition. On both counting methods, a prediction drawn from notes falls short and a count of condition-matching cases lands close.

*General form:* Predicted fixes built from a sample of annotated errors fall short of the measured count. The number of cases that match the rule's condition predicts the measured count far better. Count the condition before you predict.

- used in 1 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -32.5 cells over 6 experiments (claim <= -10.0)
- evidence: E-0001, E-0002, E-0003, E-0005, E-0006, E-0007

### K-0011 · candidate

**Applies when:** An experiment was rejected because a field it did not target lost cells, and the trainer is about to repair it or try again.

In round 3 the trainer made two repairs and one new proposal against total_cost and parts_cost losses: rewording total_cost, moving the logic to a tool, and splitting the group. It did all three without opening one broken cost cell, and the losses stayed at −4.5 to −6 cells. In round 4 the trainer stopped with priority at 48/60 stable errors and still never opened a broken cost cell. That leaves the largest block unaddressed for want of a diagnosis that was never attempted.

*General form:* When an edit damages a field it does not target, read the broken cells of the damaged field before changing how the edit is delivered. A repair that increases the damage refutes the hypothesis behind it, and that refutation should be stated before the next try.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 3 of 5 matching experiments passed the gate (60%; claim >= 40% over at least 3)
- evidence: E-0005, E-0006, E-0007

