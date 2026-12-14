# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

7 live items, 0 retired.

## What we know about the data

### K-0002 · candidate

**Applies when:** You are deciding how far a name-to-code lookup can take site_code or technician_id, or whether to chase their leftover errors.

site_code is never printed. It follows site_name in 51 of 59 cases (86%). technician_id follows technician_name in 54 of 60 cases (90%). Most site names map to one code; Inverloch Distillery is the exception at 5 of 9 (56%). The minority labels on each key (for example S-9940 once under Hollins Feed Mill, and T-499 and T-137 once each under Rhys Calloway) look like label noise, so no rule should be written to fit them. The mapping in E-0002 already recovered 47 site_code cells and 54 technician_id cells, which puts both fields near their ceiling.

*General form:* When an unprinted code field is looked up from a printed name, the share of cases that agree with each key's majority sets a ceiling on accuracy. The cases that disagree with a consistent key are suspect labels, not new rules. Only a key with low agreement is worth a closer look.

- used in 1 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `mapping`: 54 of 60 cases agree with their key's majority over 8 keys (90%, need 85%)
- evidence: E-0002

### K-0003 · disputed

**Applies when:** You are working on priority errors where the extractor returns empty because no "Priority:" line is printed.

All 60 priority labels are P1, P2 or P3, and none is printed verbatim. In the cases with no Priority: line, the label follows the printed response window ("Response required within N hours"). In E-0003 a card that mapped the window to a code fixed 25 cells, broke 2, and gained +10 on unseen cases. 8 h and 24 h lead to P2. 4 h is mixed (P1 ×2, P2, P3) and stays partly wrong. When a case holds several orders, the window comes from the current order, not the superseded one (c0037). The earlier claim that priority cannot be derived was wrong.

*General form:* A coded field whose labels never appear verbatim can still be derived from a different printed quantity. Tabulate candidate quantities against the labels before declaring the field underivable, and expect the values that map to several codes to stay partly wrong.

- used in 0 experiments, 0 passed the gate, found false 1 time(s) (E-0003)
- shown 2 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 90%)
- evidence: E-0003

### K-0007 · candidate

**Applies when:** You are deciding whether the remaining asset_tag errors can be fixed.

asset_tag has 18 of 60 labels unexplained, and these are its stable errors. They come from two causes. Some labels strip leading zeros (AT-03236 printed, AT-3236 labelled; c0086). Others name a tag printed nowhere in the documents (c0001: AT-05119, while every document shows AT-09700). The 42 direct labels keep the zeros. In C-0001 the trainer estimated that a blanket zero-stripping post tool would fix about 15 cells and break about 45. Treat these 18 as a label ceiling.

*General form:* When a minority of labels apply a formatting transform that the majority do not, with no visible signal in the document, a blanket normaliser breaks more cells than it fixes. Treat the minority as label noise.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 30% of labels are unexplained (claim: <= 35%)
- evidence: E-0004

## What we know about the extractor

### K-0004 · candidate

**Applies when:** You are writing a card for a computed field (a total or sum) that is printed in only some cases.

In E-0001's first attempt, the total_cost card told the extractor to read a printed total line. 63% of total_cost labels have no such printed source, and the field dropped from 53.5 to 22 correct cells (−31.5). The repair stated how to compute the total from the parts amounts and the rate, and the card was accepted with no loss. This extractor gives up and returns empty when the source line a card names is absent; it does not fall back to arithmetic on its own.

*General form:* A small extractor told to read a field from a specific printed line returns empty when that line is missing, even if it could compute the value. For derived fields, the card must give the computation as the main method or as an explicit fallback, not just a location.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `support_rate`: 63% of labels are unexplained (claim: >= 50%)
- evidence: E-0001

## Which fixes work

### K-0001 · candidate

**Applies when:** A code field is never printed in the documents, the extractor returns empty, and a name field that is printed separately appears in several cases with the same code label.

Use learn_mapping keyed on the printed name field, with a short card procedure: copy the memory code if one is shown, otherwise leave the field empty. In E-0002 this fixed 101 cells with none broken (site_code +47, technician_id +54), on keys whose agreement with the majority was 86–90%. Check per-key agreement first; a key below about 60% (one site here, at 56%) will stay partly wrong.

*General form:* When a field's label is absent from the documents but repeats for each value of another printed field, build a keyed lookup from the labels rather than writing prose rules. The gain is bounded by how consistently each key leads to one label.

- used in 1 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `mapping`: 51 of 59 cases agree with their key's majority over 7 keys (86%, need 80%)
- evidence: E-0002

### K-0006 · candidate

**Applies when:** A coded field is never printed, the extractor returns empty, and the card points at a line that does not exist in those documents.

Search the documents of the empty cases for a different printed value, such as a time window, and tabulate it against the labels. Map the clean values in the card and give the mixed value its majority code. (Written with E-0003: accepted, +25.0 cells.)

*General form:* When a field is empty because its named source line is absent, look for another printed quantity that determines it, and write a numbered fallback procedure from that quantity to the code.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- evidence: E-0003

## How the trainer should work

### K-0005 · candidate

**Applies when:** You are writing the predicted number of fixed cells for an experiment.

Predictions ran low in all 3 measured experiments: 150 against 290 (E-0001), 30 against 101 (E-0002), 18 against 25 (E-0003). The gap narrowed in E-0003 (ratio 0.72, against 0.3–0.5 before), once the prediction came from the field's error count rather than from the inspected cases. The mean bias is still −72.7 cells.

*General form:* Predictions built from the handful of inspected cases undercount systematically. Scaling the field's full error count by the share of cases the fix's condition covers shrank the gap substantially.

- used in 1 experiments, 1 passed the gate
- shown 1 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -72.7 cells over 3 experiments (claim <= +0.0)
- evidence: E-0001, E-0002, E-0003

