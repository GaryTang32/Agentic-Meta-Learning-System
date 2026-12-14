# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

8 live items, 1 retired.

## What we know about the data

### K-0002 · candidate

**Applies when:** site_code is still empty on every case and you are choosing the next field to fix.

site_code is never printed. It recodes site_name: 50 of 58 cases follow their site's majority code (86%). Hollins Feed Mill is 100%, Fenwick Cold Store is the weakest at 60% (n=5), and two sites have n=1. After E-0001 the card says only "leave empty", so all 54 clean cells are wrong. This is the same pattern that gave +56 and +53 cells for the two other recoded fields in E-0002.

*General form:* When several code fields are recodings of printed keys, check that every one of them received the mapping. One left on a format-only card keeps a 100% error rate while its key separates the labels as well as the keys that already worked.

- used in 1 experiments, 1 passed the gate
- shown 1 times, opened 0 times
- check `mapping`: 50 of 58 cases agree with their key's majority over 7 keys (86%, need 80%)
- evidence: E-0001, E-0002

### K-0003 · disputed

**Applies when:** You are deciding whether an asset_tag label without leading zeros is a suspect label, or extending the keyed stripping to a site not yet covered.

All 60 asset_tag labels match AT- followed by 3 to 5 digits: 45 have five digits and 15 drop the leading zeros the documents print. The stripping follows site_name. All 10 errors before E-0004 sat on Northgate Press Shop (6) or Juniper Lane Bakery (4). The keyed rule in E-0004 fixed 15 asset_tag cells with 0 broken, and asset_tag is now 0/56. Fenwick Cold Store mixes the two forms, so treat its unpadded labels as unexplained, not as a third keyed site.

*General form:* When an identifier's labels mix padded and unpadded forms, crosstab the label's shape, not its value, against each printed key before calling the convention unpredictable. A value crosstab on a near-unique field always looks inconsistent and hides a key that governs format.

- used in 0 experiments, 0 passed the gate, found false 1 time(s) (E-0004)
- shown 2 times, opened 0 times
- check `label_regex`: 60 of 60 labels match (100%, need 95%)
- evidence: E-0001, E-0004

### K-0004 · candidate

**Applies when:** You are tuning the priority rule or treating a priority label as a suspect.

All 60 priority labels are unexplained by the documents. E-0004 mapped the two stable printed cues: High→P2 (4 of 6 cases) and 48 hours→P3 (2 of 3). This fixed 12 cells with 0 broken. The 8 remaining errors give conflicting labels on the same cue (Urgent, Normal, High, 48 hours, 8 hours), and in E-0005 the notes found 0 of them fixable. Treat them as suspect labels, not as missing bands. Only c0048 hints at a superseded-order cue.

*General form:* When a coded label is approximated from two partial printed cues, count each cue's coverage and each value's consistency separately. Bands supported by one case are untested guesses, and errors that remain on an inconsistent cue may be label noise, not a missing rule.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 90%)
- evidence: E-0002, E-0004, E-0005

## What we know about the extractor

### K-0005 · candidate

**Applies when:** A field is never printed and you must decide whether the card should forbid output or defer to memory.

This extractor follows a "leave empty unless printed" line without exception: site_code came back empty on 54 of 54 cases. When the not-found line instead defers to memory, the extractor uses the mapping. After E-0003, site_code went from all empty to 53/53 correct, with no noise between repeats. Memory has an effect only through the card's not-found line.

*General form:* A small extractor treats a card's not-found instruction as binding. Forbidding output yields uniform empties, and pointing it at loaded memory converts nearly every such cell. The card wording, not the presence of memory, decides the outcome.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0002, E-0003

## Which fixes work

### K-0001 · candidate

**Applies when:** A field is never printed, the extractor leaves it empty, and a printed attribute might predict its label.

For a never-printed field whose labels recode a printed key, use learn_mapping with always on a key that separates the labels at 80% or more. Rewrite the card's not-found line to defer to memory. Leave minority labels without exception rules. This was accepted in both trials with 0 broken. In E-0002 it fixed fault_code and technician_id. In E-0003 site_code went from 0/53 to 53/53, with +19 on unseen cases, even with one site at 60% consistency.

*General form:* When an unprinted field is a recoding of a printed key, a keyed lookup plus an instruction to defer to that lookup fixes nearly the whole field at once. Minority labels on equal-looking cases are better left as suspect than patched.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0002, E-0003

### K-0008 · candidate

**Applies when:** A field's labels drop padding that the documents print. The convention holds only for some values of a visible key, and a blanket strip would break the other values.

Run a shape crosstab per approved key and map each error case to its key value. If the errors concentrate on a few key values, write a keyed rule for those values only. Leave the others on the copy-exactly rule. (Written with E-0004: accepted, +27.0 cells.)

*General form:* When a format convention holds only for some values of a visible key, attach the rule to those key values and not to the whole field. Check that the error cases actually fall on those values before committing.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- evidence: E-0004

## How the trainer should work

### K-0006 · candidate

**Applies when:** You are writing the predicted-fixed number for a broad experiment.

The trainer under-predicted fixed cells in all 4 scored experiments, by a mean of -49.2. Round 2 was closer but still about a quarter low: 42 predicted against 53 measured on site_code, and 16 against 27 on priority and asset_tag. The shortfall comes from held-back errors that share the targeted pattern.

*General form:* Forecasts built from the inspected error cases run low whenever a fix covers a pattern, because uninspected and held-back cases share that pattern. Expected breakage on cases that disagree with a keyed majority is often absorbed when those labels are judged conflicting.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -49.2 cells over 4 experiments (claim <= -5.0)
- evidence: E-0002, E-0003, E-0004

### K-0009 · candidate

**Applies when:** You are choosing which field to target next and the field with the most errors has only label_not_in_docs hints.

In E-0005 the trainer targeted priority because it had the most errors (8). K-0004, which it did not open, already said those 8 sit on Urgent, Normal and 8-hour cues that give different labels on identical-looking orders. The notes found 0 fixable cells, and code ended the step with no change. Fields with reading, wrong_candidate or empty_output hints (labour_hours, reported_date, total_cost, warranty, follow_up) were passed over. This rests on one trial.

*General form:* Rank target fields by the errors a fix could plausibly turn right, not by raw error count. When every remaining error of a field is a label the documents do not support, and a stored item already calls its cues inconsistent, a step on that field yields nothing. Fields with fewer errors that the extractor misreads are the better use of the step.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 90%)
- evidence: E-0004, E-0005

## Retired (kept so a failed idea is not re-learned)

- K-0007 (fixing): Run a crosstab on the key, add a learn_mapping with always, and rewrite the card's not-found line to defer to memory. Do not  …[truncated] — *It duplicates K-0001: same situation, same action, same evidence base (E-0003). Its content now lives in the revised K-0001, and two copies split the usage record.*

