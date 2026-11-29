# Handbook: quotes

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

5 live items, 0 retired.

## What we know about the data

### K-0001 · candidate

**Applies when:** supplier_code is wrong or empty, or a new supplier appears whose code is not yet in memory

supplier_code is never printed in the documents. It is a fixed function of the printed supplier_name: 59 of 60 labels agree with their supplier's majority over 8 suppliers. The single exception is Halvorsen (SUP-9551, 1 of 10) and is a suspect label, not a second code. A possible rival is that the code follows something else, such as the address. The 98% agreement on name alone rules that out. Five suppliers have only 2 or 3 cases, so a new supplier will have no mapping and should be left empty, not guessed.

*General form:* An identifier field that never appears in the documents can still be a deterministic function of a field that is always printed. Measure the key-to-label consistency before calling such cells underivable. Treat the rare disagreeing cells as label noise rather than a second rule.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `mapping`: 59 of 60 cases agree with their key's majority over 8 keys (98%, need 90%)
- evidence: E-0002

### K-0002 · candidate

**Applies when:** currency or payment_terms is empty or wrong on a case whose documents do not state it

When the documents are silent, currency is a per-supplier default: 29 of 30 unexplained cells agree with the supplier majority, for example Kestrel GBP, Meridian EUR, Brightwater USD. payment_terms is a much weaker default, at 42 of 51 (82%). Meridian is at 73%, and Lumen, Tanaka and Ironbridge each have 3 or fewer cases. Nobody has yet checked whether the payment_terms minority labels follow something visible, such as date or amount. Until that is checked, it is unknown whether they are noise or a rule.

*General form:* Fields that are often unprinted can be supplier-level defaults, but the strength of the default differs a lot between fields. Measure consistency per field on the unprinted cases only. Do not assume one supplier-default story fits every silent field equally well.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `mapping`: 29 of 30 cases agree with their key's majority over 6 keys (97%, need 80%)
- evidence: E-0003, E-0004

### K-0003 · candidate

**Applies when:** writing or checking an output format for dates, payment terms or lead time

All 60 labels of quote_date and valid_until are YYYY-MM-DD. All 60 payment_terms labels are one of COD, NET30, NET45 or NET60. All 60 lead_time_days labels are bare integers counting days. A range takes its upper bound and weeks are multiplied by 7: c0042 "10-13" gives 13, and c0049 "3-4 weeks" gives 28. Where documents carry several revisions, the label follows the latest one (c0038, c0078, c0049). valid_until is usually computed as the latest quote date plus "valid for N days". The extractor returned dates in the document's own style until a card rule asked for ISO. That ISO rule fixed 49.5 quote_date cells and 38.5 valid_until cells, a result from one experiment.

*General form:* Labels often use one canonical format that differs from how the documents print the value. Most early errors are then format errors, not finding errors. Check the label shapes first, along with the conventions for ranges, units and revisions, before diagnosing anything as a reading problem.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `label_regex`: 60 of 60 labels match (100%, need 95%)
- evidence: E-0001

## Which fixes work

### K-0004 · candidate

**Applies when:** a field's errors are mostly label_not_in_docs and the extractor correctly returns empty

All 3 of 3 key-to-label mapping experiments on label_not_in_docs errors passed, with 0 cells broken. supplier_code (E-0002) used an "always" mapping because the code is never printed. currency (E-0004) and payment_terms (E-0003) used "if_silent" because they are sometimes printed: currency is direct in 29 of 60 cases. For supplier_code, the card rule saying "return empty" also had to be removed, because it contradicted the memory entries.

*General form:* When labels are missing from the documents but predictable from a printed key, a learned mapping works. Pick the mode by whether the field is ever printed. Use the mapping unconditionally when the field is never printed, and only as a fallback when it sometimes is. Remove any instruction that tells the model to leave the field empty, since it competes with the mapping.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 3 of 3 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0002, E-0003, E-0004

## How the trainer should work

### K-0005 · candidate

**Applies when:** stating a predicted number of fixed cells for an experiment

The trainer under-predicted in all 4 experiments, by 22 cells on average. Predictions against measured fixes were 85→155, 45→59, 14→15 and 10→13. The largest misses came where the fix removed one systematic cause covering most of a field's errors. In E-0002 the trainer counted only the cases it had listed (45), but every one of the 59 error cells shared the same cause. A rival explanation is luck in the runs. The noise between repeated runs was 0 to 3 cells, far smaller than the gap, so luck does not account for it.

*General form:* When the diagnosis says one mechanism explains a whole error class, predict the whole class minus the suspect labels. Do not predict only the examples inspected. Persistent under-prediction means the diagnosis was more complete than the forecast admitted.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -22.0 cells over 4 experiments (claim <= +0.0)
- evidence: E-0001, E-0002, E-0003, E-0004

