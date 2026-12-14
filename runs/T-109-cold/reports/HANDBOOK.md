# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

8 live items, 1 retired.

## What we know about the data

### K-0002 · candidate

**Applies when:** You are deciding how to fill a code field (site, fault or technician code) that no document ever prints.

site_code, fault_code and technician_id are never printed. Each is a near-function of a printed name: site_name gives site_code for 90% of cases (52/58), fault_class gives fault_code for 88% (53/60), and technician_name gives technician_id for 87% (52/60). The remaining 10 to 13% are minority labels that nothing in the documents explains. The worst keys are Marlow Creek Dairy (60%) and Yusuf Demir (73%). E-0002 used keyed mappings on these fields and fixed 165 cells while breaking 1, which leaves the minority as the error floor.

*General form:* An unprinted identifier can be the majority value given a printed name, with roughly a tenth of labels disagreeing for no visible reason. Treat that disagreeing share as the floor a lookup cannot get under, not as cases for extra rules.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `mapping`: 52 of 60 cases agree with their key's majority over 8 keys (87%, need 85%)
- evidence: E-0002

### K-0006 · candidate

**Applies when:** You are reading priority errors, or any field the support profile calls fully unexplained, and are about to write the errors off as noise.

When no "Priority:" line is printed, the priority label follows the current document's "Response required within N hours". 2 and 4 hours gave P1 (4 cases), and 8 and 24 hours gave P2 (3 cases). This held in 8 noted cases and fixed 13 cells in E-0003, 5 of them on unseen cases. A superseded copy printing 48 hours appears in c0006, c0052 and c0100 and must be ignored. No case has shown more than 24 hours, so "P3 above 24 h" is untested. The support profile still classes 60/60 priority labels as unexplained, because that class only means the label is not printed as such.

*General form:* A field the support profile marks as entirely unexplained can still be derivable: its label may be a coded reading of a different printed phrase. Before writing off such a field, read the error documents for a phrase that varies with the label. The "unexplained" count does not tell you that it is noise.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 90%)
- evidence: E-0003

### K-0007 · candidate

**Applies when:** You are considering another fix attempt on the remaining reported_date errors.

The 6 remaining reported_date errors share no cause. Four labels are not in the documents and sit -152, -6, +7 and +11 days from the printed date raised. In c0033 the label equals the completion date, which is the only case of that. The other two errors are near misses of 1 and 3 days. The crosstab of completed_date against reported_date cannot show a mapping (nearly every key has n=1). Code closed E-0004 because the notes named 0 fixable cells. Treat these errors as label noise unless a new shared cause appears in at least 2 cases.

*General form:* When a field's remaining errors differ from the printed value by unrelated offsets and no two share a cause, they are label noise. Leave them alone rather than spend a step on them.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 80% of labels are unexplained (claim: >= 75%)
- evidence: E-0004

### K-0008 · candidate

**Applies when:** You are reading total_cost errors or deciding whether total_cost deserves another step.

40 of 60 total_cost labels are "unexplained" (not printed as-is), yet only 8 of 60 are stable errors. So at least 32 unexplained labels are reproduced, presumably by deriving them as hours × rate + parts total. This is unverified: no transcript was opened. Every label has two decimals (60/60). The 8 remaining errors split into 5 causes, and only one has two cases: label equals the parts total with no labour (c0032, c0056). Neither case prints a reason to drop labour. The other errors are one each: no rate given (c0016), a rounding difference of half a cent (c0043), a label 1.00 higher than the documents give (c0068), and a printed total the label contradicts (c0120). Code closed E-0005 with 1 fixable cell, so treat these as label noise.

*General form:* A field marked mostly "not printed as-is" can still be mostly correct because the extractor derives it arithmetically. Once the leftover errors split into single-case causes, they are label noise, not a missing rule. Rival explanation: the parts-only pair hides a cue such as waived labour on temporary repairs. This is ruled out only if another case with the same remark carries labour in its label.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 67% of labels are unexplained (claim: >= 60%)
- evidence: E-0005

## Which fixes work

### K-0001 · candidate

**Applies when:** A code field is always empty, its label is printed nowhere, and a name printed on the page predicts the label with high consistency in the crosstab.

Use learn_mapping keyed on the printed name once the crosstab shows about 85% or more overall agreement. Leave the minority labels alone as noise. In E-0002 this filled three always-empty fields, fixing 165 cells and breaking 1. That first attempt failed the gate because another field lost 3 cells. A one-field repair turn fixed it, which kept the mapping in place.

*General form:* When an identifier is never printed but is a stable function of a printed name, a keyed memory mapping fills it. Check consistency with a crosstab first. One broken cell in a field the edit does not touch may be run noise.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0002

### K-0005 · candidate

**Applies when:** A field defaults to one value, and most of its errors are the default being returned although the label differs.

When most errors of a field are its default value, search the error documents for a secondary phrase the label follows. Then write an ordered fallback in the card: printed value, then secondary signal (from the current, non-superseded copy only), then default. State the signal as bands, not as single values. This rests on one experiment (E-0003: 9 targeted, 13 fixed, 0 broken). Treat it as a strong lead, not a measured rate.

*General form:* When the extractor's wrong answers are nearly all the default, look in the same documents for a secondary signal the default rule ignores, and write an ordered fallback: primary field, then secondary signal, then default.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0003

## How the trainer should work

### K-0004 · candidate

**Applies when:** You are writing the predicted-fixes number for an experiment that targets many cells at once.

The trainer under-predicted fixes in all 3 accepted experiments: E-0001 by 106, E-0002 by 75, and E-0003 by 6 (7 predicted, 13 measured), a mean of -62.3. The undershoot holds on a small single-field fix too, at about 45%. A rule built on a shared signal also fixes cases the notes did not list, including on unseen cases.

*General form:* When a fix keys on a signal rather than on individual cases, predict from every training case that carries the signal, not from the cases you wrote notes on. Counting only noted cases under-predicts consistently.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -62.3 cells over 3 experiments (claim <= +0.0)
- evidence: E-0001, E-0002, E-0003

### K-0009 · candidate

**Applies when:** You are about to open a fix step on a field with fewer than about 10 stable errors.

Two consecutive steps were closed by code before any edit. E-0004 (reported_date) named 0 fixable cells, and E-0005 (total_cost) named 1. In both, the trainer's notes gave nearly every error its own cause. The round-2 coaching and K-0007 already said to skip such fields, and the trainer opened none of the 6 knowledge base items. Two steps of budget went to fields whose notes could only conclude "noise".

*General form:* Before opening a step, group the field's stable errors by named cause. If no cause covers at least two fixable cases, record the errors as noise and pick another field. Read any stored item whose trigger matches the field first; it may already say this. Disproof: a step opened under this condition that then passes the gate.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 32% of labels are direct (claim: <= 35%)
- evidence: E-0004, E-0005

## Retired (kept so a failed idea is not re-learned)

- K-0003 (data): Every priority label is unexplained by the documents (60/60). Neither fault_class (33 to 67% per class) nor site_name (40 to  …[truncated] — *E-0003 disproved it. It said priority labels could not be derived from the documents, so no rule would help. In 8 cases (c0006, c0022, c0032, c0052, c0091, c0099, c0100, c0112) the label follows the printed response hours, and a rule built on that fixed 13 cells with 0 broken. The "un …[truncated]*

