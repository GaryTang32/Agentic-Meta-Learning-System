# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

12 live items, 1 retired.

## What we know about the data

### K-0002 · candidate

**Applies when:** Changing the asset_tag rule, or deciding whether its remaining short-form labels are a convention or wrong labels.

asset_tag labels follow two conventions keyed on site. All 11 Kirkstead Sawmill and all 6 Inverloch Distillery labels drop the leading zeros of the printed five-digit tag. Every other site keeps the printed form (40/60 labels overall match AT-\d{5}). The few short labels at other sites (c0065, c0082, Fenwick AT-3556) match no printed tag and are treated as suspect labels. E-0003 applied this rule and fixed 18 of 18 targeted cells with 0 broken.

*General form:* A field can mix two format conventions for the same printed value, with the convention set by a categorical key rather than by the document. Measure label shape per key value before writing a uniform normalisation rule.

- used in 1 experiments, 1 passed the gate
- shown 4 times, opened 0 times
- check `label_regex`: 40 of 60 labels match (67%, need 60%)
- evidence: E-0001, E-0003

### K-0009 · candidate

**Applies when:** Choosing warranty as the next target, or reading a warranty move as interference from another fix.

Warranty has 14 stable errors. 12 of them are "YES" labels that appear in no document, already marked conflicting or unsupported (18 warranty cells changed status this round), and only 2 clean errors remain (c0050, c0065). Its swings of −3.5, +1.5 and +3.5 across E-0002 to E-0004 fall on these unsupported cells. That points to noise on non-derivable labels, not real interference.

*General form:* Before targeting a field, or blaming a fix for moving it, check how many of its errors are labels the documents cannot support. Swings on such cells are run-to-run noise and do not reflect anything the fix did.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `support_rate`: 30% of labels are unexplained (claim: <= 35%)
- evidence: E-0003, E-0004

### K-0012 · candidate

**Applies when:** Changing the priority card, or judging whether a remaining priority error is a label error.

Priority codes are never printed (60 of 60 labels unexplained), yet they are derived by two steps:
1. The printed Priority word maps to a code. High → P2 held in 6 of 6 labelled cases; Normal and Urgent were already mapped.
2. When no live document prints a Priority line, the live response window gives the code. This fit 10 of 12 cases.

Superseded documents do not drive the labels (c0041 and c0068 carry P1 against superseded 48 h windows). The remaining misfits are c0004, c0012, c0071 and c0092; none has a live source, and all are probable label errors.

*General form:* A code that is never printed can be fully derivable. One path is a printed word that needs mapping to the code; the other is a printed numeric cue used when the word is missing. Sources marked as superseded did not determine the labels.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 90%)
- evidence: E-0005, E-0006

## What we know about the extractor

### K-0004 · candidate

**Applies when:** Deciding whether date or number reformatting needs a post-processing tool or can be stated on the card.

The trainer expected converting dates such as "19.02.2026" and "21 March 2026" to ISO to need a tool. A card rule alone ("write YYYY-MM-DD") took reported_date and completed_date from 0/60 to 0/54 and 1/56 stable errors. The two-decimal rule did the same for labour_hours, which now has 2/58 errors (E-0001). This extractor reliably reformats dates and numbers when the target format is stated explicitly.

*General form:* A small extractor can reliably reformat dates and fixed-decimal numbers when the card states the exact target format. Try the card rule before building a conversion tool.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `label_regex`: 60 of 60 labels match (100%, need 95%)
- evidence: E-0001

## Which fixes work

### K-0001 · candidate

**Applies when:** A field is empty in most extractions because its value is never printed, and another field that is printed might determine it.

site_code and technician_id were never printed. A crosstab against site_name and technician_name showed each name keying one code in 71–100% of its cases (52/60 and 56/60 overall). A per-name majority mapping held as memory turned all 110 remaining clean errors right with 2 broken (E-0002). Minority labels (8 for site, 4 for technician) were left alone, and code later flagged them as conflicting labels. Writing exceptions for them would have fitted noise.

*General form:* When a value is never printed but another printed field may determine it, crosstab the candidate key and read the majority for each key, not only the overall rate. If most keys are 75% or more consistent, store the majority per key as a lookup. Treat the minority labels as suspect and do not write exceptions for them. Evidence so far is one experiment.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `mapping`: 56 of 60 cases agree with their key's majority over 8 keys (93%, need 80%)
- evidence: E-0002

### K-0006 · candidate

**Applies when:** A field's format has two conventions, and the stripped convention appears only at some sites. The shape crosstab shows the stripped form is 100% consistent at those sites and mixed elsewhere.

Write the format rule conditional on the key that shows 100% consistency, and check coverage within that key. Leave the other keys under the card's majority rule. Cite notes from every keyed case, so the edit clears the evidence bar. (Written with E-0003: accepted, +18.0 cells.)

*General form:* When one field has a minority convention, first check which key predicts the convention, using a shape crosstab over the full training set. Scope the rule to that key, state the coverage within it, and leave the rest under the majority rule.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- evidence: E-0003

### K-0007 · candidate

**Applies when:** A field is never printed and a printed categorical field stands in for it via a majority mapping, and you are deciding whether the leftover errors are worth another step.

fault_code is never printed. Mapping each fault_class to its majority code (77–100% pure) explains 50 of 60 labels, and E-0004 gained +40.

The 7 remaining stable errors are all minority labels inside a class. No printed cue separates them: one is a superseded record (c0041), and one has fault text that matches a single other case (c0027). In E-0007 code ended the step because no note named a fixable cell. Treat these 7 as suspect labels, not as a missing rule.

*General form:* When a printed category stands in for an unprinted code, map each category to its majority value. Expect the residue to be roughly the minority share of each category. Leftover errors that are all minorities, with no further printed cue, are label noise. Spending more steps on them yields nothing.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `mapping`: 50 of 60 cases agree with their key's majority over 6 keys (83%, need 80%)
- evidence: E-0004, E-0007

### K-0011 · candidate

**Applies when:** A coded field is absent from the documents, a printed number sits near it, and you are deciding whether to write a threshold or declare the field not derivable.

Tabulate the live-document window against the label for every visible case. In E-0006 a threshold (4 h or less → P1, 5–24 h → P2, more than 24 h → P3) fit 10 of 12 cases, and 1 of the 2 exceptions matched a superseded window. Written as a card rule, it gained +19.0 with 0 broken, and 9 of 10 unseen error cells. Treat the few cases off the threshold as suspect labels rather than as a disproof. This rests on one experiment; the 5–7 h and 25–47 h ranges are untested.

*General form:* A number printed in the documents can determine a code that is never printed. Tabulate it against the label using only current, non-superseded sources. If one threshold fits about 80% or more and the misfits have no shared cause, write it as a rule and treat the misfits as suspect labels. Requiring zero exceptions discards rules that transfer.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 5 of 5 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0005, E-0006

## How to generalise

### K-0003 · candidate

**Applies when:** About to write a format or normalisation rule inferred from a handful of example cases.

In E-0001 the trainer inferred "strip asset-tag leading zeros" from 3 visible cases. On the full set it lost 21 cells, because the majority of labels (40/60) keep the zeros. The repair reversed the rule and the bootstrap was then accepted. The rules for dates (60/60 ISO) and hours (60/60 two decimals) were checked against the full label profile, and they held.

*General form:* A format rule generalised from a few example cases can encode the minority convention. Check the rule's shape against the full label profile before using it. Write the rule only when the share it covers is near-uniform, and otherwise follow the majority shape.

- used in 1 experiments, 1 passed the gate
- shown 4 times, opened 0 times
- check `label_regex`: 20 of 60 labels match (33%, need 30%)
- evidence: E-0001

### K-0008 · disputed

**Applies when:** About to write a rule from a cue seen in a few error notes, and deciding whether it has been checked widely enough to ship.

Rules whose cue was counted over every training case held on unseen cases:
- E-0003 (site crosstab): 8 of 9 unseen error cells gained.
- E-0004 (class crosstab): 16 of 18 gained.
- E-0005 (text search for every "Priority: High", 6 of 6 P2): +6.5 of 17 unseen.

The one rule taken straight from 3 notes, E-0001, lost 21 cells on the full set. The full-set count can be a text search over all documents as well as a crosstab. This rests on 4 experiments.

*General form:* Use notes only to propose a cue. Before shipping, count that cue over every training case, by a crosstab or by a search for every occurrence, and ship only if it holds there. Rules confirmed this way transferred to unseen data. A rule generalised from a handful of examples did not.

- used in 0 experiments, 0 passed the gate, found false 1 time(s) (E-0005)
- shown 2 times, opened 0 times
- check `experiments`: 5 of 5 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0001, E-0003, E-0004, E-0005

### K-0013 · candidate

**Applies when:** A field's labels are almost all tagged as not in the documents, and categorical crosstabs found no key above the mapping bar.

For priority, every crosstab against a categorical field stayed at or below 67%, and the earlier notes (N-0061 to N-0066) filed the cases as having no cue. Two rules then fixed 33 cells: a word-to-code mapping and a numeric-window threshold. The "label not in docs" tag meant "not printed verbatim", not "not derivable". This rests on 2 experiments, both accepted, with +15.5 cells gained on unseen cases.

*General form:* Before declaring a field not derivable, also check two cues that categorical crosstabs cannot see:
- printed words that need mapping to the label's code;
- printed numbers that could set a threshold.

A tag saying the label text is absent only means it is not copied verbatim.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 5 of 5 matching experiments passed the gate (100%; claim >= 80% over at least 3)
- evidence: E-0005, E-0006

## How the trainer should work

### K-0005 · candidate

**Applies when:** Writing the predicted number of fixed cells for an experiment.

Over 6 experiments, predicted minus measured fixes averages −32.5 cells.

The underprediction persisted after coaching. E-0005 predicted 4 and measured 14, and E-0006 predicted 10 and measured 19. In both, the prediction counted the cases in the notes rather than every case carrying the cue. Predictions came close (−2) only when summed from full-set crosstab counts, as in E-0003 and E-0004.

*General form:* Predicting from the cases in your error notes undercounts a rule's reach, often by half or more. Predict from a count of every training case carrying the cue. A persistently negative bias means the counting step is being skipped.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -32.5 cells over 6 experiments (claim <= -5.0)
- evidence: E-0003, E-0004, E-0005, E-0006

## Retired (kept so a failed idea is not re-learned)

- K-0010 (fixing): Before writing a threshold, tabulate the cue value against the label for every visible case, including the superseded and the …[truncated] — *Its zero-exception clause is contradicted by E-0006. A threshold fitting 10 of 12 visible cases, with the 2 exceptions treated as suspect labels, gained +19.0 with 0 broken and fixed 9 of 10 unseen error cells. K-0011 states the measured version of this lesson.*

