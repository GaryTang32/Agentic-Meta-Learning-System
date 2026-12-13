# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

9 live items, 0 retired.

## What we know about the data

### K-0002 · candidate

**Applies when:** You are considering another step on fault_code, whose remaining errors are all flagged label_not_in_docs.

fault_code is never printed. A mapping learned from fault_class (consistency about 0.83) fixed 53 cells with 0 broken (E-0003). The 7 stable errors left are labels the mapping does not explain (10% of labels are unexplained). In E-0006 code ended the step because the 5 open notes named 0 cells that a fix could turn right. Treat these cells as label inconsistency and do not spend further steps on them.

*General form:* Once a learned key mapping has absorbed the consistent part of a field that is never printed, the remainder is roughly 1 minus the key's consistency. That remainder is label noise, not reachable errors. Stop working the field when every remaining error is "not in documents" and no second key separates those cells.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `support_rate`: 10% of labels are unexplained (claim: <= 15%)
- evidence: E-0003, E-0006

### K-0004 · candidate

**Applies when:** You are working on asset_tag errors, or deciding whether a zero-stripped asset_tag label is noise or a convention.

The zero-stripped asset_tag convention (the printed tag with leading zeros removed, e.g. AT-07492 → AT-7492) is keyed on site_name. Kirkstead Sawmill (11 of 11) and Inverloch Distillery (6 of 6) are always shortened. Northgate, Marlow Creek, Hollins and Juniper Lane (28 cases) always keep five digits. A per-site rule (E-0005) fixed 17 cells with 0 broken and gained +7.5 on unseen cases. Birchfield and Fenwick are mixed (Fenwick has AT-01147 next to AT-272), so they have no single convention. c0065 (AT-229 against a printed AT-06912) is a suspect label, not a third convention.

*General form:* A per-value crosstab can show no pattern when every label is unique. When a field's labels follow two formats, crosstab the label's shape (length, padding, format) against each candidate key instead. If a key splits cleanly into groups that are entirely one shape, write the rule only for those groups. Leave mixed groups alone; a rule there would break correct cells.

- used in 1 experiments, 1 passed the gate
- shown 3 times, opened 1 times
- check `support_rate`: 35% of labels are unexplained (claim: <= 40%)
- evidence: E-0001, E-0005

### K-0008 · candidate

**Applies when:** You are about to change the priority card, or diagnosing priority cells that the label status marks as unsupported.

No priority label is printed verbatim (60 of 60 unexplained). Labels come from a Priority word or, when that line is absent, from the response-hours line (4 h or less gives P1, 5 to 24 h gives P2). Code moved 7 cells to unsupported where the printed word matches neither the label nor the superseded card (for example c0012). Priority now has 0 stable errors, so further edits risk breaking cells for no gain.

*General form:* A field whose labels are never printed can still be fully derivable from two ordered cues. Once the stable errors reach zero, the remaining disagreements are label noise and should not be edited for.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 90%)
- evidence: E-0004

## What we know about the extractor

### K-0003 · candidate

**Applies when:** You are editing any card, or making a change aimed at other fields, and total_cost is currently correct.

Most total_cost labels (36 of 60) are not printed. They equal parts + hours × rate, and the extractor was computing them on its own. When a card rewrite named a single source line, it disabled that computation and lost 32.5 cells (E-0001, first try). A mapping change aimed only at site_code and technician_id also cost 2.25 cells (E-0002, first try). Both runs needed a repair of the total_cost card before they were accepted.

*General form:* When the extractor quietly computes a field from other values, that field is fragile. A card that names one source line suppresses the computation. Unrelated edits elsewhere in the bundle can also shift its arithmetic enough to fail the gate. Spell out the derivation explicitly, or move the arithmetic out of the prompt.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `support_rate`: 60% of labels are unexplained (claim: >= 50%)
- evidence: E-0001, E-0002

## Which fixes work

### K-0001 · candidate

**Applies when:** A coded field's label never appears in the documents, and you are deciding whether a learned key-to-code mapping will fix it and how many cells it can recover.

site_code and technician_id are never printed. A mapping keyed on site_name or technician_name recovered 53 and 57 cells (E-0002, accepted), with +34 on unseen cases. The crosstabs set a ceiling. site_name gives the majority code in 52 of 60 cases (75–100% per site) and technician_name in 55 of 60 (71–100% per name). The minority labels are not explained by any visible key, so treat them as label noise rather than writing exceptions for them.

*General form:* When an identifier is absent from the documents but a visible key determines it, a learned key-to-value mapping fixes nearly all of its cells and carries over to unseen cases. The key's majority consistency is the ceiling on what the fix can recover. Read the cases outside the majority as suspect labels, not as rules to encode.

- used in 1 experiments, 1 passed the gate
- shown 3 times, opened 0 times
- check `mapping`: 56 of 60 cases agree with their key's majority over 8 keys (93%, need 85%)
- evidence: E-0002

### K-0006 · candidate

**Applies when:** A coded field is never printed in the documents, and another printed field (class, name, type) goes with one code in the training labels at 75% or better.

For coded fields that are never printed, a learned mapping on a consistent printed key has worked in both trials. E-0002 (site_code and technician_id) fixed 110 cells with 0 broken. E-0003 (fault_code from fault_class) fixed 53 with 0 broken. Both were accepted and gained on unseen cases (+34 and +18). Leaving the minority labels unfitted broke nothing.

*General form:* When a field's label is not in the documents but a visible key predicts it with high consistency, use a learned mapping on that key rather than card prose. Leave the minority labels alone. In two trials this transferred to unseen cases with nothing broken.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0002, E-0003

### K-0007 · candidate

**Applies when:** A coded field has a labelled line that is sometimes missing, and the extractor falls back to a default. A few other cases print a word that disagrees with the label.

In one trial (E-0004, priority), adding the "Response required within N hours" cue before a P3 fallback fixed 20 cells but broke 2. It also moved total_cost by +2.5 cells. The rule was written from 8 cells, the P3 end of the hours mapping (over 24 h) is untested, and the unseen gain was only +6. Treat the ordering as plausible but unproven.

*General form:* For a field with a sometimes-missing labelled line, putting an alternate printed cue before the default worked once, with a few cells broken. Before treating it as settled, count the currently correct cells the default would capture, and test the untested ranges of the cue.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `experiments`: 3 of 3 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0004

### K-0009 · candidate

**Applies when:** A keyed rule that includes worked examples taken from training labels is refused by the lint as a list of answers.

Describe the transformation in words and leave out example values taken from single cases. (Written with E-0005: accepted, +17.5 cells.)

*General form:* When writing a keyed rule, state the operation without quoting values that are the answer to a training case.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- evidence: E-0005

## How the trainer should work

### K-0005 · candidate

**Applies when:** You are writing the predicted number of fixed cells for an experiment whose rule is keyed on a field.

The trainer under-predicts in every round. Across 5 experiments, predicted minus measured fixed cells averages -44.8. In E-0005 it predicted 8, which was the count of noted error cases it could see, but the rule turned 17 cells right. A keyed rule acts on every cell its key selects, not only on the cases the trainer has inspected. So the prediction should be built from the key's group sizes in the crosstab (here Kirkstead 11 + Inverloch 6 = 17), not from the notes.

*General form:* For a rule keyed on another field, predict the fixed cells from the size of the groups the key selects, minus the cells already correct there. Counting only the error cases you have inspected under-predicts, because inspection covers only part of the data.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -44.8 cells over 5 experiments (claim <= -5.0)
- evidence: E-0003, E-0004, E-0005

