# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

12 live items, 1 retired.

## What we know about the data

### K-0002 · unverified

**Applies when:** You are working on asset_tag errors where the extractor's value differs from the label only by leading zeros, and you are choosing a key for a convention rule.

The asset_tag labels are 43 of 60 padded (five digits) and 17 short. In 16 of the 17 short cases the extractor copies the printed padded tag. The short convention follows the site:
- Counted by site_name label: Aldgate is short in 11 of 13 cases and Hollins in 3 of 3.
- Lowther, Dunmore, Birchfield and Marlow are short in 0 of 28.
- Two "scattered" short labels (c0036 under Kirkstead, c0012 under Northgate) are in cases whose documents print Aldgate and Hollins. Their site_name labels are the odd ones.
- c0120 (label AT-4390, printed AT-09631) is a different value and a suspect label.
Rests on one no_change step (E-0003) plus transcripts. No run has yet measured a site-keyed rule.

- used in 1 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `label_regex`: 43 of 60 labels match (72%, need 70%)
- evidence: E-0001, E-0003
- transferred from problem `workorders` (K-0002)

### K-0003 · candidate

**Applies when:** Priority is empty on a case that prints no "Priority:" line but does print a "Response required within N hours" line.

All 60 priority labels are classed unexplained, and the key crosstabs are weak. Even so, the line "Response required within N hours" maps exactly: 2 h and 4 h give P1, 8 h and 24 h give P2, 48 h and 72 h give P3. This holds on the 11 cases noted in an experiment there and the 3 empties in an experiment there (several cases of that problem). Together the two rules fixed 27 cells and broke none. a case of that problem ("Urgent" labelled P2) is a single suspect label and gets no rule.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 95%)
- transferred from problem `workorders` (K-0003)

### K-0004 · disputed

**Applies when:** You are about to take a default for a YES/NO field from its only_unexplained subset, where the source line is sometimes missing.

Here warranty is 43 of 60 direct (72%), so the earlier 75% bar missed by 3 points, not because the mechanism failed. E-0001 used the majority default (NO) for missing-line cases rather than the unexplained subset, and warranty now has 1 stable error in 46. Whether the unexplained subset is skewed toward YES here has not been counted directly. This rests on one run.

- used in 0 experiments, 0 passed the gate, found false 1 time(s) (E-0001)
- shown 3 times, opened 0 times
- check `support_rate`: 72% of labels are direct (claim: >= 70%)
- evidence: E-0001
- transferred from problem `workorders` (K-0004)

## Which fixes work

### K-0001 · disputed

**Applies when:** A field is empty on every case because its value is never printed, and you are deciding whether a printed key field can supply it.

On this problem, E-0002 loaded learn_mapping when="always" for site_name→site_code, technician_name→technician_id and fault_class→fault_code. It fixed 168 cells, broke 0, and had an unseen gain of +54. That matches the earlier instance (163 fixed, 0 broken). site_name→site_code consistency is 85% here. E-0002 contradicted K-0009, not this item. Minority labels under a key stayed wrong and should be treated as suspect labels. That makes two accepted runs across two instances.

- used in 0 experiments, 0 passed the gate, found false 1 time(s) (E-0002)
- shown 2 times, opened 0 times
- check `mapping`: 50 of 59 cases agree with their key's majority over 8 keys (85%, need 80%)
- evidence: E-0002
- transferred from problem `workorders` (K-0001)

### K-0006 · unverified

**Applies when:** A YES/NO field is empty where its source line is missing, and the labels of those cases split between both values with nothing printed separating them.

Default to the majority label of the absent-line cases, guarded on the topic word appearing in no document, and leave the minority as not derivable. In an experiment there the split was only 9 NO against 8 YES. The rule still fixed 13 cells with 0 broken and +5.0 unseen gain. This rests on one experiment.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `support_rate`: 72% of labels are direct (claim: >= 75%)
- transferred from problem `workorders` (K-0006)

### K-0007 · unverified

**Applies when:** A lookup-driven or seemingly underivable field is mostly wrong because the extractor returns empty answers.

Read the documents of the empty cases for a differently worded printed line. Turn it into a short lookup, and when new keys turn up, extend the table and re-check any guard step that forbids the new outputs. In an experiment there the table plus guard fixed 20 cells. In an experiment there the empties were all unseen keys (4 h, 72 h) plus a P1 guard that blocked them, and extending both fixed 7. Rule fixes for label_not_in_docs passed the gate in 3 of 3 experiments.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- transferred from problem `workorders` (K-0007)

### K-0008 · unverified

**Applies when:** One field has two label conventions (zero-padded vs stripped) and the extractor copies the printed form, so a global rule would break the majority.

Run shape crosstabs on every approved key. Write a keyed rule only for keys that are 100% one shape, and describe the transformation without quoting example values. (Written with an experiment there: accepted, +9.0 cells.)

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- transferred from problem `workorders` (K-0008)

### K-0010 · candidate

**Applies when:** A code field is empty on most cases because the code is never printed, but a printed name or class in the same documents could stand in for it.

In E-0002, three key-to-code mappings were learned from all training labels: site name to site code, technician name to technician id, and fault class to fault code. A card guard went with them: a printed code wins, and the mapped code is used only when the key is printed. Together they fixed 168 cells and broke 0. That is 56, 54 and 58 per field, plus +54 of 57 error cells on unseen cases. Key consistency on crosstab was 77–100% per key, 85% and 90% pooled for site and technician. The off-majority labels did not become new errors; code reclassed them as conflicting.

*General form:* When a field is never printed but a printed key fixes it, learn a map from the key to its majority label over all labelled cases. Apply it only when the key is seen, and let a printed value override it. Pooled key consistency of about 85% was enough for a large net gain with no breakage. The minority labels behaved as label noise, not as a second convention.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 100% over at least 1)
- evidence: E-0002

## How to generalise

### K-0011 · candidate

**Applies when:** You have noted a dozen instances of one mechanism and must decide whether to write the fix from those instances or from all labelled cases.

The E-0002 diagnosis rested on 36 noted cases, 12 per field. The mappings were learned from all training labels instead, and the fix moved 168 training cells, 4.7 times the noted cases. On unseen cases it fixed 54 of the 57 error cells. The E-0001 cards were also written per mechanism from a handful of cases (c0022, c0041, c0092, c0105) and moved 261 cells, plus 85.5 on unseen cases. Both trials were accepted, and neither broke a cell.

*General form:* Fixes written for a mechanism and fitted on every labelled case reached unseen cases at close to their training rate. Writing the fix from the noted instances alone would have capped it at those instances. Use the notes to name the mechanism, then fit the fix to the whole labelled set.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 100% over at least 1)
- evidence: E-0001, E-0002

### K-0012 · candidate

**Applies when:** You are reading a crosstab keyed on a field the extractor reads from the page, and a few cases break an otherwise clean per-key pattern.

The site_name→asset_tag shape crosstab groups cases by the site_name label. A rule, though, fires on the site the extractor reads from the documents. Two of the four short labels outside Aldgate and Hollins (c0036, c0012) print Aldgate or Hollins and carry a different site_name label, so the label-keyed crosstab placed them as exceptions. site_name labels are unexplained in 6 of 60 cases, which is enough to blur a per-key count.

*General form:* A crosstab keyed on a label field groups cases by that label, while a keyed rule fires on the value printed in the documents. Where the key field's label disagrees with the page, cases that look like exceptions may belong to the key's majority. Check the printed key of each outlier before counting it against a rule.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 10% of labels are unexplained (claim: <= 15%)
- evidence: E-0003

## How the trainer should work

### K-0005 · unverified

**Applies when:** You are writing the numeric prediction for a rule or mapping whose condition reaches past the cases you noted.

The trainer under-predicted fixes again here. E-0001 predicted 125 and measured 261. E-0002 predicted 130 and measured 168. That is a mean bias of −87 cells over 2 experiments, the same direction as the other instance (4 of 4 predictions too low). In E-0002 the trainer also skipped the crosstab, though the tool exists. Counting the key's full coverage would have given about 168: the target fields' total error cells, less the off-majority labels.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -87.0 cells over 2 experiments (claim <= -30.0)
- evidence: E-0001, E-0002
- transferred from problem `workorders` (K-0005)

### K-0013 · note

**Applies when:** You have notes supporting a fix and are about to submit, especially when the notes describe a label-side convention.

Both round-2 steps ended without a run at the notes stage:
- In E-0003, the six notes behind the site rule (N-0037–N-0042) were marked fix "none", so the gate counted one fixable cell. This happened although the senior direction (C-0003) predicted about +11.
- In E-0004, one open note named 0 fixable cells.
No data was learned from either step. The gate measures how notes are tagged, not the strength of the pattern.

*General form:* When a gate admits a fix only on cells that notes mark as fixable, a note tagged as having no fix withdraws its support, even if the case is the evidence for the rule. Tag every note whose cell the planned fix would turn right with that fix kind before submitting, or the step ends without a measurement.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- evidence: E-0003, E-0004

## Retired (kept so a failed idea is not re-learned)

- K-0009 (data): site_name predicts site_code in 52 of 60 labels. Of the 9 stable errors at v006, 6 are empty answers on cases that load no si …[truncated] — *Its counts come from another instance's v006 and do not match here: its check sits at exactly 85% and was treated as failing. Its useful core is now measured directly in revised K-0010 (E-0002). That core is that off-majority labels are noise and that cells already empty carry no breakage risk.*

