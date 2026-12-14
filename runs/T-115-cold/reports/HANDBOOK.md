# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

10 live items, 0 retired.

## What we know about the data

### K-0002 · candidate

**Applies when:** You are writing a format or normalisation rule for asset tags whose label differs from the printed tag.

asset_tag labels mix two conventions, and site_name separates them. Labels at Marlow Creek Dairy (10 of 11 cases) and Birchfield Foundry (7 of 7) drop the zeros after "AT-": the printed AT-05368 is labelled AT-5368. The other sites keep the printed five digits, for example Lowther Glassworks 13 of 13. Two keyed memory rules plus the card's copy-as-printed default fixed 17 cells and broke 0, with +6.5 on unseen cases (E-0005). c0009 and c0109 carry a different number from the printed one and are suspect labels. The rival key, document template, was never tested.

*General form:* A label format convention can differ by a visible key such as a location. A default rule for the majority plus keyed exceptions for the pure keys outperforms any single format rule.

- used in 1 experiments, 1 passed the gate
- shown 3 times, opened 0 times
- check `label_regex`: 21 of 60 labels match (35%, need 30%)
- evidence: E-0001, E-0005

### K-0003 · candidate

**Applies when:** You are writing or extending a rule that maps a printed response time or "Priority:" word on the current, non-SUPERSEDED order to P1/P2/P3. Do not use it to decide whether priority follows from site or fault class; it does not.

Priority labels (P1/P2/P3) never appear verbatim (60 of 60 unexplained), and site_name and fault_class do not predict them. Printed response hours on the current (non-SUPERSEDED) order do predict them, monotonically: 2h→P1, 8h→P2, 24h→P2, 48h→P3, 72h→P3. "Priority: Urgent"→P1 holds in 4 of 5 cases. Rules built on this gained +18.5 (E-0004) and +6.0 (E-0006) with 0 broken. Only "4 hours" stays non-derivable (c0014 is P3, c0084 is P2, c0110 is P1), and c0044 (Urgent, labelled P2) is a suspect label.

*General form:* A coded label that never appears in the documents can still be fixed by a printed free-text value, but only once stale copies of the document are excluded. Judge whether that value is consistent only on the current document. Leave a printed value unmapped when the same wording on current documents carries several labels.

- used in 1 experiments, 1 passed the gate, found false 1 time(s) (E-0004)
- shown 5 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 95%)
- evidence: E-0004, E-0006

### K-0008 · candidate

**Applies when:** You are about to trust a key's consistency measured only on cases whose label is "not found in the documents", for a yes/no field.

For warranty, the "unexplained" subset is 22 YES / 2 NO, while all labels are 29 YES / 31 NO. Silent cases labelled NO are counted as directly supported, so the filter keeps mostly YES. Sumida, for example, is 11 of 14 NO but has 1 unexplained case. A key that is 100% YES on this subset can be NO-leaning overall: Bexley is 3/3 YES on the subset but 3/8 YES overall. Its memory entry broke c0037 (E-0003).

*General form:* When the default or negative value of a binary field also occurs as ordinary text, a "label not found in documents" filter selects mostly positive labels. Key consistency measured only on that subset is inflated by construction. Vet keys on all cases with that key.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- check `mapping`: 21 of 23 cases agree with their key's majority over 5 keys (91%, need 85%)
- evidence: E-0003

## Which fixes work

### K-0001 · candidate

**Applies when:** A field's value is never printed, the extractor returns empty for it, and a printed field might determine it.

Learning a mapping from the training labels (site_name→site_code, technician_name→technician_id, fault_class→fault_code), plus a card line "copy the memory value if shown, else empty", fixed 170 cells and broke 0 in one experiment. Key consistency was 87–95%. The extractor used the loaded memory values. This rests on a single accepted trial.

*General form:* When an unprinted code is a stable function of a printed key (about 85% consistency or better), a learned lookup memory plus a one-line "use the shown memory value" instruction fills it almost completely. Card prose alone cannot do this.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `mapping`: 57 of 60 cases agree with their key's majority over 8 keys (95%, need 90%)
- evidence: E-0002

### K-0005 · candidate

**Applies when:** A field's errors are all "label not in documents" and you are choosing between a card rule and a mapping.

The one mapping experiment on label_not_in_docs errors passed the gate, with 0 broken across three fields. Keys with fewer than 2 agreeing cases were skipped automatically, and that caused no regressions. This is one trial; the next mapping attempt should be counted against this rate.

*General form:* For codes absent from the documents but tied to a printed key, mapping-type fixes have so far been safe as well as effective (no collateral breakage). Keep counting trials before treating this as settled.

- used in 2 experiments, 2 passed the gate
- shown 4 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0002

### K-0006 · candidate

**Applies when:** A manufacturer-keyed "if silent" memory entry still produces stable errors and you are deciding whether to keep it, drop it or split it.

Narrowing to vetted keys worked for Orsini Motori (10/10 YES over all cases) and Tannhauser Pumps (8/8), and failed for Bexley Controls. Bexley was vetted on silent cases only (3/3 YES) but is 5/8 NO overall. By round 5 the Bexley entry gives 3 stable errors: c0001, c0030 and c0037, all silent and labelled NO, with the memory cited on both repeats. Its silent cases split at least 3 YES against 3 NO, so dropping the entry breaks as many cells as it fixes. No manufacturer-keyed edit can improve them, and a fix needs another visible key. Vet each key on all of its cases, not on the silent subset.

*General form:* When narrowing a mapping to trusted keys, judge each key's purity over every case carrying it. Purity measured on a subset filtered by label support can pass keys whose default-valued cases disagree. Once such a key's silent cases split evenly, keeping and removing its entry are equivalent. Count fixed minus broken for both options before trying either.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `mapping`: 49 of 60 cases agree with their key's majority over 6 keys (82%, need 75%)
- evidence: E-0003, E-0008

### K-0007 · candidate

**Applies when:** A field is labelled "not in documents", but some cases print a word or number that the card does not map, and the extractor returns empty for them.

Use doc_search on each printed variant and compare it with the labels. Write mappings only for variants where several cases agree, and leave single-case variants unmapped. (Written with E-0004: accepted, +18.5 cells.)

*General form:* Before declaring a field non-derivable, search the documents for each printed value and check label agreement per value. A small set of values often maps cleanly even when the field as a whole looks unexplained.

- used in 1 experiments, 1 passed the gate
- shown 3 times, opened 0 times
- evidence: E-0004

### K-0009 · candidate

**Applies when:** A label format convention holds for some values of a visible key and not for others, and you must choose which key to write keyed rules on.

For asset_tag, a crosstab of label shape by site_name found two pure sites: Marlow Creek Dairy at 10 of 11 and Birchfield Foundry at 7 of 7. Manufacturer and technician_name separated the shapes at only 50–70%. Keyed rules for the two pure sites fixed 17 and broke 0 (E-0005). This is one experiment, and the template rival was not tested.

*General form:* When a format convention seems to depend on a visible key, compare the purity of the label shape across several candidate keys. Write keyed exceptions only for values that are close to pure, and keep the majority behaviour as the default. Untested rival keys should be named as open.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- evidence: E-0005

### K-0010 · candidate

**Applies when:** A coded field seems to take different labels for the same printed value, and some cases contain superseded or duplicate copies of the document.

Three of priority's apparent contradictions (c0007, c0080, c0119) were printed only on SUPERSEDED orders. After dropping them, 8h and 48h each mapped to one label in 2 of 2 cases, and the rule fixed 6 and broke 0 (E-0006). Dropping superseded copies did not resolve the 4h group, which keeps three labels across three current-order cases. This rests on one field and one experiment.

*General form:* Before treating a printed value as an inconsistent predictor, recount it using only the current version of each document. In one measured case this turned an apparently inconsistent value into a consistent one. It did not help where the same wording on current documents carried different labels.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `experiments`: 4 of 4 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0004, E-0006

## How the trainer should work

### K-0004 · candidate

**Applies when:** You are writing the predicted-fixes number for an experiment.

Over 6 experiments, predicted minus measured fixes averages −32.2 cells, and all 6 predictions were low. Round 1's whole-field changes account for most of the gap (E-0002: predicted 90, measured 170). Narrow edits also came in at roughly 1.5–2× the prediction: E-0005 predicted 8 and measured 17, E-0006 predicted 4 and measured 6, E-0004 predicted 10 and measured 18. The cause is that predictions count only the cases in the notes, while the rule also reaches unnoted cases that share the key.

*General form:* Predictions that count only the error cases already inspected run low, because a rule keyed on a visible value also fixes uninspected cases that carry that value. Estimate the fixes from the key's frequency in the whole training set, not from the number of notes.

- used in 1 experiments, 1 passed the gate
- shown 1 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -32.2 cells over 6 experiments (claim <= -1.0)
- evidence: E-0002, E-0004, E-0005, E-0006

