# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

9 live items, 1 retired.

## What we know about the data

### K-0002 · candidate

**Applies when:** A code field is printed nowhere in the documents and a printed name or category sits next to it.

site_code, technician_id and fault_code are never printed. Each is a lookup from a printed key: site_name gives site_code, technician_name gives technician_id (8 of 8 per name in N-0092), and fault_class gives the majority fault_code. The fault_code label support is 54 mapped and 6 unexplained. After E-0005, 7 of 60 fault_code cells remain wrong. Notes N-0072 and N-0076 suggest the fault description text, not the class, sets the code in some of them, so the residual is not yet shown to be noise.

*General form:* An unprinted code field is often a lookup from an adjacent printed category. When the category explains most but not all labels, test whether a finer printed text splits the remainder before calling it label noise.

- used in 3 experiments, 2 passed the gate
- shown 4 times, opened 0 times
- check `mapping`: 50 of 60 cases agree with their key's majority over 6 keys (83%, need 80%)
- evidence: E-0003, E-0005, E-0006

### K-0007 · candidate

**Applies when:** The trainer is working on priority errors, or on any field whose label is an ordinal code that the documents never print in label form.

All 60 priority labels are P1, P2 or P3, and none is printed in that form. When there is no Priority line, the label follows the printed response-hours band: 4 hours or fewer gives P1, and 8 to 24 hours gives P2. The trainer read 9 cases for this rule. The rule fixed 15 priority cells and broke 2 (E-0004). Labels for printed "Normal" and "Urgent" are inconsistent at 1 to 2 cases each and remain unexplained.

*General form:* An ordinal code that the documents never print can often be derived from a printed numeric service level, such as a time-to-respond band. Look for that band before defaulting to the lowest class.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 90%)
- evidence: E-0004

## What we know about the extractor

### K-0003 · candidate

**Applies when:** Any card or memory edit is about to ship and the bundle has a field the extractor must compute rather than copy.

The total_cost label is unprinted in 60% of cases, so the extractor computes it. The field lost cells in 3 of 4 experiments: −33 in E-0001's first try, −3.0 in E-0002, and −2.0 in E-0003. In E-0003 the only edits were the site_code mapping and the site_code card. It gained +0.5 in E-0004. Run-to-run noise (6 cells flip between identical runs) is the rival explanation. Noise should move the field in both directions, but the three losses all point one way. Four runs is still a thin base.

*General form:* A field the small model must compute from several printed parts is the most fragile output in a bundle. It loses cells even when an edit touches only an unrelated field, so splitting a proposal reduces the loss but does not remove it. Read that field's change on every run, not only when it is targeted.

- used in 0 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- check `support_rate`: 60% of labels are unexplained (claim: >= 50%)
- evidence: E-0001, E-0002, E-0003, E-0004

## Which fixes work

### K-0005 · candidate

**Applies when:** A code field is printed nowhere and a printed name maps to it, and a bundled multi-field proposal was rejected for a side effect on another field.

The site_code lookup was resubmitted alone (E-0003) with a card pointing to the memory entry. It fixed 53 cells and broke 0, with +16 on unseen cases, and passed. Splitting did not remove the side effect, though: total_cost still lost 2.0 cells, against a 2.5-cell allowance, so the lookup accounts for part of E-0002's 3-cell loss. Splitting passed the gate by a 0.5-cell margin, not because the cause was isolated.

*General form:* When a bundled proposal is rejected for damage in a field it did not target, split it and resubmit the part that gained cells. Measure the untouched field again, because the split part may carry most of the damage itself.

- used in 1 experiments, 1 passed the gate
- shown 3 times, opened 0 times
- check `mapping`: 52 of 60 cases agree with their key's majority over 8 keys (87%, need 85%)
- evidence: E-0002, E-0003

### K-0006 · candidate

**Applies when:** A format convention in the labels holds for some values of a printed key but not for others, and the rule text is tempting to illustrate with a real value.

Run crosstab with shapes=true on the key first, scope the rule to consistent keys, and describe the convention in words without any case value. (Written with E-0004: accepted, +34.0 cells.)

*General form:* When label shapes are mixed, find the visible key that separates them and scope the rule to it. Do not put example values from single cases in the rule, because the lint reads them as a list of answers.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- evidence: E-0004

### K-0009 · candidate

**Applies when:** A lookup or rule edit that is correct for its own fields is shipping in the same call as fields it should not touch, and a small test run showed those untouched fields losing cells.

E-0002 bundled the fault_code and technician_id lookups with a compute_total_cost tool in the shared call and was rejected. E-0005 shipped the same mappings without the tool, in a separate extraction group. It was accepted with 110 fixed, 0 broken and +37 on unseen cases, and interference stayed below 1.5 cells. Two things changed between the runs (tool removed, group split), so this one accepted trial does not show which change mattered.

*General form:* When a correct edit disturbs neighbouring fields in a shared extraction call, shipping it in its own group without extra tools removed the disturbance once. If a retry changes several things at once, the credit stays unassigned until one change is tested alone.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 2 of 3 matching experiments passed the gate (67%; claim >= 60% over at least 2)
- evidence: E-0002, E-0005

## How to generalise

### K-0008 · candidate

**Applies when:** The trainer has a convention or lookup derived from one printed key and is deciding how many key values to cover.

The trainer covered every key value with at least two agreeing training cases and left mixed values alone. These rules transferred to unseen cases: E-0003 recovered 16 of 17 unseen error cells, and E-0004 recovered 12 of 15. In E-0004, a plain crosstab of asset_tag by site showed 7–25% consistency because every tag is unique. A crosstab by label shape separated the sites cleanly, at 11/11 and 6/6. Two runs support this.

*General form:* Scoping a rule to key values with at least two agreeing cases, and skipping mixed values, transferred about 85–95% of fixes to unseen cases. When every label value is unique, compare by label shape rather than value. A key can look useless by value and still separate the format convention perfectly.

- used in 2 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `experiments`: 1 of 2 matching experiments passed the gate (50%; claim >= 50% over at least 2)
- evidence: E-0003, E-0004

## How the trainer should work

### K-0004 · candidate

**Applies when:** The trainer is writing its predicted fixed count for an experiment.

Every prediction so far has been too low. The mean of predicted minus measured is −37.2 cells over 5 experiments: E-0001 140 against 238, E-0002 120 against 163, E-0003 44 against 53, E-0004 12 against 33, E-0005 95 against 110. Since the trainer began computing coverage across all reachable cases, the miss has fallen to −15 in E-0005. Each prediction is still low because the trainer counts only cases it has read.

*General form:* Forecasts built from the cases inspected undercount systematically. Scaling key coverage by every cell the key reaches shrank the miss by about half, and a residual low bias remained.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -37.2 cells over 5 experiments (claim <= -10.0)
- evidence: E-0001, E-0002, E-0003, E-0004, E-0005

### K-0010 · candidate

**Applies when:** The trainer is about to stop work on a field by calling its remaining errors label noise or a ceiling.

E-0006 closed fault_code as "cross-class noise" with 7 residual errors. Two of the residual transcripts (c0049, c0057) were never opened, and the trainer's own notes N-0072 and N-0076 named an untested rival: the fault description, sometimes on a superseded card, decides the code within a class. The no-change verdict cost nothing this round, but the field's last 10% stays unexplained.

*General form:* A no-change verdict that calls residual errors label noise needs every residual case read, and the rival "a finer key in the documents explains them" tested and refuted. Otherwise the field is unresolved, not at its ceiling.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 10% of labels are unexplained (claim: <= 15%)
- evidence: E-0005, E-0006

## Retired (kept so a failed idea is not re-learned)

- K-0001 (fixing): Learning a mapping from the visible key and rewording the target cards fixed 163 cells, with 1 broken, on three unprinted cod …[truncated] — *Superseded. K-0005, now revised with E-0003, holds the lookup-fix lesson, and K-0003 holds the interference lesson. K-0001 was never opened and its status reads as failed, even though the fix kind passed when isolated.*

