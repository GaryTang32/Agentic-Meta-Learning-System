# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

11 live items, 2 retired.

## What we know about the data

### K-0002 · candidate

**Applies when:** You are about to write exceptions for the few site_code, technician_id or fault_code cells that disagree with their key's mapping.

Key-to-code consistency is 97% for fault_class to fault_code (58 of 60), 90% for technician_name to technician_id (54 of 60) and 85% for site_name to site_code (50 of 59). The cases that disagree mostly carry another key's majority code: Aldgate gets S-2236 (Dunmore's code), and three technicians get T-193 (Yusuf Demir's code). They are best treated as label noise, not as a second rule. Do not chase them.

*General form:* When a key-to-code mapping holds for most cases and the minority values are other keys' codes, treat the minority as swapped or noisy labels, not as conditions to model.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- check `mapping`: 50 of 59 cases agree with their key's majority over 8 keys (85%, need 80%)
- evidence: E-0002

### K-0004 · candidate

**Applies when:** You are considering another edit to priority, or a priority case disagrees with the card's word map or hour bands.

No priority label is printed as a code; all 60 are derived. The measured convention is Urgent P1, High P2, Normal P3, and without a Priority line 2 hours P1, 8 to 24 hours P2, 48 to 72 hours P3. After E-0006 no stable errors remain among 56 clean cells. c0015 (2 hours, P2) and c0061 (Urgent, P3) are single dissenters and suspect labels. The card's "nearer band" clause for 3-7 and 25-47 hours has no visible case behind it.

*General form:* When a field's labels are never printed in their own form, every label is derived. Find which printed source value lacks a derivation in the failing cases, complete the derivation there, and mark any clause covering values never seen as untested.

- used in 1 experiments, 1 passed the gate
- shown 4 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 90%)
- evidence: E-0001, E-0006

### K-0008 · candidate

**Applies when:** You are about to work on the empty warranty answers, or to judge a default from the unexplained cases alone.

About 31 of 60 cases give an empty warranty answer or flip to one, and their labels split almost evenly: 14 YES and 16 NO among the 30 empties. The "14 of 17 are YES" figure comes only from the unexplained group. The other 13 empties are NO labels counted as "direct", possibly because the short word "no" occurs elsewhere in the text. That cause is not proven, but the four of these transcripts opened (c0008, c0037, c0057, c0106) all say not_found, and E-0004 ended with 0 fixable cells named.

*General form:* When a label is a short common word, a text match can count it as supported by chance. Cases that are really silent then leave the unsupported group for one label value only, so the remaining group looks one-sided. Judge a default on every case where the extractor finds nothing, not only on those marked unsupported.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `support_rate`: 72% of labels are direct (claim: >= 70%)
- evidence: E-0001, E-0004

### K-0013 · candidate

**Applies when:** You are weighing a default or a manufacturer-keyed rule for cases where no Warranty line is printed.

Among warranty labels with no match in the documents, the manufacturer's majority label agrees in 13 of 16 cases over 4 manufacturers (81%). Over all 60 cases it agrees in only 44 (73%), so it is no substitute for a printed line. The 81% leaves out silent cases whose NO label was counted as "direct" (see K-0008), and majorities are scored on the same cases they come from. No experiment has tested this, so treat it as a weak candidate and not as a convention.

*General form:* A keyed majority can look strong on the unsupported cases and weaker on all cases. With few cases per key, scoring the majority on the cases that set it inflates the result. Compare it with a single constant default on every silent case, and trust it only after a run on cases it was not built from.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `mapping`: 13 of 16 cases agree with their key's majority over 4 keys (81%, need 75%)
- evidence: E-0004, E-0008

## What we know about the extractor

### K-0011 · candidate

**Applies when:** The card maps some printed words or numbers to codes, and errors appear on printed values the card does not list.

The extractor does not fill gaps in a priority mapping reliably. With only Urgent and Normal mapped, a printed High came back empty in three of four cases and was unstable in the fourth. With only 8-hour and 72-hour anchors, 24-hour windows mostly came back P3 where all four labels are P2. Listing High and the full bands in the card fixed 10 cells and broke 0 (E-0006, one experiment).

*General form:* A small extractor given a partial mapping leaves an unlisted word empty or guesses, and extrapolates unlisted numbers from the nearest anchor, often wrongly. List every printed value seen in the documents, and write numeric scales as explicit ranges instead of anchor points.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 3 of 3 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0006

## Which fixes work

### K-0001 · candidate

**Applies when:** A field's label never appears in the documents, and you suspect a printed name or category determines it.

Learn a conditional mapping from the printed key, used only when no code is printed. This fixed site_code, technician_id and fault_code in one move: 168 cells right, 0 broken, +54 on unseen cases. The mapping was written from 12 noted cases per field but reached every cell with the same key, so it generalised beyond the notes. Measure the key's consistency with a crosstab first. Keys at 85–97% loaded and gained, so a residue of that size does not block the fix.

*General form:* When an absent identifier is fixed by a visible key, recover it with a mapping from that key that applies only when the identifier is silent. Do not ask the extractor to infer it. Measure the key's consistency first. A key around 85% or better was enough here, and one mapping covered every case sharing the key, not only the inspected ones.

- used in 0 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0002

### K-0007 · candidate

**Applies when:** You want an exception to an instruction already in the card, or a memory entry holding such an exception has measured zero.

The Aldgate zero-drop as a memory entry fixed 0 cells while the card still said to copy the tag as printed (E-0003). The same rule fixed 12 and broke 1 once it was a card step placed before the copy step, with the copy step limited to all other sites (E-0005). It is not known whether the E-0003 entry was loaded, so the cause may be the conflicting instruction or non-delivery. The card edit removes both.

*General form:* Write an exception into the same procedure as the instruction it overrides: test the condition first, then limit the original instruction to the remaining cases. A separate conditional note that contradicts a standing instruction measured zero in one trial, either because it lost the conflict or because it was never loaded.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0003, E-0005

### K-0010 · candidate

**Applies when:** You are about to write a numeric range or threshold rule from a group of error cases that sit in one part of the scale.

The first draft for priority, "24 hours or less gives P2", fitted the errors but would have moved three correct 2-hour P1 cases (c0008, c0037, c0049). Listing the correct cases across the scale narrowed it to 8 to 24 hours, and the run fixed 10 and broke 0 (E-0006). The one 2-hour case labelled P2 was left as a suspect label. This rests on one experiment; the wider draft was never run.

*General form:* Error cases show where a range is needed but not where it ends. Set its edges from the correct cases on both sides before writing it. If a range would move several agreeing correct cases, narrow it; a single dissenter inside a range is more likely a suspect label than a reason to redraw it.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 3 of 3 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0006

## How to generalise

### K-0009 · candidate

**Applies when:** Labels differ from the printed value in the same way in many cases, and you must decide whether that is a convention and how wide to make the rule.

Grouping asset_tag label shapes by site showed 11 of 13 Aldgate labels without the leading zero, while other sites had only one or two such cases each. The rule limited to Aldgate fixed 12 cells and broke 1, with a gain of 6 over the 8 error cells the trainer had not been shown (E-0005). The same grouping gave 0 fixes in E-0003, where only the form of the edit differed, so that failure did not disprove the grouping. This rests on one convention and two runs.

*General form:* Group the shape of the labels, not their values, by a visible key. If one key value holds the deviation in most of its cases and the others only in scattered ones, limit the rule to that key value. One such rule carried over to unseen cases. If a first attempt measures zero, question how the rule was delivered before dropping the pattern.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0003, E-0005

## How the trainer should work

### K-0003 · candidate

**Applies when:** You are writing the predicted-fixed number for a proposal.

The average of -43.4 cells over 5 runs comes almost entirely from two broad fixes: 150 predicted against 236 measured in E-0001, and 30 against 168 in E-0002. Single-field fixes counted case by case were close when the edit took effect: 10 against 12 in E-0005 and 8 against 10 in E-0006. The narrow miss was E-0003, 11 against 0, where the edit had no effect. Do not add a large upward correction to narrow fixes.

*General form:* Predict from the number of cells that share the mechanism, not from the cases inspected. Broad fixes were badly under-predicted when only inspected cases were counted. Narrow fixes with a full count landed within a few cells unless the edit had no effect, so state that risk separately and leave the count alone.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -43.4 cells over 5 experiments (claim <= -20.0)
- evidence: E-0001, E-0002, E-0003, E-0005, E-0006

### K-0012 · candidate

**Applies when:** You are about to start a fix on a field with several stable errors but only one or two open notes, or to mark every note of a field as having no fix.

Three of 8 experiments (E-0004, E-0007, E-0008) ended without an edit because the open notes named 0 fixable cells. In E-0008 labour_hours had 5 stable errors but only 1 note. Of the 4 without a note, 3 were not_found in both repeats and 1 copied a printed time that differs from the label; 3 of those 4 labels do have a printed match somewhere in the documents. Warranty was closed in the same way by 24 notes marked "none", each judging one case alone, so a default or keyed rule across cases could no longer be tried.

*General form:* A field can be closed by thin or case-by-case notes before its errors are understood. Note every stable error first, and separate labels that have a printed match from those that have none. Mark a case as unfixable only after asking whether a rule across cases, such as a default or a keyed lookup, could reach it, because one document alone cannot show that.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 35% of labels are unexplained (claim: <= 40%)
- evidence: E-0004, E-0007, E-0008

## Retired (kept so a failed idea is not re-learned)

- K-0005 (extractor): 13 of the 30 warranty errors are "NO" labels with direct support where the extractor answers empty with how=not_found. In the …[truncated] — *It treated the 13 NO labels with "direct" support as negatives printed in a wording the card misses. The trainer's notes in E-0004 found no Warranty line in the cases they covered and named 0 fixable cells. The item itself said the support class would be suspect if no shared phrase wa …[truncated]*
- K-0006 (fixing): Count the shape of the labels per key with a crosstab. If one key holds the convention in most of its cases, write a keyed me …[truncated] — *Its advice to use a keyed memory entry measured 0 fixed in E-0003. Its sound part, grouping label shapes by key, was confirmed by E-0005 and is carried by the new generalising item. The delivery lesson is in K-0007.*

