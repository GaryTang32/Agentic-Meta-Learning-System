# Run report: `T-104-cold`

Problem `workorders` · backend `claude-cli` · extractor `haiku`, trainer `sonnet`, senior `opus` · knowledge base `on` · flow `full` (moves chosen by the trainer, asking the senior on).

Built by `amls report` from the workspace records.

## Accuracy by sealed bundle

| Bundle | Round | Training raw | Training clean | Validation raw | Validation clean | Coverage | Cells that flipped | Spent so far |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v000 | 0 | 48.8% | 49.0% | 49.4% | 49.6% | 99.6% | 8 | $0.26 |
| v002 | 1 | 84.4% | 90.1% | 84.1% | 89.7% | 93.6% | 0 | $1.11 |
| v003 | 2 | 91.6% | 98.0% | 89.4% | 96.5% | 93.1% | 2 | $2.92 |
| v003 | 3 | 91.6% | 98.0% | 89.4% | 96.5% | 93.1% | 2 | $3.57 |
| v003 | 4 | 91.6% | 98.0% | 89.4% | 96.5% | 93.1% | 2 | $3.98 |

Locked test split, used 1 time(s): shipped bundle `v003` scores **89.9%** raw; the empty bundle scores 47.0%.

## Round 0

- Noise floor: 8 of 1080 training cells flipped between two runs of the same bundle.
- Label audit: 64.2% of training labels have a path from the documents found by code ({'direct': 492, 'mapped': 104, 'normalised': 97, 'unexplained': 387}).

## Experiments

| ID | Round | Step | Target | KB | Fix types | Predicted fixed | Measured fixed / broken | Gain | Threshold | Verdict | Why |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E-0001 | 1 | bootstrap | all fields | on | rule | 90 | 241 / 5 | +240.0 | 4.0 | accepted |  |
| E-0002 | 1 | fix | fault_code, priority, technician_id | on | mapping, rule | 30 | 143 / 0 | +143.5 | 2.0 | accepted |  |
| E-0003 | 2 | fix | site_code, asset_tag | on | keyed rule, mapping, rule | 54 | 78 / 0 | +78.0 | 2.0 | accepted | after asking the senior (C-0001) |
| E-0004 | 2 | fix | fault_code | on | - | 0 | - | - | - | no_change | after asking the senior (C-0002) · the trainer proposed no edits |
| E-0005 | 3 | fix | labour_hours | on | - | 0 | - | - | - | no_change | after asking the senior (C-0003) · the trainer proposed no edits |

Totals: {"total": 5, "accepted": 3, "no_change": 2}. Repair turns: 0 offered, 0 accepted afterwards. Rethinks after a failure: 0 required, 0 written, 0 of the proposals that followed passed the gate. Skills the trainer loaded for itself: none. Mean of predicted minus measured fixes: -96.0 cells over 3 scored predictions.

## The trainer's moves

| Round | Step | Move | Fields | Chosen by | Why |
| --- | --- | --- | --- | --- | --- |
| 1 | 0 | bootstrap | - | code | the bundle is empty |
| 1 | 1 | fix | fault_code, priority, technician_id | trainer | These three fields fail on nearly every cell and the labels are not in the documents, so they probably share a cause. The likely cause is a  |
| 2 | 0 | fix | site_code, asset_tag | trainer | These two fields hold most of the remaining stable errors (40 of 40 and 13 of 40), and both are flagged as labels that don't appear in the d |
| 2 | 1 | fix | fault_code | trainer | fault_code has the most stable errors left (5 on 40 clean cells), all hinted as label_not_in_docs. I'll check crosstab and label_profile fir |
| 3 | 0 | fix | labour_hours | trainer | labour_hours has the most open stable errors outside the closed fault_code (3 of 40 clean cells, with a wrong_candidate hint). I'll start th |
| 3 | 1 | stop | - | code, overruling the trainer | overruled: fault_class has fewer than 3 stable errors · fault_class is the one open field with several stable errors (2), and both are `wrong_candidate`, which a card rule on which candidate wins  |
| 4 | 0 | stop | - | trainer | Nothing the bundle can express would fix what is left. The open errors are one-offs or labels not found in the documents, and the two fields |

1 of 7 moves were overruled by code.

## Consultations with the senior

| ID | Round | During | Topic | Rounds | Closed by | Cost | Proposal that followed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C-0001 | 2 | fixing site_code, asset_tag (round 2) | asset_tag zero-stripping labels | 1 | the trainer's step ending | $0.15 | E-0003 accepted |
| C-0002 | 2 | fixing fault_code (round 2) | fault_code residual errors: noise or rule? | 2 | the trainer's step ending | $0.29 | E-0004 no_change |
| C-0003 | 3 | fixing labour_hours (round 3) | labour_hours: no edit, labels look wrong | 1 | the trainer's step ending | $0.17 | E-0005 no_change |

3 proposals followed a consultation; 1 of them passed the gate. Code removed 0 edit block(s) the senior wrote. Total cost of consultations: $0.61.

## The learning method

- **Notes.** 67 notes, one per error cell: by suggested fix {'mapping': 42, 'rule': 11, 'none': 8, 'tool': 6}; now {'resolved': 58, 'open': 9}. Code dropped 0 edit(s) whose notes came from too few cases.
- **Test runs.** 2 small-sample test(s): {'code': 2}.
- **Code's check before the full run.** 4 proposal(s) checked; 0 had a problem (lint 0, evidence bar 0, a field broken on the small test 0) and the trainer had one turn to revise; 0 of those were then accepted by the gate.
- **Extraction plan.** The shipped bundle fills the fields in 1 model call(s) per case.
- **Lessons.** By author and status: {'trainer: candidate': 2, 'senior: candidate': 5, 'senior: disputed': 1}.
- **The senior.** Consultations opened by {'the trainer': 3}; 3 began with its own blind diagnosis; 3 ended with a direction; code escalated 0 time(s), 0 of them without waiting for the trainer to choose the field.

| Consultation | The senior's prediction | Experiment that followed | Verdict | Gain |
| --- | --- | --- | --- | --- |
| C-0001 | I expect stripped labels to be at least 90% concentrated in 2 sites. A rule limited to those sites would fix 10 of the 1 | E-0003 | accepted | 78.0 |
| C-0002 | I expect at least 3 deviating-but-correct cases, and the code printed in at least 80% of them. That means the field clos | E-0004 | no_change | None |
| C-0003 | 0 cases other than c0016 follow the estimate. c0016's total_cost implies 8.00 hours. | E-0005 | no_change | None |

Coaching notes now in the trainer's brief: Before proposing no edit, run the test your own `would_disprove` names. If you skip it, record the field as open, not as noise. · Diagnose from the full `errors` list of the field, not the visible subset, and state in the diagnosis how many of the stable errors you examined. · At each step, open every knowledge base item whose `applies_when` matches your situation. No item has been opened in three rounds.

## Asking in place of guessing

Every fix proposal states its doubt, or none. Two decisions go to the senior whatever it states: proposing no edit, and leaving alone a cause that enough cases show. Of 4 fix proposals, 0 stated a doubt and 2 made such a decision; 2 needed the senior in all. 2 of those went to the senior, 0 only after code sent the answer back; 0 could not be asked because the round's allowance was used up. 0 proposal(s) were submitted with a doubt still open. Fields left as they are after the senior checked: fault_code, labour_hours.
3 consultation(s), rounds in each: [1, 2, 1] (limit 3); the longest message was 1883 characters.

## Patterns behind the errors

Every note of the run, counted by code by how the extractor's answer differs from the label. A pattern is the general form; the instances are what was seen. In this run the trainer was shown these rows before each fix and told to write the fix for the pattern, to count several instances together, and to leave a cause that fewer than 2 open cases show.

| Field | Pattern | Cases | Instances seen | Turned right | Still open | Reading of what is open |
| --- | --- | --- | --- | --- | --- | --- |
| asset_tag | another_value | 12 | - | 11 | 1 | left as labels in doubt |
| fault_code | empty_answer | 12 | - | 11 | 1 | one-off: 1 case, left alone |
| priority | empty_answer | 12 | - | 12 | 0 | all turned right |
| site_code | empty_answer | 12 | - | 12 | 0 | all turned right |
| technician_id | empty_answer | 12 | - | 12 | 0 | all turned right |
| fault_code | characters_differ | 4 | 2→3 ×1, 5→2 ×1, 2→5 ×1, 3→2 ×1, 2→8 ×1, 5→7 ×1, 8→2 ×1, 8→5 ×1 | 0 | 4 | left as labels in doubt |
| labour_hours | number_differs | 3 | - | 0 | 3 | left as labels in doubt |

One-offs at the end of the run, left alone by rule (1): `fault_code` c0028 empty_answer, cause "code derived from fault class".

## The journey graph

188 nodes and 474 relationships (LadybugDB 0.15.3), rebuilt from the records. The trainer wrote 4 journey entries: 11 solutions and 3 rival explanations, across 11 named causes, with 1 link(s) between causes. Reads of the graph by the trainer during the run: {'shown': 3}.

Error type against kind of fix, as the graph holds it for this run (a proposal with two kinds counts for both):

| Error type | Kind of fix | Tried | Accepted | Mean gain of the accepted |
| --- | --- | --- | --- | --- |
| label_not_in_docs | rule | 2 | 2 | +110.8 |
| label_not_in_docs | mapping | 2 | 2 | +110.8 |
| label_not_in_docs | keyed rule | 1 | 1 | +78.0 |
| label_not_in_docs | no edit proposed | 2 | 0 |  |
| wrong_candidate | no edit proposed | 1 | 0 |  |

The journey as a graph: error types, the causes named under them, the experiments that addressed each cause, the solutions proposed, consultations and the bundle versions produced.

```mermaid
flowchart LR
    E_0001["E-0001 · bootstrap<br/>accepted +240.0"]:::ok
    E_0002["E-0002 · fix<br/>accepted +143.5"]:::ok
    E_0003["E-0003 · fix<br/>accepted +78.0"]:::ok
    E_0004["E-0004 · fix<br/>no_change "]:::no
    E_0005["E-0005 · fix<br/>no_change "]:::no
    cause_code_derived_from_fault_class(["code derived from fault class<br/>12 cases"]):::cause
    cause_code_derived_from_fault_class --> E_0002
    cause_response_hours_not_mapped(["response hours not mapped<br/>5 cases"]):::cause
    cause_response_hours_not_mapped --> E_0002
    cause_priority_word_not_mapped(["priority word not mapped<br/>7 cases"]):::cause
    cause_priority_word_not_mapped --> E_0002
    cause_id_derived_from_technician_name(["id derived from technician name<br/>12 cases"]):::cause
    cause_id_derived_from_technician_name --> E_0002
    cause_site_code_mapped_from_site_name(["site_code mapped from site_name<br/>12 cases"]):::cause
    cause_site_code_mapped_from_site_name --> E_0003
    cause_leading_zeros_stripped_in_label(["leading zeros stripped in label<br/>11 cases"]):::cause
    cause_leading_zeros_stripped_in_label --> E_0003
    cause_label_not_in_documents(["label not in documents<br/>1 cases"]):::cause
    cause_label_not_in_documents --> E_0003
    cause_label_not_derivable_from_fault_class(["label not derivable from fault class<br/>4 cases"]):::cause
    cause_label_not_derivable_from_fault_class --> E_0004
    cause_label_not_derivable_from_documents(["label not derivable from documents<br/>1 cases"]):::cause
    cause_label_not_derivable_from_documents --> E_0005
    cause_label_contradicts_documents(["label contradicts documents<br/>1 cases"]):::cause
    cause_label_contradicts_documents --> E_0005
    cause_label_equals_estimate_not_time_on_site(["label equals estimate not time on site<br/>1 cases"]):::cause
    cause_label_equals_estimate_not_time_on_site --> E_0005
    wrong_candidate{{"wrong_candidate"}}:::etype
    wrong_candidate --> cause_label_equals_estimate_not_time_on_site
    label_not_in_docs{{"label_not_in_docs"}}:::etype
    label_not_in_docs --> cause_label_contradicts_documents
    label_not_in_docs --> cause_label_not_derivable_from_documents
    label_not_in_docs --> cause_label_not_derivable_from_fault_class
    label_not_in_docs --> cause_label_not_in_documents
    label_not_in_docs --> cause_leading_zeros_stripped_in_label
    label_not_in_docs --> cause_site_code_mapped_from_site_name
    label_not_in_docs --> cause_id_derived_from_technician_name
    label_not_in_docs --> cause_priority_word_not_mapped
    label_not_in_docs --> cause_response_hours_not_mapped
    label_not_in_docs --> cause_code_derived_from_fault_class
    S_E_0002_1[/"mapping: learn_mapping from fault_class to fault…"/]:::sol
    E_0002 --> S_E_0002_1
    S_E_0002_2[/"mapping: learn_mapping from technician_name to t…"/]:::sol
    E_0002 --> S_E_0002_2
    S_E_0002_3[/"rule: Map Urgent to P1, High to P2 and Normal…"/]:::sol
    E_0002 --> S_E_0002_3
    S_E_0002_4[/"rule: Map 4 h to P1, 8 h to P2, and anything…"/]:::sol
    E_0002 --> S_E_0002_4
    S_E_0003_1[/"mapping: learn_mapping from site_name to site_co…"/]:::sol
    E_0003 --> S_E_0003_1
    S_E_0003_2[/"keyed rule: Keyed rules on the two site names that…"/]:::sol
    E_0003 --> S_E_0003_2
    S_E_0003_3[/"none: A one-off in a single case that is prob…"/]:::sol
    E_0003 --> S_E_0003_3
    S_E_0004_1[/"none: Leave the cause alone. Five cases show…"/]:::sol
    E_0004 --> S_E_0004_1
    S_E_0005_1[/"none: Leave alone as a suspect label; one cas…"/]:::sol
    E_0005 --> S_E_0005_1
    S_E_0005_2[/"none: Leave alone as a suspect label; the inv…"/]:::sol
    E_0005 --> S_E_0005_2
    S_E_0005_3[/"none: Leave alone as a suspect label; total_c…"/]:::sol
    E_0005 --> S_E_0005_3
    C_0001(("C-0001<br/>senior, opened by the trainer")):::senior
    C_0001 --> E_0003
    C_0002(("C-0002<br/>senior, opened by the trainer")):::senior
    C_0002 --> E_0004
    C_0003(("C-0003<br/>senior, opened by the trainer")):::senior
    C_0003 --> E_0005
    v001[("v001")]:::bundle
    E_0001 --> v001
    v002[("v002")]:::bundle
    E_0002 --> v002
    v003[("v003")]:::bundle
    E_0003 --> v003
    classDef ok fill:#d8f5e9,stroke:#00b894,color:#191919
    classDef no fill:#f3f3f3,stroke:#9a9a9a,color:#191919
    classDef cause fill:#e3effd,stroke:#257de0,color:#191919
    classDef etype fill:#fff3d6,stroke:#f2a600,color:#191919
    classDef sol fill:#fde8de,stroke:#f47230,color:#191919
    classDef senior fill:#fbe6ef,stroke:#ee7fac,color:#191919
    classDef bundle fill:#ffffff,stroke:#666666,color:#191919
```

## Knowledge base

8 items · by kind {'fixing': 2, 'data': 3, 'behaviour': 3} · by status {'candidate': 7, 'disputed': 1} · senior operations {'applied': 14}.
0 items were opened by the trainer at least once; 2 were cited as used in a proposal; the trainer found 1 false on this problem (K-0003).

## Cost

| Role | Calls | Cost | Model time |
| --- | --- | --- | --- |
| extractor | 930 | $1.19 | 173 min |
| trainer | 33 | $1.35 | 6 min |
| senior | 20 | $1.67 | 6 min |

Total: $4.20 over 983 model calls.

## Against the hidden truth (synthetic data only; no agent sees this)

- Planted label problems in training and validation: {'corrupt': 90, 'missing_doc': 18, 'unseen_key': 3}.
- Code flagged 112 cells; 77 of them are planted problems (precision 69%, recall 69%; caught by kind {'corrupt': 65, 'missing_doc': 12}).
- Of 62 planted wrong labels in training, the shipped bundle reproduces 0 and answers 62 with the true value instead.
- val: 89.4% against the labels (the most an honest bundle could score is 92.0%: the cells whose label is right and can be reached), 94.2% against the truth (ceiling 97.2%: the cells some document can answer). On cells with nothing planted the bundle scores 96.7%. Mapped code: 0.889 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 28, reproduced by the bundle: 1.
- test: 89.9% against the labels (the most an honest bundle could score is 91.3%: the cells whose label is right and can be reached), 95.4% against the truth (ceiling 97.2%: the cells some document can answer). On cells with nothing planted the bundle scores 97.9%. Mapped code: 1.0 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 32, reproduced by the bundle: 1.
- Suspect labels: the senior checked 8 cells blind and 3 were marked; 3 of those are truly wrong labels.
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
| label corrupt | 32 | 95.8% |
| locale | 33 | 100.0% |
| parts cost not printed | 17 | 96.1% |
| planned differs from actual | 17 | 100.0% |
| priority from response time | 8 | 95.8% |
| report missing | 24 | 100.0% |
| total not printed | 17 | 96.1% |
| warranty not printed | 21 | 61.9% |

