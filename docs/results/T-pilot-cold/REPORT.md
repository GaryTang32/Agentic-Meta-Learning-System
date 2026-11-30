# Run report: `T-pilot-cold`

Problem `workorders` · backend `claude-cli` · extractor `haiku`, trainer `sonnet`, senior `opus` · knowledge base `on` · flow `full` (moves chosen by the trainer, asking the senior on).

Built by `amls report` from the workspace records.

## Accuracy by sealed bundle

| Bundle | Round | Training raw | Training clean | Validation raw | Validation clean | Coverage | Cells that flipped | Spent so far |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v000 | 0 | 50.0% | 50.4% | 48.3% | 49.3% | 98.8% | 11 | $0.27 |
| v001 | 1 | 72.8% | 78.2% | 70.1% | 76.0% | 92.8% | 4 | $1.54 |
| v003 | 2 | 80.8% | 87.3% | 78.6% | 86.1% | 91.9% | 6 | $3.00 |
| v004 | 3 | 91.2% | 98.5% | 88.9% | 96.8% | 91.8% | 5 | $4.87 |
| v004 | 4 | 91.2% | 98.5% | 88.9% | 96.8% | 91.8% | 5 | $5.08 |

Locked test split, used 1 time(s): shipped bundle `v004` scores **89.1%** raw; the empty bundle scores 50.0%.

## Round 0

- Noise floor: 11 of 1080 training cells flipped between two runs of the same bundle.
- Label audit: 59.4% of training labels have a path from the documents found by code ({'direct': 477, 'mapped': 97, 'normalised': 68, 'unexplained': 438}).

## Experiments

| ID | Round | Step | Target | KB | Fix types | Predicted fixed | Measured fixed / broken | Gain | Threshold | Verdict | Why |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E-0001 | 1 | bootstrap | all fields | on | rule | 140 | 238 / 0 | +245.5 | 4.7 | accepted after repair | first try gained +210.5 and damaged total_cost -33.0; repair: accepted after repair |
| E-0002 | 1 | fix | site_code, fault_code, technician_id | on | mapping, rule | 120 | 163 / 1 | +163.0 | 2.0 | rejected | first try gained +163.0 and damaged total_cost -3.0; repair: lint failed: tool compute_total_cost: test failed on case c0020: output '' does not contain '536.55' · another field total_cost lost 3.0 cells (allowed 2.5, noise ±1.0) |
| E-0003 | 2 | fix | site_code | on | mapping, rule | 44 | 53 / 0 | +53.0 | 2.0 | accepted | after a written rethink |
| E-0004 | 2 | fix | asset_tag, priority | on | keyed rule, rule | 12 | 33 / 2 | +34.0 | 2.4 | accepted |  |
| E-0005 | 3 | fix | fault_code, technician_id | on | group, mapping, rule | 95 | 110 / 0 | +110.0 | 2.0 | accepted | after a written rethink · after asking the senior (C-0001) |
| E-0006 | 3 | fix | fault_code | on | - | 0 | - | - | - | no_change | after asking the senior (C-0002) · the trainer proposed no edits |

Totals: {"total": 6, "accepted": 4, "rejected": 1, "no_change": 1}. Repair turns: 2 offered, 1 accepted afterwards. Rethinks after a failure: 2 required, 2 written, 2 of the proposals that followed passed the gate. Skills the trainer loaded for itself: none. Mean of predicted minus measured fixes: -37.2 cells over 5 scored predictions.

## The trainer's moves

| Round | Step | Move | Fields | Chosen by | Why |
| --- | --- | --- | --- | --- | --- |
| 1 | 0 | bootstrap | - | code | the bundle is empty |
| 1 | 1 | fix | site_code, fault_code, technician_id | trainer | These three fields fail on almost every clean cell, and every error is flagged label_not_in_docs. That points to a shared cause: a code or f |
| 2 | 0 | fix | site_code | trainer | The `site_code` labels are not in the documents, but the crosstab shows `site_name` leads to one code 75-100% of the time, across 8 names. A |
| 2 | 1 | fix | asset_tag, priority | trainer | Both fields have many stable errors that are all `label_not_in_docs`, so the answer is probably a code or convention that a keyed memory ent |
| 3 | 0 | fix | fault_code, technician_id | trainer | Retry the E-0002 lookups (fault_class to fault_code, technician_name to technician_id) as mappings only, without the `compute_total_cost` to |
| 3 | 1 | fix | fault_code | trainer | fault_code has the most stable errors left (5 of 40 clean cells, all hinted label_not_in_docs). E-0005 fixed most of the field, so these loo |
| 4 | 0 | stop | - | trainer | Training accuracy is 98%, and the remaining errors are one-offs: one stable error each in fault_class, completed_date, follow_up and warrant |

0 of 7 moves were overruled by code.

## Consultations with the senior

| ID | Round | During | Topic | Rounds | Closed by | Cost | Proposal that followed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C-0001 | 3 | fixing fault_code, technician_id (round 3) | fault_code labels look underivable | 1 | the trainer's step ending | $0.15 | E-0005 accepted |
| C-0002 | 3 | fixing fault_code (round 3) | fault_code leftovers: noise or no edit | 1 | the trainer's step ending | $0.12 | E-0006 no_change |

2 proposals followed a consultation; 1 of them passed the gate. Code removed 0 edit block(s) the senior wrote. Total cost of consultations: $0.27.

## The learning method

- **Notes.** 95 notes, one per error cell: by suggested fix {'mapping': 69, 'tool': 6, 'rule': 13, 'none': 7}; now {'resolved': 86, 'open': 9}. Code dropped 0 edit(s) whose notes came from too few cases.
- **Test runs.** 3 small-sample test(s): {'code': 3}.
- **Code's check before the full run.** 5 proposal(s) checked; 3 had a problem (lint 1, evidence bar 0, a field broken on the small test 2) and the trainer had one turn to revise; 2 of those were then accepted by the gate.
- **Extraction plan.** The shipped bundle fills the fields in 2 model call(s) per case: work_order_number, site_name, site_code, asset_tag, manufacturer, fault_class, priority, reported_date, completed_date, technician_name, labour_hours, downtime_minutes, parts_cost, total_cost, warranty, follow_up | fault_code, technician_id. 0 accepted proposal(s) separated fields after one disturbed another.
- **Lessons.** By author and status: {'trainer: retired': 1, 'senior: candidate': 6, 'trainer: candidate': 3}.
- **The senior.** Consultations opened by {'the trainer': 2}; 2 began with its own blind diagnosis; 2 ended with a direction; code escalated 0 time(s), 0 of them without waiting for the trainer to choose the field.

| Consultation | The senior's prediction | Experiment that followed | Verdict | Gain |
| --- | --- | --- | --- | --- |
| C-0001 | No key reaches 90%. The best key's consistency will be under 60%. | E-0005 | accepted | 110.0 |
| C-0002 | 4 of the 5 rows read as label noise. At most 1 row shows a mismatch between class and code, so the outcome is no edit on | E-0006 | no_change | None |

Coaching notes now in the trainer's brief: Before you propose no change because a field's remaining errors are noise, open every residual transcript and state which result rules out "a finer printed key explains them." · When a retry changes two things at once and is accepted, write the lesson naming both changes, and do not credit one until a run tests it alone. · Keep the coverage × reachable-cells arithmetic, then add the cells your unread cases would contribute at the same coverage. Your last miss was still −15.

## Asking in place of guessing

Every fix proposal states its doubt, or none. Two decisions go to the senior whatever it states: proposing no edit, and leaving alone a cause that enough cases show. Of 5 fix proposals, 1 stated a doubt and 1 made such a decision; 2 needed the senior in all. 1 of those went to the senior, 0 only after code sent the answer back; 0 could not be asked because the round's allowance was used up. 1 proposal(s) were submitted with a doubt still open. Fields left as they are after the senior checked: fault_code.
2 consultation(s), rounds in each: [1, 1] (limit 3); the longest message was 1921 characters.

## Patterns behind the errors

Every note of the run, counted by code by how the extractor's answer differs from the label. A pattern is the general form; the instances are what was seen. In this run the trainer was shown these rows before each fix and told to write the fix for the pattern, to count several instances together, and to leave a cause that fewer than 2 open cases show.

| Field | Pattern | Cases | Instances seen | Turned right | Still open | Reading of what is open |
| --- | --- | --- | --- | --- | --- | --- |
| fault_code | empty_answer | 24 | - | 19 | 5 | open: 2 cases a fix could turn right |
| site_code | empty_answer | 24 | - | 24 | 0 | all turned right |
| technician_id | empty_answer | 24 | - | 24 | 0 | all turned right |
| priority | characters_differ | 12 | 3→2 ×6, 3→1 ×5, 1→2 ×1 | 9 | 3 | left as labels in doubt |
| asset_tag | another_value | 11 | - | 10 | 1 | left as labels in doubt |

## The journey graph

232 nodes and 663 relationships (LadybugDB 0.15.3), rebuilt from the records. The trainer wrote 5 journey entries: 14 solutions and 5 rival explanations, across 10 named causes, with 0 link(s) between causes. Reads of the graph by the trainer during the run: {'shown': 4}.

Error type against kind of fix, as the graph holds it for this run (a proposal with two kinds counts for both):

| Error type | Kind of fix | Tried | Accepted | Mean gain of the accepted |
| --- | --- | --- | --- | --- |
| label_not_in_docs | rule | 4 | 3 | +65.7 |
| label_not_in_docs | mapping | 3 | 2 | +81.5 |
| label_not_in_docs | group | 1 | 1 | +110.0 |
| label_not_in_docs | keyed rule | 1 | 1 | +34.0 |
| label_not_in_docs | no edit proposed | 1 | 0 |  |

The journey as a graph: error types, the causes named under them, the experiments that addressed each cause, the solutions proposed, consultations and the bundle versions produced.

```mermaid
flowchart LR
    E_0001["E-0001 · bootstrap<br/>accepted +245.5"]:::ok
    E_0002["E-0002 · fix<br/>rejected +163.0"]:::no
    E_0003["E-0003 · fix<br/>accepted +53.0"]:::ok
    E_0004["E-0004 · fix<br/>accepted +34.0"]:::ok
    E_0005["E-0005 · fix<br/>accepted +110.0"]:::ok
    E_0006["E-0006 · fix<br/>no_change "]:::no
    cause_site_code_is_a_lookup_from_site_name(["site code is a lookup from site name<br/>24 cases"]):::cause
    cause_site_code_is_a_lookup_from_site_name --> E_0003
    cause_site_code_is_a_lookup_from_site_name --> E_0002
    cause_code_derived_from_fault_description(["code derived from fault description<br/>18 cases"]):::cause
    cause_code_derived_from_fault_description --> E_0006
    cause_code_derived_from_fault_description --> E_0005
    cause_code_derived_from_fault_description --> E_0002
    cause_id_from_technician_name(["id from technician name<br/>24 cases"]):::cause
    cause_id_from_technician_name --> E_0005
    cause_id_from_technician_name --> E_0002
    cause_leading_zeros_stripped_in_label(["leading zeros stripped in label<br/>10 cases"]):::cause
    cause_leading_zeros_stripped_in_label --> E_0004
    cause_label_not_derivable_from_documents(["label not derivable from documents<br/>1 cases"]):::cause
    cause_label_not_derivable_from_documents --> E_0004
    cause_response_hours_band_not_mapped(["response hours band not mapped<br/>9 cases"]):::cause
    cause_response_hours_band_not_mapped --> E_0004
    cause_printed_normal_gives_inconsistent_label(["printed normal gives inconsistent label<br/>2 cases"]):::cause
    cause_printed_normal_gives_inconsistent_label --> E_0004
    cause_printed_urgent_gives_p2(["printed urgent gives p2<br/>1 cases"]):::cause
    cause_printed_urgent_gives_p2 --> E_0004
    cause_label_off_class_mapping(["label off class mapping<br/>3 cases"]):::cause
    cause_label_off_class_mapping --> E_0006
    cause_label_off_class_mapping --> E_0005
    cause_code_derived_from_fault_class(["code derived from fault class<br/>3 cases"]):::cause
    cause_code_derived_from_fault_class --> E_0005
    label_not_in_docs{{"label_not_in_docs"}}:::etype
    label_not_in_docs --> cause_code_derived_from_fault_class
    label_not_in_docs --> cause_label_off_class_mapping
    label_not_in_docs --> cause_printed_urgent_gives_p2
    label_not_in_docs --> cause_printed_normal_gives_inconsistent_label
    label_not_in_docs --> cause_response_hours_band_not_mapped
    label_not_in_docs --> cause_label_not_derivable_from_documents
    label_not_in_docs --> cause_leading_zeros_stripped_in_label
    label_not_in_docs --> cause_id_from_technician_name
    label_not_in_docs --> cause_code_derived_from_fault_description
    label_not_in_docs --> cause_site_code_is_a_lookup_from_site_name
    S_E_0002_1[/"mapping: learn_mapping from site_name, plus a ca…"/]:::sol
    E_0002 --> S_E_0002_1
    S_E_0002_2[/"mapping: learn_mapping from technician_name, plu…"/]:::sol
    E_0002 --> S_E_0002_2
    S_E_0002_3[/"mapping: learn_mapping from fault_class, plus a…"/]:::sol
    E_0002 --> S_E_0002_3
    S_E_0003_1[/"mapping: learn_mapping site_name to site_code, p…"/]:::sol
    E_0003 --> S_E_0003_1
    S_E_0004_1[/"keyed rule: Keyed rules for Kirkstead Sawmill and I…"/]:::sol
    E_0004 --> S_E_0004_1
    S_E_0004_2[/"rule: Card procedure mapping N hours to P1, P…"/]:::sol
    E_0004 --> S_E_0004_2
    S_E_0004_3[/"none: Only two cases, and nothing visible exp…"/]:::sol
    E_0004 --> S_E_0004_3
    S_E_0004_4[/"none: A one-off with no visible cause."/]:::sol
    E_0004 --> S_E_0004_4
    S_E_0004_5[/"none: A single case, so it is likely a wrong…"/]:::sol
    E_0004 --> S_E_0004_5
    S_E_0005_1[/"mapping: learn_mapping from technician_name, a c…"/]:::sol
    E_0005 --> S_E_0005_1
    S_E_0005_2[/"mapping: learn_mapping from fault_class, a card…"/]:::sol
    E_0005 --> S_E_0005_2
    S_E_0005_3[/"none: Three cells with no visible explanation…"/]:::sol
    E_0005 --> S_E_0005_3
    S_E_0006_1[/"none: The labels look wrong because the extra…"/]:::sol
    E_0006 --> S_E_0006_1
    S_E_0006_2[/"none: There are only 2 cases and the fault te…"/]:::sol
    E_0006 --> S_E_0006_2
    C_0001(("C-0001<br/>senior, opened by the trainer")):::senior
    C_0001 --> E_0005
    C_0002(("C-0002<br/>senior, opened by the trainer")):::senior
    C_0002 --> E_0006
    v001[("v001")]:::bundle
    E_0001 --> v001
    v002[("v002")]:::bundle
    E_0003 --> v002
    v003[("v003")]:::bundle
    E_0004 --> v003
    v004[("v004")]:::bundle
    E_0005 --> v004
    classDef ok fill:#d8f5e9,stroke:#00b894,color:#191919
    classDef no fill:#f3f3f3,stroke:#9a9a9a,color:#191919
    classDef cause fill:#e3effd,stroke:#257de0,color:#191919
    classDef etype fill:#fff3d6,stroke:#f2a600,color:#191919
    classDef sol fill:#fde8de,stroke:#f47230,color:#191919
    classDef senior fill:#fbe6ef,stroke:#ee7fac,color:#191919
    classDef bundle fill:#ffffff,stroke:#666666,color:#191919
```

## Knowledge base

10 items · by kind {'fixing': 4, 'data': 2, 'extractor': 1, 'behaviour': 2, 'generalising': 1} · by status {'retired': 1, 'candidate': 9} · senior operations {'applied': 18}.
0 items were opened by the trainer at least once; 3 were cited as used in a proposal; the trainer found 0 false on this problem.

## Cost

| Role | Calls | Cost | Model time |
| --- | --- | --- | --- |
| extractor | 1688 | $1.83 | 263 min |
| trainer | 47 | $2.23 | 9 min |
| senior | 13 | $1.27 | 4 min |

Total: $5.33 over 1748 model calls.

## Against the hidden truth (synthetic data only; no agent sees this)

- Planted label problems in training and validation: {'corrupt': 98, 'missing_doc': 12, 'unseen_key': 3}.
- Code flagged 132 cells; 89 of them are planted problems (precision 67%, recall 79%; caught by kind {'corrupt': 77, 'missing_doc': 9, 'unseen_key': 3}).
- Of 54 planted wrong labels in training, the shipped bundle reproduces 2 and answers 52 with the true value instead.
- val: 88.9% against the labels (the most an honest bundle could score is 91.3%: the cells whose label is right and can be reached), 96.9% against the truth (ceiling 99.4%: the cells some document can answer). On cells with nothing planted the bundle scores 97.4%. Mapped code: 1.0 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 44, reproduced by the bundle: 0.
- test: 89.1% against the labels (the most an honest bundle could score is 91.1%: the cells whose label is right and can be reached), 94.6% against the truth (ceiling 97.2%: the cells some document can answer). On cells with nothing planted the bundle scores 97.4%. Mapped code: 1.0 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 33, reproduced by the bundle: 1.
- Suspect labels: the senior checked 7 cells blind and 1 were marked; 1 of those are truly wrong labels.
- Share of all labels that differ from the truth: 6.1%.

Accuracy against the truth on the test split, by planted scenario (cells that some document can answer):

| Scenario | Test cells | Right |
| --- | --- | --- |
| conflict | 10 | 90.0% |
| downtime in hours | 23 | 100.0% |
| draft | 12 | 100.0% |
| estimate differs from actual | 16 | 100.0% |
| follow-up from the remark | 18 | 72.2% |
| hours as colon | 8 | 100.0% |
| hours as decimal | 9 | 100.0% |
| hours as h_min | 11 | 100.0% |
| keyed | 8 | 100.0% |
| label corrupt | 33 | 93.9% |
| locale | 46 | 87.7% |
| parts cost not printed | 18 | 98.2% |
| planned differs from actual | 16 | 87.5% |
| priority from response time | 17 | 100.0% |
| report missing | 24 | 100.0% |
| total not printed | 14 | 92.9% |
| warranty not printed | 15 | 80.0% |

