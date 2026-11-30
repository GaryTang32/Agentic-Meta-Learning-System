# Run report: `T-pilot-warm`

Problem `workorders` · backend `claude-cli` · extractor `haiku`, trainer `sonnet`, senior `opus` · knowledge base `on` · flow `full` (moves chosen by the trainer, asking the senior on).

Built by `amls report` from the workspace records.

## Accuracy by sealed bundle

| Bundle | Round | Training raw | Training clean | Validation raw | Validation clean | Coverage | Cells that flipped | Spent so far |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v000 | 0 | 50.0% | 50.4% | 48.4% | 49.4% | 98.8% | 6 | $0.26 |
| v001 | 1 | 73.7% | 78.0% | 70.4% | 76.5% | 93.6% | 0 | $1.57 |
| v002 | 2 | 89.2% | 94.2% | 85.4% | 92.4% | 93.3% | 0 | $4.03 |
| v004 | 3 | 91.6% | 97.6% | 89.8% | 98.2% | 92.5% | 23 | $5.75 |
| v004 | 4 | 91.6% | 97.6% | 89.8% | 98.2% | 92.5% | 23 | $6.51 |
| v004 | 5 | 91.6% | 97.6% | 89.8% | 98.2% | 92.5% | 23 | $6.86 |

Locked test split, used 1 time(s): shipped bundle `v004` scores **88.9%** raw; the empty bundle scores 49.6%.

## Round 0

- Noise floor: 6 of 1080 training cells flipped between two runs of the same bundle.
- Label audit: 59.4% of training labels have a path from the documents found by code ({'direct': 477, 'mapped': 97, 'normalised': 68, 'unexplained': 438}).

## Experiments

| ID | Round | Step | Target | KB | Fix types | Predicted fixed | Measured fixed / broken | Gain | Threshold | Verdict | Why |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E-0001 | 1 | bootstrap | all fields | on | rule | 110 | 253 / 0 | +256.0 | 3.5 | accepted after repair | first try gained +214.5 and damaged total_cost -33.0; repair: accepted after repair |
| E-0002 | 1 | fix | site_code, fault_code, technician_id | on | mapping, rule, tool | 100 | 163 / 9 | +153.0 | 2.0 | rejected | first try gained +163.0 and damaged total_cost -2.5; repair: still rejected after repair · target field total_cost lost 10.0 cells (allowed 2.5, noise ±1.0) |
| E-0003 | 2 | fix | site_code, fault_code, technician_id | on | mapping | 150 | 163 / 0 | +163.0 | 2.0 | accepted | after a written rethink · after asking the senior (C-0001) |
| E-0004 | 2 | fix | priority, asset_tag | on | keyed rule, rule | 7 | - | - | - | lint_failed | after asking the senior (C-0002) · keyed rule site_name=Kirkstead Sawmill|asset_tag: contains 2 values that are each the answer to a single train |
| E-0005 | 3 | fix | priority | on | rule | 15 | 22 / 2 | +20.0 | 2.0 | accepted | after a written rethink · after asking the senior (C-0003) |
| E-0006 | 3 | fix | asset_tag | on | keyed rule | 6 | 12 / 0 | +15.0 | 2.4 | accepted | after a written rethink |
| E-0007 | 4 | fix | fault_code | on | - | 0 | - | - | - | no_change | after asking the senior (C-0004) · the trainer proposed no edits |

Totals: {"total": 7, "accepted": 4, "rejected": 1, "lint_failed": 1, "no_change": 1}. Repair turns: 2 offered, 1 accepted afterwards. Rethinks after a failure: 3 required, 3 written, 3 of the proposals that followed passed the gate. Skills the trainer loaded for itself: none. Mean of predicted minus measured fixes: -46.4 cells over 5 scored predictions.

## The trainer's moves

| Round | Step | Move | Fields | Chosen by | Why |
| --- | --- | --- | --- | --- | --- |
| 1 | 0 | bootstrap | - | code | the bundle is empty |
| 1 | 1 | fix | site_code, fault_code, technician_id | trainer | All three fail on every clean cell with the hint label_not_in_docs. The labels look like codes that map from a name printed in the documents |
| 2 | 0 | fix | site_code, fault_code, technician_id | trainer | These three fields are wrong in every clean cell, and the board says the label is not in the documents. E-0002 was rejected only because tot |
| 2 | 1 | fix | priority, asset_tag | trainer | These two fields have the most stable errors left (19 and 11 on clean cells), and all of them are `label_not_in_docs`. That suggests the lab |
| 3 | 0 | fix | priority | trainer | Priority has the most stable errors (19), and E-0004 never tested it because the asset_tag lint failed. I'm fixing it on its own, as the sen |
| 3 | 1 | fix | asset_tag | trainer | asset_tag has the most stable errors left (11 of 40 clean cells), and all of them are labels that are not in the documents. E-0004's keyed r |
| 4 | 0 | fix | fault_code | trainer | fault_code has the most stable errors left (5 on 40 clean cells, all hinted "label_not_in_docs"). That suggests a code convention or mapping |
| 4 | 1 | stop | - | trainer | Training accuracy is 98%. fault_code, the only field with several stable errors (5), was closed after the senior checked it (C-0001), and al |
| 5 | 0 | stop | - | trainer | Remaining errors are label_not_in_docs cells or one-offs, and fault_code is closed after the senior's check, so nothing the bundle can expre |

0 of 9 moves were overruled by code.

## Consultations with the senior

| ID | Round | During | Topic | Rounds | Closed by | Cost | Proposal that followed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C-0001 | 2 | fixing site_code, fault_code, technician_id (round 2) | minority fault_code labels | 1 | the trainer's step ending | $0.27 | E-0003 accepted |
| C-0002 | 2 | fixing priority, asset_tag (round 2) | Normal priority labels | 1 | the trainer's step ending | $0.13 | E-0004 lint_failed |
| C-0003 | 3 | fixing priority (round 3) | priority hours bands and 48h | 1 | the trainer's step ending | $0.17 | E-0005 accepted |
| C-0004 | 4 | fixing fault_code (round 4) | fault_code: no edit, minority labels as noise | 1 | the trainer's step ending | $0.13 | E-0007 no_change |

4 proposals followed a consultation; 2 of them passed the gate. Code removed 0 edit block(s) the senior wrote. Total cost of consultations: $0.69.

## The learning method

- **Notes.** 102 notes, one per error cell: by suggested fix {'mapping': 67, 'none': 9, 'rule': 22, 'tool': 4}; now {'resolved': 89, 'open': 9, 'failed': 4}. Code dropped 0 edit(s) whose notes came from too few cases.
- **Test runs.** 5 small-sample test(s): {'code': 5}.
- **Code's check before the full run.** 6 proposal(s) checked; 2 had a problem (lint 0, evidence bar 0, a field broken on the small test 2) and the trainer had one turn to revise; 1 of those were then accepted by the gate.
- **Extraction plan.** The shipped bundle fills the fields in 1 model call(s) per case.
- **Lessons.** By author and status: {'trainer: failed': 1, 'senior: candidate': 7, 'trainer: candidate': 3}.
- **The senior.** Consultations opened by {'the trainer': 4}; 4 began with its own blind diagnosis; 4 ended with a direction; code escalated 0 time(s), 0 of them without waiting for the trainer to choose the field.

| Consultation | The senior's prediction | Experiment that followed | Verdict | Gain |
| --- | --- | --- | --- | --- |
| C-0001 | I expect at most 3 of the ~10 broken total_cost cases to overlap with cases whose code fields changed. A mapping-only re | E-0003 | accepted | 163.0 |
| C-0002 | At most 2 of the 15 cases fall outside a single pair of N thresholds. | E-0004 | lint_failed | None |
| C-0003 | 11 priority cells fixed and 0 broken. c0004 and c0012 stay wrong. The table shows 0 currently correct cells that conflic | E-0005 | accepted | 20.0 |
| C-0004 | At most 1 of the 5 cases will be explained by a manufacturer split. Expected gain from any fault_code edit: 0 cells. Noi | E-0007 | no_change | None |

Coaching notes now in the trainer's brief: Before you close a field as noise, pull its current errors list and name every cell your explanation covers. A count carried over from an earlier round does not count. · When a cell flips between repeats, open both repeats' transcripts and compare which memory entries were loaded before you file it as run noise. · Your predictions are still about half of what is measured. Compute prediction_fixed as class size × key consistency, then check that number against the size of the class you counted from.

## Asking in place of guessing

Every fix proposal states its doubt, or none. Two decisions go to the senior whatever it states: proposing no edit, and leaving alone a cause that enough cases show. Of 6 fix proposals, 4 stated a doubt and 2 made such a decision; 4 needed the senior in all. 3 of those went to the senior, 2 only after code sent the answer back; 0 could not be asked because the round's allowance was used up. 3 proposal(s) were submitted with a doubt still open. Fields left as they are after the senior checked: fault_code.
4 consultation(s), rounds in each: [1, 1, 1, 1] (limit 3); the longest message was 1993 characters.

## Patterns behind the errors

Every note of the run, counted by code by how the extractor's answer differs from the label. A pattern is the general form; the instances are what was seen. In this run the trainer was shown these rows before each fix and told to write the fix for the pattern, to count several instances together, and to leave a cause that fewer than 2 open cases show.

| Field | Pattern | Cases | Instances seen | Turned right | Still open | Reading of what is open |
| --- | --- | --- | --- | --- | --- | --- |
| fault_code | empty_answer | 24 | - | 19 | 5 | open: 2 cases a fix could turn right |
| site_code | empty_answer | 24 | - | 24 | 0 | all turned right |
| technician_id | empty_answer | 24 | - | 24 | 0 | all turned right |
| priority | characters_differ | 12 | 1→2 ×1, 3→2 ×6, 3→1 ×5 | 11 | 1 | left as labels in doubt |
| asset_tag | another_value | 11 | - | 6 | 5 | open: 4 cases a fix could turn right |
| priority | empty_answer | 7 | - | 5 | 2 | left as labels in doubt |

One-offs at the end of the run, left alone by rule (2): `fault_code` c0057 empty_answer, cause "code derived from fault class"; `fault_code` c0062 empty_answer, cause "superseded card has a different fault class".

## The journey graph

354 nodes and 925 relationships (LadybugDB 0.15.3), rebuilt from the records. The trainer wrote 6 journey entries: 40 solutions and 11 rival explanations, across 30 named causes, with 0 link(s) between causes. Reads of the graph by the trainer during the run: {'shown': 6, 'trace': 1}.

Error type against kind of fix, as the graph holds it for this run (a proposal with two kinds counts for both):

| Error type | Kind of fix | Tried | Accepted | Mean gain of the accepted |
| --- | --- | --- | --- | --- |
| label_not_in_docs | rule | 3 | 1 | +20.0 |
| label_not_in_docs | mapping | 2 | 1 | +163.0 |
| label_not_in_docs | keyed rule | 2 | 1 | +15.0 |
| label_not_in_docs | tool | 1 | 0 |  |
| label_not_in_docs | no edit proposed | 1 | 0 |  |

The journey as a graph: error types, the causes named under them, the experiments that addressed each cause, the solutions proposed, consultations and the bundle versions produced.

```mermaid
flowchart LR
    E_0001["E-0001 · bootstrap<br/>accepted +256.0"]:::ok
    E_0002["E-0002 · fix<br/>rejected +153.0"]:::no
    E_0003["E-0003 · fix<br/>accepted +163.0"]:::ok
    E_0004["E-0004 · fix<br/>lint_failed "]:::no
    E_0005["E-0005 · fix<br/>accepted +20.0"]:::ok
    E_0006["E-0006 · fix<br/>accepted +15.0"]:::ok
    E_0007["E-0007 · fix<br/>no_change "]:::no
    invoices_medium_E_0001["invoices-medium/E-0001 · bootstrap<br/>accepted +249.0"]:::ok
    invoices_medium_E_0002["invoices-medium/E-0002 · fix<br/>accepted +64.0"]:::ok
    invoices_medium_E_0003["invoices-medium/E-0003 · fix<br/>accepted +7.0"]:::ok
    invoices_medium_E_0004["invoices-medium/E-0004 · fix<br/>rejected +3.0"]:::no
    invoices_medium_E_0005["invoices-medium/E-0005 · fix<br/>no_change "]:::no
    invoices_medium_E_0006["invoices-medium/E-0006 · fix<br/>no_change "]:::no
    invoices_medium_E_0007["invoices-medium/E-0007 · fix<br/>no_change "]:::no
    cause_site_code_not_printed_derived_from_site_name(["site code not printed, derived from site name<br/>24 cases"]):::cause
    cause_site_code_not_printed_derived_from_site_name --> E_0003
    cause_site_code_not_printed_derived_from_site_name --> E_0002
    cause_code_derived_from_fault_class(["code derived from fault class<br/>18 cases"]):::cause
    cause_code_derived_from_fault_class --> E_0003
    cause_code_derived_from_fault_class --> E_0002
    cause_lubrication_class_maps_to_two_codes(["lubrication class maps to two codes<br/>3 cases"]):::cause
    cause_lubrication_class_maps_to_two_codes --> E_0007
    cause_lubrication_class_maps_to_two_codes --> E_0003
    cause_lubrication_class_maps_to_two_codes --> E_0002
    cause_id_not_printed_maps_from_technician_name(["id not printed, maps from technician name<br/>6 cases"]):::cause
    cause_id_not_printed_maps_from_technician_name --> E_0002
    cause_maps_from_technician_name(["maps from technician name<br/>18 cases"]):::cause
    cause_maps_from_technician_name --> E_0003
    cause_maps_from_technician_name --> E_0002
    cause_superseded_card_has_a_different_fault_class(["superseded card has a different fault class<br/>2 cases"]):::cause
    cause_superseded_card_has_a_different_fault_class --> E_0007
    cause_label_disagrees_with_fault_class(["label disagrees with fault class<br/>1 cases"]):::cause
    cause_label_disagrees_with_fault_class --> E_0007
    cause_normal_priority_no_mapping(["normal priority no mapping<br/>7 cases"]):::cause
    cause_normal_priority_no_mapping --> E_0005
    cause_normal_priority_no_mapping --> E_0004
    cause_urgent_not_always_p1(["urgent not always p1<br/>1 cases"]):::cause
    cause_urgent_not_always_p1 --> E_0005
    cause_urgent_not_always_p1 --> E_0004
    cause_response_hours_label_p2(["response hours label p2<br/>11 cases"]):::cause
    cause_response_hours_label_p2 --> E_0005
    cause_response_hours_label_p2 --> E_0004
    cause_leading_zeros_kept(["leading zeros kept<br/>10 cases"]):::cause
    cause_leading_zeros_kept --> E_0006
    cause_leading_zeros_kept --> E_0004
    cause_label_not_derivable(["label not derivable<br/>1 cases"]):::cause
    cause_label_not_derivable --> E_0006
    cause_label_not_derivable --> E_0004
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
    label_not_in_docs --> cause_label_not_derivable
    label_not_in_docs --> cause_leading_zeros_kept
    label_not_in_docs --> cause_response_hours_label_p2
    label_not_in_docs --> cause_urgent_not_always_p1
    label_not_in_docs --> cause_normal_priority_no_mapping
    label_not_in_docs --> cause_label_disagrees_with_fault_class
    label_not_in_docs --> cause_superseded_card_has_a_different_fault_class
    label_not_in_docs --> cause_maps_from_technician_name
    label_not_in_docs --> cause_id_not_printed_maps_from_technician_name
    label_not_in_docs --> cause_lubrication_class_maps_to_two_codes
    label_not_in_docs --> cause_code_derived_from_fault_class
    label_not_in_docs --> cause_site_code_not_printed_derived_from_site_name
    S_E_0002_1[/"mapping: learn_mapping from site_name to site_co…"/]:::sol
    E_0002 --> S_E_0002_1
    S_E_0002_2[/"mapping: learn_mapping from fault_class to fault…"/]:::sol
    E_0002 --> S_E_0002_2
    S_E_0002_3[/"mapping: learn_mapping from technician_name to t…"/]:::sol
    E_0002 --> S_E_0002_3
    S_E_0002_4[/"none: It is a single case and probably a nois…"/]:::sol
    E_0002 --> S_E_0002_4
    S_E_0003_1[/"mapping: learn_mapping site_name to site_code."/]:::sol
    E_0003 --> S_E_0003_1
    S_E_0003_2[/"mapping: learn_mapping fault_class to fault_code."/]:::sol
    E_0003 --> S_E_0003_2
    S_E_0003_3[/"mapping: learn_mapping technician_name to techni…"/]:::sol
    E_0003 --> S_E_0003_3
    S_E_0003_4[/"none: Suspect labels, each another class's ma…"/]:::sol
    E_0003 --> S_E_0003_4
    S_E_0004_1[/"keyed rule: Keyed rules for Kirkstead Sawmill and I…"/]:::sol
    E_0004 --> S_E_0004_1
    S_E_0004_2[/"rule: An hours-banded step 3 in the priority…"/]:::sol
    E_0004 --> S_E_0004_2
    S_E_0004_3[/"none: Estimated labour, downtime and fault_cl…"/]:::sol
    E_0004 --> S_E_0004_3
    S_E_0004_4[/"none: A single case, so it is a one-off."/]:::sol
    E_0004 --> S_E_0004_4
    S_E_0004_5[/"none: A single case, so it is a one-off."/]:::sol
    E_0004 --> S_E_0004_5
    S_E_0005_1[/"rule: Hours bands in the card, used only when…"/]:::sol
    E_0005 --> S_E_0005_1
    S_E_0005_2[/"rule: Normal gives P3."/]:::sol
    E_0005 --> S_E_0005_2
    S_E_0005_3[/"none: One-off; the label is suspect."/]:::sol
    E_0005 --> S_E_0005_3
    S_E_0006_1[/"keyed rule: A keyed rule at Kirkstead Sawmill and I…"/]:::sol
    E_0006 --> S_E_0006_1
    S_E_0006_2[/"none: A one-off in a single case; the label m…"/]:::sol
    E_0006 --> S_E_0006_2
    S_E_0007_1[/"none: No edit. The labels look wrong, and a r…"/]:::sol
    E_0007 --> S_E_0007_1
    S_E_0007_2[/"none: The manufacturer crosstab shows no hidd…"/]:::sol
    E_0007 --> S_E_0007_2
    S_E_0007_3[/"none: Only 2 cases show it and the label fits…"/]:::sol
    E_0007 --> S_E_0007_3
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
    C_0001 --> E_0003
    C_0002(("C-0002<br/>senior, opened by the trainer")):::senior
    C_0002 --> E_0004
    C_0003(("C-0003<br/>senior, opened by the trainer")):::senior
    C_0003 --> E_0005
    C_0004(("C-0004<br/>senior, opened by the trainer")):::senior
    C_0004 --> E_0007
    v001[("v001")]:::bundle
    E_0001 --> v001
    v002[("v002")]:::bundle
    E_0003 --> v002
    v003[("v003")]:::bundle
    E_0005 --> v003
    v004[("v004")]:::bundle
    E_0006 --> v004
    classDef ok fill:#d8f5e9,stroke:#00b894,color:#191919
    classDef no fill:#f3f3f3,stroke:#9a9a9a,color:#191919
    classDef cause fill:#e3effd,stroke:#257de0,color:#191919
    classDef etype fill:#fff3d6,stroke:#f2a600,color:#191919
    classDef sol fill:#fde8de,stroke:#f47230,color:#191919
    classDef senior fill:#fbe6ef,stroke:#ee7fac,color:#191919
    classDef bundle fill:#ffffff,stroke:#666666,color:#191919
```

## Knowledge base

22 items · by kind {'data': 7, 'fixing': 11, 'behaviour': 3, 'generalising': 1} · by status {'candidate': 12, 'unverified': 9, 'failed': 1} · senior operations {'applied': 22}.
0 items were opened by the trainer at least once; 6 were cited as used in a proposal; the trainer found 0 false on this problem.

## Cost

| Role | Calls | Cost | Model time |
| --- | --- | --- | --- |
| extractor | 1508 | $1.98 | 283 min |
| trainer | 55 | $2.68 | 11 min |
| senior | 23 | $2.43 | 8 min |

Total: $7.09 over 1586 model calls.

## Against the hidden truth (synthetic data only; no agent sees this)

- Planted label problems in training and validation: {'corrupt': 98, 'unseen_key': 3, 'missing_doc': 12}.
- Code flagged 121 cells; 91 of them are planted problems (precision 75%, recall 80%; caught by kind {'corrupt': 79, 'unseen_key': 3, 'missing_doc': 9}).
- Of 54 planted wrong labels in training, the shipped bundle reproduces 1 and answers 52 with the true value instead.
- val: 89.8% against the labels (the most an honest bundle could score is 91.3%: the cells whose label is right and can be reached), 97.8% against the truth (ceiling 99.4%: the cells some document can answer). On cells with nothing planted the bundle scores 98.4%. Mapped code: 1.0 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 44, reproduced by the bundle: 0.
- test: 88.9% against the labels (the most an honest bundle could score is 91.1%: the cells whose label is right and can be reached), 94.6% against the truth (ceiling 97.2%: the cells some document can answer). On cells with nothing planted the bundle scores 97.2%. Mapped code: 0.975 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 33, reproduced by the bundle: 0.
- Suspect labels: the senior checked 9 cells blind and 4 were marked; 4 of those are truly wrong labels.
- Share of all labels that differ from the truth: 6.1%.

Accuracy against the truth on the test split, by planted scenario (cells that some document can answer):

| Scenario | Test cells | Right |
| --- | --- | --- |
| conflict | 10 | 90.0% |
| downtime in hours | 23 | 100.0% |
| draft | 12 | 100.0% |
| estimate differs from actual | 16 | 100.0% |
| follow-up from the remark | 18 | 98.2% |
| hours as colon | 8 | 100.0% |
| hours as decimal | 9 | 100.0% |
| hours as h_min | 11 | 100.0% |
| keyed | 8 | 58.3% |
| label corrupt | 33 | 92.9% |
| locale | 46 | 87.0% |
| parts cost not printed | 18 | 100.0% |
| planned differs from actual | 16 | 87.5% |
| priority from response time | 17 | 98.0% |
| report missing | 24 | 100.0% |
| total not printed | 14 | 95.2% |
| warranty not printed | 15 | 80.0% |

