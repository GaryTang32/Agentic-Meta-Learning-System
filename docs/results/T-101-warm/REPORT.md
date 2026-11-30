# Run report: `T-101-warm`

Problem `workorders` · backend `claude-cli` · extractor `haiku`, trainer `sonnet`, senior `opus` · knowledge base `on` · flow `full` (moves chosen by the trainer, asking the senior on).

Built by `amls report` from the workspace records.

## Accuracy by sealed bundle

| Bundle | Round | Training raw | Training clean | Validation raw | Validation clean | Coverage | Cells that flipped | Spent so far |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v000 | 0 | 49.1% | 49.7% | 50.0% | 50.6% | 98.8% | 11 | $0.27 |
| v002 | 1 | 82.4% | 88.1% | 83.6% | 91.0% | 92.5% | 5 | $1.09 |
| v004 | 2 | 87.7% | 93.8% | 90.2% | 98.8% | 92.3% | 4 | $2.82 |
| v006 | 3 | 89.9% | 96.9% | 92.0% | 99.0% | 92.4% | 2 | $4.62 |
| v006 | 4 | 89.9% | 96.9% | 92.0% | 99.0% | 92.4% | 2 | $6.58 |
| v006 | 5 | 89.9% | 96.9% | 92.0% | 99.0% | 92.4% | 2 | $7.72 |

Locked test split, used 2 time(s): shipped bundle `v006` scores **89.0%** raw; the empty bundle scores 49.9%.

## Round 0

- Noise floor: 11 of 1080 training cells flipped between two runs of the same bundle.
- Label audit: 62.8% of training labels have a path from the documents found by code ({'direct': 471, 'mapped': 146, 'normalised': 61, 'unexplained': 402}).

## Experiments

| ID | Round | Step | Target | KB | Fix types | Predicted fixed | Measured fixed / broken | Gain | Threshold | Verdict | Why |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E-0001 | 1 | bootstrap | all fields | on | rule | 100 | 186 / 3 | +189.5 | 4.7 | accepted |  |
| E-0002 | 1 | fix | site_code, fault_code, technician_id | on | mapping, rule | 30 | 166 / 1 | +166.0 | 2.0 | accepted |  |
| E-0003 | 2 | fix | priority, asset_tag | on | rule | 10 | 32 / 0 | +32.5 | 2.0 | accepted |  |
| E-0004 | 2 | fix | labour_hours | on | rule | 12 | 26 / 2 | +24.0 | 2.0 | accepted | after asking the senior (C-0001) |
| E-0005 | 3 | fix | asset_tag | on | keyed rule, rule | 18 | 20 / 0 | +20.5 | 2.0 | accepted |  |
| E-0006 | 3 | fix | follow_up | on | rule | 3 | 4 / 0 | +4.5 | 2.0 | accepted | after asking the senior (C-0002) |
| E-0007 | 4 | fix | completed_date | on | rule | 2 | 2 / 0 | +2.0 | 2.4 | rejected | after asking the senior (C-0003) · target gain +2.0 cells is below the threshold 2.4 (noise ±1.2 cells) |
| E-0008 | 4 | fix | priority | on | - | 0 | - | - | - | no_change | after asking the senior (C-0004) · the trainer proposed no edits |
| E-0009 | 5 | fix | completed_date | on | - | 0 | - | - | - | no_change | after a written rethink · after asking the senior (C-0005) · the trainer proposed no edits |

Totals: {"total": 9, "accepted": 6, "rejected": 1, "no_change": 2}. Repair turns: 0 offered, 0 accepted afterwards. Rethinks after a failure: 1 required, 1 written, 0 of the proposals that followed passed the gate. Skills the trainer loaded for itself: none. Mean of predicted minus measured fixes: -37.29 cells over 7 scored predictions.

## The trainer's moves

| Round | Step | Move | Fields | Chosen by | Why |
| --- | --- | --- | --- | --- | --- |
| 1 | 0 | bootstrap | - | code | the bundle is empty |
| 1 | 1 | fix | site_code, fault_code, technician_id | trainer | These three fields are wrong on every clean cell, and the board marks their labels as not in the documents. They look like codes that map fr |
| 2 | 0 | fix | priority, asset_tag | trainer | Priority (26 stable errors) and asset_tag (15) are the largest open groups, and both are flagged label_not_in_docs. That points to a keyed m |
| 2 | 1 | fix | labour_hours | trainer | labour_hours has the most stable errors (20 of 40 clean cells) and no proposal yet. Its errors split between choosing the wrong candidate (7 |
| 3 | 0 | fix | asset_tag | trainer | asset_tag has the most stable errors (22 of 60), all hinted as label_not_in_docs. Under the senior's coaching, I will search the documents f |
| 3 | 1 | fix | follow_up | trainer | follow_up has the most stable errors on the board (8 of 40 clean cells) and has never had a proposal. completed_date and priority have fewer |
| 4 | 0 | fix | completed_date | trainer | completed_date has the most visible stable errors (7, with 9 on the full count), and no proposal has been made for it yet. The planned-date  |
| 4 | 1 | fix | priority | trainer | Priority has the most stable errors left (5 visible on 40 clean cells, 12 of 60 overall). It has had only one accepted proposal. I'll open t |
| 5 | 0 | fix | completed_date | trainer | completed_date has the most open errors (7 stable). E-0007 fixed 2 cells with 0 broken but fell just below the 2.4 threshold. I will rebuild |
| 5 | 1 | stop | - | trainer | The two fields with real errors, priority and completed_date, are closed after the senior's checks (C-0004, C-0003). Their remaining errors  |

0 of 10 moves were overruled by code.

## Consultations with the senior

| ID | Round | During | Topic | Rounds | Closed by | Cost | Proposal that followed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C-0001 | 2 | fixing labour_hours (round 2) | labour_hours unsupported labels | 1 | the trainer's step ending | $0.11 | E-0004 accepted |
| C-0002 | 3 | fixing follow_up (round 3) | follow_up YES labels with no support | 2 | the trainer's step ending | $0.36 | E-0006 accepted |
| C-0003 | 4 | fixing completed_date (round 4) | slash dates and suspect labels | 1 | the trainer's step ending | $0.17 | E-0007 rejected |
| C-0004 | 4 | fixing priority (round 4) | priority Normal to P3 labels | 1 | the trainer's step ending | $0.11 | E-0008 no_change |
| C-0005 | 5 | fixing completed_date (round 5) | completed_date slash rule below the evidence bar | 1 | the trainer's step ending | $0.31 | E-0009 no_change |

5 proposals followed a consultation; 2 of them passed the gate. Code removed 0 edit block(s) the senior wrote. Total cost of consultations: $1.06.

## The learning method

- **Notes.** 96 notes, one per error cell: by suggested fix {'mapping': 40, 'memory': 6, 'none': 18, 'tool': 11, 'rule': 21}; now {'resolved': 70, 'open': 22, 'failed': 4}. Code dropped 0 edit(s) whose notes came from too few cases.
- **Test runs.** 4 small-sample test(s): {'code': 4}.
- **Code's check before the full run.** 6 proposal(s) checked; 2 had a problem (lint 1, evidence bar 0, a field broken on the small test 1) and the trainer had one turn to revise; 2 of those were then accepted by the gate.
- **Extraction plan.** The shipped bundle fills the fields in 1 model call(s) per case.
- **Lessons.** By author and status: {'trainer: retired': 2, 'senior: candidate': 3, 'trainer: candidate': 4}.
- **The senior.** Consultations opened by {'the trainer': 5}; 5 began with its own blind diagnosis; 5 ended with a direction; code escalated 0 time(s), 0 of them without waiting for the trainer to choose the field.

| Consultation | The senior's prediction | Experiment that followed | Verdict | Gain |
| --- | --- | --- | --- | --- |
| C-0001 | Service-report cases among those you can see: about 60% have a label equal to Time on site. Net gain of the rule as writ | E-0004 | accepted | 24.0 |
| C-0002 | I put 60% on this: at least 75% of the cases containing these remarks are labelled NO, so the 5 YES cells are noise. The | E-0006 | accepted | 4.5 |
| C-0003 | completed_date: 2 fixed (c0071, c0072), 0 broken; other date fields 0 broken. | E-0007 | rejected | 2.0 |
| C-0004 | Normal is labelled P2 in about 85% of training cases. No threshold meets the bar. Expected edit gain: 0 cells. | E-0008 | no_change | None |
| C-0005 | P appears in at most 2 cases, so the field closes with no edit and a gain of 0. | E-0009 | no_change | None |

Coaching notes now in the trainer's brief: For an edit that touches every case of a field, count all the matching error cases before you write prediction_fixed. Your broad-edit predictions have undershot by 2 to 5 times, while your narrow ones were accurate. · When every field's reachable errors are at or below the gate threshold, stop and say so in one line. Do not open another no-change experiment. · Before you close a field as noise, check whether its errors all lean the same way, for example all one level off. A shared direction is a pattern to test, not noise.

## Asking in place of guessing

Every fix proposal states its doubt, or none. Two decisions go to the senior whatever it states: proposing no edit, and leaving alone a cause that enough cases show. Of 8 fix proposals, 4 stated a doubt and 1 made such a decision; 4 needed the senior in all. 4 of those went to the senior, 1 only after code sent the answer back; 0 could not be asked because the round's allowance was used up. 3 proposal(s) were submitted with a doubt still open. Fields left as they are after the senior checked: completed_date, priority.
5 consultation(s), rounds in each: [1, 2, 1, 1, 1] (limit 3); the longest message was 1993 characters.

## Patterns behind the errors

Every note of the run, counted by code by how the extractor's answer differs from the label. A pattern is the general form; the instances are what was seen. In this run the trainer was shown these rows before each fix and told to write the fix for the pattern, to count several instances together, and to leave a cause that fewer than 2 open cases show.

| Field | Pattern | Cases | Instances seen | Turned right | Still open | Reading of what is open |
| --- | --- | --- | --- | --- | --- | --- |
| asset_tag | another_value | 15 | - | 14 | 1 | left as labels in doubt |
| fault_code | empty_answer | 12 | - | 11 | 1 | one-off: 1 case, left alone |
| labour_hours | number_differs | 12 | - | 9 | 3 | left as labels in doubt |
| site_code | empty_answer | 12 | - | 12 | 0 | all turned right |
| technician_id | empty_answer | 12 | - | 12 | 0 | all turned right |
| priority | empty_answer | 10 | - | 10 | 0 | all turned right |
| follow_up | another_value | 8 | - | 2 | 6 | left as labels in doubt |
| completed_date | empty_answer | 5 | - | 0 | 5 | open: 2 cases a fix could turn right |
| priority | characters_differ | 5 | 2→3 ×5 | 0 | 5 | open: 3 cases a fix could turn right (2→3) |
| completed_date | date_differs | 2 | +4 days ×1, +54 days ×1 | 0 | 2 | left as labels in doubt |

One-offs at the end of the run, left alone by rule (1): `fault_code` c0027 empty_answer, cause "code derived from fault text".

## The journey graph

362 nodes and 947 relationships (LadybugDB 0.15.3), rebuilt from the records. The trainer wrote 8 journey entries: 41 solutions and 12 rival explanations, across 37 named causes, with 0 link(s) between causes. Reads of the graph by the trainer during the run: {'shown': 8}.

Error type against kind of fix, as the graph holds it for this run (a proposal with two kinds counts for both):

| Error type | Kind of fix | Tried | Accepted | Mean gain of the accepted |
| --- | --- | --- | --- | --- |
| label_not_in_docs | rule | 6 | 5 | +49.5 |
| label_not_in_docs | mapping | 1 | 1 | +166.0 |
| label_not_in_docs | keyed rule | 1 | 1 | +20.5 |
| label_not_in_docs | no edit proposed | 2 | 0 |  |
| reading | rule | 1 | 1 | +4.5 |
| wrong_candidate | rule | 2 | 2 | +14.2 |

The journey as a graph: error types, the causes named under them, the experiments that addressed each cause, the solutions proposed, consultations and the bundle versions produced.

```mermaid
flowchart LR
    E_0001["E-0001 · bootstrap<br/>accepted +189.5"]:::ok
    E_0002["E-0002 · fix<br/>accepted +166.0"]:::ok
    E_0003["E-0003 · fix<br/>accepted +32.5"]:::ok
    E_0004["E-0004 · fix<br/>accepted +24.0"]:::ok
    E_0005["E-0005 · fix<br/>accepted +20.5"]:::ok
    E_0006["E-0006 · fix<br/>accepted +4.5"]:::ok
    E_0007["E-0007 · fix<br/>rejected +2.0"]:::no
    E_0008["E-0008 · fix<br/>no_change "]:::no
    E_0009["E-0009 · fix<br/>no_change "]:::no
    invoices_medium_E_0001["invoices-medium/E-0001 · bootstrap<br/>accepted +249.0"]:::ok
    invoices_medium_E_0002["invoices-medium/E-0002 · fix<br/>accepted +64.0"]:::ok
    invoices_medium_E_0003["invoices-medium/E-0003 · fix<br/>accepted +7.0"]:::ok
    invoices_medium_E_0004["invoices-medium/E-0004 · fix<br/>rejected +3.0"]:::no
    invoices_medium_E_0005["invoices-medium/E-0005 · fix<br/>no_change "]:::no
    cause_site_name_maps_to_code(["site name maps to code<br/>12 cases"]):::cause
    cause_site_name_maps_to_code --> E_0002
    cause_code_derived_from_fault_text(["code derived from fault text<br/>12 cases"]):::cause
    cause_code_derived_from_fault_text --> E_0002
    cause_id_is_not_printed_keyed_by_technician_name(["id is not printed, keyed by technician name<br/>12 cases"]):::cause
    cause_id_is_not_printed_keyed_by_technician_name --> E_0002
    cause_word_priority_not_mapped(["word priority not mapped<br/>7 cases"]):::cause
    cause_word_priority_not_mapped --> E_0003
    cause_response_hours_not_mapped(["response hours not mapped<br/>3 cases"]):::cause
    cause_response_hours_not_mapped --> E_0003
    cause_normal_word_label_mismatch(["normal word label mismatch<br/>5 cases"]):::cause
    cause_normal_word_label_mismatch --> E_0008
    cause_normal_word_label_mismatch --> E_0003
    cause_leading_zeros_stripped(["leading zeros stripped<br/>14 cases"]):::cause
    cause_leading_zeros_stripped --> E_0005
    cause_leading_zeros_stripped --> E_0003
    cause_label_unrelated_to_documents(["label unrelated to documents<br/>1 cases"]):::cause
    cause_label_unrelated_to_documents --> E_0005
    cause_label_unrelated_to_documents --> E_0003
    cause_time_on_site_is_the_label(["time on site is the label<br/>9 cases"]):::cause
    cause_time_on_site_is_the_label --> E_0004
    cause_no_service_report_label_differs_from_estimate(["no service report, label differs from estimate<br/>2 cases"]):::cause
    cause_no_service_report_label_differs_from_estimate --> E_0004
    cause_label_unsupported_by_documents(["label unsupported by documents<br/>1 cases"]):::cause
    cause_label_unsupported_by_documents --> E_0004
    cause_unsupported_yes_label(["unsupported yes label<br/>5 cases"]):::cause
    cause_unsupported_yes_label --> E_0006
    cause_future_work_remark_read_as_no(["future-work remark read as no<br/>2 cases"]):::cause
    cause_future_work_remark_read_as_no --> E_0006
    cause_ticked_box_labelled_no(["ticked box labelled no<br/>1 cases"]):::cause
    cause_ticked_box_labelled_no --> E_0006
    cause_label_not_derivable(["label not derivable<br/>2 cases"]):::cause
    cause_label_not_derivable --> E_0009
    cause_label_not_derivable --> E_0007
    cause_no_report_label_equals_planned_date(["no report, label equals planned date<br/>1 cases"]):::cause
    cause_no_report_label_equals_planned_date --> E_0009
    cause_slash_dates_month_first(["slash dates month-first<br/>2 cases"]):::cause
    cause_slash_dates_month_first --> E_0009
    cause_slash_dates_month_first --> E_0007
    cause_no_report_label_equals_raised_date(["no report, label equals raised date<br/>1 cases"]):::cause
    cause_no_report_label_equals_raised_date --> E_0007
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
    invoices_medium_cause_label_not_derivable --> invoices_medium_E_0004
    invoices_medium_cause_label_day_month_swapped(["label day/month swapped<br/>5 cases"]):::cause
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
    wrong_candidate --> cause_future_work_remark_read_as_no
    wrong_candidate --> cause_unsupported_yes_label
    reading{{"reading"}}:::etype
    reading --> cause_ticked_box_labelled_no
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
    label_not_in_docs --> cause_no_report_label_equals_raised_date
    label_not_in_docs --> cause_slash_dates_month_first
    label_not_in_docs --> cause_no_report_label_equals_planned_date
    label_not_in_docs --> cause_label_not_derivable
    label_not_in_docs --> cause_future_work_remark_read_as_no
    label_not_in_docs --> cause_unsupported_yes_label
    label_not_in_docs --> cause_label_unsupported_by_documents
    label_not_in_docs --> cause_no_service_report_label_differs_from_estimate
    label_not_in_docs --> cause_time_on_site_is_the_label
    label_not_in_docs --> cause_label_unrelated_to_documents
    label_not_in_docs --> cause_leading_zeros_stripped
    label_not_in_docs --> cause_normal_word_label_mismatch
    label_not_in_docs --> cause_response_hours_not_mapped
    label_not_in_docs --> cause_word_priority_not_mapped
    label_not_in_docs --> cause_id_is_not_printed_keyed_by_technician_name
    label_not_in_docs --> cause_code_derived_from_fault_text
    label_not_in_docs --> cause_site_name_maps_to_code
    S_E_0002_1[/"mapping: learn_mapping from site_name to site_co…"/]:::sol
    E_0002 --> S_E_0002_1
    S_E_0002_2[/"mapping: learn_mapping from technician_name to t…"/]:::sol
    E_0002 --> S_E_0002_2
    S_E_0002_3[/"mapping: learn_mapping from fault_class to fault…"/]:::sol
    E_0002 --> S_E_0002_3
    S_E_0003_1[/"rule: Add Urgent as P1 and High as P2, and ig…"/]:::sol
    E_0003 --> S_E_0003_1
    S_E_0003_2[/"rule: Map response hours as ranges: up to 4 i…"/]:::sol
    E_0003 --> S_E_0003_2
    S_E_0003_3[/"none: Labels are mixed, so a global strip bre…"/]:::sol
    E_0003 --> S_E_0003_3
    S_E_0003_4[/"none: Only 2 cases, with no visible separator…"/]:::sol
    E_0003 --> S_E_0003_4
    S_E_0003_5[/"none: A single case. The label is not derivab…"/]:::sol
    E_0003 --> S_E_0003_5
    S_E_0004_1[/"rule: Make Time on site from the service repo…"/]:::sol
    E_0004 --> S_E_0004_1
    S_E_0004_2[/"none: Only two cases show it, and the fault_c…"/]:::sol
    E_0004 --> S_E_0004_2
    S_E_0004_3[/"none: A single case, and the label looks wron…"/]:::sol
    E_0004 --> S_E_0004_3
    S_E_0005_1[/"keyed rule: Two site-keyed memory rules to strip le…"/]:::sol
    E_0005 --> S_E_0005_1
    S_E_0005_2[/"none: A single case, so a one-off and probabl…"/]:::sol
    E_0005 --> S_E_0005_2
    S_E_0006_1[/"rule: Card step: with no checkbox, a remark p…"/]:::sol
    E_0006 --> S_E_0006_1
    S_E_0006_2[/"none: The two remarks are 64% NO and no key s…"/]:::sol
    E_0006 --> S_E_0006_2
    S_E_0006_3[/"none: A single case, so the label is suspect."/]:::sol
    E_0006 --> S_E_0006_3
    S_E_0007_1[/"rule: The card says NN/NN/YYYY is MM/DD/YYYY…"/]:::sol
    E_0007 --> S_E_0007_1
    S_E_0007_2[/"none: No consistent key: a no-report rule mat…"/]:::sol
    E_0007 --> S_E_0007_2
    S_E_0008_1[/"none: No edit: no key found and the Normal sp…"/]:::sol
    E_0008 --> S_E_0008_1
    S_E_0009_1[/"none: Deferred: 2 cases are below the bar, an…"/]:::sol
    E_0009 --> S_E_0009_1
    S_E_0009_2[/"none: Probable label noise."/]:::sol
    E_0009 --> S_E_0009_2
    S_E_0009_3[/"none: No consistent key across 3 cases."/]:::sol
    E_0009 --> S_E_0009_3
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
    C_0001(("C-0001<br/>senior, opened by the trainer")):::senior
    C_0001 --> E_0004
    C_0002(("C-0002<br/>senior, opened by the trainer")):::senior
    C_0002 --> E_0006
    C_0003(("C-0003<br/>senior, opened by the trainer")):::senior
    C_0003 --> E_0007
    C_0004(("C-0004<br/>senior, opened by the trainer")):::senior
    C_0004 --> E_0008
    C_0005(("C-0005<br/>senior, opened by the trainer")):::senior
    C_0005 --> E_0009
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
    v006[("v006")]:::bundle
    E_0006 --> v006
    classDef ok fill:#d8f5e9,stroke:#00b894,color:#191919
    classDef no fill:#f3f3f3,stroke:#9a9a9a,color:#191919
    classDef cause fill:#e3effd,stroke:#257de0,color:#191919
    classDef etype fill:#fff3d6,stroke:#f2a600,color:#191919
    classDef sol fill:#fde8de,stroke:#f47230,color:#191919
    classDef senior fill:#fbe6ef,stroke:#ee7fac,color:#191919
    classDef bundle fill:#ffffff,stroke:#666666,color:#191919
```

## Knowledge base

20 items · by kind {'data': 7, 'fixing': 11, 'behaviour': 1, 'generalising': 1} · by status {'candidate': 10, 'unverified': 8, 'retired': 2} · senior operations {'applied': 29, 'rejected by code': 1}.
1 items were opened by the trainer at least once; 7 were cited as used in a proposal; the trainer found 0 false on this problem.

## Cost

| Role | Calls | Cost | Model time |
| --- | --- | --- | --- |
| extractor | 1748 | $2.27 | 332 min |
| trainer | 66 | $3.10 | 12 min |
| senior | 33 | $2.81 | 10 min |

Total: $8.17 over 1847 model calls.

## Against the hidden truth (synthetic data only; no agent sees this)

- Planted label problems in training and validation: {'corrupt': 89, 'missing_doc': 30, 'unseen_key': 3}.
- Code flagged 123 cells; 96 of them are planted problems (precision 78%, recall 79%; caught by kind {'corrupt': 70, 'missing_doc': 23, 'unseen_key': 3}).
- Of 64 planted wrong labels in training, the shipped bundle reproduces 2 and answers 62 with the true value instead.
- val: 92.0% against the labels (the most an honest bundle could score is 93.7%: the cells whose label is right and can be reached), 96.5% against the truth (ceiling 98.3%: the cells some document can answer). On cells with nothing planted the bundle scores 98.0%. Mapped code: 1.0 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 25, reproduced by the bundle: 0.
- test: 89.0% against the labels (the most an honest bundle could score is 90.9%: the cells whose label is right and can be reached), 95.7% against the truth (ceiling 98.3%: the cells some document can answer). On cells with nothing planted the bundle scores 97.3%. Mapped code: 1.0 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 40, reproduced by the bundle: 2.
- Suspect labels: the senior checked 17 cells blind and 10 were marked; 7 of those are truly wrong labels.
- Share of all labels that differ from the truth: 6.0%.

Accuracy against the truth on the test split, by planted scenario (cells that some document can answer):

| Scenario | Test cells | Right |
| --- | --- | --- |
| conflict | 8 | 100.0% |
| downtime in hours | 21 | 100.0% |
| draft | 6 | 100.0% |
| estimate differs from actual | 20 | 100.0% |
| follow-up from the remark | 19 | 100.0% |
| hours as colon | 6 | 100.0% |
| hours as decimal | 13 | 100.0% |
| hours as h_min | 10 | 100.0% |
| keyed | 8 | 100.0% |
| label corrupt | 40 | 95.0% |
| locale | 41 | 97.6% |
| parts cost not printed | 20 | 100.0% |
| planned differs from actual | 16 | 100.0% |
| priority from response time | 16 | 100.0% |
| report missing | 12 | 75.0% |
| total not printed | 16 | 85.4% |
| warranty not printed | 10 | 20.0% |

