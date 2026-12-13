# Handbook: quotes

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

5 live items, 0 retired.

## What we know about the data

### K-0002 · candidate

**Applies when:** A field's value is never or rarely printed and you are deciding which visible field could supply it.

supplier_code is never printed, and supplier_name predicts it in 59 of 60 cases. Where currency is not printed, supplier_name predicts it in 29 of 30 cases. payment_terms follows supplier_name only at 73–90% for the four large suppliers and 50–67% for those with 2–3 cases, so its mapping will keep some wrong cells.

*General form:* An identifier of the issuing party can fully determine an unprinted code field, partly determine an unprinted unit field, and only weakly determine a commercial-terms field. Measure consistency per key before trusting a mapping, and expect residual errors where a key has few cases.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `mapping`: 59 of 60 cases agree with their key's majority over 8 keys (98%, need 90%)
- evidence: E-0002

### K-0003 · candidate

**Applies when:** A field's label support shows a large "unexplained" share and you are about to treat those labels as noise or unrecoverable.

valid_until is 65% "unexplained" and lead_time_days is 38 of 60 "unexplained". Most of these are not noise: they are quote_date plus a printed validity period, and the upper bound of a range with weeks converted to days. E-0001 recovered them with card rules (+41.5 and +30.5).

*General form:* The support classifier marks labels computed from printed values (date plus a period, the end of a range, a unit conversion) as unexplained. Before writing such labels off, test whether simple arithmetic on visible values reproduces them.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 65% of labels are unexplained (claim: >= 50%)
- evidence: E-0001

## What we know about the extractor

### K-0004 · candidate

**Applies when:** You are about to build post-processing tools for date format conversion, date arithmetic, ranges or code normalisation.

In E-0001, card prose alone got the extractor to convert dates to ISO, add 60 days to a quote date, take the upper bound of a range, convert weeks to days and normalise payment terms. Gains were +52, +41.5, +30.5 and +41 cells, and training reached 100% with 0 tools. This rests on 2 accepted rule experiments. The cause of the 9-point validation gap is not yet examined.

*General form:* For this small extractor, a card rule that states the target format and the arithmetic in one sentence was enough for conversions and simple date or range arithmetic. Try the card rule first and build a tool only if the card measurably fails.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0001, E-0002

## Which fixes work

### K-0001 · candidate

**Applies when:** A field is empty in the documents but its labels are almost fully determined by a visible key such as the supplier name.

Run a crosstab of the empty field against a visible key. Use learn_mapping with "always" when the field is never printed (supplier_code, 98%), or "if_silent" when it is sometimes printed (currency 97%, payment_terms 73–90%). In the same edit, change the card's not-found rule so the extractor uses the memory entry. E-0002 was accepted with +87 and 0 broken; this rests on 1 experiment.

*General form:* When a card says to return empty if a value is not printed, the extractor will not use a memory entry until the card says to. Change the not-found rule in the same edit as adding the mapping. A guard that defers to printed values let a 73–90% consistent mapping help without breaking printed cases, in one trial.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `mapping`: 29 of 30 cases agree with their key's majority over 6 keys (97%, need 90%)
- evidence: E-0002

## How the trainer should work

### K-0005 · candidate

**Applies when:** You are writing the predicted fixed count for a card-wide or mapping-wide change.

The trainer predicted 55 and 40 fixes; the runs measured 160 and 87, a mean bias of −76 over 2 experiments. It counted only the cases it had read, but both edits applied to every case sharing the format or the key.

*General form:* When an edit applies to every case with a given format or key, predict from the number of cases that match the condition in the whole training set, not from the error notes you read.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -76.0 cells over 2 experiments (claim <= -20.0)
- evidence: E-0001, E-0002

