# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

10 live items, 1 retired.

## What we know about the data

### K-0002 · candidate

**Applies when:** You are about to write exceptions for the few site_code, technician_id or fault_code cells that disagree with their key's mapping.

Key-to-code consistency is 97% for fault_class to fault_code (58 of 60), 90% for technician_name to technician_id (54 of 60) and 85% for site_name to site_code (50 of 59). The cases that disagree mostly carry another key's majority code: Aldgate gets S-2236 (Dunmore's code), and three technicians get T-193 (Yusuf Demir's code). They are best treated as label noise, not as a second rule. Do not chase them.

*General form:* When a key-to-code mapping holds for most cases and the minority values are other keys' codes, treat the minority as swapped or noisy labels, not as conditions to model.

- used in 0 experiments, 0 passed the gate
- shown 5 times, opened 0 times
- check `mapping`: 50 of 59 cases agree with their key's majority over 8 keys (85%, need 80%)
- evidence: E-0002

### K-0004 · candidate

**Applies when:** You are considering another edit to priority and need to know which of the 9 remaining errors a rule could still fix.

No priority label is printed as a code; all 60 are derived. The High gap is closed: E-0008 mapped High to P2 (4 fixed, 0 broken). Of the 9 errors left, 5 have a 24-hour window labelled P2, four of them visible (c0026, c0070, c0075, c0118), so about 5 cells is the ceiling for a rule. Leave the other four alone: they contradict a printed word or window the card already covers, such as c0061 (Urgent, labelled P3) and c0015 (2 hours, labelled P2, while c0008 and c0037 are P1). E-0010 re-read the visible cases and found no new evidence.

*General form:* When a derived field has leftover errors, sort them into inputs the rule does not cover and labels that contradict an input it does cover. Only the first group can be fixed by extending the rule, and its size is the ceiling for the gain. Recount both groups after each accepted fix, because the share of unfixable errors grows.

- used in 3 experiments, 1 passed the gate, found false 1 time(s) (E-0010)
- shown 6 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 95%)
- evidence: E-0001, E-0006, E-0008, E-0009, E-0010

### K-0007 · candidate

**Applies when:** A field with very short labels (YES/NO, one or two characters) shows "direct" support or empty_output hints, but the extractor says not_found.

"Direct" support for warranty NO labels is not proof that the answer is printed. 13 of the 30 listed errors are NO labels marked direct with an empty answer, yet the 23 empty-answer notes from E-0004 all report no Warranty line. What the matcher hits is not established: c0029 prints "Parts used: none" and is still classed unexplained. The 29 empty-answer errors split 16 NO to 13 YES, so silence does not itself indicate either value.

*General form:* For very short labels, an automatic "the label appears in the documents" flag can match unrelated text. Read a few flagged cases for a statement about the field itself before treating the empty answers as extractor misses. If there is none, count them with the underivable labels.

- used in 0 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- check `support_rate`: 72% of labels are direct (claim: >= 70%)
- evidence: E-0004

### K-0010 · candidate

**Applies when:** You are about to diagnose empty answers in a field whose card points to one particular document, and another field reads the same document.

Three cases (c0039, c0079, c0103) account for 3 of the 5 labour_hours errors and 3 of the 6 follow_up errors. In all of them the extractor returned not_found on both repeats, and both cards read the service report. This fits a missing or unreadable service report better than two separate card faults, but the documents were not opened to confirm it. Check that the report exists in these cases before writing a rule for either field.

*General form:* Group leftover empty answers by case across all fields that read the same source document. When the same cases are empty in several fields, suspect that the source is absent or unreadable before blaming each field's instructions. Confirm by opening the source, because the overlap alone does not prove it.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 35% of labels are unexplained (claim: <= 40%)
- evidence: E-0007, E-0011

## Which fixes work

### K-0001 · candidate

**Applies when:** A field's label never appears in the documents, and you suspect a printed name or category determines it.

Learn a conditional mapping from the printed key, used only when no code is printed. This fixed site_code, technician_id and fault_code in one move: 168 cells right, 0 broken, +54 on unseen cases. The mapping was written from 12 noted cases per field but reached every cell with the same key, so it generalised beyond the notes. Measure the key's consistency with a crosstab first. Keys at 85–97% loaded and gained, so a residue of that size does not block the fix.

*General form:* When an absent identifier is fixed by a visible key, recover it with a mapping from that key that applies only when the identifier is silent. Do not ask the extractor to infer it. Measure the key's consistency first. A key around 85% or better was enough here, and one mapping covered every case sharing the key, not only the inspected ones.

- used in 0 experiments, 0 passed the gate
- shown 6 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0002

### K-0006 · failed

**Applies when:** A label differs from the printed value only by missing leading zeros, and you are considering another keyed rule for it.

16 of the 17 asset_tag errors are the printed tag with its leading zeros removed; c0120 has different digits. c0110 (AT-00546 to AT-546) loses two zeros, which fits number conversion better than a one-character drop. Short labels are concentrated by site: 11 of 13 at Aldgate and 3 of 3 at Hollins. One Aldgate-keyed memory rule (E-0003) was predicted to fix 11 and fixed 0. The record does not show whether the rule failed to load or lost to the card's "copy as printed, including any leading zero", so the convention is untested, not disproved.

*General form:* When labels lose all leading zeros, suspect number conversion in the label source and count how it concentrates by key. If a keyed rule then changes no outputs, that says nothing about the pattern until a transcript shows the rule was loaded and whether a standing instruction contradicts it.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- check `label_regex`: 17 of 60 labels match (28%, need 25%)
- evidence: E-0003, E-0005

### K-0008 · failed

**Applies when:** A proposal that combined several additions to one rule section fixed its named cells but lost overall, and you must decide what to keep.

E-0006 added High and a 9-to-24-hour band together: 8 fixed, 10 broken, gain -2.0. Tested alone, the High entry fixed 4 and broke 0 (E-0008, accepted). A rule for exactly 24 hours, tested on top of that, fixed 6 and broke 1 (E-0009, +3.5, rejected on unseen cases). High alone is therefore cleared, and the suspicion falls on the band's range or wording, or on the two edits interacting. The broken cells were never identified, so the mechanism is still unknown.

*General form:* A net loss from a combined edit does not condemn its parts. Resubmit the parts one at a time, starting with the one that adds a missing entry for an explicitly printed value. In the one case measured, that part was harmless and was accepted, while the broader range rule remained the suspect.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `experiments`: 2 of 4 matching experiments passed the gate (50%; claim <= 70% over at least 3)
- evidence: E-0006, E-0008, E-0009

### K-0009 · failed

**Applies when:** A narrow rule turned all its named cells right but was rejected for no gain on unseen cases, and you are deciding whether to retry, widen or drop it.

E-0009 gave P2 for a window of exactly 24 hours. All 4 named cells turned right (6 fixed, 1 broken, +3.5), but the gain on unseen cases was +0.0 over 3 error cells. Only one of those three was a 24-hour case, so the unseen test could show at most one fix and says very little either way. The rule stays undecided, and the run gives no ground for a wider band.

*General form:* When a narrow rule is rejected for no unseen gain, ask how many unseen error cells actually met the rule's condition, not how many unseen errors there were. If only one or two did, record the rule as undecided and do not resubmit it without new evidence. A test of one exact value is no evidence about neighbouring values.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 2 of 4 matching experiments passed the gate (50%; claim <= 70% over at least 3)
- evidence: E-0009, E-0006, E-0010

## How the trainer should work

### K-0003 · candidate

**Applies when:** You are writing the predicted-fixed and predicted-broken numbers for a proposal.

Over 6 experiments the mean of predicted minus measured fixes is -36.3 cells, but the two broad proposals cause nearly all of it (E-0001: 150 against 236; E-0002: 30 against 168). The three narrow rules were each low by only 1 or 2 cells (E-0006: 6 against 8; E-0008: 3 against 4; E-0009: 4 against 6). The keyed rule was too high (E-0003: 11 against 0). For the three narrow rules 0 broken was predicted each time, and 10, 0 and 1 were measured, so the broken count is the less reliable number.

*General form:* Counting the visible target cells predicts the fixes of a narrow rule to within a cell or two, slightly low because unseen cases share the mechanism. Do not scale a prediction by the average past error when a few broad edits dominate that average. Give the broken count its own reasoning, since a default of zero was wrong in two of three narrow edits.

- used in 1 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -36.3 cells over 6 experiments (claim <= -30.0)
- evidence: E-0001, E-0002, E-0003, E-0006, E-0008, E-0009

### K-0011 · candidate

**Applies when:** The first broad edits have been accepted and you are choosing whether to spend another step on a field with few errors left.

Both round 1 proposals were accepted (236 and 168 cells fixed). Of the 9 steps since, only E-0008 was accepted (4 fixed), 3 were rejected and 5 ended with no edit. The one success filled a printed value the card did not cover (High). Look for that kind of gap first, and close the field if there is none.

*General form:* After the first broad instructions are in place, expect most further steps to yield nothing. Spend a step only where a printed input value has no instruction and at least two errors share it. If no such gap exists, record the field as closed and move on.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 3 of 5 matching experiments passed the gate (60%; claim <= 60% over at least 2)
- evidence: E-0001, E-0002, E-0003, E-0004, E-0005, E-0006, E-0007, E-0008, E-0009, E-0010, E-0011

## Retired (kept so a failed idea is not re-learned)

- K-0005 (extractor): 13 of the 30 warranty errors are "NO" labels with direct support where the extractor answers empty with how=not_found. In the …[truncated] — *Its central claim, that the negative is printed in a wording the card does not name, was not borne out. In round 3 the trainer read the visible error cases (N-0046 to N-0069, E-0004) and found no warranty wording in any case where the extractor returned empty. The empty answers follow …[truncated]*

