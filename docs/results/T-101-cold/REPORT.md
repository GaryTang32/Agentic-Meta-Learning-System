# Run report: `T-101-cold`

Problem `workorders` · backend `claude-cli` · extractor `haiku`, trainer `sonnet`, senior `opus` · knowledge base `on` · flow `full` (moves chosen by the trainer, asking the senior on).

Built by `amls report` from the workspace records.

## Accuracy by sealed bundle

| Bundle | Round | Training raw | Training clean | Validation raw | Validation clean | Coverage | Cells that flipped | Spent so far |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v000 | 0 | 48.4% | 49.0% | 49.5% | 50.1% | 98.8% | 8 | $0.25 |
| v002 | 1 | 82.8% | 88.7% | 84.3% | 91.5% | 92.5% | 2 | $1.35 |
| v004 | 2 | 88.1% | 94.8% | 90.2% | 98.6% | 92.0% | 2 | $3.09 |
| v005 | 3 | 89.9% | 96.4% | 91.7% | 98.7% | 92.7% | 0 | $4.95 |
| v006 | 4 | 90.7% | 98.1% | 92.2% | 99.7% | 92.0% | 4 | $5.95 |
| v006 | 5 | 90.7% | 98.1% | 92.2% | 99.7% | 92.0% | 4 | $6.57 |
| v006 | 5 | 90.7% | 98.1% | 92.2% | 99.7% | 92.0% | 4 | $7.11 |

Locked test split, used 1 time(s): shipped bundle `v006` scores **89.0%** raw; the empty bundle scores 49.5%.

## Round 0

- Noise floor: 8 of 1080 training cells flipped between two runs of the same bundle.
- Label audit: 62.8% of training labels have a path from the documents found by code ({'direct': 471, 'mapped': 146, 'normalised': 61, 'unexplained': 402}).

## Experiments

| ID | Round | Step | Target | KB | Fix types | Predicted fixed | Measured fixed / broken | Gain | Threshold | Verdict | Why |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E-0001 | 1 | bootstrap | all fields | on | rule | 110 | 201 / 4 | +201.0 | 4.0 | accepted |  |
| E-0002 | 1 | fix | site_code, technician_id, fault_code | on | mapping, rule | 120 | 166 / 0 | +166.0 | 2.0 | accepted | after asking the senior (C-0001) |
| E-0003 | 2 | fix | priority | on | rule | 14 | 33 / 0 | +33.0 | 2.0 | accepted | after asking the senior (C-0002) |
| E-0004 | 2 | fix | labour_hours | on | rule | 10 | 26 / 2 | +24.0 | 2.0 | accepted | after asking the senior (C-0003) |
| E-0005 | 3 | fix | asset_tag | on | keyed rule, rule | 16 | 21 / 2 | +21.0 | 2.0 | accepted |  |
| E-0006 | 3 | fix | completed_date | on | rule | 3 | 2 / 0 | +1.5 | 2.0 | rejected | after asking the senior (C-0004) · target gain +1.5 cells is below the threshold 2.0 (noise ±0.3 cells) |
| E-0007 | 4 | fix | priority | on | rule | 5 | 8 / 0 | +7.5 | 2.0 | accepted |  |
| E-0008 | 4 | fix | total_cost | on | - | 0 | - | - | - | no_change | after asking the senior (C-0005) · the trainer proposed no edits |
| E-0009 | 5 | fix | follow_up | on | - | 0 | - | - | - | no_change | after asking the senior (C-0006) · the trainer proposed no edits |

Totals: {"total": 9, "accepted": 6, "rejected": 1, "no_change": 2}. Repair turns: 0 offered, 0 accepted afterwards. Rethinks after a failure: 0 required, 0 written, 0 of the proposals that followed passed the gate. Skills the trainer loaded for itself: none. Mean of predicted minus measured fixes: -25.57 cells over 7 scored predictions.

## The trainer's moves

| Round | Step | Move | Fields | Chosen by | Why |
| --- | --- | --- | --- | --- | --- |
| 1 | 0 | bootstrap | - | code | the bundle is empty |
| 1 | 1 | fix | site_code, technician_id, fault_code | trainer | All three fail on nearly every clean cell, and the labels are not in the documents. Each looks like a code that maps from a name printed in  |
| 2 | 0 | fix | priority | trainer | Priority has the most stable errors (26 of 40 clean cells), and all of them are labels the documents do not state. By the senior's coaching, |
| 2 | 1 | fix | labour_hours | trainer | labour_hours has the most stable errors (20 of 40 clean cells). Seven of them are wrong_candidate, so a transcript can show which value the  |
| 3 | 0 | fix | asset_tag | trainer | Asset_tag holds the most stable errors (15), and 14 of them differ only by leading zeros. I will test whether something visible in the docum |
| 3 | 1 | fix | completed_date | trainer | completed_date has the most stable errors left (7 of 39 clean cells, 8 hinted label_not_in_docs) and no proposal yet. I'll read its errors f |
| 4 | 0 | fix | priority | trainer | Priority has the most stable errors (5 visible, 12 across all training cells) and its last proposal was accepted with a large gain, so anoth |
| 4 | 1 | fix | total_cost | trainer | total_cost has the most open errors on the cases I can see (4 visible, 8 on the full count). That is above the roughly 3 cells the gate need |
| 5 | 0 | fix | follow_up | trainer | These are the only fields with reading or wrong_candidate hints, which the senior's coaching points to. Each has only 1-2 stable errors, so  |
| 5 | 1 | stop | - | trainer | Most of the remaining errors are `label_not_in_docs` (7 of 8 on completed_date, 4 of 6 on labour_hours), so no card, tool or memory edit can |
| 5 | 2 | stop | - | trainer | `completed_date` is a ceiling: the senior's date check found no shared phrase across the empty cases, and only c0062 matches a document date |

0 of 11 moves were overruled by code.

## Consultations with the senior

| ID | Round | During | Topic | Rounds | Closed by | Cost | Proposal that followed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C-0001 | 1 | fixing site_code, technician_id, fault_code (round 1) | Hydraulic conflict in fault_code mapping | 1 | the trainer's step ending | $0.13 | E-0002 accepted |
| C-0002 | 2 | fixing priority (round 2) | Normal maps to P3? | 1 | the trainer's step ending | $0.10 | E-0003 accepted |
| C-0003 | 2 | fixing labour_hours (round 2) | Field labour_hours. 9 of 12 listed errors (c0022, c0039, c0057, c0059, | 1 | the trainer's step ending | $0.14 | E-0004 accepted |
| C-0004 | 3 | fixing completed_date (round 3) | completed_date slash-date rule with 2 noted cases | 1 | the trainer's step ending | $0.30 | E-0006 rejected |
| C-0005 | 4 | fixing total_cost (round 4) | total_cost: no edit, labels not derivable | 1 | the trainer's step ending | $0.10 | E-0008 no_change |
| C-0006 | 5 | fixing follow_up (round 5) | Doubt: I plan to propose no edit for follow_up. Its 2 visible stable e | 1 | the trainer's step ending | $0.10 | E-0009 no_change |
| C-0007 | 5 | choosing the next move (round 5) | completed_date ceiling | 1 | the trainer's step ending | $0.06 | - |

6 proposals followed a consultation; 3 of them passed the gate. Code removed 0 edit block(s) the senior wrote. Total cost of consultations: $0.94.

## The learning method

- **Notes.** 88 notes, one per error cell: by suggested fix {'mapping': 39, 'none': 17, 'rule': 26, 'tool': 6}; now {'resolved': 70, 'open': 16, 'failed': 2}. Code dropped 0 edit(s) whose notes came from too few cases.
- **Test runs.** 6 small-sample test(s): {'code': 6}.
- **Code's check before the full run.** 8 proposal(s) checked; 1 had a problem (lint 0, evidence bar 0, a field broken on the small test 1) and the trainer had one turn to revise; 1 of those were then accepted by the gate.
- **Extraction plan.** The shipped bundle fills the fields in 1 model call(s) per case.
- **Lessons.** By author and status: {'trainer: candidate': 5, 'senior: candidate': 8, 'trainer: failed': 1}.
- **The senior.** Consultations opened by {'the trainer': 7}; 6 began with its own blind diagnosis; 7 ended with a direction; code escalated 0 time(s), 0 of them without waiting for the trainer to choose the field.

| Consultation | The senior's prediction | Experiment that followed | Verdict | Gain |
| --- | --- | --- | --- | --- |
| C-0001 | 5 of 6 classes reach 90% or more. The mapping fixes about 33 of the 40 visible fault_code cells. | E-0002 | accepted | 166.0 |
| C-0002 | At least 8 of 9 Normal cases are labelled P3 (all but c0050). The Normal line alone fixes 5 visible cells (about 7 of 60 | E-0003 | accepted | 33.0 |
| C-0003 | I expect at least 2 currently correct cases where the label equals the estimate despite a Time on site being present. Th | E-0004 | accepted | 24.0 |
| C-0004 | 2 fixed, 0 broken on completed_date. The net gain is +2 or less, so the gate may call it noise. | E-0006 | rejected | 1.5 |
| C-0005 | 0 of the 4 values are found in any training document. | E-0008 | no_change | None |
| C-0006 | I expect at most 2 of the 5 to share a cue, which means a ceiling. Any rule from this search would fix at most 1 cell ne | E-0009 | no_change | None |

Coaching notes now in the trainer's brief: Before calling a field a ceiling, open every stable error the errors tool lists and set aside each one marked "label support direct"; diagnose those as extraction misses, not noise. · When a coaching note asks for a count, such as non-error cases that share a cue, run it and report the number even if you expect it not to change your decision. · Name a rival cause for each ceiling claim, and say which case read would rule it out, before you stop.

## Asking in place of guessing

Every fix proposal states its doubt, or none. Two decisions go to the senior whatever it states: proposing no edit, and leaving alone a cause that enough cases show. Of 8 fix proposals, 4 stated a doubt and 3 made such a decision; 6 needed the senior in all. 5 of those went to the senior, 2 only after code sent the answer back; 0 could not be asked because the round's allowance was used up. 3 proposal(s) were submitted with a doubt still open. Fields left as they are after the senior checked: follow_up, total_cost.
7 consultation(s), rounds in each: [1, 1, 1, 1, 1, 1, 1] (limit 3); the longest message was 1993 characters.

## Patterns behind the errors

Every note of the run, counted by code by how the extractor's answer differs from the label. A pattern is the general form; the instances are what was seen. In this run the trainer was shown these rows before each fix and told to write the fix for the pattern, to count several instances together, and to leave a cause that fewer than 2 open cases show.

| Field | Pattern | Cases | Instances seen | Turned right | Still open | Reading of what is open |
| --- | --- | --- | --- | --- | --- | --- |
| asset_tag | another_value | 12 | - | 11 | 1 | left as labels in doubt |
| fault_code | empty_answer | 12 | - | 11 | 1 | left as labels in doubt |
| labour_hours | number_differs | 12 | - | 9 | 3 | left as labels in doubt |
| site_code | empty_answer | 12 | - | 12 | 0 | all turned right |
| technician_id | empty_answer | 12 | - | 12 | 0 | all turned right |
| priority | empty_answer | 10 | - | 10 | 0 | all turned right |
| priority | characters_differ | 5 | 2→3 ×5 | 5 | 0 | all turned right |
| completed_date | empty_answer | 4 | - | 0 | 4 | one-off: 1 case, left alone |
| total_cost | empty_answer | 3 | - | 0 | 3 | left as labels in doubt |
| completed_date | date_differs | 2 | +4 days ×1, +54 days ×1 | 0 | 2 | left as labels in doubt |
| follow_up | another_value | 2 | - | 0 | 2 | left as labels in doubt |
| completed_date | day_month_exchanged | 1 | - | 0 | 1 | one-off: 1 case, left alone |
| total_cost | number_differs | 1 | - | 0 | 1 | left as labels in doubt |

## The journey graph

265 nodes and 739 relationships (LadybugDB 0.15.3), rebuilt from the records. The trainer wrote 8 journey entries: 18 solutions and 8 rival explanations, across 23 named causes, with 0 link(s) between causes. Reads of the graph by the trainer during the run: {'shown': 7}.

Error type against kind of fix, as the graph holds it for this run (a proposal with two kinds counts for both):

| Error type | Kind of fix | Tried | Accepted | Mean gain of the accepted |
| --- | --- | --- | --- | --- |
| label_not_in_docs | rule | 6 | 5 | +50.3 |
| label_not_in_docs | mapping | 1 | 1 | +166.0 |
| label_not_in_docs | keyed rule | 1 | 1 | +21.0 |
| label_not_in_docs | no edit proposed | 2 | 0 |  |
| reading | no edit proposed | 1 | 0 |  |
| wrong_candidate | rule | 1 | 1 | +24.0 |
| wrong_candidate | no edit proposed | 1 | 0 |  |

The journey as a graph: error types, the causes named under them, the experiments that addressed each cause, the solutions proposed, consultations and the bundle versions produced.

```mermaid
flowchart LR
    E_0001["E-0001 · bootstrap<br/>accepted +201.0"]:::ok
    E_0002["E-0002 · fix<br/>accepted +166.0"]:::ok
    E_0003["E-0003 · fix<br/>accepted +33.0"]:::ok
    E_0004["E-0004 · fix<br/>accepted +24.0"]:::ok
    E_0005["E-0005 · fix<br/>accepted +21.0"]:::ok
    E_0006["E-0006 · fix<br/>rejected +1.5"]:::no
    E_0007["E-0007 · fix<br/>accepted +7.5"]:::ok
    E_0008["E-0008 · fix<br/>no_change "]:::no
    E_0009["E-0009 · fix<br/>no_change "]:::no
    cause_site_code_not_printed_derived_from_site_name(["site code not printed, derived from site name<br/>12 cases"]):::cause
    cause_site_code_not_printed_derived_from_site_name --> E_0002
    cause_id_not_printed_maps_from_technician_name(["id not printed, maps from technician name<br/>6 cases"]):::cause
    cause_id_not_printed_maps_from_technician_name --> E_0002
    cause_maps_from_technician_name(["maps from technician name<br/>6 cases"]):::cause
    cause_maps_from_technician_name --> E_0002
    cause_code_derived_from_fault_description(["code derived from fault description<br/>10 cases"]):::cause
    cause_code_derived_from_fault_description --> E_0002
    cause_priority_word_not_mapped(["priority word not mapped<br/>7 cases"]):::cause
    cause_priority_word_not_mapped --> E_0003
    cause_normal_mapped_to_wrong_code(["normal mapped to wrong code<br/>5 cases"]):::cause
    cause_normal_mapped_to_wrong_code --> E_0007
    cause_normal_mapped_to_wrong_code --> E_0003
    cause_response_hours_not_mapped(["response hours not mapped<br/>3 cases"]):::cause
    cause_response_hours_not_mapped --> E_0003
    cause_time_on_site_is_the_label(["time on site is the label<br/>9 cases"]):::cause
    cause_time_on_site_is_the_label --> E_0004
    cause_label_not_derivable_no_service_report(["label not derivable, no service report<br/>3 cases"]):::cause
    cause_label_not_derivable_no_service_report --> E_0004
    cause_leading_zeros_stripped_in_label(["leading zeros stripped in label<br/>11 cases"]):::cause
    cause_leading_zeros_stripped_in_label --> E_0005
    cause_label_differs_from_document_tag(["label differs from document tag<br/>1 cases"]):::cause
    cause_label_differs_from_document_tag --> E_0005
    cause_no_service_report_label_not_in_docs(["no service report, label not in docs<br/>1 cases"]):::cause
    cause_no_service_report_label_not_in_docs --> E_0006
    cause_label_unexplained(["label unexplained<br/>1 cases"]):::cause
    cause_label_unexplained --> E_0006
    cause_slash_date_is_month_first(["slash date is month first<br/>2 cases"]):::cause
    cause_slash_date_is_month_first --> E_0006
    cause_no_service_report_cost_not_derivable(["no service report, cost not derivable<br/>3 cases"]):::cause
    cause_no_service_report_cost_not_derivable --> E_0008
    cause_label_differs_from_stated_total_charge(["label differs from stated total charge<br/>1 cases"]):::cause
    cause_label_differs_from_stated_total_charge --> E_0008
    cause_checked_box_but_label_no(["checked box but label no<br/>1 cases"]):::cause
    cause_checked_box_but_label_no --> E_0009
    cause_follow_up_label_not_derivable_from_remarks(["follow-up label not derivable from remarks<br/>0 cases"]):::cause
    cause_follow_up_label_not_derivable_from_remarks --> E_0009
    reading{{"reading"}}:::etype
    reading --> cause_checked_box_but_label_no
    label_not_in_docs{{"label_not_in_docs"}}:::etype
    label_not_in_docs --> cause_follow_up_label_not_derivable_from_remarks
    label_not_in_docs --> cause_label_differs_from_stated_total_charge
    label_not_in_docs --> cause_no_service_report_cost_not_derivable
    label_not_in_docs --> cause_slash_date_is_month_first
    label_not_in_docs --> cause_label_unexplained
    label_not_in_docs --> cause_no_service_report_label_not_in_docs
    label_not_in_docs --> cause_label_differs_from_document_tag
    label_not_in_docs --> cause_leading_zeros_stripped_in_label
    label_not_in_docs --> cause_label_not_derivable_no_service_report
    label_not_in_docs --> cause_time_on_site_is_the_label
    label_not_in_docs --> cause_response_hours_not_mapped
    label_not_in_docs --> cause_normal_mapped_to_wrong_code
    label_not_in_docs --> cause_priority_word_not_mapped
    label_not_in_docs --> cause_code_derived_from_fault_description
    label_not_in_docs --> cause_maps_from_technician_name
    label_not_in_docs --> cause_id_not_printed_maps_from_technician_name
    label_not_in_docs --> cause_site_code_not_printed_derived_from_site_name
    S_E_0002_1[/"mapping: learn_mapping from site_name, plus a ca…"/]:::sol
    E_0002 --> S_E_0002_1
    S_E_0002_2[/"mapping: learn_mapping from technician_name, plu…"/]:::sol
    E_0002 --> S_E_0002_2
    S_E_0002_3[/"mapping: learn_mapping from fault_class, plus a…"/]:::sol
    E_0002 --> S_E_0002_3
    S_E_0003_1[/"rule: Card maps Urgent to P1 and High to P2,…"/]:::sol
    E_0003 --> S_E_0003_1
    S_E_0003_2[/"rule: Hours scale of 4 hours or less P1, 24 h…"/]:::sol
    E_0003 --> S_E_0003_2
    S_E_0003_3[/"none: The labels split P2 and P3 with no visi…"/]:::sol
    E_0003 --> S_E_0003_3
    S_E_0004_1[/"rule: The card prefers the service report's T…"/]:::sol
    E_0004 --> S_E_0004_1
    S_E_0004_2[/"none: Labels unsupported by the documents; c0…"/]:::sol
    E_0004 --> S_E_0004_2
    S_E_0005_1[/"keyed rule: Memory rules keyed on the Aldgate and D…"/]:::sol
    E_0005 --> S_E_0005_1
    S_E_0005_2[/"none: It is a one-off in a single case, so it…"/]:::sol
    E_0005 --> S_E_0005_2
    S_E_0006_1[/"rule: A numbered card procedure: dots are day…"/]:::sol
    E_0006 --> S_E_0006_1
    S_E_0006_2[/"none: The labels (c0025, c0062, c0118) point…"/]:::sol
    E_0006 --> S_E_0006_2
    S_E_0006_3[/"none: Two cases with no common source; a one-…"/]:::sol
    E_0006 --> S_E_0006_3
    S_E_0007_1[/"rule: Normal gives P3 unless the fault class…"/]:::sol
    E_0007 --> S_E_0007_1
    S_E_0008_1[/"none: Leave alone: the labels are not in the…"/]:::sol
    E_0008 --> S_E_0008_1
    S_E_0008_2[/"none: A single case with a suspect label; the…"/]:::sol
    E_0008 --> S_E_0008_2
    S_E_0009_1[/"none: Left alone as a ceiling. The two remark…"/]:::sol
    E_0009 --> S_E_0009_1
    S_E_0009_2[/"none: One-off with an unexplained label; no r…"/]:::sol
    E_0009 --> S_E_0009_2
    C_0001(("C-0001<br/>senior, opened by the trainer")):::senior
    C_0001 --> E_0002
    C_0002(("C-0002<br/>senior, opened by the trainer")):::senior
    C_0002 --> E_0003
    C_0003(("C-0003<br/>senior, opened by the trainer")):::senior
    C_0003 --> E_0004
    C_0004(("C-0004<br/>senior, opened by the trainer")):::senior
    C_0004 --> E_0006
    C_0005(("C-0005<br/>senior, opened by the trainer")):::senior
    C_0005 --> E_0008
    C_0006(("C-0006<br/>senior, opened by the trainer")):::senior
    C_0006 --> E_0009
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
    E_0007 --> v006
    classDef ok fill:#d8f5e9,stroke:#00b894,color:#191919
    classDef no fill:#f3f3f3,stroke:#9a9a9a,color:#191919
    classDef cause fill:#e3effd,stroke:#257de0,color:#191919
    classDef etype fill:#fff3d6,stroke:#f2a600,color:#191919
    classDef sol fill:#fde8de,stroke:#f47230,color:#191919
    classDef senior fill:#fbe6ef,stroke:#ee7fac,color:#191919
    classDef bundle fill:#ffffff,stroke:#666666,color:#191919
```

## Knowledge base

14 items · by kind {'fixing': 6, 'data': 5, 'behaviour': 2, 'generalising': 1} · by status {'candidate': 13, 'failed': 1} · senior operations {'applied': 27}.
0 items were opened by the trainer at least once; 5 were cited as used in a proposal; the trainer found 0 false on this problem.

## Cost

| Role | Calls | Cost | Model time |
| --- | --- | --- | --- |
| extractor | 1838 | $2.38 | 345 min |
| trainer | 62 | $2.69 | 11 min |
| senior | 29 | $2.26 | 9 min |

Total: $7.33 over 1929 model calls.

## Against the hidden truth (synthetic data only; no agent sees this)

- Planted label problems in training and validation: {'corrupt': 89, 'missing_doc': 30, 'unseen_key': 3}.
- Code flagged 129 cells; 100 of them are planted problems (precision 78%, recall 82%; caught by kind {'corrupt': 74, 'missing_doc': 23, 'unseen_key': 3}).
- Of 64 planted wrong labels in training, the shipped bundle reproduces 2 and answers 62 with the true value instead.
- val: 92.2% against the labels (the most an honest bundle could score is 93.7%: the cells whose label is right and can be reached), 96.7% against the truth (ceiling 98.3%: the cells some document can answer). On cells with nothing planted the bundle scores 98.2%. Mapped code: 1.0 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 25, reproduced by the bundle: 0.
- test: 89.0% against the labels (the most an honest bundle could score is 90.9%: the cells whose label is right and can be reached), 95.7% against the truth (ceiling 98.3%: the cells some document can answer). On cells with nothing planted the bundle scores 97.3%. Mapped code: 1.0 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 40, reproduced by the bundle: 2.
- Suspect labels: the senior checked 15 cells blind and 7 were marked; 5 of those are truly wrong labels.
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
| priority from response time | 16 | 95.8% |
| report missing | 12 | 83.3% |
| total not printed | 16 | 87.5% |
| warranty not printed | 10 | 20.0% |

