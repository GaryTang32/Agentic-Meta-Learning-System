# Run report: `T-103-cold`

Problem `workorders` · backend `claude-cli` · extractor `haiku`, trainer `sonnet`, senior `opus` · knowledge base `on` · flow `full` (moves chosen by the trainer, asking the senior on).

Built by `amls report` from the workspace records.

## Accuracy by sealed bundle

| Bundle | Round | Training raw | Training clean | Validation raw | Validation clean | Coverage | Cells that flipped | Spent so far |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v000 | 0 | 50.0% | 50.7% | 46.7% | 47.5% | 98.6% | 10 | $0.26 |
| v002 | 1 | 86.5% | 92.3% | 81.8% | 87.7% | 92.8% | 12 | $1.07 |
| v004 | 2 | 90.0% | 96.8% | 86.7% | 93.0% | 92.4% | 19 | $2.61 |
| v004 | 3 | 90.0% | 96.8% | 86.7% | 93.0% | 92.4% | 19 | $3.71 |
| v004 | 4 | 90.0% | 96.8% | 86.7% | 93.0% | 92.4% | 19 | $3.95 |

Locked test split, used 1 time(s): shipped bundle `v004` scores **90.6%** raw; the empty bundle scores 49.4%.

## Round 0

- Noise floor: 10 of 1080 training cells flipped between two runs of the same bundle.
- Label audit: 59.7% of training labels have a path from the documents found by code ({'direct': 469, 'mapped': 140, 'normalised': 36, 'unexplained': 435}).

## Experiments

| ID | Round | Step | Target | KB | Fix types | Predicted fixed | Measured fixed / broken | Gain | Threshold | Verdict | Why |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E-0001 | 1 | bootstrap | all fields | on | rule | 120 | 217 / 2 | +222.0 | 4.9 | accepted |  |
| E-0002 | 1 | fix | site_code, fault_code, technician_id | on | mapping, rule | 90 | 163 / 3 | +163.0 | 2.0 | accepted |  |
| E-0003 | 2 | fix | priority, asset_tag | on | keyed rule, rule | 14 | 34 / 3 | +35.5 | 3.3 | accepted |  |
| E-0004 | 2 | fix | priority | on | rule | 3 | 4 / 4 | +4.5 | 2.0 | accepted |  |
| E-0005 | 3 | fix | reported_date | on | - | 0 | - | - | - | no_change | after asking the senior (C-0001) · the trainer proposed no edits |

Totals: {"total": 5, "accepted": 4, "no_change": 1}. Repair turns: 0 offered, 0 accepted afterwards. Rethinks after a failure: 0 required, 0 written, 0 of the proposals that followed passed the gate. Skills the trainer loaded for itself: none. Mean of predicted minus measured fixes: -47.75 cells over 4 scored predictions.

## The trainer's moves

| Round | Step | Move | Fields | Chosen by | Why |
| --- | --- | --- | --- | --- | --- |
| 1 | 0 | bootstrap | - | code | the bundle is empty |
| 1 | 1 | fix | site_code, fault_code, technician_id | trainer | These three fields are wrong on every clean cell, and every error is flagged label_not_in_docs. That points to codes that map from a visible |
| 2 | 0 | fix | priority, asset_tag | trainer | These two fields carry nearly all the remaining stable errors (21 and 20 cells). Every one of them is flagged label_not_in_docs, so the like |
| 2 | 1 | fix | priority | trainer | Priority has the most stable errors (10 of 40 clean cells), all with labels not found in the documents. That points to a keyed mapping or de |
| 3 | 0 | fix | reported_date | trainer | reported_date has 3 stable errors on training cells and no proposal yet. Priority is at the noise floor after E-0004 (+0.5 gain), so I'm lea |
| 3 | 1 | stop | - | trainer | The remaining errors are mostly `label_not_in_docs`, which the bundle cannot fix. `priority` is the largest open field at 6 stable errors, b |
| 4 | 0 | stop | - | trainer | The stable errors left are label_not_in_docs, or one-off cells in fault_class, follow_up and labour_hours. The bundle cannot express a fix f |

0 of 7 moves were overruled by code.

## Consultations with the senior

| ID | Round | During | Topic | Rounds | Closed by | Cost | Proposal that followed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C-0001 | 3 | fixing reported_date (round 3) | reported_date labels not in documents | 2 | the trainer's step ending | $0.37 | E-0005 no_change |

1 proposals followed a consultation; 0 of them passed the gate. Code removed 0 edit block(s) the senior wrote. Total cost of consultations: $0.37.

## The learning method

- **Notes.** 71 notes, one per error cell: by suggested fix {'mapping': 36, 'rule': 16, 'none': 8, 'tool': 11}; now {'resolved': 59, 'open': 10, 'failed': 2}. Code dropped 0 edit(s) whose notes came from too few cases.
- **Test runs.** 2 small-sample test(s): {'code': 2}.
- **Code's check before the full run.** 4 proposal(s) checked; 2 had a problem (lint 1, evidence bar 0, a field broken on the small test 1) and the trainer had one turn to revise; 2 of those were then accepted by the gate.
- **Extraction plan.** The shipped bundle fills the fields in 1 model call(s) per case.
- **Lessons.** By author and status: {'trainer: candidate': 3, 'senior: candidate': 7}.
- **The senior.** Consultations opened by {'the trainer': 1}; 1 began with its own blind diagnosis; 1 ended with a direction; code escalated 0 time(s), 0 of them without waiting for the trainer to choose the field.

| Consultation | The senior's prediction | Experiment that followed | Verdict | Gain |
| --- | --- | --- | --- | --- |
| C-0001 | In c0095, at least 2 of the mismatching labels other than the date (parts_cost, priority or fault_class) match c0010's d | E-0005 | no_change | None |

Coaching notes now in the trainer's brief: Before saying a field is all noise, account for every stable error the errors tool lists, not only the cases you were shown. Errors with a different hint, such as a lone "reading" case, need their own one-line verdict. · Before you write an edit for a suspected copied or shifted label, write down a second value that must also match if the suspicion is true, and check it by reading. Drop the edit if that check fails. · Pick the next field by the number of stable errors that are not label_not_in_docs, rather than by the total error count.

## Asking in place of guessing

Every fix proposal states its doubt, or none. Two decisions go to the senior whatever it states: proposing no edit, and leaving alone a cause that enough cases show. Of 4 fix proposals, 0 stated a doubt and 1 made such a decision; 1 needed the senior in all. 1 of those went to the senior, 0 only after code sent the answer back; 0 could not be asked because the round's allowance was used up. 0 proposal(s) were submitted with a doubt still open. Fields left as they are after the senior checked: reported_date.
1 consultation(s), rounds in each: [2] (limit 3); the longest message was 1929 characters.

## Patterns behind the errors

Every note of the run, counted by code by how the extractor's answer differs from the label. A pattern is the general form; the instances are what was seen. In this run the trainer was shown these rows before each fix and told to write the fix for the pattern, to count several instances together, and to leave a cause that fewer than 2 open cases show.

| Field | Pattern | Cases | Instances seen | Turned right | Still open | Reading of what is open |
| --- | --- | --- | --- | --- | --- | --- |
| priority | characters_differ | 14 | 3→1 ×5, 3→2 ×5, 2→3 ×2, 2→1 ×1, 1→3 ×1 | 8 | 6 | open: 2 cases a fix could turn right (3→2) |
| asset_tag | another_value | 12 | - | 9 | 3 | open: 2 cases a fix could turn right |
| fault_code | empty_answer | 12 | - | 12 | 0 | all turned right |
| site_code | empty_answer | 12 | - | 12 | 0 | all turned right |
| technician_id | empty_answer | 12 | - | 12 | 0 | all turned right |
| priority | empty_answer | 6 | - | 6 | 0 | all turned right |
| reported_date | date_differs | 3 | -39 days ×1, -40 days ×1, -73 days ×1 | 0 | 3 | left as labels in doubt |

One-offs at the end of the run, left alone by rule (1): `priority` c0025 characters_differ (3→2), cause "response-time line instead of priority".

## The journey graph

196 nodes and 490 relationships (LadybugDB 0.15.3), rebuilt from the records. The trainer wrote 4 journey entries: 10 solutions and 3 rival explanations, across 11 named causes, with 0 link(s) between causes. Reads of the graph by the trainer during the run: {'shown': 3}.

Error type against kind of fix, as the graph holds it for this run (a proposal with two kinds counts for both):

| Error type | Kind of fix | Tried | Accepted | Mean gain of the accepted |
| --- | --- | --- | --- | --- |
| label_not_in_docs | rule | 3 | 3 | +67.7 |
| label_not_in_docs | keyed rule | 1 | 1 | +35.5 |
| label_not_in_docs | mapping | 1 | 1 | +163.0 |
| label_not_in_docs | no edit proposed | 1 | 0 |  |

The journey as a graph: error types, the causes named under them, the experiments that addressed each cause, the solutions proposed, consultations and the bundle versions produced.

```mermaid
flowchart LR
    E_0001["E-0001 · bootstrap<br/>accepted +222.0"]:::ok
    E_0002["E-0002 · fix<br/>accepted +163.0"]:::ok
    E_0003["E-0003 · fix<br/>accepted +35.5"]:::ok
    E_0004["E-0004 · fix<br/>accepted +4.5"]:::ok
    E_0005["E-0005 · fix<br/>no_change "]:::no
    cause_site_code_from_site_name(["site code from site name<br/>12 cases"]):::cause
    cause_site_code_from_site_name --> E_0002
    cause_code_derived_from_fault_class(["code derived from fault class<br/>12 cases"]):::cause
    cause_code_derived_from_fault_class --> E_0002
    cause_id_derivable_from_technician_name(["id derivable from technician name<br/>12 cases"]):::cause
    cause_id_derivable_from_technician_name --> E_0002
    cause_urgent_word_unmapped(["urgent word unmapped<br/>7 cases"]):::cause
    cause_urgent_word_unmapped --> E_0003
    cause_response_time_line_instead_of_priority(["response-time line instead of priority<br/>5 cases"]):::cause
    cause_response_time_line_instead_of_priority --> E_0003
    cause_normal_labelled_p2(["normal labelled p2<br/>1 cases"]):::cause
    cause_normal_labelled_p2 --> E_0004
    cause_leading_zeros_stripped_in_label(["leading zeros stripped in label<br/>11 cases"]):::cause
    cause_leading_zeros_stripped_in_label --> E_0003
    cause_response_time_hours_mapped_wrong(["response-time hours mapped wrong<br/>4 cases"]):::cause
    cause_response_time_hours_mapped_wrong --> E_0004
    cause_2_hour_response_unmapped(["2-hour response unmapped<br/>3 cases"]):::cause
    cause_2_hour_response_unmapped --> E_0004
    cause_label_date_not_in_documents(["label date not in documents<br/>3 cases"]):::cause
    cause_label_date_not_in_documents --> E_0005
    label_not_in_docs{{"label_not_in_docs"}}:::etype
    label_not_in_docs --> cause_label_date_not_in_documents
    label_not_in_docs --> cause_2_hour_response_unmapped
    label_not_in_docs --> cause_response_time_hours_mapped_wrong
    label_not_in_docs --> cause_leading_zeros_stripped_in_label
    label_not_in_docs --> cause_normal_labelled_p2
    label_not_in_docs --> cause_response_time_line_instead_of_priority
    label_not_in_docs --> cause_urgent_word_unmapped
    label_not_in_docs --> cause_id_derivable_from_technician_name
    label_not_in_docs --> cause_code_derived_from_fault_class
    label_not_in_docs --> cause_site_code_from_site_name
    S_E_0002_1[/"mapping: learn_mapping from site_name to site_co…"/]:::sol
    E_0002 --> S_E_0002_1
    S_E_0002_2[/"mapping: learn_mapping from fault_class to fault…"/]:::sol
    E_0002 --> S_E_0002_2
    S_E_0002_3[/"mapping: learn_mapping from technician_name to t…"/]:::sol
    E_0002 --> S_E_0002_3
    S_E_0003_1[/"rule: Card map: Urgent = P1."/]:::sol
    E_0003 --> S_E_0003_1
    S_E_0003_2[/"rule: Map the hours: 4 = P1, 8 = P2, 48 = P3."/]:::sol
    E_0003 --> S_E_0003_2
    S_E_0003_3[/"keyed rule: Strip leading zeros, keyed on Fenwick C…"/]:::sol
    E_0003 --> S_E_0003_3
    S_E_0004_1[/"rule: Treat a response window of 4 hours or l…"/]:::sol
    E_0004 --> S_E_0004_1
    S_E_0004_2[/"none: The same hours value carries different…"/]:::sol
    E_0004 --> S_E_0004_2
    S_E_0004_3[/"none: One-off; no fix."/]:::sol
    E_0004 --> S_E_0004_3
    S_E_0005_1[/"none: No edit. The labels cannot be derived f…"/]:::sol
    E_0005 --> S_E_0005_1
    C_0001(("C-0001<br/>senior, opened by the trainer")):::senior
    C_0001 --> E_0005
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

10 items · by kind {'fixing': 3, 'data': 3, 'extractor': 1, 'behaviour': 2, 'generalising': 1} · by status {'candidate': 10} · senior operations {'applied': 14}.
0 items were opened by the trainer at least once; 2 were cited as used in a proposal; the trainer found 0 false on this problem.

## Cost

| Role | Calls | Cost | Model time |
| --- | --- | --- | --- |
| extractor | 1058 | $1.36 | 198 min |
| trainer | 35 | $1.52 | 7 min |
| senior | 16 | $1.31 | 5 min |

Total: $4.19 over 1109 model calls.

## Against the hidden truth (synthetic data only; no agent sees this)

- Planted label problems in training and validation: {'missing_doc': 30, 'corrupt': 100, 'unseen_key': 3}.
- Code flagged 123 cells; 85 of them are planted problems (precision 69%, recall 64%; caught by kind {'missing_doc': 15, 'corrupt': 67, 'unseen_key': 3}).
- Of 64 planted wrong labels in training, the shipped bundle reproduces 0 and answers 64 with the true value instead.
- val: 86.7% against the labels (the most an honest bundle could score is 89.4%: the cells whose label is right and can be reached), 93.0% against the truth (ceiling 96.1%: the cells some document can answer). On cells with nothing planted the bundle scores 96.4%. Mapped code: 1.0 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 36, reproduced by the bundle: 1.
- test: 90.6% against the labels (the most an honest bundle could score is 93.7%: the cells whose label is right and can be reached), 95.4% against the truth (ceiling 99.4%: the cells some document can answer). On cells with nothing planted the bundle scores 96.3%. Mapped code: 0.914 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 31, reproduced by the bundle: 2.
- Suspect labels: the senior checked 8 cells blind and 5 were marked; 5 of those are truly wrong labels.
- Share of all labels that differ from the truth: 6.1%.

Accuracy against the truth on the test split, by planted scenario (cells that some document can answer):

| Scenario | Test cells | Right |
| --- | --- | --- |
| conflict | 14 | 100.0% |
| downtime in hours | 20 | 98.3% |
| draft | 24 | 100.0% |
| estimate differs from actual | 22 | 98.5% |
| follow-up from the remark | 22 | 63.6% |
| hours as colon | 12 | 100.0% |
| hours as decimal | 13 | 97.4% |
| hours as h_min | 5 | 100.0% |
| keyed | 6 | 66.7% |
| label corrupt | 31 | 89.2% |
| locale | 60 | 98.9% |
| parts cost not printed | 19 | 98.2% |
| planned differs from actual | 14 | 97.6% |
| priority from response time | 12 | 100.0% |
| total not printed | 20 | 86.7% |
| warranty not printed | 14 | 85.7% |

