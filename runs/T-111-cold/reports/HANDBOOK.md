# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

13 live items, 1 retired.

## What we know about the data

### K-0002 · candidate

**Applies when:** You are planning more work on fault_code errors that remain after the fault_class mapping.

fault_class matches its majority fault_code in 49 of 60 cases (82%). The residual errors fall into two groups:
- 7 minority labels under mapped classes (c0046, c0052, c0057, c0059, c0082, c0083, c0091), spread over 5 different codes with no separating key.
- 4 Lubrication cells (F-47 in 4 of 7).
E-0008 also ruled out manufacturer as a guard for a Lubrication default, because each manufacturer spans 3 or more codes, and E-0005 already showed the plain default gains +0.0 on unseen cases. The field is at its ceiling under the documents; treat the residue as suspect or underivable.

*General form:* After a majority mapping, split the residual errors by cause before working further. Usually only one group is reachable (a missing entry or a second key), and the rest are minority or underivable labels with a ceiling near the key's consistency.

- used in 3 experiments, 1 passed the gate
- shown 5 times, opened 0 times
- check `mapping`: 49 of 60 cases agree with their key's majority over 6 keys (82%, need 75%)
- evidence: E-0002, E-0004, E-0005, E-0008

### K-0010 · candidate

**Applies when:** You are about to spend a step on follow_up's remaining errors, or you are reading its "direct" support class as proof that a label is derivable.

Of follow_up's 8 stable errors, only c0116 can be reached: "Follow-up required: [x]" is printed and the extractor read only Remarks. In 3 cells (c0053, c0089, c0092) the Remarks line plainly states the opposite of the label, so those labels are suspect. In 2 cells (c0006, c0040) there is no source, and labels split YES/NO for that document type. Code classes c0053 and c0092 as "direct" even though Remarks contradict them. For a YES/NO field the token can come from another line, such as "Warranty: Yes" on c0053, so "direct" (58% of labels) overstates how many labels can be derived. This rests on one notes pass (E-0007, N-0077–N-0082).

*General form:* For a yes/no field, a label value "found in the documents" proves little, because YES/NO tokens appear on unrelated lines. Judge whether a label can be derived from the line the field actually comes from. When that line states the opposite of the label, treat the label as suspect and do not write a rule for it.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 42% of labels are unexplained (claim: >= 35%)
- evidence: E-0007

### K-0013 · candidate

**Applies when:** You are considering any further work on completed_date errors, or a "use reported/planned date" fallback for it.

44 of 60 completed_date labels (73%) are unexplained by the documents. All 10 stable errors are label_not_in_docs, in two groups:
- In 7, the extractor copied the printed completion date and the label differs by an offset with no pattern (−139, −90, −89, −1, +35, +60 days, plus one day/month exchange). c0024 and c0057 are flagged conflicting.
- In 3 (c0006, c0040, c0109), there is no service report. Only one of these labels equals the reported date.

A rival cause would be a systematic shift or a second date source. The scattered offsets rule out the shift, and the trainer's notes (N-0083..N-0088) found no matching date anywhere in the cases.

*General form:* When a date field's residual errors are cases where the extractor copied the printed date and the labels differ by scattered offsets, treat them as label noise, not as a hidden convention. A constant offset or a matching second date in the documents would indicate a convention. Neither was present.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 73% of labels are unexplained (claim: >= 60%)
- evidence: E-0009

## What we know about the extractor

### K-0006 · candidate

**Applies when:** You are deciding whether an error needs a stronger form of instruction (tool, mapping) or whether a card rule or keyed memory rule will be followed.

On label_not_in_docs errors, this extractor followed every explicit card default and site-keyed memory rule it was given. The cells named by those edits turned right 56 of 56 for card rules (E-0002, E-0003, E-0004) and 9 of 9 for keyed rules (E-0004), across 3 accepted experiments. The remaining losses came from label-side minorities, not from the extractor ignoring the instruction.

*General form:* A small extractor reliably obeys explicit conditional defaults and key-conditioned rules. When such an edit leaves errors, look first at label minorities the rule cannot cover, not at instruction strength.

- used in 2 experiments, 1 passed the gate
- shown 3 times, opened 0 times
- check `experiments`: 3 of 4 matching experiments passed the gate (75%; claim >= 60% over at least 2)
- evidence: E-0002, E-0003, E-0004, E-0005, E-0006

## Which fixes work

### K-0001 · candidate

**Applies when:** A code field is never printed, the extractor returns empty, and you are considering a keyed lookup from a printed field.

The site, fault and technician codes are not printed. Learned mappings from site name, fault class and technician name, used with when="always", fixed 155 cells and broke 0 in E-0002, including 51 on unseen cases. The card also had to drop its "not printed, return empty" wording. This rests on one experiment.

*General form:* When a code is never printed but a printed key predicts it, a keyed mapping applied to every case beats prose instructions. The card's "return empty if not printed" wording must be removed, or the extractor keeps returning empty.

- used in 0 experiments, 0 passed the gate
- shown 5 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0002

### K-0004 · candidate

**Applies when:** A yes/no field has a card default for a missing source line, and most of its errors are cases where the line is absent and the label is the other value.

Warranty labels are NO 44 / YES 16. The old card answered YES when no Warranty line existed. A search found no wording cue (guarantee, covered or contract: 0 hits) and no key that separates the no-line YES cases. Flipping the default to NO measured 20 fixed and 10 broken, +11.5 net, accepted. The breaks are the no-line YES minority and were 2.5× the predicted 4. This rests on 1 experiment.

*General form:* When a missing-value default is the main error source and no cue separates the minority, setting the default to the majority label of the missing-value cases is net positive. Expect breaks of about the minority's full size, not the minority among the inspected errors. One trial so far.

- used in 0 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- check `support_rate`: 25% of labels are unexplained (claim: <= 35%)
- evidence: E-0003

### K-0005 · candidate

**Applies when:** A field's labels are unique per case (ids, tags), the extractor copies the page correctly, and the label differs only in format at some key values.

Asset tags are unique, so an exact-value crosstab by site gives 8–33% consistency and hides the pattern. The shape crosstab shows the pattern: Corran Bay Terminal 11/12 unpadded, Juniper Lane Bakery 6/6, other sites 2/36. Site-keyed memory rules for those two sites measured 18 fixed and 0 broken, against 9 fixed and 1 broken predicted. The lint refused a fault_code memory value at 4 of 7 agreement (57%). The exact lint threshold has not been measured.

*General form:* For fields whose values are unique per case, compare the key against the value's shape, not its exact value. A format convention that holds at only some key values is fixed by rules keyed on those values. A global normaliser would break the cells where the convention does not hold.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0004

### K-0008 · candidate

**Applies when:** You are about to write a default rule for a class whose labels split near evenly, such as a 55–65% majority, and only a handful of unseen cases share that class.

The Lubrication default (F-47, 4 of 7 = 57%) fixed its 4 training cells but gained +0.0 on unseen cases (E-0005). Both unseen Lubrication cells carried minority labels (F-46, F-15). The High→P2 priority default (3 of 5 = 60%) gained +1.8 on unseen cases (E-0006). Same kind of rule and a similar split, but opposite gate outcomes: with one or two unseen cells, the unseen check is decided by chance. Treat such a default as a gamble, not a sure fix.

*General form:* A majority default for a class with a near-even label split has an expected unseen gain of only about the majority share per matching case. When only one or two unseen cases match, a zero result is common. Before proposing, count the unseen cases the condition matches and the probability that none of them carries the majority label.

- used in 1 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `mapping`: 49 of 60 cases agree with their key's majority over 6 keys (82%, need 80%)
- evidence: E-0005, E-0006

### K-0009 · candidate

**Applies when:** You are rewriting a whole card slot, such as a definition, and the new text names or refers to another field's source line.

E-0005 rewrote the fault_code definition and added "check the follow-up line for re-inspection codes". follow_up then lost 4 cells (allowed 1.2), and that alone was enough to sink the bundle. E-0006 edited one slot of one field and moved no other field. This rests on one trial. Run-to-run noise is the rival explanation, and the gate's ±0.0 noise band makes it unlikely.

*General form:* When an edit to one field's instructions mentions another field's source text, the small model may start treating that text as part of the first field, and the other field degrades. Keep edits confined to the slot and field they target. When an edit must mention another field, predict breaks for that field too.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 3 of 4 matching experiments passed the gate (75%; claim >= 60% over at least 2)
- evidence: E-0005, E-0006

## How to generalise

### K-0014 · candidate

**Applies when:** A remark or cue appears in one error case and you are tempted to turn it into a rule.

In N-0088, a "second visit" remark sat on an error whose label equals the planned date (c0019). The same remark appears in c0018, c0050 and c0052, which are all correct with the printed date. A rule written from c0019 would be right on 1 of 4 cases carrying the cue. The trainer correctly declined the rule after checking the other carriers of the cue.

*General form:* Before writing a rule from a cue seen in an error, count every case that carries the cue, including the correct ones. If most cue-carrying cases already agree with the current answer, the cue does not predict the label, and the rule would break more than it fixes.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 73% of labels are unexplained (claim: >= 50%)
- evidence: E-0009

## How the trainer should work

### K-0003 · candidate

**Applies when:** You are about to write the predicted fixed and broken counts for any proposal, especially a shared rule, default change or mapping.

From E-0001 to E-0004 the trainer predicted 37–65% of the fixes it measured; the mean predicted-minus-measured bias over E-0001–E-0006 is −37.5. In round 3 the predicted fixes were exact: 4 of 4 in E-0005 and 3 of 3 in E-0006. The breaks were wrong: 0 predicted against 4 measured in a field the edit did not target (E-0005), and 1 predicted against 0 (E-0006). Once fix counts are close, the remaining error sits in breaks, especially breaks outside the target field.

*General form:* Fix predictions tighten first, while break predictions stay wrong longest. The usual reason is that breaks in fields the edit did not target are never counted. Predict breaks for every field whose source text the edit touches, not only for the target field.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -37.5 cells over 6 experiments (claim <= -5.0)
- evidence: E-0001, E-0002, E-0003, E-0004, E-0005, E-0006

### K-0011 · candidate

**Applies when:** You are choosing which field to work on next and its open notes are mostly suspect or unsourced labels.

Two steps in a row were lost the same way. E-0007 (follow_up: 8 stable errors, 1 reachable cell) and E-0009 (completed_date: 10 stable errors, 0 reachable) both ended without an experiment because the open notes named fewer than 2 cells one fix could turn. E-0009 happened after this lesson existed and after round-4 coaching said to count reachable cells first. The item was never opened. Across 18 stable errors in the two fields, the reachable count was 1.

*General form:* Before choosing a target, count how many of its errors a single fix could turn, not how many errors it has. A field whose errors are mostly unsourced labels can show a large error count and still have nothing reachable. Once a rule against this exists, the cost of breaking it again is a whole step.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 73% of labels are unexplained (claim: >= 60%)
- evidence: E-0007, E-0009

### K-0012 · note

**Applies when:** You suspect an earlier edit to one field broke cells of another field, and you look up the second field's history to confirm.

In E-0008 the trainer looked up follow_up's history and saw only E-0001. The 4 follow_up cells that E-0005 broke were missing, because a field's history lists only experiments that targeted it. The coupling check was deferred, and K-0009 still rests on one trial.

*General form:* A field's experiment history usually lists only experiments aimed at that field, so breaks caused by edits to other fields do not appear there. To audit cross-field damage, open the per-field results of the suspect experiment itself.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- evidence: E-0005, E-0008

## Retired (kept so a failed idea is not re-learned)

- K-0007 (fixing): Count the cells already wrong. If the current output is empty, a card default for the majority value cannot break anything, s …[truncated] — *E-0005 refuted the claim that a default replacing empty answers "loses nothing". It measured 4 broken follow_up cells and +0.0 on unseen cases. The empty answers were wrong for the training cells only; the minority-labelled unseen cells and other fields could still lose. The attached  …[truncated]*

