# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

9 live items, 0 retired.

## What we know about the data

### K-0002 · candidate

**Applies when:** Priority errors remain, or you are about to treat priority labels as noise or as a key lookup.

All 60 priority labels count as unexplained, and no printed key decides them: site_name agreement is 53% (31 of 59), and the other keys give 33–75%. The labels do follow two printed cues. The "Priority:" word gives Urgent→P1, High/Normal→P2. The "Response required within N hours" line gives 2 or fewer→P1, up to 24→P2, 48 or more→P3. Card rules on these cues took priority from 12 stable errors to 0 (E-0004 +11 cells, E-0005 +3). The cells left are suspect labels: c0061 (Urgent labelled P3) and c0015 (2 hours labelled P2).

*General form:* A closed-set field that the support classifier marks entirely unexplained may still be derivable from an indirect printed cue, such as a word scale or a numeric threshold. When no key reaches about 70% agreement, look for such a cue before concluding the labels are noise.

- used in 2 experiments, 2 passed the gate
- shown 2 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 95%)
- evidence: E-0002, E-0003, E-0004, E-0005

### K-0003 · candidate

**Applies when:** asset_tag errors where value and label differ only by leading zeros remain after the site-keyed strip rule from E-0004 is in place, and you are deciding whether a further key exists or the rest are noise.

43 of the 60 asset_tag labels copy the printed AT-0dddd verbatim. The other 17 (28%) drop the leading zeros. The stripped form clusters at Aldgate Bottling Plant (about 11 of 13 cases there), against roughly 6 of 47 elsewhere. A zero-strip rule scoped to that site gained +10 asset_tag cells with 2 broken (E-0004). The remaining stripped labels have no separating key across site_name and manufacturer, and c0120 (AT-4390, printed AT-09631) is a wrong label. A crosstab on raw tag values shows about 8% consistency at every site and hides the pattern; only the shape crosstab reveals it.

*General form:* When a minority of labels apply a cosmetic transformation to a printed identifier, crosstab the label shape (not the raw value) against printed keys. A key where the transformed form is the large majority supports a rule scoped to that key. Cases outside any such key are inconsistent labelling and should be left alone.

- used in 1 experiments, 1 passed the gate, found false 1 time(s) (E-0004)
- shown 3 times, opened 0 times
- check `label_regex`: 43 of 60 labels match (72%, need 65%)
- evidence: E-0002, E-0004, E-0005

### K-0008 · candidate

**Applies when:** You are reopening total_cost, or deciding whether its remaining errors are noise.

37 of 60 total_cost labels are unexplained, and the 11 stable errors split into at least five separate patterns:
  - parts-only labels: c0004, c0008, c0047, c0069
  - half-cent labels rounded down: c0012, c0067, both 85.625 written as 85.62
  - empty not_found answers: c0039, c0079, c0103
  - a zero label: c0028
  - a dropped parts quantity: c0070

  E-0006 examined only the first, second and last patterns, and the parts-only pattern has no cue found across follow-up and three phrase searches. The base rate of parts-only labels among jobs with both labour and parts has still not been counted.

*General form:* A field computed from other fields can hold several small, unrelated error patterns at once. Sorting every stable error by pattern before judging the field shows which patterns are genuinely isolated and which are repeats or unexamined.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 62% of labels are unexplained (claim: >= 50%)
- evidence: E-0006

## Which fixes work

### K-0001 · candidate

**Applies when:** A field's errors are almost all label_not_in_docs with empty answers, and a printed value such as a name or class appears in every case.

The codes site_code, technician_id and fault_code are never printed. They follow site_name, technician_name and fault_class, with 85%, 90% and 97% of cases agreeing with their key's majority. One learn_mapping per field (when="always") fixed 168 cells with 0 broken, and gained +54 on unseen cases (E-0003). Run the crosstab first. Learn_mapping only builds entries for keys with at least two agreeing cases, so a key seen once stays empty. This rests on one experiment.

*General form:* When a field is absent from the documents but a printed value decides it in at least about 85% of cases, a mapping built by code from the labels fixes the whole field, including keys the trainer never examined. Prose rules cannot do this. Confirm the agreement with a crosstab before building the mapping, and expect keys seen in only one case to stay unfilled.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- check `mapping`: 58 of 60 cases agree with their key's majority over 6 keys (97%, need 90%)
- evidence: E-0003

### K-0005 · candidate

**Applies when:** A field's labels sometimes drop a printed formatting detail, such as a leading zero, with no obvious pattern, and a global rule would break the majority that keep it.

Crosstab the label shape (shapes=true) against each printed key, look for a key where the stripped form is the large majority, and write a keyed rule only for that key. Write the rule as a description with no example values, or the lint refuses it. (Written with E-0004: accepted, +21.0 cells.)

*General form:* When a convention holds for only part of the cases, separate it with a visible key and scope the rule to that key. A global normalisation rule breaks the cases that kept the original form. Keep case values out of memory rules.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- evidence: E-0004

### K-0006 · candidate

**Applies when:** A threshold rule leaves stable errors at one boundary value, and the labels at that value are mixed.

Count the labels for that exact value with doc_search and a case check. Move the cut only if the majority is clear, and accept that the minority cells will break. (Written with E-0005: accepted, +4.5 cells.)

*General form:* When a numeric threshold rule fails at one boundary value, count all cases that print that value and follow the label majority. Treat the minority as noise unless a printed key separates it.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- evidence: E-0005

## How to generalise

### K-0007 · candidate

**Applies when:** A field's stable errors are hinted label_not_in_docs and you are deciding between a text rule, a key mapping, or leaving them as noise.

In this run, all 3 rule experiments aimed at label_not_in_docs errors passed the gate: E-0003 (codes), E-0004 (priority words, hours and a site-keyed strip) and E-0005 (hours threshold). The hint usually meant the label was a normalisation of printed text that the support classifier does not recognise, not an absent fact. The genuinely underivable cells were single cases with no pattern (c0061, c0120, c0015).

*General form:* An error hint saying the label is not in the documents often marks a normalisation the classifier cannot see: a word-to-code scale, a threshold on a printed number, or a keyed format. Search for such a cue across the whole field first. Treat as label noise only the isolated cases that no cue or key covers.

- used in 1 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `experiments`: 3 of 3 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0003, E-0004, E-0005

## How the trainer should work

### K-0004 · candidate

**Applies when:** You are writing prediction_fixed for an experiment whose fix acts on every case sharing a key, cue or threshold.

Over 4 experiments the trainer predicted 63.2 fewer fixes than were measured on average (150/254, 30/168, 12/22, 3/4). The gap is widest when it predicts from the sampled cases. In E-0004 the asset_tag part was predicted from 8 listed cases, but the key covered 11. The gap nearly closes when it first counts every case with doc_search: in E-0005 it predicted 3 and measured 4.

*General form:* For a fix that acts on every case with some property, predict from a whole-field count of cases having that property (search the trigger text or crosstab the key), minus the minority expected to break. Sample-based predictions underestimate several-fold.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -63.2 cells over 4 experiments (claim <= -1.0)
- evidence: E-0002, E-0003, E-0004, E-0005

### K-0009 · candidate

**Applies when:** You are about to stop work on a field, or propose no edit, because its remaining errors look like suspect labels or one-offs.

In E-0006 the trainer declared total_cost at its floor with 11 stable errors. Its diagnosis gives evidence for 6 of them, and it called the rounding error a single case while c0067 repeats c0012 exactly. It also skipped the base-rate count that it named as its own doubt. A no-change verdict is only as good as its coverage of the error list.

*General form:* Before declaring a field irreducible, account for every stable error by pattern, check each claimed one-off against the full error list for repeats, and run any count you have already named as your main doubt. An unaccounted error or an unrun self-named check makes a stop decision premature.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 62% of labels are unexplained (claim: >= 50%)
- evidence: E-0006

