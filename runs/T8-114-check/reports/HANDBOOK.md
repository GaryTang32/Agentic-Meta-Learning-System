# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

17 live items, 2 retired.

## What we know about the data

### K-0002 · candidate

**Applies when:** You are deciding whether a site_code or technician_id label that disagrees with its name's usual code is a real exception.

The minority site_code labels are mostly another site's majority code: S-8390, Garrow Hill's code, appears under Hollins, Fenwick, Eskdale and Corran Bay. Likewise T-278 appears under three other technicians and T-810 under two. This fits codes copied from neighbouring records, not per-visit codes. Of 59 site cases, 51 agree with their name's majority, and of 60 technician cases, 53 do.

*General form:* When a minority label for a key equals another key's majority label, treat it as a cross-record label slip, not an exception to encode.

- used in 0 experiments, 0 passed the gate
- shown 7 times, opened 2 times
- check `mapping`: 51 of 59 cases agree with their key's majority over 8 keys (86%, need 80%)
- evidence: E-0002

### K-0008 · candidate

**Applies when:** You are working on the remaining priority errors, or judging whether a priority label is wrong.

Priority labels follow the live order's printed word (High P2, Normal P3, Urgent P1) or, with no Priority line, the response window. The hours seen so far are ordered: 2 and 4 hours go with P1 (5 of 5 cases), 8 hours with P2 (4 of 6), 24 hours with P2 (2 of 2), and 48 and 72 hours with P3 (6 of 6). The two 8-hour misfits, c0029 (P1) and c0077 (P3), point in opposite directions and are suspect labels. The attached check only confirms that the codes are never printed, not the bands.

*General form:* A coded label that is never printed can still follow an ordered scale of a printed quantity. Tabulate every printed value against the label and look for contiguous bands. Isolated misfits that disagree in opposite directions inside one band are more likely wrong labels than a second rule.

- used in 1 experiments, 1 passed the gate
- shown 3 times, opened 1 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 90%)
- evidence: E-0004

### K-0010 · candidate

**Applies when:** You are returning to warranty after E-0011, or reading its support classes, error hints or unexplained-only crosstabs.

Before E-0011 the extractor returned empty on 23 warranty errors, with labels split 12 NO to 11 YES. A constant default was therefore weak, but manufacturer separated most of them and E-0011 fixed 20 cells. The unexplained-only crosstab hid this because silent NO cases such as c0009 and c0057 are classed "direct", probably through chance matches on "no". Six stable errors remain: five are YES labels answered NO, four of them marked conflicting by code, and c0080 is a NO label answered YES.

*General form:* For labels that are very short common words, automatic support classes can count chance text matches as evidence, so filtering on such a class skews the label mix. Define the silent group by the absence of the printed line, and count the whole group. An even split in that group rules out a good constant default, but not a default that depends on a key.

- used in 1 experiments, 1 passed the gate
- shown 5 times, opened 1 times
- check `support_rate`: 75% of labels are direct (claim: >= 70%)
- evidence: E-0005, E-0011

### K-0013 · candidate

**Applies when:** You see an asset_tag label whose digit count differs from the printed tag, or are deciding whether such a label is suspect.

Labels use four digits at Hollins Feed Mill (10 of 11) and Kirkstead Sawmill (9 of 10), dropping the printed leading zero. All 37 labels at Garrow Hill, Marlow Creek, Fenwick, Eskdale, Corran Bay and Birchfield have five digits. Inverloch has one of each, too few to set a convention. After E-0006 the field has no stable errors on clean cells, so contrary labels are suspects, not grounds for another rule.

*General form:* An identifier's label format can depend on the organisation or location it belongs to. Once a group's convention is established, treat its rare contrary labels as suspect, and do not assume a convention for a group with only one or two cases.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `label_regex`: 60 of 60 labels match (100%, need 95%)
- evidence: E-0006

### K-0014 · candidate

**Applies when:** You are considering another follow_up fix after E-0007, or reading its remaining errors.

Four stable errors remain and they share no mechanism. c0006 is YES on "all in order" wording that is NO in c0055, c0058 and c0068. c0045 is YES on an empty box, c0038 is NO on a ticked box, and c0095 is YES with no remark or checkbox. Code marks c0006 and c0045 conflicting and c0095 unsupported, so only c0038 still counts as a clean error.

*General form:* When the errors left after a successful fix each contradict matching cases and point in opposite directions, treat them as suspect labels. Stop work on that output unless new cases reveal a shared cause.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `support_rate`: 35% of labels are unexplained (claim: >= 30%)
- evidence: E-0007

### K-0016 · candidate

**Applies when:** You are returning to total_cost after E-0009, or deciding whether its remaining errors are noise.

The 9 stable total_cost errors split into groups. In three (c0015, c0048, c0078) the label equals parts alone while the extractor added labour; E-0009 counted only two of these, and c0031, which includes labour, is a counterexample with no separating key found. In two (c0001, c0005) the extractor counted a "4 x" line once, and the label equals labour plus quantity-weighted parts. In two (c0050, c0059) the label disagrees with the printed total charge; c0043 is a one-cent rounding difference and c0095 has no derivable source. The attached check confirms only that most labels are not explained by the documents.

*General form:* For a computed amount, group errors by the arithmetic that turns the output into the label: a component left out, a multiplier ignored, or a rounding step. A group just below the evidence bar in the visible cases can reach it once held-back errors are counted, so record it as open, not closed. Reaching the bar still does not justify a rule while a matching counterexample is unexplained.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `support_rate`: 57% of labels are unexplained (claim: >= 50%)
- evidence: E-0009

## Which fixes work

### K-0001 · candidate

**Applies when:** A field is never printed, the extractor returns empty for it, and its label looks constant for some visible name or category in the same document.

A learn_mapping keyed on a printed value fixed three unprinted code fields in 2 of 2 accepted experiments. Keyed on site_name or technician_name, it fixed site_code and technician_id (+109 cells). Keyed on fault_class, it fixed fault_code (54 of 55 clean cells, +54). Crosstab consistency was 86–88%, and no exception rules were written. In both cases the card's "do not derive or infer" line had to be removed for the memory entry to be used.

*General form:* When an unprinted value follows a visible name or category at about 85% or more consistency over all cases, a single mapping on that key fixes nearly all clean cells, and the disagreeing 10–15% need no exceptions. Any instruction that forbids deriving the value must be removed, or the mapping is ignored.

- used in 2 experiments, 1 passed the gate
- shown 8 times, opened 2 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 90% over at least 2)
- evidence: E-0002, E-0003

### K-0007 · candidate

**Applies when:** A field's errors are hinted as label_not_in_docs, or its labels are all "unexplained", and you are deciding whether to give up on it.

The label_not_in_docs hint means the label string is not printed, not that it cannot be derived. Four accepted experiments aimed mainly at this hint gained +109, +54, +45.5 and +20 cells (E-0002, E-0003, E-0004, E-0006) by linking printed values to the label's form or code. The hint also covers underivable labels: in E-0007 the gain came from empty outputs, and three label_not_in_docs cells were left unfixed. In E-0005 no link was found and no edit was proposed.

*General form:* When a label is not printed, test whether a printed value leads to it, or whether it is a reformatted version of a printed value, before calling it noise. If a consistent link exists, state it and remove any instruction that forbids it. If the remaining cases are isolated and contradict matching cases, leave them alone and record what was tested.

- used in 1 experiments, 0 passed the gate
- shown 6 times, opened 2 times
- check `experiments`: 4 of 4 matching experiments passed the gate (100%; claim >= 60% over at least 3)
- evidence: E-0002, E-0003, E-0004, E-0005, E-0006, E-0007

### K-0011 · candidate

**Applies when:** The extractor copies a printed identifier faithfully, but some labels hold a shorter or reformatted version of it while others keep the printed form.

Run the crosstab on label shapes, not raw values. By raw value, no site with 3 or more cases passed 33% consistency for asset_tag, while by shape Hollins was 10/11 and Kirkstead 9/10 four-digit. A rule keyed on those two sites, with the zero kept elsewhere, fixed 20 cells and broke 0, including a gain of 8 on 9 unseen error cells. This is one experiment.

*General form:* When labels of a near-unique identifier appear in two formats, cross-tabulate the format, not the value, against candidate keys. Raw values hide the convention because almost every value is distinct. If one format concentrates in a few key values, restrict the reformatting rule to those and keep the printed form elsewhere.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `label_regex`: 20 of 60 labels match (33%, need 30%)
- evidence: E-0006

### K-0012 · candidate

**Applies when:** A yes/no field comes back empty because its usual printed line is missing, and a free-text remark implies the answer.

The follow_up card was rewritten as an ordered procedure: checkbox first, then the remark's meaning (job complete, nothing advised gives NO) with three worked examples. It fixed 8 cells and broke 0, including a gain of 4 on 4 unseen error cells. The order, the meaning and the examples were changed together, so the run does not show which one mattered. This is one experiment.

*General form:* When an extractor returns nothing because the usual printed line is absent, give it an ordered fallback: the explicit line first, then the free text. Describe the deciding meaning and add a few examples, rather than a closed list of phrases. The evidence supports the combination, not any single part of it.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0007

### K-0015 · candidate

**Applies when:** A coded field follows a printed quantity through a table already on the card, and the extractor still picks the wrong row.

E-0008 added a pre tool for the response window and also added the missing 4-hour row to the card: 7 fixed, 0 broken, 3.0 of the gain on unseen cases. Only the 2-hour cases (c0068, c0078) support the tool itself, because the card already had that row and the extractor still wrote P2. The 4-hour cases (c0052, c0058) were empty because the row was missing, so the card edit alone may explain them. The tool returns nothing for 24 and 48 hours, and those cases stayed empty.

*General form:* A deterministic lookup tool is worth trying when the extractor misapplies a table row it already has. When the row is simply missing, completing the table may be enough. A tool inherits every gap in its table, so moving an incomplete table into code does not extend its coverage. If tool and instruction change together, do not credit the gain to the tool alone.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0008

### K-0018 · candidate

**Applies when:** The extractor returns empty because a source line is absent, the labels are never empty, and you are weighing the risk of adding a default.

In E-0011 every warranty label was YES or NO, so each empty answer was already wrong. The new default was limited to documents with no live Warranty line, and the run measured 20 fixed and 0 broken. The safety came from both conditions together: no empty labels, and a trigger that leaves printed lines alone. This rests on one experiment.

*General form:* A non-empty default is low risk only if the labels are never empty and the default applies only where the source line is absent. If some labels are legitimately empty, or the trigger also reaches cases that print a value, it can break correct cells. Confirm both conditions before treating a default as free.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0011

## How to generalise

### K-0006 · candidate

**Applies when:** A key-to-label crosstab is mostly consistent and you are deciding whether its minority cells deserve exception rules.

In fault_code, all 7 minority labels (out of 60 cases) equal another fault_class's majority code. The same held for the site_code minorities in K-0002. Mappings written with no exceptions on these keys fixed 54 of 55 and 109 of 109 target cells and broke 2. The code had already moved minority cells out of the clean set.

*General form:* When the minority labels under a key are almost all other keys' majority values, they behave like label swaps, not real exceptions. A mapping that ignores them reaches nearly every clean cell. Exceptions written for them would encode noise.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `mapping`: 53 of 60 cases agree with their key's majority over 6 keys (88%, need 85%)
- evidence: E-0002, E-0003

### K-0009 · note

**Applies when:** You are writing a lookup table, in a rule or a tool, that leaves unlisted values empty.

This happened twice on priority. The E-0004 card listed 72, 8 and 2 hours, and at least 8 of the 14 errors left were empty answers on other values. E-0008 added only 4 hours, the value seen in visible errors, although the trainer had opened K-0008, which also lists 24 and 48 hours. Six of the 8 errors left after E-0008 are empty answers on 24 hours (c0012, c0097) or 48 hours (c0015, c0080, c0087, c0102), and one transcript says 24 is not in the table.

*General form:* A table built only from values in the visible errors, with an instruction to leave the rest empty, is obeyed literally and fails on every unlisted value. Before submitting, compare its rows with every trigger value in the training documents and in any knowledge item already opened. Account for each missing value explicitly.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- evidence: E-0004, E-0008

### K-0019 · candidate

**Applies when:** A line is missing in some documents, a constant default looks like a coin flip on those cases, and you are deciding whether a visible key can set the default.

Counted over all 60 training cases, manufacturer leads to one warranty label in 53 (88%), including cases that print the line. E-0011 used that split for silent documents: NO by default, YES for Sumida Pneumatics and Hartwell Dynamics. It fixed 20 cells and broke 0, while K-0010's count of the empty answers (12 NO, 11 YES) puts a constant NO at about 12. On unseen cases it gained 7 of 11 error cells, so the transfer is real but imperfect, and it rests on one experiment.

*General form:* To choose a default for cases where the source line is missing, measure how a visible key relates to the label over all cases, including those that print the line. If the relation is strong, use one default plus keyed exceptions that apply only when the line is absent. Judge it by the gain on unseen cases and compare it with the best constant default.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `mapping`: 53 of 60 cases agree with their key's majority over 6 keys (88%, need 75%)
- evidence: E-0011, E-0005

## How the trainer should work

### K-0004 · candidate

**Applies when:** You are writing the predicted-fixed number and the figure you have comes from your notes or the visible error list.

Over 8 experiments, predicted minus measured fixes averages -26.5 cells, and early large gains dominate that mean. In the last four, the shortfall was close to the gain on unseen cases: E-0006 predicted 12 and measured 20 (8 unseen), E-0007 4 and 8 (4 unseen), E-0008 4 and 7 (3 unseen), E-0011 15 and 20 (7 unseen). In E-0011 the trainer expected 13 of 14 shown silent cases to come right, so its 15 left little room for hidden errors.

*General form:* The visible error list is only part of the errors a fix is scored on, so a count taken from it is a floor. Predict from a whole-training-set count of cases that meet the trigger and are currently wrong. If only the visible count is available, add a separate number for the hidden errors you expect to reach; mentioning them without changing the prediction does not correct the bias.

- used in 2 experiments, 2 passed the gate
- shown 4 times, opened 1 times
- check `prediction_bias`: mean predicted minus measured fixes is -26.5 cells over 8 experiments (claim <= -20.0)
- evidence: E-0001, E-0002, E-0003, E-0004, E-0006, E-0007, E-0008, E-0011

### K-0017 · note

**Applies when:** You are about to stop on a field because its open notes name nothing fixable, while its stable error count is higher than its number of open notes.

In E-0010 the priority step ended with no change because its 2 open notes, both on suspect labels, named 0 fixable cells. The field had 8 stable errors, and the other 6 had no note at all. The three of those opened afterwards shared one cause: a printed response window that the instructions leave empty. This rests on one stopped step, so it is a caution and not a measured rate.

*General form:* Notes describe only the errors someone examined, so "no fixable notes" does not mean "no fixable errors". Before stopping, compare the number of open notes with the measured stable error count. If errors are unaccounted for, look for input values the current instructions leave unanswered, and record the field as open rather than finished.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- evidence: E-0010, E-0008

## Retired (kept so a failed idea is not re-learned)

- K-0003 (data): All 60 priority labels are unexplained by the documents (P2 23, P3 21, P1 16), and the extractor returns empty on all of them …[truncated] — *E-0004 disproved it. The item said priority had no support and should be left alone, but a card rule fixed 45 cells and broke 1. Its check still passes because "unexplained" only means the code is not printed, not that it cannot be derived. Its general form would steer the trainer awa …[truncated]*
- K-0005 (fixing): Run crosstab of the category against the field across all training cases, not just the noted ones. If every category with fiv …[truncated] — *Duplicate of K-0001, now revised to cover category keys with E-0003 as evidence. Its one distinct point, choosing the live document before reading the key, applies only to this problem's superseded documents and rests on 3 cases.*

