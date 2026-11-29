# Handbook: shipments

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

11 live items, 1 retired.

## What we know about the data

### K-0001 · candidate

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) An identifier field that never appears in the documents can still be a deterministic function of a field that is always printed. Measure the key-to-label consistency before calling such cells underivable. Treat the rare disagreeing cells as label noise rather than a second rule.

- used in 3 experiments, 2 passed the gate
- shown 20 times, opened 1 times
- transferred from problem `quotes` (K-0001)

### K-0002 · candidate

**Applies when:** A field is often unprinted and you are deciding whether a supplier-level default mapping is safe for it.

Verified here: carrier_name predicts currency in 58 of 59 cases (98%) and in 42 of 43 silent cases. It predicts incoterm in only 45 of 59 cases (76%); Coral Bay is at 50% and Blue Meridian at 62%. The currency mapping fixed 17 cells, equal to its 17 stable errors (E-0011). The incoterm mapping, combined with a tool, broke 14 cells against 2 predicted (E-0009). Treat currency as carrier-determined. For incoterm, use a default only for keys that are 100% consistent, which here means Vantage and Silverline.

- used in 3 experiments, 1 passed the gate
- shown 15 times, opened 2 times
- check `mapping`: 42 of 43 cases agree with their key's majority over 7 keys (98%, need 95%)
- evidence: E-0009, E-0011
- transferred from problem `quotes` (K-0002)

### K-0003 · candidate

**Applies when:** a situation like the one this lesson came from (read the lesson)

In this problem the ship_date labels are DD/MM/YYYY, while the documents print dates in mixed forms such as ISO and spelled-out months. As a result, 57 of 60 ship_date errors and 39 of 60 eta_date errors are format errors, not finding errors. In E-0002 a ship_date normaliser fixed 51 cells, and eta_date moved +29.5 cells as a side effect.

- used in 6 experiments, 1 passed the gate
- shown 20 times, opened 3 times
- check `label_regex`: 60 of 60 labels match (100%, need 90%)
- evidence: E-0002
- transferred from problem `quotes` (K-0003)

### K-0009 · candidate

**Applies when:** A numeric field is printed as a range (e.g. "19-22") and the extractor returns the whole range or the wrong end.

For transit_days, the label of a printed range is its upper bound. A post tool returning the upper number fixed 30 cells and broke 2, with +13 on unseen cases (E-0008). This rests on one experiment. The 18 labels with "unexplained" support are not covered by this rule and are still unexamined.

*General form:* When a duration is printed as a range, the label may follow one fixed end, here the conservative upper bound. A deterministic post-processor that selects that end can fix the error class without any change to the model's instructions.

- used in 1 experiments, 1 passed the gate
- shown 10 times, opened 1 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 50% over at least 1)
- evidence: E-0008

### K-0010 · candidate

**Applies when:** You are building a carrier-keyed default for incoterm and must decide between unconditional mode and fallback-only mode.

Carrier predicts incoterm better when the term is unprinted than across all labels. Over the 35 unexplained labels, carrier consistency is 81% pooled, and five carriers agree 16 of 16. Over all 60 labels, several of those same carriers are weaker (Northstar DAP 10/13, Atlas EXW 8/9, Blue Meridian DAP 5/8), because printed terms often differ from the carrier's default. A carrier default is therefore only safe when applied if the term is silent. A rival is that the silent labels are a separate artefact of how the labels were made; the 16-of-16 agreement makes chance unlikely, but it does not separate an artefact from a real default.

*General form:* A supplier key can fix an unprinted field's value almost perfectly while printed values for the same supplier vary. Measure consistency on the unprinted cases separately from all cases. When the unprinted cases are much more consistent, apply the default only as a fallback, never as an override.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `mapping`: 28 of 35 cases agree with their key's majority over 7 keys (80%, need 80%)
- evidence: E-0013, E-0015

### K-0012 · candidate

**Applies when:** You are considering any change to freight_cost, or judging its remaining errors.

95% of freight_cost labels are normalised from the documents. The label is the booking's "Amount due" grand total, tax included, written as a plain decimal with two places and no thousands separator or currency sign. With no card at all, the extractor already picks this total correctly on 57 of 59 cells. Two of the residual errors are suspect labels. c0034's label 181096.58 appears nowhere in its documents, whose total is 111629.56. c0064's label follows Amendment 2 while its weight follows the original booking, so it supports no single version rule. That leaves only c0089 (a thousands separator) as an honest, fixable error.

*General form:* A monetary total label can be a normalised grand-total line that the model already finds without instruction. After that, the residual errors are mostly unprintable or version-inconsistent labels plus one formatting slip. Separate these before deciding that any fix is worth its risk.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 95% of labels are normalised (claim: >= 90%)
- evidence: E-0017, E-0012

## What we know about the extractor

### K-0006 · candidate

**Applies when:** An experiment improved its target field but the gate rejected it because a field it never edited lost cells.

Moves in untouched fields fall into two patterns. Mixed-sign moves look like underestimated noise: freight_cost −6.0 (E-0005), −4.0 (E-0007), +6.0 (E-0008), −1.5 (E-0016). One pair moves together in both directions. Incoterm edits cost freight_cost −10.5 (E-0009) and −12.5 (E-0013), and both of those experiments were rejected only for that loss. Freight_cost edits raised incoterm by +8.5 (E-0012) and +3.0 (E-0017). Four experiments with a consistent direction on one field pair point to a real coupling, most likely that the two fields draw on the same document region or card context, rather than to noise. A control run of the unchanged bundle that moved either field by more than 5 cells would support the noise rival instead. That control has still not been run.

*General form:* Distinguish two kinds of collateral movement. Moves that change sign across unrelated edits point to underestimated noise. When editing field A repeatedly moves field B the same way, and editing B moves A back, the two fields are coupled. Diagnose the shared context they draw on before editing either of them again.

- used in 1 experiments, 0 passed the gate
- shown 9 times, opened 1 times
- check `experiments`: 0 of 2 matching experiments passed the gate (0%; claim <= 0% over at least 2)
- evidence: E-0005, E-0007, E-0008, E-0009, E-0012, E-0013, E-0016, E-0017

## Which fixes work

### K-0004 · candidate

**Applies when:** A field's errors are mostly label_not_in_docs and a key field predicts the label, and you must choose between an always-mode and an if_silent mapping.

When a field is unprinted but a printed key determines it, a key-to-label mapping has improved the target field in all 4 trials: E-0004 +56, E-0007 +56, E-0011 +17.5, E-0015 +17.5 with +8.5 on unseen cases. Two of the 4 passed the gate (E-0007, E-0015). E-0015 used fallback-only (`if_silent`) mode with a card that limited it to cases where no value is printed, and lost only 2 cells elsewhere. Both rejections were caused by untouched fields, not by the target field.

- used in 7 experiments, 2 passed the gate
- shown 18 times, opened 6 times
- check `experiments`: 2 of 4 matching experiments passed the gate (50%; claim >= 40% over at least 3)
- evidence: E-0004, E-0007, E-0011, E-0015
- transferred from problem `quotes` (K-0004)

### K-0011 · candidate

**Applies when:** You are about to edit a field that already has 3 or fewer stable errors, in order to fix one visible case.

freight_cost was correct on 57 of 59 cells with an empty card. E-0017 added a full five-part card and a plain_amount post tool to fix one formatting case (c0089). It fixed that 1 cell and broke 12, for a target gain of −13 and an unseen-case gain of −5. The trainer had predicted 0 broken. The best expected gain was 1 cell, which is below the gate threshold of 3.5. The only earlier edit to this field that cleared its own threshold was E-0012, a card with no tool, which broke 0 cells and gained 4.25 over 4 repeats. That rests on two experiments, and E-0017 changed the card and the tool together, so which of them did the damage is unknown.

*General form:* When a field is near its ceiling, an edit can gain at most the few remaining errors. That is often less than the acceptance threshold, while it puts every currently correct cell at risk. A broad instruction or post-processing step written to fix one case can break many cells. Before editing such a field, compare its remaining stable errors with the gate threshold. If you edit it anyway, change one component at a time so the cause of any breakage can be attributed.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 0 of 2 matching experiments passed the gate (0%; claim <= 0% over at least 2)
- evidence: E-0017, E-0012

## How the trainer should work

### K-0007 · candidate

**Applies when:** Stating predicted fixed and broken cell counts for an experiment.

Predicted minus measured fixes averages −4.8 cells over 13 experiments. Breaks were underpredicted in all 6 experiments of rounds 3–5: E-0009 2 vs 14, E-0011 0 vs 3, E-0013 1 vs 18, E-0015 1 vs 3, E-0016 0 vs 1, and E-0017 0 vs 12. In E-0017 the trainer predicted that no currently correct cell would change. It did so on a field that K-0006 already records as losing 4 to 13 cells under nearby edits, and it neither opened nor cited this item or K-0006. A break prediction of 0 has never been correct in rounds 3–5.

*General form:* An agent predicting from the cases it inspected underestimates breakage, almost always. The miss is largest on fields that are near their ceiling, where most cells are correct and so exposed. Never predict zero breaks. Base the break estimate on the losses that earlier edits to the same field produced.

- used in 0 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -4.8 cells over 13 experiments (claim <= -4.0)
- evidence: E-0009, E-0011, E-0013, E-0015, E-0016, E-0017

### K-0008 · note

**Applies when:** Writing a tool for the bundle that imports any module or uses date/time arithmetic.

Two of eight experiments (E-0003, E-0006), both on eta_date, were lost at lint before any measurement. E-0006 failed because the tool imported `time`, which the sandbox forbids. Date arithmetic for computed ETAs has to be written without restricted imports, and the tool should be dry-run on one case before it is submitted.

*General form:* In a sandboxed tool environment, a failed import costs a whole experiment without producing any measurement. Before submitting, confirm which modules are allowed, write date arithmetic with only the permitted ones, and test the tool on one real case.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- evidence: E-0003, E-0006

## Retired (kept so a failed idea is not re-learned)

- K-0005 (behaviour): (Transferred from another problem as a hypothesis; not yet verified here.) When the diagnosis says one mechanism explains a w …[truncated] — *K-0005 duplicates K-0007, which now carries the measured bias over 9 experiments, including round 3. The trainer never opened K-0005.*

