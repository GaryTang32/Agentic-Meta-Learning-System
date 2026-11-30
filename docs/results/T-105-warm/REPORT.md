# Run report: `T-105-warm`

Problem `workorders` · backend `claude-cli` · extractor `haiku`, trainer `sonnet`, senior `opus` · knowledge base `on` · flow `full` (moves chosen by the trainer, asking the senior on).

Built by `amls report` from the workspace records.

## Accuracy by sealed bundle

| Bundle | Round | Training raw | Training clean | Validation raw | Validation clean | Coverage | Cells that flipped | Spent so far |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v000 | 0 | 49.5% | 49.7% | 47.6% | 47.7% | 99.6% | 13 | $0.25 |
| v002 | 1 | 81.7% | 87.1% | 79.6% | 85.9% | 93.0% | 8 | $1.87 |
| v004 | 2 | 85.7% | 92.0% | 83.6% | 90.5% | 92.5% | 7 | $4.03 |
| v004 | 3 | 85.7% | 92.0% | 83.6% | 90.5% | 92.5% | 7 | $5.05 |
| v004 | 4 | 85.7% | 92.0% | 83.6% | 90.5% | 92.5% | 7 | $5.81 |
| v004 | 5 | 85.7% | 92.0% | 83.6% | 90.5% | 92.5% | 7 | $5.97 |

Locked test split, used 1 time(s): shipped bundle `v004` scores **83.5%** raw; the empty bundle scores 48.5%.

## Round 0

- Noise floor: 13 of 1080 training cells flipped between two runs of the same bundle.
- Label audit: 57.4% of training labels have a path from the documents found by code ({'direct': 485, 'mapped': 55, 'normalised': 80, 'unexplained': 460}).

## Experiments

| ID | Round | Step | Target | KB | Fix types | Predicted fixed | Measured fixed / broken | Gain | Threshold | Verdict | Why |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E-0001 | 1 | bootstrap | all fields | on | rule | 90 | 231 / 0 | +235.5 | 5.1 | accepted after repair | first try gained +226.0 and damaged total_cost -3.5; repair: accepted after repair |
| E-0002 | 1 | fix | site_code, technician_id, fault_code | on | mapping, rule | 90 | 106 / 0 | +106.0 | 2.0 | accepted | after asking the senior (C-0001) |
| E-0003 | 2 | fix | technician_id, priority | on | rule | 12 | 32 / 1 | +32.5 | 2.0 | accepted | after asking the senior (C-0002) |
| E-0004 | 2 | fix | technician_id, asset_tag | on | keyed rule | 9 | 12 / 1 | +12.0 | 2.0 | accepted | after asking the senior (C-0003) |
| E-0005 | 3 | fix | site_code | on | - | 0 | - | - | - | no_change | after asking the senior (C-0004) · the trainer proposed no edits |
| E-0006 | 4 | fix | technician_id | on | - | 0 | - | - | - | no_change | after asking the senior (C-0005) · the trainer proposed no edits |

Totals: {"total": 6, "accepted": 4, "no_change": 2}. Repair turns: 1 offered, 1 accepted afterwards. Rethinks after a failure: 0 required, 0 written, 0 of the proposals that followed passed the gate. Skills the trainer loaded for itself: none. Mean of predicted minus measured fixes: -45.0 cells over 4 scored predictions.

## The trainer's moves

| Round | Step | Move | Fields | Chosen by | Why |
| --- | --- | --- | --- | --- | --- |
| 1 | 0 | bootstrap | - | code | the bundle is empty |
| 1 | 1 | fix | site_code, technician_id, fault_code | trainer | All three fail on every clean cell, and the board marks every error as label_not_in_docs. That points to codes that map from a visible key,  |
| 2 | 0 | fix | technician_id, priority | trainer | Both fields return empty answers, and the label is not in the documents. technician_name has 0 stable errors, so technician_id may map from  |
| 2 | 1 | fix | technician_id, asset_tag | trainer | These two have the most stable errors on the board (technician_id 40 of 40, asset_tag 13 of 40). Every hint is label_not_in_docs, so the lab |
| 3 | 0 | fix | site_code | trainer | site_code has 8 stable errors that cards and memory can still address. technician_id is blocked on an unapproved key, so I am not editing it |
| 3 | 1 | stop | - | trainer | `technician_id` is blocked until `technician_name` is approved as a memory key, and no card or tool can fix it. The remaining errors are sca |
| 4 | 0 | fix | technician_id | code, overruling the trainer | overruled: warranty has fewer than 3 stable errors · Warranty has the most open errors that still look fixable (2 wrong_candidate, 7 label_not_in_docs). technician_id stays closed, because its  |
| 4 | 1 | stop | - | trainer | Nothing the bundle can express would fix the errors that are left. The big error clusters are labels not in the documents and are closed, an |
| 5 | 0 | stop | - | trainer | The only fields with real error counts (technician_id, site_code) are closed with labels that are not in the documents. The remaining 1–3 ce |

1 of 9 moves were overruled by code.

## Consultations with the senior

| ID | Round | During | Topic | Rounds | Closed by | Cost | Proposal that followed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C-0001 | 1 | fixing site_code, technician_id, fault_code (round 1) | technician_id has no approved key | 2 | the trainer's step ending | $0.32 | E-0002 accepted |
| C-0002 | 2 | fixing technician_id, priority (round 2) | technician_id no edit | 1 | the trainer's step ending | $0.21 | E-0003 accepted |
| C-0003 | 2 | fixing technician_id, asset_tag (round 2) | asset_tag unsupported labels | 1 | the trainer's step ending | $0.14 | E-0004 accepted |
| C-0004 | 3 | fixing site_code (round 3) | site_code residual errors | 2 | the trainer's step ending | $0.26 | E-0005 no_change |
| C-0005 | 4 | choosing the next move (round 4) | technician_id lookup via technician_name | 1 | the trainer's step ending | $0.22 | E-0006 no_change |

5 proposals followed a consultation; 3 of them passed the gate. Code removed 0 edit block(s) the senior wrote. Total cost of consultations: $1.16.

## The learning method

- **Notes.** 96 notes, one per error cell: by suggested fix {'mapping': 60, 'none': 15, 'rule': 21}; now {'resolved': 43, 'failed': 2, 'open': 51}. Code dropped 0 edit(s) whose notes came from too few cases.
- **Test runs.** 3 small-sample test(s): {'code': 3}.
- **Code's check before the full run.** 5 proposal(s) checked; 0 had a problem (lint 0, evidence bar 0, a field broken on the small test 0) and the trainer had one turn to revise; 0 of those were then accepted by the gate.
- **Extraction plan.** The shipped bundle fills the fields in 1 model call(s) per case.
- **Lessons.** By author and status: {'trainer: candidate': 3, 'senior: candidate': 7}.
- **The senior.** Consultations opened by {'the trainer': 5}; 4 began with its own blind diagnosis; 4 ended with a direction; code escalated 0 time(s), 0 of them without waiting for the trainer to choose the field.

| Consultation | The senior's prediction | Experiment that followed | Verdict | Gain |
| --- | --- | --- | --- | --- |
| C-0001 | About 90 cells fixed in total, roughly 46 on fault_code and 44 on site_code. 0 broken. technician_id fixes 0. | E-0002 | accepted | 106.0 |
| C-0002 | About 12 of the 19 priority errors fixed, 0 broken. The 8 h bucket caps it at 11–13. | E-0003 | accepted | 32.5 |
| C-0003 |  | E-0004 | accepted | 12.0 |
| C-0004 | c0102 will be a minority-label case like the other four. c0112 will be a variant site name. At most 1 of these 2 cells c | E-0005 | no_change | None |

Coaching notes now in the trainer's brief: Before you name a field as a target, check its fixed count in every earlier experiment that named it. If it moved 0 cells two or more times for the same reason, record it as closed and do not list it again. · Judge a fix by the per-field fixed and broken counts, not by the experiment's overall verdict or gain. An accepted bundle can contain a target field that did not move at all. · When you write a prediction, count the records the mechanism will reach, not the notes you wrote. Then state the gate's noise level next to that number.

## Asking in place of guessing

Every fix proposal states its doubt, or none. Two decisions go to the senior whatever it states: proposing no edit, and leaving alone a cause that enough cases show. Of 5 fix proposals, 2 stated a doubt and 1 made such a decision; 2 needed the senior in all. 2 of those went to the senior, 1 only after code sent the answer back; 0 could not be asked because the round's allowance was used up. 1 proposal(s) were submitted with a doubt still open. Fields left as they are after the senior checked: site_code, technician_id.
5 consultation(s), rounds in each: [2, 1, 1, 2, 1] (limit 3); the longest message was 1993 characters.

## Patterns behind the errors

Every note of the run, counted by code by how the extractor's answer differs from the label. A pattern is the general form; the instances are what was seen. In this run the trainer was shown these rows before each fix and told to write the fix for the pattern, to count several instances together, and to leave a cause that fewer than 2 open cases show.

| Field | Pattern | Cases | Instances seen | Turned right | Still open | Reading of what is open |
| --- | --- | --- | --- | --- | --- | --- |
| technician_id | empty_answer | 40 | - | 0 | 40 | open: 36 cases a fix could turn right |
| site_code | empty_answer | 13 | - | 10 | 3 | left as labels in doubt |
| asset_tag | another_value | 12 | - | 9 | 3 | left as labels in doubt |
| fault_code | empty_answer | 12 | - | 12 | 0 | all turned right |
| priority | empty_answer | 12 | - | 12 | 0 | all turned right |
| site_code | another_value | 5 | - | 0 | 5 | left as labels in doubt |

## The journey graph

338 nodes and 851 relationships (LadybugDB 0.15.3), rebuilt from the records. The trainer wrote 5 journey entries: 32 solutions and 10 rival explanations, across 27 named causes, with 0 link(s) between causes. Reads of the graph by the trainer during the run: {'shown': 5}.

Error type against kind of fix, as the graph holds it for this run (a proposal with two kinds counts for both):

| Error type | Kind of fix | Tried | Accepted | Mean gain of the accepted |
| --- | --- | --- | --- | --- |
| label_not_in_docs | rule | 2 | 2 | +69.2 |
| label_not_in_docs | keyed rule | 1 | 1 | +12.0 |
| label_not_in_docs | mapping | 1 | 1 | +106.0 |
| label_not_in_docs | no edit proposed | 2 | 0 |  |

The journey as a graph: error types, the causes named under them, the experiments that addressed each cause, the solutions proposed, consultations and the bundle versions produced.

```mermaid
flowchart LR
    E_0001["E-0001 · bootstrap<br/>accepted +235.5"]:::ok
    E_0002["E-0002 · fix<br/>accepted +106.0"]:::ok
    E_0003["E-0003 · fix<br/>accepted +32.5"]:::ok
    E_0004["E-0004 · fix<br/>accepted +12.0"]:::ok
    E_0005["E-0005 · fix<br/>no_change "]:::no
    E_0006["E-0006 · fix<br/>no_change "]:::no
    invoices_medium_E_0001["invoices-medium/E-0001 · bootstrap<br/>accepted +249.0"]:::ok
    invoices_medium_E_0002["invoices-medium/E-0002 · fix<br/>accepted +64.0"]:::ok
    invoices_medium_E_0003["invoices-medium/E-0003 · fix<br/>accepted +7.0"]:::ok
    invoices_medium_E_0004["invoices-medium/E-0004 · fix<br/>rejected +3.0"]:::no
    invoices_medium_E_0005["invoices-medium/E-0005 · fix<br/>no_change "]:::no
    invoices_medium_E_0006["invoices-medium/E-0006 · fix<br/>no_change "]:::no
    invoices_medium_E_0007["invoices-medium/E-0007 · fix<br/>no_change "]:::no
    quotes_E_0001["quotes/E-0001 · bootstrap<br/>accepted +173.5"]:::ok
    cause_site_code_maps_from_site_name(["site code maps from site name<br/>12 cases"]):::cause
    cause_site_code_maps_from_site_name --> E_0002
    cause_id_derived_from_technician_name(["id derived from technician name<br/>38 cases"]):::cause
    cause_id_derived_from_technician_name --> E_0006
    cause_id_derived_from_technician_name --> E_0004
    cause_id_derived_from_technician_name --> E_0003
    cause_id_derived_from_technician_name --> E_0002
    cause_code_derived_from_fault_class(["code derived from fault class<br/>12 cases"]):::cause
    cause_code_derived_from_fault_class --> E_0002
    cause_priority_derived_from_response_hours(["priority derived from response hours<br/>12 cases"]):::cause
    cause_priority_derived_from_response_hours --> E_0003
    cause_same_technician_name_two_different_ids(["same technician name, two different ids<br/>2 cases"]):::cause
    cause_same_technician_name_two_different_ids --> E_0006
    cause_same_technician_name_two_different_ids --> E_0004
    cause_leading_zeros_stripped_in_label(["leading zeros stripped in label<br/>9 cases"]):::cause
    cause_leading_zeros_stripped_in_label --> E_0004
    cause_label_absent_from_documents(["label absent from documents<br/>3 cases"]):::cause
    cause_label_absent_from_documents --> E_0004
    cause_minority_label_under_a_consistent_site_name(["minority label under a consistent site name<br/>5 cases"]):::cause
    cause_minority_label_under_a_consistent_site_name --> E_0005
    cause_unstable_code_for_juniper_lane_bakery(["unstable code for juniper lane bakery<br/>3 cases"]):::cause
    cause_unstable_code_for_juniper_lane_bakery --> E_0005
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
    label_not_in_docs --> cause_unstable_code_for_juniper_lane_bakery
    label_not_in_docs --> cause_minority_label_under_a_consistent_site_name
    label_not_in_docs --> cause_label_absent_from_documents
    label_not_in_docs --> cause_leading_zeros_stripped_in_label
    label_not_in_docs --> cause_same_technician_name_two_different_ids
    label_not_in_docs --> cause_priority_derived_from_response_hours
    label_not_in_docs --> cause_code_derived_from_fault_class
    label_not_in_docs --> cause_id_derived_from_technician_name
    label_not_in_docs --> cause_site_code_maps_from_site_name
    S_E_0002_1[/"mapping: learn_mapping from site_name to site_co…"/]:::sol
    E_0002 --> S_E_0002_1
    S_E_0002_2[/"mapping: learn_mapping from fault_class to fault…"/]:::sol
    E_0002 --> S_E_0002_2
    S_E_0002_3[/"none: The key technician_name is not approved…"/]:::sol
    E_0002 --> S_E_0002_3
    S_E_0003_1[/"rule: A numbered card procedure: ignore super…"/]:::sol
    E_0003 --> S_E_0003_1
    S_E_0003_2[/"none: No edit. The key type is not approved,…"/]:::sol
    E_0003 --> S_E_0003_2
    S_E_0004_1[/"none: No edit: the approved keys sit near cha…"/]:::sol
    E_0004 --> S_E_0004_1
    S_E_0004_2[/"none: Left alone: two cases, probably wrong l…"/]:::sol
    E_0004 --> S_E_0004_2
    S_E_0004_3[/"keyed rule: Keyed rules on site_name for Hollins Fe…"/]:::sol
    E_0004 --> S_E_0004_3
    S_E_0004_4[/"none: Left alone: the labels are printed nowh…"/]:::sol
    E_0004 --> S_E_0004_4
    S_E_0005_1[/"none: Leave alone: the labels look wrong or a…"/]:::sol
    E_0005 --> S_E_0005_1
    S_E_0005_2[/"none: Leave alone: three different labels for…"/]:::sol
    E_0005 --> S_E_0005_2
    S_E_0006_1[/"none: No edit. The mapping is blocked by the…"/]:::sol
    E_0006 --> S_E_0006_1
    S_E_0006_2[/"none: Only 2 cases show this, so it is a one-…"/]:::sol
    E_0006 --> S_E_0006_2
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
    C_0001 --> E_0002
    C_0002(("C-0002<br/>senior, opened by the trainer")):::senior
    C_0002 --> E_0003
    C_0003(("C-0003<br/>senior, opened by the trainer")):::senior
    C_0003 --> E_0004
    C_0004(("C-0004<br/>senior, opened by the trainer")):::senior
    C_0004 --> E_0005
    C_0005(("C-0005<br/>senior, opened by the trainer")):::senior
    C_0005 --> E_0006
    v001[("v001")]:::bundle
    E_0001 --> v001
    v002[("v002")]:::bundle
    E_0002 --> v002
    v003[("v003")]:::bundle
    E_0003 --> v003
    v004[("v004")]:::bundle
    E_0004 --> v004
    classDef ok fill:#d8f5e9,stroke:#00b894,color:#191919
    classDef no fill:#f3f3f3,stroke:#9a9a9a,color:#191919
    classDef cause fill:#e3effd,stroke:#257de0,color:#191919
    classDef etype fill:#fff3d6,stroke:#f2a600,color:#191919
    classDef sol fill:#fde8de,stroke:#f47230,color:#191919
    classDef senior fill:#fbe6ef,stroke:#ee7fac,color:#191919
    classDef bundle fill:#ffffff,stroke:#666666,color:#191919
```

## Knowledge base

21 items · by kind {'data': 7, 'fixing': 9, 'behaviour': 3, 'generalising': 1, 'extractor': 1} · by status {'candidate': 13, 'unverified': 8} · senior operations {'applied': 20, 'rejected by code': 1}.
0 items were opened by the trainer at least once; 6 were cited as used in a proposal; the trainer found 0 false on this problem.

## Cost

| Role | Calls | Cost | Model time |
| --- | --- | --- | --- |
| extractor | 1170 | $1.50 | 214 min |
| trainer | 58 | $2.56 | 10 min |
| senior | 26 | $2.14 | 9 min |

Total: $6.19 over 1254 model calls.

## Against the hidden truth (synthetic data only; no agent sees this)

- Planted label problems in training and validation: {'corrupt': 95, 'missing_doc': 24, 'unseen_key': 3}.
- Code flagged 121 cells; 85 of them are planted problems (precision 70%, recall 70%; caught by kind {'corrupt': 68, 'missing_doc': 17}).
- Of 71 planted wrong labels in training, the shipped bundle reproduces 2 and answers 63 with the true value instead.
- val: 83.6% against the labels (the most an honest bundle could score is 91.7%: the cells whose label is right and can be reached), 87.7% against the truth (ceiling 96.1%: the cells some document can answer). On cells with nothing planted the bundle scores 91.0%. Mapped code: 0.963 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 24, reproduced by the bundle: 0.
- test: 83.5% against the labels (the most an honest bundle could score is 90.7%: the cells whose label is right and can be reached), 89.6% against the truth (ceiling 97.2%: the cells some document can answer). On cells with nothing planted the bundle scores 91.6%. Mapped code: 0.926 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 35, reproduced by the bundle: 0.
- Suspect labels: the senior checked 15 cells blind and 3 were marked; 3 of those are truly wrong labels.
- Share of all labels that differ from the truth: 6.0%.

Accuracy against the truth on the test split, by planted scenario (cells that some document can answer):

| Scenario | Test cells | Right |
| --- | --- | --- |
| conflict | 6 | 100.0% |
| downtime in hours | 10 | 100.0% |
| draft | 15 | 100.0% |
| estimate differs from actual | 13 | 100.0% |
| follow-up from the remark | 17 | 100.0% |
| hours as colon | 9 | 100.0% |
| hours as decimal | 14 | 100.0% |
| hours as h_min | 5 | 100.0% |
| keyed | 6 | 100.0% |
| label corrupt | 35 | 94.3% |
| locale | 38 | 92.1% |
| parts cost not printed | 18 | 100.0% |
| planned differs from actual | 14 | 92.9% |
| priority from response time | 11 | 100.0% |
| report missing | 24 | 87.5% |
| total not printed | 16 | 93.8% |
| warranty not printed | 13 | 46.2% |

