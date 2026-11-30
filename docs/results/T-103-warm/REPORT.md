# Run report: `T-103-warm`

Problem `workorders` · backend `claude-cli` · extractor `haiku`, trainer `sonnet`, senior `opus` · knowledge base `on` · flow `full` (moves chosen by the trainer, asking the senior on).

Built by `amls report` from the workspace records.

## Accuracy by sealed bundle

| Bundle | Round | Training raw | Training clean | Validation raw | Validation clean | Coverage | Cells that flipped | Spent so far |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v000 | 0 | 49.6% | 50.2% | 46.6% | 47.4% | 98.6% | 9 | $0.27 |
| v002 | 1 | 87.0% | 93.4% | 82.7% | 88.5% | 92.6% | 8 | $1.17 |
| v004 | 2 | 90.4% | 97.2% | 86.7% | 93.0% | 92.5% | 7 | $2.65 |
| v004 | 3 | 90.4% | 97.2% | 86.7% | 93.0% | 92.5% | 7 | $4.38 |
| v005 | 4 | 91.2% | 97.4% | 87.2% | 93.6% | 92.9% | 5 | $5.88 |
| v005 | 5 | 91.2% | 97.4% | 87.2% | 93.6% | 92.9% | 5 | $6.55 |

Locked test split, used 1 time(s): shipped bundle `v005` scores **91.9%** raw; the empty bundle scores 49.3%.

## Round 0

- Noise floor: 9 of 1080 training cells flipped between two runs of the same bundle.
- Label audit: 59.7% of training labels have a path from the documents found by code ({'direct': 469, 'mapped': 140, 'normalised': 36, 'unexplained': 435}).

## Experiments

| ID | Round | Step | Target | KB | Fix types | Predicted fixed | Measured fixed / broken | Gain | Threshold | Verdict | Why |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E-0001 | 1 | bootstrap | all fields | on | rule | 150 | 232 / 0 | +238.0 | 4.2 | accepted |  |
| E-0002 | 1 | fix | site_code, fault_code, technician_id | on | mapping, rule | 30 | 163 / 1 | +163.0 | 2.0 | accepted |  |
| E-0003 | 2 | fix | asset_tag | on | keyed rule, rule | 12 | 24 / 0 | +24.0 | 2.0 | accepted |  |
| E-0004 | 2 | fix | priority | on | rule | 6 | 11 / 1 | +10.0 | 2.0 | accepted |  |
| E-0005 | 3 | fix | priority | on | - | 0 | - | - | - | no_change | after asking the senior (C-0001) · the trainer proposed no edits |
| E-0006 | 3 | fix | reported_date | on | - | 0 | - | - | - | no_change | after asking the senior (C-0002) · the trainer proposed no edits |
| E-0007 | 4 | fix | follow_up | on | rule | 6 | 3 / 0 | +3.0 | 2.0 | accepted | after asking the senior (C-0003) |
| E-0008 | 5 | fix | labour_hours | on | - | 0 | - | - | - | no_change | after asking the senior (C-0004) · the trainer proposed no edits |

Totals: {"total": 8, "accepted": 5, "no_change": 3}. Repair turns: 0 offered, 0 accepted afterwards. Rethinks after a failure: 0 required, 0 written, 0 of the proposals that followed passed the gate. Skills the trainer loaded for itself: none. Mean of predicted minus measured fixes: -45.8 cells over 5 scored predictions.

## The trainer's moves

| Round | Step | Move | Fields | Chosen by | Why |
| --- | --- | --- | --- | --- | --- |
| 1 | 0 | bootstrap | - | code | the bundle is empty |
| 1 | 1 | fix | site_code, fault_code, technician_id | trainer | These three fail on every clean cell (37/37, 37/37 and 38/38), each with the hint "label not in docs". That points to one shared cause, such |
| 2 | 0 | fix | asset_tag | trainer | asset_tag has the most stable errors (20 of 40 clean cells). In 16 of them the extractor's zero-padded 5-digit tag differs from a label with |
| 2 | 1 | fix | priority | trainer | Priority has the most stable errors (21 of 60 training cells, 14 of 40 in the visible cases). Every one is flagged label_not_in_docs, so I e |
| 3 | 0 | fix | priority | trainer | Priority has the most stable errors (7 on the visible clean cells, 11 overall). Its hints are all label_not_in_docs, so I will check whether |
| 3 | 1 | fix | reported_date | trainer | reported_date has the most open errors of the fields I may choose (3 on the visible clean cells, 5 of 60 overall) and no proposal yet. prior |
| 4 | 0 | fix | follow_up | trainer | follow_up has two wrong_candidate errors. That is the most actionable error type left. The other open fields hold only label_not_in_docs res |
| 4 | 1 | stop | - | trainer | The remaining errors are label_not_in_docs, plus a few one-off reading errors in labour_hours and fault_class. No bundle edit can pass the g |
| 5 | 0 | fix | labour_hours | trainer | labour_hours has the most open errors outside the two closed fields, and two of its hints (reading, empty_output) point at extractor behavio |
| 5 | 1 | stop | - | trainer | Every field is either closed after the senior's check or has at most one stable error, which is a one-off. The bundle has nothing left to ch |

0 of 10 moves were overruled by code.

## Consultations with the senior

| ID | Round | During | Topic | Rounds | Closed by | Cost | Proposal that followed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C-0001 | 3 | fixing priority (round 3) | priority: no edit | 2 | the trainer's step ending | $0.40 | E-0005 no_change |
| C-0002 | 3 | fixing reported_date (round 3) | reported_date residual labels | 2 | the trainer's step ending | $0.16 | E-0006 no_change |
| C-0003 | 4 | fixing follow_up (round 4) | follow_up remarks rule, evidence bar | 1 | the trainer's step ending | $0.24 | E-0007 accepted |
| C-0004 | 5 | fixing labour_hours (round 5) | labour_hours no edit | 1 | the trainer's step ending | $0.11 | E-0008 no_change |

4 proposals followed a consultation; 1 of them passed the gate. Code removed 0 edit block(s) the senior wrote. Total cost of consultations: $0.90.

## The learning method

- **Notes.** 68 notes, one per error cell: by suggested fix {'mapping': 36, 'tool': 6, 'rule': 18, 'none': 8}; now {'resolved': 55, 'open': 13}. Code dropped 0 edit(s) whose notes came from too few cases.
- **Test runs.** 3 small-sample test(s): {'code': 3}.
- **Code's check before the full run.** 7 proposal(s) checked; 3 had a problem (lint 1, evidence bar 0, a field broken on the small test 2) and the trainer had one turn to revise; 3 of those were then accepted by the gate.
- **Extraction plan.** The shipped bundle fills the fields in 1 model call(s) per case.
- **Lessons.** By author and status: {'trainer: retired': 1, 'senior: candidate': 6, 'trainer: candidate': 3}.
- **The senior.** Consultations opened by {'the trainer': 4}; 4 began with its own blind diagnosis; 4 ended with a direction; code escalated 0 time(s), 0 of them without waiting for the trainer to choose the field.

| Consultation | The senior's prediction | Experiment that followed | Verdict | Gain |
| --- | --- | --- | --- | --- |
| C-0001 | At most 3 of the 5 reported_date errors share one pattern. A rule for that pattern would fix 2 to 3 cells. | E-0005 | no_change | None |
| C-0002 | 0 of 3 labels equal completed_date or sit a constant offset from it. 0 superseded-card cases other than c0116 have a lab | E-0006 | no_change | None |
| C-0003 | Listing: 0 signal cases labelled NO. Edit: 8 fixed, 0 broken on follow_up. One of the 9 is likely lost to run noise or a | E-0007 | accepted | 3.0 |
| C-0004 | 1 case in the "equals the estimate" group: c0010 alone. Fallback net gain ≤1, so the field closes. | E-0008 | no_change | None |

Coaching notes now in the trainer's brief: Before closing a field, write one line for each cell the errors tool lists. A closure that leaves any listed cell unnamed is not finished. · When two or more suspect labels share the same exact value, count that value across all labels of the field before calling them unrelated one-offs. · State the denominator of every tabulation. If it covers only visible or opened cases, say so and do not use it alone to reject a rule.

## Asking in place of guessing

Every fix proposal states its doubt, or none. Two decisions go to the senior whatever it states: proposing no edit, and leaving alone a cause that enough cases show. Of 7 fix proposals, 1 stated a doubt and 3 made such a decision; 4 needed the senior in all. 4 of those went to the senior, 1 only after code sent the answer back; 0 could not be asked because the round's allowance was used up. 0 proposal(s) were submitted with a doubt still open. Fields left as they are after the senior checked: labour_hours, priority, reported_date.
4 consultation(s), rounds in each: [2, 2, 1, 1] (limit 3); the longest message was 1993 characters.

## Patterns behind the errors

Every note of the run, counted by code by how the extractor's answer differs from the label. A pattern is the general form; the instances are what was seen. In this run the trainer was shown these rows before each fix and told to write the fix for the pattern, to count several instances together, and to leave a cause that fewer than 2 open cases show.

| Field | Pattern | Cases | Instances seen | Turned right | Still open | Reading of what is open |
| --- | --- | --- | --- | --- | --- | --- |
| priority | characters_differ | 13 | 3→1 ×6, 3→2 ×6, 1→3 ×1 | 6 | 7 | open: 5 cases a fix could turn right (3→2) |
| asset_tag | another_value | 12 | - | 11 | 1 | left as labels in doubt |
| fault_code | empty_answer | 12 | - | 12 | 0 | all turned right |
| site_code | empty_answer | 12 | - | 12 | 0 | all turned right |
| technician_id | empty_answer | 12 | - | 12 | 0 | all turned right |
| reported_date | date_differs | 3 | -39 days ×1, -40 days ×1, -73 days ×1 | 0 | 3 | left as labels in doubt |
| follow_up | another_value | 2 | - | 2 | 0 | all turned right |
| labour_hours | empty_answer | 1 | - | 0 | 1 | left as labels in doubt |
| labour_hours | number_differs | 1 | - | 0 | 1 | left as labels in doubt |

One-offs at the end of the run, left alone by rule (1): `priority` c0014 characters_differ (3→2), cause "normal word maps to p2 not p3".

## The journey graph

308 nodes and 756 relationships (LadybugDB 0.15.3), rebuilt from the records. The trainer wrote 7 journey entries: 34 solutions and 12 rival explanations, across 33 named causes, with 1 link(s) between causes. Reads of the graph by the trainer during the run: {'shown': 7, 'trace': 1}.

Error type against kind of fix, as the graph holds it for this run (a proposal with two kinds counts for both):

| Error type | Kind of fix | Tried | Accepted | Mean gain of the accepted |
| --- | --- | --- | --- | --- |
| empty_output | no edit proposed | 1 | 0 |  |
| label_not_in_docs | rule | 4 | 4 | +50.0 |
| label_not_in_docs | keyed rule | 1 | 1 | +24.0 |
| label_not_in_docs | mapping | 1 | 1 | +163.0 |
| label_not_in_docs | no edit proposed | 3 | 0 |  |
| reading | no edit proposed | 1 | 0 |  |
| wrong_candidate | rule | 1 | 1 | +3.0 |

The journey as a graph: error types, the causes named under them, the experiments that addressed each cause, the solutions proposed, consultations and the bundle versions produced.

```mermaid
flowchart LR
    E_0001["E-0001 · bootstrap<br/>accepted +238.0"]:::ok
    E_0002["E-0002 · fix<br/>accepted +163.0"]:::ok
    E_0003["E-0003 · fix<br/>accepted +24.0"]:::ok
    E_0004["E-0004 · fix<br/>accepted +10.0"]:::ok
    E_0005["E-0005 · fix<br/>no_change "]:::no
    E_0006["E-0006 · fix<br/>no_change "]:::no
    E_0007["E-0007 · fix<br/>accepted +3.0"]:::ok
    E_0008["E-0008 · fix<br/>no_change "]:::no
    invoices_medium_E_0001["invoices-medium/E-0001 · bootstrap<br/>accepted +249.0"]:::ok
    invoices_medium_E_0002["invoices-medium/E-0002 · fix<br/>accepted +64.0"]:::ok
    invoices_medium_E_0003["invoices-medium/E-0003 · fix<br/>accepted +7.0"]:::ok
    invoices_medium_E_0004["invoices-medium/E-0004 · fix<br/>rejected +3.0"]:::no
    invoices_medium_E_0005["invoices-medium/E-0005 · fix<br/>no_change "]:::no
    invoices_medium_E_0006["invoices-medium/E-0006 · fix<br/>no_change "]:::no
    cause_code_not_printed_maps_from_site_name(["code not printed, maps from site name<br/>6 cases"]):::cause
    cause_code_not_printed_maps_from_site_name --> E_0002
    cause_maps_from_site_name(["maps from site name<br/>6 cases"]):::cause
    cause_maps_from_site_name --> E_0002
    cause_code_derived_from_fault_class(["code derived from fault class<br/>12 cases"]):::cause
    cause_code_derived_from_fault_class --> E_0002
    cause_id_not_printed_tied_to_technician_name(["id not printed, tied to technician name<br/>6 cases"]):::cause
    cause_id_not_printed_tied_to_technician_name --> E_0002
    cause_tied_to_technician_name(["tied to technician name<br/>5 cases"]):::cause
    cause_tied_to_technician_name --> E_0002
    cause_leading_zeros_stripped_in_label(["leading zeros stripped in label<br/>11 cases"]):::cause
    cause_leading_zeros_stripped_in_label --> E_0003
    cause_label_not_in_docs_superseded_order(["label not in docs, superseded order<br/>1 cases"]):::cause
    cause_label_not_in_docs_superseded_order --> E_0003
    cause_response_hours_window_gives_priority(["response-hours window gives priority<br/>11 cases"]):::cause
    cause_response_hours_window_gives_priority --> E_0005
    cause_response_hours_window_gives_priority --> E_0004
    cause_normal_word_maps_to_p2_not_p3(["normal word maps to p2 not p3<br/>1 cases"]):::cause
    cause_normal_word_maps_to_p2_not_p3 --> E_0005
    cause_normal_word_maps_to_p2_not_p3 --> E_0004
    cause_urgent_maps_to_p3_label(["urgent maps to p3 label<br/>1 cases"]):::cause
    cause_urgent_maps_to_p3_label --> E_0005
    cause_urgent_maps_to_p3_label --> E_0004
    cause_label_not_derivable_from_documents(["label not derivable from documents<br/>3 cases"]):::cause
    cause_label_not_derivable_from_documents --> E_0006
    cause_remarks_imply_follow_up(["remarks imply follow-up<br/>2 cases"]):::cause
    cause_remarks_imply_follow_up --> E_0007
    cause_no_service_report_label_equals_estimate(["no service report, label equals estimate<br/>1 cases"]):::cause
    cause_no_service_report_label_equals_estimate --> E_0008
    cause_label_disagrees_with_printed_time_on_site(["label disagrees with printed time on site<br/>1 cases"]):::cause
    cause_label_disagrees_with_printed_time_on_site --> E_0008
    invoices_medium_cause_vendor_code_not_printed_follows_vendor_name(["vendor code not printed, follows vendor name<br/>6 cases"]):::cause
    invoices_medium_cause_vendor_code_not_printed_follows_vendor_name --> invoices_medium_E_0002
    invoices_medium_cause_follows_vendor_name(["follows vendor name<br/>6 cases"]):::cause
    invoices_medium_cause_follows_vendor_name --> invoices_medium_E_0002
    invoices_medium_cause_terms_derived_from_dates(["terms derived from dates<br/>7 cases"]):::cause
    invoices_medium_cause_terms_derived_from_dates --> invoices_medium_E_0002
    invoices_medium_cause_terms_with_no_date_or_text_evidence(["terms with no date or text evidence<br/>3 cases"]):::cause
    invoices_medium_cause_terms_with_no_date_or_text_evidence --> invoices_medium_E_0002
    invoices_medium_cause_printed_terms_disagree_with_label(["printed terms disagree with label<br/>2 cases"]):::cause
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
    invoices_medium_cause_due_date_derived_from_invoice_date_plus_days(["due date derived from invoice date plus days<br/>0 cases"]):::cause
    invoices_medium_cause_due_date_derived_from_invoice_date_plus_days --> invoices_medium_E_0004
    invoices_medium_cause_net_gross_label_swap(["net gross label swap<br/>0 cases"]):::cause
    invoices_medium_cause_net_gross_label_swap --> invoices_medium_E_0005
    wrong_candidate{{"wrong_candidate"}}:::etype
    wrong_candidate --> invoices_medium_cause_net_gross_label_swap
    wrong_candidate --> invoices_medium_cause_label_taken_from_superseded_document
    wrong_candidate --> invoices_medium_cause_label_day_month_swapped
    wrong_candidate --> invoices_medium_cause_prefix_dropped_in_label
    wrong_candidate --> cause_remarks_imply_follow_up
    reading{{"reading"}}:::etype
    reading --> cause_label_disagrees_with_printed_time_on_site
    empty_output{{"empty_output"}}:::etype
    empty_output --> cause_no_service_report_label_equals_estimate
    label_not_in_docs{{"label_not_in_docs"}}:::etype
    label_not_in_docs --> invoices_medium_cause_due_date_derived_from_invoice_date_plus_days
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
    label_not_in_docs --> cause_label_not_derivable_from_documents
    label_not_in_docs --> cause_urgent_maps_to_p3_label
    label_not_in_docs --> cause_normal_word_maps_to_p2_not_p3
    label_not_in_docs --> cause_response_hours_window_gives_priority
    label_not_in_docs --> cause_label_not_in_docs_superseded_order
    label_not_in_docs --> cause_leading_zeros_stripped_in_label
    label_not_in_docs --> cause_tied_to_technician_name
    label_not_in_docs --> cause_id_not_printed_tied_to_technician_name
    label_not_in_docs --> cause_code_derived_from_fault_class
    label_not_in_docs --> cause_maps_from_site_name
    label_not_in_docs --> cause_code_not_printed_maps_from_site_name
    S_E_0002_1[/"mapping: learn_mapping from fault_class, plus a…"/]:::sol
    E_0002 --> S_E_0002_1
    S_E_0002_2[/"mapping: learn_mapping from site_name, plus a ca…"/]:::sol
    E_0002 --> S_E_0002_2
    S_E_0002_3[/"mapping: learn_mapping from technician_name, plu…"/]:::sol
    E_0002 --> S_E_0002_3
    S_E_0003_1[/"keyed rule: Memory rules on site_name for Inverloch…"/]:::sol
    E_0003 --> S_E_0003_1
    S_E_0003_2[/"none: One case (c0028), probably a wrong labe…"/]:::sol
    E_0003 --> S_E_0003_2
    S_E_0004_1[/"rule: Card steps that give P1 when the live c…"/]:::sol
    E_0004 --> S_E_0004_1
    S_E_0004_2[/"none: A one-off in a single case, so there is…"/]:::sol
    E_0004 --> S_E_0004_2
    S_E_0004_3[/"none: A one-off and probably a wrong label, s…"/]:::sol
    E_0004 --> S_E_0004_3
    S_E_0005_1[/"none: No edit. A P2 rule for N>4 would fix ab…"/]:::sol
    E_0005 --> S_E_0005_1
    S_E_0005_2[/"none: Suspect label: nothing in the documents…"/]:::sol
    E_0005 --> S_E_0005_2
    S_E_0005_3[/"none: Suspect misaligned label row: 5 other f…"/]:::sol
    E_0005 --> S_E_0005_3
    S_E_0006_1[/"none: No edit. The labels look wrong or under…"/]:::sol
    E_0006 --> S_E_0006_1
    S_E_0007_1[/"rule: An ordered card procedure: printed line…"/]:::sol
    E_0007 --> S_E_0007_1
    S_E_0008_1[/"none: Only 1 of the 2 no-report cases has a l…"/]:::sol
    E_0008 --> S_E_0008_1
    S_E_0008_2[/"none: A single suspect label contradicted by…"/]:::sol
    E_0008 --> S_E_0008_2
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
    C_0001(("C-0001<br/>senior, opened by the trainer")):::senior
    C_0001 --> E_0005
    C_0002(("C-0002<br/>senior, opened by the trainer")):::senior
    C_0002 --> E_0006
    C_0003(("C-0003<br/>senior, opened by the trainer")):::senior
    C_0003 --> E_0007
    C_0004(("C-0004<br/>senior, opened by the trainer")):::senior
    C_0004 --> E_0008
    v001[("v001")]:::bundle
    E_0001 --> v001
    v002[("v002")]:::bundle
    E_0002 --> v002
    v003[("v003")]:::bundle
    E_0003 --> v003
    v004[("v004")]:::bundle
    E_0004 --> v004
    v005[("v005")]:::bundle
    E_0007 --> v005
    classDef ok fill:#d8f5e9,stroke:#00b894,color:#191919
    classDef no fill:#f3f3f3,stroke:#9a9a9a,color:#191919
    classDef cause fill:#e3effd,stroke:#257de0,color:#191919
    classDef etype fill:#fff3d6,stroke:#f2a600,color:#191919
    classDef sol fill:#fde8de,stroke:#f47230,color:#191919
    classDef senior fill:#fbe6ef,stroke:#ee7fac,color:#191919
    classDef bundle fill:#ffffff,stroke:#666666,color:#191919
```

## Knowledge base

21 items · by kind {'data': 8, 'fixing': 9, 'behaviour': 2, 'generalising': 2} · by status {'candidate': 12, 'unverified': 8, 'retired': 1} · senior operations {'applied': 24}.
0 items were opened by the trainer at least once; 8 were cited as used in a proposal; the trainer found 0 false on this problem.

## Cost

| Role | Calls | Cost | Model time |
| --- | --- | --- | --- |
| extractor | 1508 | $1.88 | 273 min |
| trainer | 56 | $2.45 | 9 min |
| senior | 33 | $2.80 | 9 min |

Total: $7.13 over 1597 model calls.

## Against the hidden truth (synthetic data only; no agent sees this)

- Planted label problems in training and validation: {'corrupt': 100, 'missing_doc': 30, 'unseen_key': 3}.
- Code flagged 115 cells; 85 of them are planted problems (precision 74%, recall 64%; caught by kind {'corrupt': 67, 'missing_doc': 15, 'unseen_key': 3}).
- Of 64 planted wrong labels in training, the shipped bundle reproduces 1 and answers 63 with the true value instead.
- val: 87.2% against the labels (the most an honest bundle could score is 89.4%: the cells whose label is right and can be reached), 93.8% against the truth (ceiling 96.1%: the cells some document can answer). On cells with nothing planted the bundle scores 97.1%. Mapped code: 1.0 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 36, reproduced by the bundle: 0.
- test: 91.9% against the labels (the most an honest bundle could score is 93.7%: the cells whose label is right and can be reached), 97.1% against the truth (ceiling 99.4%: the cells some document can answer). On cells with nothing planted the bundle scores 97.9%. Mapped code: 0.926 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 31, reproduced by the bundle: 1.
- Suspect labels: the senior checked 8 cells blind and 6 were marked; 6 of those are truly wrong labels.
- Share of all labels that differ from the truth: 6.1%.

Accuracy against the truth on the test split, by planted scenario (cells that some document can answer):

| Scenario | Test cells | Right |
| --- | --- | --- |
| conflict | 14 | 100.0% |
| downtime in hours | 20 | 100.0% |
| draft | 24 | 95.8% |
| estimate differs from actual | 22 | 100.0% |
| follow-up from the remark | 22 | 83.3% |
| hours as colon | 12 | 100.0% |
| hours as decimal | 13 | 100.0% |
| hours as h_min | 5 | 100.0% |
| keyed | 6 | 100.0% |
| label corrupt | 31 | 93.5% |
| locale | 60 | 98.3% |
| parts cost not printed | 19 | 100.0% |
| planned differs from actual | 14 | 100.0% |
| priority from response time | 12 | 75.0% |
| total not printed | 20 | 95.0% |
| warranty not printed | 14 | 85.7% |

