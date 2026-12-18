# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

20 live items, 3 retired.

## What we know about the data

### K-0002 · disputed

**Applies when:** You are about to write a padding or zero-strip rule for asset_tag and have not yet crosstabbed label shape against fault_class or technician_name.

41 of 60 asset_tag labels have the AT-ddddd shape. In 13 cases the printed tag is padded and the label drops zeros. E-0003 proposed no edit. Shape crosstabs there on site_name (Corran Bay 9 of 12 four-digit labels, Juniper Lane 5 of 6) and on manufacturer did not separate the zero-drop cases from the correct padded ones. Raw tags are unique per case, so only a shape crosstab is informative. No strip rule has been measured. fault_class and technician_name are the keys still unchecked.

- used in 0 experiments, 0 passed the gate, found false 1 time(s) (E-0003)
- shown 2 times, opened 3 times
- check `label_regex`: 41 of 60 labels match (68%, need 65%)
- evidence: E-0003
- transferred from problem `workorders` (K-0002)

### K-0003 · candidate

**Applies when:** Priority is empty on a case that prints no "Priority:" line but does print a "Response required within N hours" line.

All 60 priority labels are classed unexplained, and the key crosstabs are weak. Even so, the line "Response required within N hours" maps exactly: 2 h and 4 h give P1, 8 h and 24 h give P2, 48 h and 72 h give P3. This holds on the 11 cases noted in an experiment there and the 3 empties in an experiment there (several cases of that problem). Together the two rules fixed 27 cells and broke none. a case of that problem ("Urgent" labelled P2) is a single suspect label and gets no rule.

- used in 1 experiments, 1 passed the gate
- shown 5 times, opened 2 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 95%)
- transferred from problem `workorders` (K-0003)

### K-0004 · unverified

**Applies when:** You are about to read an only_unexplained crosstab, or a label split, on a YES/NO field whose source line is sometimes missing.

Counted directly, the 17 warranty cases with no warranty line split 9 NO and 8 YES, and no key separates them (an experiment there). The only_unexplained subset reads 100% YES because the classifier counts a NO label as direct support whenever the token appears anywhere. The round-1 YES default drawn from that subset was wrong. The default that worked is recorded in another lesson there.

- used in 0 experiments, 0 passed the gate
- shown 12 times, opened 0 times
- check `support_rate`: 75% of labels are direct (claim: >= 75%)
- transferred from problem `workorders` (K-0004)

### K-0010 · candidate

**Applies when:** You are filling a never-printed code field from a printed name or class key and need a current count of how far a majority mapping alone will reach.

The current crosstab gives site_name → site_code at 53 of 59 cases (90%). E-0004 counted 54 of 60, a 1-case drift between counts, not a contradiction. A mapping plus card change in E-0004 fixed 53 site_code and 55 technician_id cells, with no exceptions encoded. fault_class → fault_code is weaker: Lubrication 4 of 7, Mechanical 10 of 14. Its 13 residual errors match its 12 unexplained labels.

*General form:* An unprinted code usually follows one printed key at 80–90% consistency. Map the majority, leave off-majority labels as noise unless a printed feature separates them, and check per-key consistency rather than the overall rate.

- used in 2 experiments, 1 passed the gate, found false 1 time(s) (E-0004)
- shown 6 times, opened 1 times
- check `mapping`: 53 of 59 cases agree with their key's majority over 8 keys (90%, need 85%)
- evidence: E-0004, E-0005, E-0008

### K-0022 · candidate

**Applies when:** You are choosing whether to spend a step on completed_date, whose 8–10 stable errors all carry the label_not_in_docs hint.

Of completed_date's 10 current errors, 4 are cases where the extractor read the printed "Work completed on" line correctly (c0019, c0036, c0107, c0116). In those 4, the label matches no single change of the printed date: it is off by 1, 35, 89 and 139 days. Three more are empty answers where no completion line is printed (c0006, c0040, c0109). c0024 prints "03/05/2026" with slashes, and its label reads it month-first, against the extractor's day-first answer. That is one case, so it is not a convention. All 60 labels have the yyyy-mm-dd shape. In E-0012 the notes named 0 fixable cells, so the residual is treated as label noise and no rule was written.

*General form:* When a date field's remaining errors are cases where the printed date was read correctly and the label differs by no single change (swap, offset, other heading), the residual is label noise. Writing a rule for those cells would fit noise.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `label_regex`: 60 of 60 labels match (100%, need 100%)
- evidence: E-0012

## What we know about the extractor

### K-0012 · candidate

**Applies when:** You are adding memory or mapping entries for a field whose card tells the extractor to output only printed values or to leave the field empty.

The same site_name and technician_name mappings measured 0 fixed in E-0002, where the card kept "copy a code only if printed / leave empty". They measured 108 fixed and 0 broken in E-0004, where those card lines were rewritten to name the memory entry as the source. E-0005 repeated this on fault_code: card prohibitions removed plus mapping gave 47 fixed. The extractor obeys a card prohibition over a loaded memory entry. Evidence is 3 experiments on 3 fields.

*General form:* A small extractor follows a prohibition in its instructions over a looked-up value in its memory. A lookup that supplies unprinted values does nothing until the prohibition is removed or rewritten to name the lookup as the source. Measured: the same lookup went from zero effect to fixing nearly all of its target cells once the prohibition went.

- used in 3 experiments, 2 passed the gate
- shown 6 times, opened 0 times
- check `experiments`: 2 of 3 matching experiments passed the gate (67%; claim >= 60% over at least 2)
- evidence: E-0002, E-0004, E-0005

## Which fixes work

### K-0001 · candidate

**Applies when:** A field is empty on every case because its value is never printed, and you are deciding whether a printed key field can supply it.

The three code fields (site code, fault code, technician id) had key consistency of 85–87% on crosstab, from site name, fault class and technician name. Loading the mappings into memory with learn_mapping when="always" fixed 163 cells, broke 0, and gained +54 on unseen cases (an experiment there, 1 experiment). Minority labels under a key, such as a case of that problem (a value of that instance) under (a value of that instance), stayed wrong; treat them as suspect labels, not as exceptions to encode. The claim that card rewrites disturb unrelated fields was not measured: the rewrites were withdrawn before the run.

- used in 2 experiments, 1 passed the gate
- shown 9 times, opened 2 times
- check `mapping`: 53 of 59 cases agree with their key's majority over 8 keys (90%, need 80%)
- transferred from problem `workorders` (K-0001)

### K-0006 · candidate

**Applies when:** A YES/NO field is empty where its source line is missing, and the labels of those cases split between both values with nothing printed separating them.

Default to the majority label of the absent-line cases, guarded on the topic word appearing in no document, and leave the minority as not derivable. In an experiment there the split was only 9 NO against 8 YES. The rule still fixed 13 cells with 0 broken and +5.0 unseen gain. This rests on one experiment.

- used in 1 experiments, 1 passed the gate
- shown 5 times, opened 0 times
- check `support_rate`: 75% of labels are direct (claim: >= 75%)
- transferred from problem `workorders` (K-0006)

### K-0007 · candidate

**Applies when:** A lookup-driven or seemingly underivable field is mostly wrong because the extractor returns empty answers.

Read the documents of the empty cases for a differently worded printed line. Turn it into a short lookup, and when new keys turn up, extend the table and re-check any guard step that forbids the new outputs. In an experiment there the table plus guard fixed 20 cells. In an experiment there the empties were all unseen keys (4 h, 72 h) plus a P1 guard that blocked them, and extending both fixed 7. Rule fixes for label_not_in_docs passed the gate in 3 of 3 experiments.

- used in 2 experiments, 2 passed the gate
- shown 12 times, opened 0 times
- transferred from problem `workorders` (K-0007)

### K-0008 · unverified

**Applies when:** One field has two label conventions (zero-padded vs stripped) and the extractor copies the printed form, so a global rule would break the majority.

Run shape crosstabs on every approved key. Write a keyed rule only for keys that are 100% one shape, and describe the transformation without quoting example values. (Written with an experiment there: accepted, +9.0 cells.)

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- transferred from problem `workorders` (K-0008)

### K-0014 · candidate

**Applies when:** A field is empty on every case because its value is never printed, and a printed name or class field predicts it in most cases.

The fix has three parts, all in one experiment:
- a learn_mapping from the printed key, using keys with at least two agreeing cases;
- removal of every card line that forbids unprinted or inferred values;
- no keyed exceptions for off-majority labels.
This form passed the gate twice: E-0004 measured +108 with +33 on unseen cases, and E-0005 measured +47 with +18 on unseen cases. The mapping alone failed in E-0002.

*General form:* For an unprinted field that a printed key predicts, ship the majority lookup together with removal of any "only printed / do not infer" instruction. Do not write exceptions for minority labels. In two of two trials this passed and generalised to held-out cases. The lookup without the instruction change failed.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `mapping`: 49 of 60 cases agree with their key's majority over 6 keys (82%, need 80%)
- evidence: E-0002, E-0004, E-0005

### K-0016 · candidate

**Applies when:** A field is empty on cases where the documents print a category word (such as an urgency or status word) and no numeric line that the card already maps.

Priority cells with no "Response required within" line but with a printed Urgent/High/Normal word were empty. A pre tool mapping Urgent→P1 (4 of 4 noted), Normal→P3 (5 of 6, c0027 suspect) and High→P2 (2 of 2 noted, 3 of 5 overall) fixed 27 cells, broke 2, and gained +7 on unseen cases (E-0006). The tool returns nothing when the response line is present, so the earlier rule stays in force there. This is one experiment, and High is the weakest arm of the mapping.

*General form:* When an empty field's label is a fixed conversion of a printed category word, do the conversion in a pre tool that stays silent wherever a stronger source is present. Measure each word's fit separately, because one weak arm can hide inside a good overall rate.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 100% over at least 1)
- evidence: E-0006

### K-0017 · candidate

**Applies when:** A YES/NO field is empty on cases where its source line is absent, and the labels of those cases are mostly one value that the visible notes show. The gate's test run also shows printed-line cases flipped by the same rule.

45 of 60 warranty labels are printed directly. The silent cases in the notes were NO in 10 of 12. A card default of NO fixed 21 cells, broke 1, and gained +10 on unseen cases (E-0007). Its first wording ("any document") flipped printed-YES cases c0057 and c0020 to NO. Guarding on the line being absent from every document, and stating that a printed value wins, repaired both. This confirms K-0006 here. K-0004's even split from another instance does not hold on this one.

*General form:* A default for a field's silent cases must be guarded on absence across the whole input, and the printed value must be stated as overriding it. A loosely worded default leaks onto cases that do print the value. Check those cases in the test run before submitting.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `support_rate`: 75% of labels are direct (claim: >= 70%)
- evidence: E-0007

### K-0018 · failed

**Applies when:** A class-to-code mapping lacks one class whose top label holds less than 60% of its cases, and you are deciding whether that class can be mapped at all.

E-0008 did not test this approach. The Lubrication key (F-47 in 4 of 7, plus F-46 ×2 and F-15 ×1) was skipped by learn_mapping's 0.6 agreement floor, so 0 cells changed. The ceiling is the 4 F-47 cells. The 3 others stay wrong under any class mapping. Whether the majority mapping helps is still unknown, and the record should not be read as a refutation.

*General form:* When a class's majority label sits below a loader's agreement threshold, a mapping run will silently do nothing. Either supply that entry another way or accept that the class is not covered. Do not count the null run as evidence against the mapping.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `mapping`: 49 of 60 cases agree with their key's majority over 6 keys (82%, need 80%)
- evidence: E-0008

### K-0019 · candidate

**Applies when:** A mapping experiment is about to run, or has just come back with zero fixed cells, and you are deciding whether the mapping idea itself was wrong.

4 experiments on this problem used a mapping fix. Both rejections came from the mapping never reaching the extractor, not from wrong values. In E-0002 a card line saying "leave empty" overrode the entries. In E-0008, learn_mapping dropped the Lubrication key because its top label held 4 of 7 cases (57%), under the 0.6 agreement floor, so no entry loaded. The trainer's own note before the run said "check that this run loads it", and the run went ahead without that check.

*General form:* When a lookup-style fix measures zero, first confirm the entries were actually loaded and that no standing instruction overrides them. Loaders that apply an agreement threshold drop keys without warning, and a plurality key below that threshold is a common case. A zero result from an edit that never applied tells you nothing about the idea.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 2 of 4 matching experiments passed the gate (50%; claim <= 50% over at least 4)
- evidence: E-0002, E-0008, E-0004, E-0005

### K-0020 · candidate

**Applies when:** A date field is empty on cases whose documents print the same date under a second heading, and the card names only the first heading.

List the headings the field's date can appear under in the documents. Name the fallback heading in where_to_look after the primary one, keep the primary heading first, and state the conversion as a general rule without case-specific examples. (Written with E-0009: accepted, +8.5 cells.)

*General form:* When a field is empty but its value is printed under a second label, name that label as a fallback after the primary one, and keep the primary one first.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- evidence: E-0009

### K-0021 · candidate

**Applies when:** A YES/NO field has both a printed checkbox and a generic narrative line, and the extractor follows the narrative when they disagree.

Check how the labels line up with the checkbox in every case. If the tick decides the label in all cases, write a pre tool that states the tick, and put the tick first in the card procedure. Leave the narrative as the fallback. (Written with E-0010: accepted, +6.5 cells.)

*General form:* When a printed checkbox and a generic narrative line disagree, and the labels follow the checkbox, state the checkbox in a deterministic note and make the card read it first.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- evidence: E-0010

## How to generalise

### K-0023 · candidate

**Applies when:** A field's stable errors are nearly all hinted label_not_in_docs, their count is about the field's unexplained-label count, and no key crosstab separates them; you are deciding whether to try again.

asset_tag has 22 stable errors, and 22 of its 60 labels are unexplained. fault_code has 13 errors against 12 unexplained labels. Four attempts on pools like these all gained 0: E-0003 (asset_tag, no key found), E-0008 (a fault_code mapping that never loaded), E-0011 (fault_code, no edits) and E-0012 (completed_date, 0 fixable cells). Over the same rounds, every accepted gain came from fields where the extractor returned empty or wrong-candidate answers to a value the documents do support.

*General form:* When a field's residual errors match its count of labels the documents do not support, and no available key separates those labels, further attempts on that field have returned nothing. Rank the next move by the count of cells whose label the documents support, not by the field's raw error count.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 37% of labels are unexplained (claim: <= 40%)
- evidence: E-0003, E-0008, E-0011, E-0012

## How the trainer should work

### K-0005 · unverified

**Applies when:** You are writing the numeric prediction for a fix, and your count is the number of cases you inspected or that have error notes.

Every accepted fix was under-predicted. Wide rules counted from notes missed by 14–19 cells: 11 against 27 (E-0006) and 10 against 21 (E-0007). Narrow fixes predicted from a search count missed by only 1–2 cells: 5 against 7 (E-0009) and 5 against 6 (E-0010). The two over-predictions (47→0 in E-0002, 4→0 in E-0008) came from a mapping that never loaded, not from miscounting. The mean bias is -5.0 over 9 experiments.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -5.0 cells over 9 experiments (claim <= -4.0)
- evidence: E-0002, E-0006, E-0007, E-0008, E-0009, E-0010
- transferred from problem `workorders` (K-0005)

### K-0013 · candidate

**Applies when:** You have just settled a consultation and are about to write the edits for that step.

In C-0001 the trainer agreed that the card's "never invent an id" line would go. The E-0002 edits contained only the mappings and no card change. The prediction of 47 fixed then measured 0, because the agreed mechanism was never shipped. The trace shows the solution "mapping only, no card rewrite" directly contradicting the settled consultation.

*General form:* Decisions settled in a consultation can be silently dropped when the edits are written. A large prediction miss with zero fixes and zero breaks suggests the edit never reached the model's behaviour, rather than that the diagnosis was wrong. One clear case so far.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is +7.0 cells over 2 experiments (claim >= +1.0)
- evidence: E-0002

## Retired (kept so a failed idea is not re-learned)

- K-0009 (data): site_name predicts site_code in 52 of 60 labels. Of the 9 stable errors at v006, 6 are empty answers on cases that load no si …[truncated] — *It was transferred from another instance, and its Corran Bay figure of 4 of 7 is false here: the crosstab gives 10 of 12 (E-0002). Its useful part, writing no keyed exceptions for off-majority labels, is now in K-0014, backed by E-0004 and E-0005.*
- K-0011 (fixing): Run crosstab from the name key to the code. If majority agreement is high and each key has at least two agreeing cases, use l …[truncated] — *Its prescription ("use learn_mapping … no card rewrite") is what made E-0002 fix 0 of 47 cells. The card's printed-only line suppressed the mapping. It is replaced by the extractor item on card-over-memory precedence.*
- K-0015 (fixing): Remove the card lines that forbid inference, and write a learn_mapping from the printed key to the field in the same experime …[truncated] — *Duplicates K-0014, which now cites E-0005, the fault_class case. One well-supported item is better than two overlapping ones.*

