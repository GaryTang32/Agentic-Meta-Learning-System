# Run report: `T-104-warm`

Problem `workorders` · backend `claude-cli` · extractor `haiku`, trainer `sonnet`, senior `opus` · knowledge base `on` · flow `full` (moves chosen by the trainer, asking the senior on).

Built by `amls report` from the workspace records.

## Accuracy by sealed bundle

| Bundle | Round | Training raw | Training clean | Validation raw | Validation clean | Coverage | Cells that flipped | Spent so far |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v000 | 0 | 48.7% | 48.9% | 49.4% | 49.6% | 99.6% | 8 | $0.26 |
| v002 | 1 | 86.7% | 92.0% | 85.1% | 90.6% | 94.0% | 12 | $1.40 |
| v004 | 2 | 91.3% | 97.1% | 88.9% | 95.4% | 93.6% | 6 | $2.74 |
| v005 | 3 | 91.7% | 97.9% | 89.3% | 96.7% | 93.2% | 5 | $4.80 |
| v005 | 4 | 91.7% | 97.9% | 89.3% | 96.7% | 93.2% | 5 | $5.35 |

Locked test split, used 1 time(s): shipped bundle `v004` scores **89.5%** raw; the empty bundle scores 46.7%.

## Round 0

- Noise floor: 8 of 1080 training cells flipped between two runs of the same bundle.
- Label audit: 64.2% of training labels have a path from the documents found by code ({'direct': 492, 'mapped': 104, 'normalised': 97, 'unexplained': 387}).

## Experiments

| ID | Round | Step | Target | KB | Fix types | Predicted fixed | Measured fixed / broken | Gain | Threshold | Verdict | Why |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E-0001 | 1 | bootstrap | all fields | on | rule | 90 | 242 / 5 | +241.0 | 4.0 | accepted |  |
| E-0002 | 1 | fix | site_code, fault_code, technician_id | on | mapping, rule | 110 | 167 / 0 | +165.5 | 2.0 | accepted after repair | first try gained +167.0 and damaged total_cost -5.0; repair: accepted after repair |
| E-0003 | 2 | fix | priority | on | rule | 20 | 28 / 2 | +27.5 | 2.2 | accepted |  |
| E-0004 | 2 | fix | asset_tag | on | keyed rule, rule | 18 | 20 / 0 | +20.0 | 2.0 | accepted |  |
| E-0005 | 3 | fix | priority, fault_code | on | rule | 3 | 5 / 0 | +5.0 | 2.0 | accepted | after asking the senior (C-0001) |
| E-0006 | 3 | fix | labour_hours, fault_code, priority | on | - | 0 | - | - | - | no_change | after asking the senior (C-0002) · the trainer proposed no edits |

Totals: {"total": 6, "accepted": 5, "no_change": 1}. Repair turns: 1 offered, 1 accepted afterwards. Rethinks after a failure: 0 required, 0 written, 0 of the proposals that followed passed the gate. Skills the trainer loaded for itself: none. Mean of predicted minus measured fixes: -44.2 cells over 5 scored predictions.

## The trainer's moves

| Round | Step | Move | Fields | Chosen by | Why |
| --- | --- | --- | --- | --- | --- |
| 1 | 0 | bootstrap | - | code | the bundle is empty |
| 1 | 1 | fix | site_code, fault_code, technician_id | trainer | All three have errors on every clean cell with the label not found in the documents. That points to a code the extractor cannot read off the |
| 2 | 0 | fix | priority | trainer | Priority has the most stable errors (27), and the extractor returns an empty value in every one. The only visible candidate signal is the re |
| 2 | 1 | fix | asset_tag | trainer | asset_tag has the most stable errors (13 on 40 visible clean cells, 21/60 overall), and all of them are labels not found in the documents. T |
| 3 | 0 | fix | priority, fault_code | trainer | Both fields still have the most stable errors (5 each), and every error is hinted `label_not_in_docs`. The senior's coaching says to look in |
| 3 | 1 | fix | labour_hours, fault_code, priority | trainer | These three fields carry the most stable errors (6, 7 and 8 of the clean cells). Each is mostly flagged label_not_in_docs, so I'll look for  |
| 4 | 0 | stop | - | trainer | The remaining stable errors are one-offs or mostly `label_not_in_docs`: fault_class has 2, and parts_cost, total_cost and follow_up have 1 e |

0 of 7 moves were overruled by code.

## Consultations with the senior

| ID | Round | During | Topic | Rounds | Closed by | Cost | Proposal that followed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C-0001 | 3 | fixing priority, fault_code (round 3) | fault_code labels disagree with fault class | 2 | the trainer's step ending | $0.40 | E-0005 accepted |
| C-0002 | 3 | fixing labour_hours, fault_code, priority (round 3) | no edit for labour_hours, fault_code, priority | 2 | the trainer's step ending | $0.50 | E-0006 no_change |

2 proposals followed a consultation; 1 of them passed the gate. Code removed 0 edit block(s) the senior wrote. Total cost of consultations: $0.90.

## The learning method

- **Notes.** 72 notes, one per error cell: by suggested fix {'mapping': 36, 'rule': 26, 'none': 10}; now {'resolved': 61, 'open': 11}. Code dropped 0 edit(s) whose notes came from too few cases.
- **Test runs.** 3 small-sample test(s): {'code': 3}.
- **Code's check before the full run.** 5 proposal(s) checked; 3 had a problem (lint 1, evidence bar 0, a field broken on the small test 2) and the trainer had one turn to revise; 3 of those were then accepted by the gate.
- **Extraction plan.** The shipped bundle fills the fields in 1 model call(s) per case.
- **Lessons.** By author and status: {'trainer: retired': 1, 'senior: retired': 1, 'senior: candidate': 5, 'trainer: candidate': 3, 'senior: note': 1}.
- **The senior.** Consultations opened by {'the trainer': 2}; 2 began with its own blind diagnosis; 2 ended with a direction; code escalated 0 time(s), 0 of them without waiting for the trainer to choose the field.

| Consultation | The senior's prediction | Experiment that followed | Verdict | Gain |
| --- | --- | --- | --- | --- |
| C-0001 | 3 priority cells fixed on training, 0 broken. c0065 and c0082 stay wrong. | E-0005 | accepted | 5.0 |
| C-0002 | 0 fixable cells across the three fields. c0016 fits 8.00, and no key value groups two of the fault_code minority cases. | E-0006 | no_change | None |

Coaching notes now in the trainer's brief: Before calling a field's residuals noise, open every remaining stable error, not a sample, and check whether two or more of them share the same label value. · When a search or tool output is cut off, rerun it with a narrower query until every hit is visible, and do not let a conclusion rest on the visible fraction. · When setting rule boundaries, write down every observed value with its label, and mark any boundary that lies between observed values as untested in the doubt field.

## Asking in place of guessing

Every fix proposal states its doubt, or none. Two decisions go to the senior whatever it states: proposing no edit, and leaving alone a cause that enough cases show. Of 5 fix proposals, 2 stated a doubt and 2 made such a decision; 2 needed the senior in all. 2 of those went to the senior, 0 only after code sent the answer back; 0 could not be asked because the round's allowance was used up. 2 proposal(s) were submitted with a doubt still open. Fields left as they are after the senior checked: fault_code, labour_hours, priority.
2 consultation(s), rounds in each: [2, 2] (limit 3); the longest message was 1993 characters.

## Patterns behind the errors

Every note of the run, counted by code by how the extractor's answer differs from the label. A pattern is the general form; the instances are what was seen. In this run the trainer was shown these rows before each fix and told to write the fix for the pattern, to count several instances together, and to leave a cause that fewer than 2 open cases show.

| Field | Pattern | Cases | Instances seen | Turned right | Still open | Reading of what is open |
| --- | --- | --- | --- | --- | --- | --- |
| priority | empty_answer | 15 | - | 15 | 0 | all turned right |
| asset_tag | another_value | 12 | - | 11 | 1 | left as labels in doubt |
| fault_code | empty_answer | 12 | - | 11 | 1 | one-off: 1 case, left alone |
| site_code | empty_answer | 12 | - | 12 | 0 | all turned right |
| technician_id | empty_answer | 12 | - | 12 | 0 | all turned right |
| fault_code | characters_differ | 4 | 2→3 ×1, 5→2 ×1, 2→5 ×1, 3→2 ×1, 2→8 ×1, 5→7 ×1, 8→2 ×1, 8→5 ×1 | 0 | 4 | left as labels in doubt |
| labour_hours | number_differs | 3 | - | 0 | 3 | left as labels in doubt |
| priority | characters_differ | 2 | 2→3 ×1, 1→2 ×1 | 0 | 2 | left as labels in doubt |

One-offs at the end of the run, left alone by rule (1): `fault_code` c0028 empty_answer, cause "code derived from fault class".

## The journey graph

305 nodes and 748 relationships (LadybugDB 0.15.3), rebuilt from the records. The trainer wrote 5 journey entries: 32 solutions and 9 rival explanations, across 30 named causes, with 1 link(s) between causes. Reads of the graph by the trainer during the run: {'shown': 5}.

Error type against kind of fix, as the graph holds it for this run (a proposal with two kinds counts for both):

| Error type | Kind of fix | Tried | Accepted | Mean gain of the accepted |
| --- | --- | --- | --- | --- |
| label_not_in_docs | rule | 4 | 4 | +54.5 |
| label_not_in_docs | mapping | 1 | 1 | +165.5 |
| label_not_in_docs | keyed rule | 1 | 1 | +20.0 |
| label_not_in_docs | no edit proposed | 1 | 0 |  |
| wrong_candidate | no edit proposed | 1 | 0 |  |

The journey as a graph: error types, the causes named under them, the experiments that addressed each cause, the solutions proposed, consultations and the bundle versions produced.

```mermaid
flowchart LR
    E_0001["E-0001 · bootstrap<br/>accepted +241.0"]:::ok
    E_0002["E-0002 · fix<br/>accepted +165.5"]:::ok
    E_0003["E-0003 · fix<br/>accepted +27.5"]:::ok
    E_0004["E-0004 · fix<br/>accepted +20.0"]:::ok
    E_0005["E-0005 · fix<br/>accepted +5.0"]:::ok
    E_0006["E-0006 · fix<br/>no_change "]:::no
    invoices_medium_E_0001["invoices-medium/E-0001 · bootstrap<br/>accepted +249.0"]:::ok
    invoices_medium_E_0002["invoices-medium/E-0002 · fix<br/>accepted +64.0"]:::ok
    invoices_medium_E_0003["invoices-medium/E-0003 · fix<br/>accepted +7.0"]:::ok
    invoices_medium_E_0004["invoices-medium/E-0004 · fix<br/>rejected +3.0"]:::no
    invoices_medium_E_0005["invoices-medium/E-0005 · fix<br/>no_change "]:::no
    invoices_medium_E_0006["invoices-medium/E-0006 · fix<br/>no_change "]:::no
    invoices_medium_E_0007["invoices-medium/E-0007 · fix<br/>no_change "]:::no
    quotes_E_0001["quotes/E-0001 · bootstrap<br/>accepted +173.5"]:::ok
    cause_site_code_derived_from_site_name(["site code derived from site name<br/>12 cases"]):::cause
    cause_site_code_derived_from_site_name --> E_0002
    cause_code_derived_from_fault_class(["code derived from fault class<br/>12 cases"]):::cause
    cause_code_derived_from_fault_class --> E_0002
    cause_id_not_printed_maps_from_technician_name(["id not printed, maps from technician name<br/>6 cases"]):::cause
    cause_id_not_printed_maps_from_technician_name --> E_0002
    cause_maps_from_technician_name(["maps from technician name<br/>6 cases"]):::cause
    cause_maps_from_technician_name --> E_0002
    cause_response_hours_not_mapped(["response hours not mapped<br/>9 cases"]):::cause
    cause_response_hours_not_mapped --> E_0005
    cause_response_hours_not_mapped --> E_0003
    cause_priority_word_not_mapped(["priority word not mapped<br/>8 cases"]):::cause
    cause_priority_word_not_mapped --> E_0006
    cause_priority_word_not_mapped --> E_0005
    cause_priority_word_not_mapped --> E_0003
    cause_label_not_in_docs(["label not in docs<br/>1 cases"]):::cause
    cause_label_not_in_docs --> E_0004
    cause_leading_zeros_stripped(["leading zeros stripped<br/>11 cases"]):::cause
    cause_leading_zeros_stripped --> E_0004
    cause_code_differs_from_class_mapping_no_visible_signal(["code differs from class mapping, no visible s…<br/>4 cases"]):::cause
    cause_code_differs_from_class_mapping_no_visible_signal --> E_0006
    cause_code_differs_from_class_mapping_no_visible_signal --> E_0005
    cause_label_contradicts_printed_time(["label contradicts printed time<br/>1 cases"]):::cause
    cause_label_contradicts_printed_time --> E_0006
    invoices_medium_cause_vendor_code_not_printed_follows_vendor_name(["vendor code not printed, follows vendor name<br/>6 cases"]):::cause
    invoices_medium_cause_vendor_code_not_printed_follows_vendor_name --> invoices_medium_E_0002
    invoices_medium_cause_follows_vendor_name(["follows vendor name<br/>6 cases"]):::cause
    invoices_medium_cause_follows_vendor_name --> invoices_medium_E_0002
    invoices_medium_cause_terms_derived_from_dates(["terms derived from dates<br/>7 cases"]):::cause
    invoices_medium_cause_terms_derived_from_dates --> invoices_medium_E_0002
    invoices_medium_cause_terms_with_no_date_or_text_evidence(["terms with no date or text evidence<br/>3 cases"]):::cause
    invoices_medium_cause_terms_with_no_date_or_text_evidence --> invoices_medium_E_0007
    invoices_medium_cause_terms_with_no_date_or_text_evidence --> invoices_medium_E_0002
    invoices_medium_cause_printed_terms_disagree_with_label(["printed terms disagree with label<br/>2 cases"]):::cause
    invoices_medium_cause_printed_terms_disagree_with_label --> invoices_medium_E_0007
    invoices_medium_cause_printed_terms_disagree_with_label --> invoices_medium_E_0002
    invoices_medium_cause_label_not_in_documents(["label not in documents<br/>6 cases"]):::cause
    invoices_medium_cause_label_not_in_documents --> invoices_medium_E_0003
    invoices_medium_cause_prefix_dropped_in_label(["prefix dropped in label<br/>7 cases"]):::cause
    invoices_medium_cause_prefix_dropped_in_label --> invoices_medium_E_0003
    invoices_medium_cause_label_not_derivable(["label not derivable<br/>1 cases"]):::cause
    invoices_medium_cause_label_not_derivable --> invoices_medium_E_0006
    invoices_medium_cause_label_not_derivable --> invoices_medium_E_0004
    invoices_medium_cause_label_day_month_swapped(["label day/month swapped<br/>5 cases"]):::cause
    invoices_medium_cause_label_day_month_swapped --> invoices_medium_E_0006
    invoices_medium_cause_label_day_month_swapped --> invoices_medium_E_0004
    invoices_medium_cause_email_due_date_conflicts_with_terms(["email due date conflicts with terms<br/>1 cases"]):::cause
    invoices_medium_cause_email_due_date_conflicts_with_terms --> invoices_medium_E_0004
    invoices_medium_cause_no_due_date_or_terms_printed_default_60_days(["no due date or terms printed, default 60 days<br/>2 cases"]):::cause
    invoices_medium_cause_no_due_date_or_terms_printed_default_60_days --> invoices_medium_E_0004
    invoices_medium_cause_label_not_derivable_from_documents(["label not derivable from documents<br/>6 cases"]):::cause
    invoices_medium_cause_label_not_derivable_from_documents --> invoices_medium_E_0005
    invoices_medium_cause_label_not_derivable_from_documents --> invoices_medium_E_0004
    invoices_medium_cause_label_taken_from_superseded_document(["label taken from superseded document<br/>2 cases"]):::cause
    invoices_medium_cause_label_taken_from_superseded_document --> invoices_medium_E_0005
    invoices_medium_cause_vendor_name_printed_in_short_form_memory_key_not_matched(["vendor name printed in short form, memory key…<br/>2 cases"]):::cause
    invoices_medium_cause_vendor_name_printed_in_short_form_memory_key_not_matched --> invoices_medium_E_0007
    invoices_medium_cause_due_date_derived_from_invoice_date_plus_days(["due date derived from invoice date plus days<br/>0 cases"]):::cause
    invoices_medium_cause_due_date_derived_from_invoice_date_plus_days --> invoices_medium_E_0004
    invoices_medium_cause_net_gross_label_swap(["net gross label swap<br/>0 cases"]):::cause
    invoices_medium_cause_net_gross_label_swap --> invoices_medium_E_0005
    wrong_candidate{{"wrong_candidate"}}:::etype
    wrong_candidate --> invoices_medium_cause_net_gross_label_swap
    wrong_candidate --> invoices_medium_cause_label_taken_from_superseded_document
    wrong_candidate --> invoices_medium_cause_label_day_month_swapped
    wrong_candidate --> invoices_medium_cause_prefix_dropped_in_label
    label_not_in_docs{{"label_not_in_docs"}}:::etype
    label_not_in_docs --> invoices_medium_cause_due_date_derived_from_invoice_date_plus_days
    label_not_in_docs --> invoices_medium_cause_vendor_name_printed_in_short_form_memory_key_not_matched
    label_not_in_docs --> invoices_medium_cause_label_not_derivable_from_documents
    label_not_in_docs --> invoices_medium_cause_no_due_date_or_terms_printed_default_60_days
    label_not_in_docs --> invoices_medium_cause_email_due_date_conflicts_with_terms
    label_not_in_docs --> invoices_medium_cause_label_day_month_swapped
    label_not_in_docs --> invoices_medium_cause_label_not_derivable
    label_not_in_docs --> invoices_medium_cause_label_not_in_documents
    label_not_in_docs --> invoices_medium_cause_printed_terms_disagree_with_label
    label_not_in_docs --> invoices_medium_cause_terms_with_no_date_or_text_evidence
    label_not_in_docs --> invoices_medium_cause_terms_derived_from_dates
    label_not_in_docs --> invoices_medium_cause_follows_vendor_name
    label_not_in_docs --> invoices_medium_cause_vendor_code_not_printed_follows_vendor_name
    label_not_in_docs --> cause_label_contradicts_printed_time
    label_not_in_docs --> cause_code_differs_from_class_mapping_no_visible_signal
    label_not_in_docs --> cause_leading_zeros_stripped
    label_not_in_docs --> cause_label_not_in_docs
    label_not_in_docs --> cause_priority_word_not_mapped
    label_not_in_docs --> cause_response_hours_not_mapped
    label_not_in_docs --> cause_maps_from_technician_name
    label_not_in_docs --> cause_id_not_printed_maps_from_technician_name
    label_not_in_docs --> cause_code_derived_from_fault_class
    label_not_in_docs --> cause_site_code_derived_from_site_name
    S_E_0002_1[/"mapping: learn_mapping from site_name to site_co…"/]:::sol
    E_0002 --> S_E_0002_1
    S_E_0002_2[/"mapping: learn_mapping from fault_class to fault…"/]:::sol
    E_0002 --> S_E_0002_2
    S_E_0002_3[/"mapping: learn_mapping from technician_name to t…"/]:::sol
    E_0002 --> S_E_0002_3
    S_E_0003_1[/"rule: Add Urgent = P1, High = P2, Normal = P3…"/]:::sol
    E_0003 --> S_E_0003_1
    S_E_0003_2[/"rule: Map 4 h = P1, 8 h = P2, 48 h and 72 h =…"/]:::sol
    E_0003 --> S_E_0003_2
    S_E_0004_1[/"keyed rule: Keyed rules on site_name for the two st…"/]:::sol
    E_0004 --> S_E_0004_1
    S_E_0004_2[/"none: A one-off in a single case, left alone…"/]:::sol
    E_0004 --> S_E_0004_2
    S_E_0005_1[/"rule: Banded hours rule: 4 or fewer is P1, 5…"/]:::sol
    E_0005 --> S_E_0005_1
    S_E_0005_2[/"none: Two cases with no printed signal. Likel…"/]:::sol
    E_0005 --> S_E_0005_2
    S_E_0005_3[/"none: Fix=none, conditional. asset_tag and te…"/]:::sol
    E_0005 --> S_E_0005_3
    S_E_0006_1[/"none: No edit. Three cases with three differe…"/]:::sol
    E_0006 --> S_E_0006_1
    S_E_0006_2[/"none: No edit. The senior agreed that cases w…"/]:::sol
    E_0006 --> S_E_0006_2
    S_E_0006_3[/"none: No edit. Two cases are under the eviden…"/]:::sol
    E_0006 --> S_E_0006_3
    invoices_medium_S_E_0002_1[/"mapping: learn_mapping from vendor_name to vendo…"/]:::sol
    invoices_medium_E_0002 --> invoices_medium_S_E_0002_1
    invoices_medium_S_E_0002_2[/"mapping: Covered by the same mapping."/]:::sol
    invoices_medium_E_0002 --> invoices_medium_S_E_0002_2
    invoices_medium_S_E_0002_3[/"rule: Numbered procedure in the card: day gap…"/]:::sol
    invoices_medium_E_0002 --> invoices_medium_S_E_0002_3
    invoices_medium_S_E_0002_4[/"none: The documents do not support the labels…"/]:::sol
    invoices_medium_E_0002 --> invoices_medium_S_E_0002_4
    invoices_medium_S_E_0002_5[/"none: The extractor agrees with every visible…"/]:::sol
    invoices_medium_E_0002 --> invoices_medium_S_E_0002_5
    invoices_medium_S_E_0003_1[/"keyed rule: Memory rule for Meridian Fasteners GmbH…"/]:::sol
    invoices_medium_E_0003 --> invoices_medium_S_E_0003_1
    invoices_medium_S_E_0003_2[/"none: Four cases show it. No label can be der…"/]:::sol
    invoices_medium_E_0003 --> invoices_medium_S_E_0003_2
    invoices_medium_S_E_0004_1[/"none: Left alone. The swaps contradict the do…"/]:::sol
    invoices_medium_E_0004 --> invoices_medium_S_E_0004_1
    invoices_medium_S_E_0004_2[/"none: A one-off with a suspect label."/]:::sol
    invoices_medium_E_0004 --> invoices_medium_S_E_0004_2
    invoices_medium_S_E_0004_3[/"rule: An ordered card procedure: printed due…"/]:::sol
    invoices_medium_E_0004 --> invoices_medium_S_E_0004_3
    invoices_medium_S_E_0004_4[/"none: A one-off with a suspect label."/]:::sol
    invoices_medium_E_0004 --> invoices_medium_S_E_0004_4
    invoices_medium_S_E_0005_1[/"none: No rule. The labels cannot be derived f…"/]:::sol
    invoices_medium_E_0005 --> invoices_medium_S_E_0005_1
    invoices_medium_S_E_0005_2[/"none: No rule. Two cases that conflict with t…"/]:::sol
    invoices_medium_E_0005 --> invoices_medium_S_E_0005_2
    invoices_medium_S_E_0005_3[/"none: One case only, so it is left alone."/]:::sol
    invoices_medium_E_0005 --> invoices_medium_S_E_0005_3
    invoices_medium_S_E_0006_1[/"none: Left alone as copied label noise. The r…"/]:::sol
    invoices_medium_E_0006 --> invoices_medium_S_E_0006_1
    invoices_medium_S_E_0006_2[/"none: A one-off with an underivable label. No…"/]:::sol
    invoices_medium_E_0006 --> invoices_medium_S_E_0006_2
    invoices_medium_S_E_0007_1[/"none: Only about 3 cells are reachable, below…"/]:::sol
    invoices_medium_E_0007 --> invoices_medium_S_E_0007_1
    invoices_medium_S_E_0007_2[/"none: The labels are unsupported and the Brig…"/]:::sol
    invoices_medium_E_0007 --> invoices_medium_S_E_0007_2
    invoices_medium_S_E_0007_3[/"none: Every visible source agrees with the ex…"/]:::sol
    invoices_medium_E_0007 --> invoices_medium_S_E_0007_3
    C_0001(("C-0001<br/>senior, opened by the trainer")):::senior
    C_0001 --> E_0005
    C_0002(("C-0002<br/>senior, opened by the trainer")):::senior
    C_0002 --> E_0006
    v001[("v001")]:::bundle
    E_0001 --> v001
    v002[("v002")]:::bundle
    E_0002 --> v002
    v003[("v003")]:::bundle
    E_0003 --> v003
    v004[("v004")]:::bundle
    E_0004 --> v004
    v005[("v005")]:::bundle
    E_0005 --> v005
    classDef ok fill:#d8f5e9,stroke:#00b894,color:#191919
    classDef no fill:#f3f3f3,stroke:#9a9a9a,color:#191919
    classDef cause fill:#e3effd,stroke:#257de0,color:#191919
    classDef etype fill:#fff3d6,stroke:#f2a600,color:#191919
    classDef sol fill:#fde8de,stroke:#f47230,color:#191919
    classDef senior fill:#fbe6ef,stroke:#ee7fac,color:#191919
    classDef bundle fill:#ffffff,stroke:#666666,color:#191919
```

## Knowledge base

22 items · by kind {'data': 8, 'fixing': 9, 'behaviour': 4, 'generalising': 1} · by status {'candidate': 10, 'unverified': 8, 'proven': 1, 'retired': 2, 'note': 1} · senior operations {'applied': 20, 'rejected by code': 1}.
0 items were opened by the trainer at least once; 4 were cited as used in a proposal; the trainer found 1 false on this problem (K-0013).

## Cost

| Role | Calls | Cost | Model time |
| --- | --- | --- | --- |
| extractor | 1388 | $1.68 | 243 min |
| trainer | 46 | $2.04 | 8 min |
| senior | 20 | $1.84 | 6 min |

Total: $5.56 over 1454 model calls.

## Against the hidden truth (synthetic data only; no agent sees this)

- Planted label problems in training and validation: {'corrupt': 90, 'missing_doc': 18, 'unseen_key': 3}.
- Code flagged 110 cells; 79 of them are planted problems (precision 72%, recall 71%; caught by kind {'corrupt': 67, 'missing_doc': 12}).
- Of 62 planted wrong labels in training, the shipped bundle reproduces 0 and answers 61 with the true value instead.
- val: 88.9% against the labels (the most an honest bundle could score is 92.0%: the cells whose label is right and can be reached), 93.7% against the truth (ceiling 97.2%: the cells some document can answer). On cells with nothing planted the bundle scores 96.2%. Mapped code: 0.889 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 28, reproduced by the bundle: 1.
- test: 89.5% against the labels (the most an honest bundle could score is 91.3%: the cells whose label is right and can be reached), 95.1% against the truth (ceiling 97.2%: the cells some document can answer). On cells with nothing planted the bundle scores 97.4%. Mapped code: 1.0 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 32, reproduced by the bundle: 1.
- Suspect labels: the senior checked 9 cells blind and 3 were marked; 3 of those are truly wrong labels.
- Share of all labels that differ from the truth: 5.7%.

Accuracy against the truth on the test split, by planted scenario (cells that some document can answer):

| Scenario | Test cells | Right |
| --- | --- | --- |
| conflict | 10 | 100.0% |
| downtime in hours | 13 | 100.0% |
| draft | 3 | 100.0% |
| estimate differs from actual | 14 | 100.0% |
| follow-up from the remark | 20 | 100.0% |
| hours as colon | 11 | 100.0% |
| hours as decimal | 11 | 100.0% |
| hours as h_min | 6 | 100.0% |
| keyed | 8 | 100.0% |
| label corrupt | 32 | 96.9% |
| locale | 33 | 100.0% |
| parts cost not printed | 17 | 100.0% |
| planned differs from actual | 17 | 100.0% |
| priority from response time | 8 | 66.7% |
| report missing | 24 | 100.0% |
| total not printed | 17 | 94.1% |
| warranty not printed | 21 | 61.9% |

