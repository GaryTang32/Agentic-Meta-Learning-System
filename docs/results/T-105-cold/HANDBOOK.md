# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

9 live items, 0 retired.

## What we know about the data

### K-0003 · candidate

**Applies when:** You are building or extending a name-to-code mapping and deciding how many cells it can fix, or whether to chase its remaining misses.

Both hidden codes follow a printed name in 83% of cases. site_code follows site_name in 49 of 59 cases, and technician_id follows technician_name in 50 of 60. The minority labels are almost always the majority code of another site or technician: Kirkstead Sawmill has S-1322 once and S-6868 once, and Elsie Thornbury has T-633 twice, which is Felix Aubert's code. These read as injected label noise at roughly 17%, so a perfect mapping tops out near 83% on these fields. The minority cells should not get rules.

*General form:* When a hidden code follows a printed name at a fixed high rate, and the exceptions are other entities' codes rather than new ones, treat the exceptions as label noise. Set the expected ceiling at the consistency rate rather than writing exceptions.

- used in 2 experiments, 1 passed the gate
- shown 3 times, opened 0 times
- check `mapping`: 50 of 60 cases agree with their key's majority over 8 keys (83%, need 80%)
- evidence: E-0002

### K-0004 · candidate

**Applies when:** A field's labels are all classed as unexplained, and you are deciding whether any printed text can still predict them.

All 60 priority labels are classed as unexplained, split 20/20/20 across P1, P2 and P3. Even so, printed cues fixed 27 cells in E-0003: "Priority: Normal" gives P3, and with no Priority line a 4-hour response deadline gives P1 and a deadline of 48 hours or more gives P3. No approved key predicts priority or technician_id. fault_class (38–57%) and manufacturer (20–40%) sit near chance.

*General form:* A support class of "unexplained" means the label text is not printed. It does not mean nothing printed predicts the label: words that stand for a level, and stated deadlines, can map to coded labels. Search for such cues before looking for a proxy key, and judge any proxy key against chance.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 90%)
- evidence: E-0001, E-0002, E-0003

### K-0008 · candidate

**Applies when:** You are deciding whether to normalise asset_tag digits (strip or pad zeros), or you are counting how many asset_tag errors a format change could fix.

47 of 60 asset_tag labels are zero-padded to five digits (AT-99999). 13 are stripped (10 four-digit, 3 three-digit), and all 13 are stable errors where the extractor copied the padded printed tag. In E-0005 the trainer crosstabbed manufacturer, site_name and fault_class and read three cases (c0015, c0022, c0056). No key or document feature separated stripped from padded labels. One stripped value, AT-493, is the label of both c0082 and c0109, and c0109's documents print a different tag, so some stripped labels are suspect. A rival explanation is a hidden per-site or per-period convention. The crosstabs rule out site and manufacturer. Treat the 13 as an unexplained label convention, which caps this field at 47/60 under padding.

*General form:* When most labels of an identifier keep a printed padding and a minority drop it, with no key or document cue separating them, the minority is a label inconsistency, not a format rule. Any blanket normalisation breaks more cells than it fixes, so treat the minority as a ceiling on the field.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `label_regex`: 47 of 60 labels match (78%, need 75%)
- evidence: E-0005

## What we know about the extractor

### K-0002 · candidate

**Applies when:** A learned mapping was added for a field that is never printed, and fewer cells were fixed than predicted, with the misses still returned as "".

In E-0002 the site_name→site_code memory loaded for c0002 (S-9769) and c0056 (S-7516). The extractor still answered "" with how=not_found in both repeats, because the card's not-found line says to return "" when no S-9999 code is printed. Of the 21 site_code errors left, 19 are empty answers, and 12 of those have mapped support. The fix measured 16 fixed against 40 predicted. That memory works at all, through the 16 fixes, rules out the rival that the extractor ignores memory entirely. If the not-found line is removed and these cells stay "", this item is wrong.

*General form:* When a field's value comes from injected memory and not from the document, an instruction to return empty unless the value is printed can override the memory. Make sure a field's empty-answer instruction does not contradict its injected value before you judge the mapping itself.

- used in 1 experiments, 1 passed the gate
- shown 3 times, opened 0 times
- check `mapping`: 49 of 59 cases agree with their key's majority over 8 keys (83%, need 80%)
- evidence: E-0002

## Which fixes work

### K-0001 · candidate

**Applies when:** A field is never printed in the documents, but its label follows consistently from a name that is printed, and that name is an approved memory key.

Use learn_mapping keyed on a printed name only if that name is an approved memory key, and confirm the majority share with crosstab first. technician_id follows technician_name in 50 of 60 cases (83%), but technician_name is not approved. technician_id therefore stays wrong in all 60 cells, and no rule or approved key can repair it.

*General form:* A strong mapping from an unapproved key is not a usable fix. Check whether the key is approved before planning a mapping, and treat a field that only an unapproved key predicts as blocked rather than revisiting it each round.

- used in 2 experiments, 1 passed the gate
- shown 3 times, opened 0 times
- check `mapping`: 50 of 60 cases agree with their key's majority over 8 keys (83%, need 80%)
- evidence: E-0002, E-0003, E-0004

### K-0005 · candidate

**Applies when:** A coded field is not printed, and the extractor defaults to a middle value. A printed deadline or level word may separate the labels.

Before remapping a printed cue, count the currently-correct cells that carry it. Map only the cue values whose labels you have seen; here 8-hour and 24-hour deadlines were left at the default. Doing this in E-0003 gave 27 fixes and 1 break. The trainer blamed that break (completed_date on c0047) on unclear wording, but one cell is within run-to-run noise (12 cells per run), so naming the field in every sentence is not shown to matter.

*General form:* When a default value hides a printed cue, remap only the cue values whose labels you have observed, and first count the correct cells you could break. Do not credit a single side-break to unclear wording unless it repeats across runs.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0003

### K-0006 · candidate

**Applies when:** A card's "return empty if not printed" line overrides a memory value that loaded and matched the label, and a sampled check shows an unrelated field flipping once.

The card's line "Return '' if no code is printed" overrode a loaded site_code memory value that matched the label, in c0046, c0056, c0078 and c0116. A numbered procedure that put the memory fact before the empty fallback gained +20.5 on site_code with 0 target breaks (E-0004). The side moves elsewhere (total_cost −2, priority −1) are within noise.

*General form:* When a fallback instruction beats an injected fact, reorder the procedure so the injected fact comes first and name the field in each step. Treat one break in an unmentioned field as noise until the gate's repeats show otherwise.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0002, E-0004

## How the trainer should work

### K-0007 · candidate

**Applies when:** You are about to write a predicted fix count after a sampled check run.

The trainer under-predicted every experiment so far, by 38.8 cells on average. In round 2 it predicted 10 fixes and measured 27 (E-0003), then predicted 3 and measured 8 (E-0004). Both times the measured count was about 2.7 times the prediction. The prediction counted only the sampled cases, not every cell in the field that showed the same cue or failure.

*General form:* A prediction built only from the cases sampled for a check undercounts whenever the cause covers more cells than the sample. Count every cell that shows the same cue or failure across the field, then discount that count by the expected miss rate.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -38.8 cells over 4 experiments (claim <= -5.0)
- evidence: E-0001, E-0002, E-0003, E-0004

### K-0009 · candidate

**Applies when:** You are sizing an error class from your notes or a sample before you decide whether it is worth an edit or before you predict a fix count.

In E-0005 the trainer sized the "leading zeros stripped" class at 9 cases. The errors list and label profile show 13 stripped labels among 17 stable asset_tag errors. That is the fifth consecutive undercount, after the predicted-versus-measured gap of −38.8 cells over E-0002 to E-0004. The no-edit decision still held, because 13 cells against 47 padded would also fail. A close call sized from notes would have been mis-decided.

*General form:* Size an error class from the full error list or label-shape profile, never from the cases you happened to note. Sampled tallies have run systematically low, which biases both predictions and the decision to give up on a class.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -38.8 cells over 4 experiments (claim <= -1.0)
- evidence: E-0002, E-0003, E-0004, E-0005

