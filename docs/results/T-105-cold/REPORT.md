# Run report: `T-105-cold`

Problem `workorders` · backend `claude-cli` · extractor `haiku`, trainer `sonnet`, senior `opus` · knowledge base `on` · flow `full` (moves chosen by the trainer, asking the senior on).

Built by `amls report` from the workspace records.

## Accuracy by sealed bundle

| Bundle | Round | Training raw | Training clean | Validation raw | Validation clean | Coverage | Cells that flipped | Spent so far |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v000 | 0 | 49.6% | 49.9% | 47.2% | 47.3% | 99.6% | 14 | $0.27 |
| v002 | 1 | 78.8% | 83.3% | 78.8% | 84.3% | 93.8% | 55 | $1.33 |
| v004 | 2 | 84.5% | 90.2% | 82.1% | 88.3% | 93.1% | 12 | $3.68 |
| v004 | 3 | 84.5% | 90.2% | 82.1% | 88.3% | 93.1% | 12 | $4.60 |
| v004 | 4 | 84.5% | 90.2% | 82.1% | 88.3% | 93.1% | 12 | $5.01 |

Locked test split, used 1 time(s): shipped bundle `v004` scores **81.7%** raw; the empty bundle scores 48.6%.

## Round 0

- Noise floor: 14 of 1080 training cells flipped between two runs of the same bundle.
- Label audit: 57.4% of training labels have a path from the documents found by code ({'direct': 485, 'mapped': 55, 'normalised': 80, 'unexplained': 460}).

## Experiments

| ID | Round | Step | Target | KB | Fix types | Predicted fixed | Measured fixed / broken | Gain | Threshold | Verdict | Why |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E-0001 | 1 | bootstrap | all fields | on | rule | 130 | 287 / 0 | +295.0 | 5.3 | accepted |  |
| E-0002 | 1 | fix | site_code, technician_id | on | mapping | 40 | 16 / 0 | +27.5 | 4.8 | accepted | after asking the senior (C-0001) |
| E-0003 | 2 | fix | technician_id, priority | on | rule | 10 | 27 / 1 | +28.0 | 2.0 | accepted | after asking the senior (C-0002) |
| E-0004 | 2 | fix | technician_id, site_code, asset_tag | on | rule | 3 | 8 / 0 | +20.5 | 5.0 | accepted | after asking the senior (C-0003) |
| E-0005 | 3 | fix | asset_tag, site_code | on | - | 0 | - | - | - | no_change | after asking the senior (C-0004) · the trainer proposed no edits |

Totals: {"total": 5, "accepted": 4, "no_change": 1}. Repair turns: 0 offered, 0 accepted afterwards. Rethinks after a failure: 0 required, 0 written, 0 of the proposals that followed passed the gate. Skills the trainer loaded for itself: none. Mean of predicted minus measured fixes: -38.75 cells over 4 scored predictions.

## The trainer's moves

| Round | Step | Move | Fields | Chosen by | Why |
| --- | --- | --- | --- | --- | --- |
| 1 | 0 | bootstrap | - | code | the bundle is empty |
| 1 | 1 | fix | site_code, technician_id | trainer | Both fields are wrong in all 40 clean cells and the label is not in the documents. That suggests a code that follows from a name printed in  |
| 2 | 0 | fix | technician_id, priority | trainer | These two have the most stable errors, 40 of 40 and 18 of 40, and the code hints say the label is not in the documents for either. That poin |
| 2 | 1 | fix | technician_id, site_code, asset_tag | trainer | All three fields have stable errors that code hints as label_not_in_docs. technician_id is wrong in 40 of 40 clean cells, while technician_n |
| 3 | 0 | fix | asset_tag, site_code | trainer | technician_id is blocked because its only predictive key is unapproved, and I'm recording that once and moving on. asset_tag (13 stable erro |
| 3 | 1 | stop | - | trainer | The only large error block, technician_id, is blocked by an unapproved key, and site_code and asset_tag are closed after the senior's check. |
| 4 | 0 | stop | - | trainer | technician_id is not derivable from the documents with approved keys, and the senior agreed. The remaining non-label errors (warranty 2, rep |

0 of 7 moves were overruled by code.

## Consultations with the senior

| ID | Round | During | Topic | Rounds | Closed by | Cost | Proposal that followed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C-0001 | 1 | fixing site_code, technician_id (round 1) | technician_id labels not derivable | 1 | the trainer's step ending | $0.14 | E-0002 accepted |
| C-0002 | 2 | fixing technician_id, priority (round 2) | technician_id with no approved key | 1 | the trainer's step ending | $0.12 | E-0003 accepted |
| C-0003 | 2 | fixing technician_id, site_code, asset_tag (round 2) | technician_id key | 1 | the trainer's step ending | $0.16 | E-0004 accepted |
| C-0004 | 3 | fixing asset_tag, site_code (round 3) | asset_tag zero-strip left alone | 1 | the trainer's step ending | $0.15 | E-0005 no_change |
| C-0005 | 4 | choosing the next move (round 4) | technician_id: stop? | 1 | the trainer's step ending | $0.07 | - |

4 proposals followed a consultation; 3 of them passed the gate. Code removed 0 edit block(s) the senior wrote. Total cost of consultations: $0.64.

## The learning method

- **Notes.** 83 notes, one per error cell: by suggested fix {'mapping': 45, 'none': 13, 'rule': 16, 'tool': 9}; now {'resolved': 26, 'open': 57}. Code dropped 0 edit(s) whose notes came from too few cases.
- **Test runs.** 3 small-sample test(s): {'code': 3}.
- **Code's check before the full run.** 4 proposal(s) checked; 3 had a problem (lint 1, evidence bar 0, a field broken on the small test 2) and the trainer had one turn to revise; 2 of those were then accepted by the gate.
- **Extraction plan.** The shipped bundle fills the fields in 1 model call(s) per case.
- **Lessons.** By author and status: {'trainer: candidate': 3, 'senior: candidate': 6}.
- **The senior.** Consultations opened by {'the trainer': 5}; 4 began with its own blind diagnosis; 4 ended with a direction; code escalated 0 time(s), 0 of them without waiting for the trainer to choose the field.

| Consultation | The senior's prediction | Experiment that followed | Verdict | Gain |
| --- | --- | --- | --- | --- |
| C-0001 | site_code: 90% or more of multi-case names map to their most common code. technician_id: 75–85%, with Elsie's c0032 amon | E-0002 | accepted | 27.5 |
| C-0002 | About 7 priority cells fixed, at most 1 broken. | E-0003 | accepted | 28.0 |
| C-0003 | None of the three crosstabs reaches 80%. The best one, site_name, lands around 40%. The expected technician_id fix from  | E-0004 | accepted | 20.5 |
| C-0004 | No feature reaches the threshold, so 0 asset_tag cells are fixed this round. | E-0005 | no_change | None |

Coaching notes now in the trainer's brief: Before you size an error class or close a field, read the full `errors` list and the `label_profile` shapes and quote that count, not the tally from your notes. · Open every knowledge-base item you have never opened and whose applies-when matches your next target before you diagnose; three items have never been read, one of them about a card line overriding loaded memory, which is your …[truncated] · When the largest remaining blocks are capped by label noise, stop on that field and move to the next field whose errors include a non-label hint, such as `reading` or `wrong_candidate`.

## Asking in place of guessing

Every fix proposal states its doubt, or none. Two decisions go to the senior whatever it states: proposing no edit, and leaving alone a cause that enough cases show. Of 4 fix proposals, 2 stated a doubt and 1 made such a decision; 2 needed the senior in all. 2 of those went to the senior, 0 only after code sent the answer back; 0 could not be asked because the round's allowance was used up. 1 proposal(s) were submitted with a doubt still open. Fields left as they are after the senior checked: asset_tag, site_code.
5 consultation(s), rounds in each: [1, 1, 1, 1, 1] (limit 3); the longest message was 1993 characters.

## Patterns behind the errors

Every note of the run, counted by code by how the extractor's answer differs from the label. A pattern is the general form; the instances are what was seen. In this run the trainer was shown these rows before each fix and told to write the fix for the pattern, to count several instances together, and to leave a cause that fewer than 2 open cases show.

| Field | Pattern | Cases | Instances seen | Turned right | Still open | Reading of what is open |
| --- | --- | --- | --- | --- | --- | --- |
| technician_id | empty_answer | 36 | - | 0 | 36 | open: 33 cases a fix could turn right |
| site_code | empty_answer | 19 | - | 14 | 5 | open: 2 cases a fix could turn right |
| asset_tag | another_value | 13 | - | 0 | 13 | open: 9 cases a fix could turn right |
| priority | characters_differ | 12 | 2→3 ×9, 2→1 ×3 | 12 | 0 | all turned right |
| site_code | another_value | 3 | - | 0 | 3 | left as labels in doubt |

## The journey graph

225 nodes and 572 relationships (LadybugDB 0.15.3), rebuilt from the records. The trainer wrote 4 journey entries: 14 solutions and 4 rival explanations, across 10 named causes, with 0 link(s) between causes. Reads of the graph by the trainer during the run: {'shown': 3}.

Error type against kind of fix, as the graph holds it for this run (a proposal with two kinds counts for both):

| Error type | Kind of fix | Tried | Accepted | Mean gain of the accepted |
| --- | --- | --- | --- | --- |
| label_not_in_docs | rule | 2 | 2 | +24.2 |
| label_not_in_docs | mapping | 1 | 1 | +27.5 |
| label_not_in_docs | no edit proposed | 1 | 0 |  |

The journey as a graph: error types, the causes named under them, the experiments that addressed each cause, the solutions proposed, consultations and the bundle versions produced.

```mermaid
flowchart LR
    E_0001["E-0001 · bootstrap<br/>accepted +295.0"]:::ok
    E_0002["E-0002 · fix<br/>accepted +27.5"]:::ok
    E_0003["E-0003 · fix<br/>accepted +28.0"]:::ok
    E_0004["E-0004 · fix<br/>accepted +20.5"]:::ok
    E_0005["E-0005 · fix<br/>no_change "]:::no
    cause_code_not_printed_derived_from_site_name(["code not printed, derived from site name<br/>12 cases"]):::cause
    cause_code_not_printed_derived_from_site_name --> E_0002
    cause_id_derived_from_technician_name(["id derived from technician name<br/>33 cases"]):::cause
    cause_id_derived_from_technician_name --> E_0004
    cause_id_derived_from_technician_name --> E_0003
    cause_id_derived_from_technician_name --> E_0002
    cause_minority_id_for_a_name(["minority id for a name<br/>3 cases"]):::cause
    cause_minority_id_for_a_name --> E_0003
    cause_minority_id_for_a_name --> E_0002
    cause_normal_labelled_p3(["normal labelled p3<br/>4 cases"]):::cause
    cause_normal_labelled_p3 --> E_0003
    cause_no_priority_line_response_hours_deadline(["no priority line, response-hours deadline<br/>8 cases"]):::cause
    cause_no_priority_line_response_hours_deadline --> E_0003
    cause_memory_value_ignored(["memory value ignored<br/>4 cases"]):::cause
    cause_memory_value_ignored --> E_0004
    cause_same_site_name_different_code(["same site name, different code<br/>4 cases"]):::cause
    cause_same_site_name_different_code --> E_0005
    cause_code_not_printed_no_memory_for_site(["code not printed, no memory for site<br/>2 cases"]):::cause
    cause_code_not_printed_no_memory_for_site --> E_0005
    cause_leading_zeros_stripped_in_label(["leading zeros stripped in label<br/>9 cases"]):::cause
    cause_leading_zeros_stripped_in_label --> E_0005
    cause_leading_zeros_stripped_in_label --> E_0004
    cause_label_not_derivable_from_docs(["label not derivable from docs<br/>4 cases"]):::cause
    cause_label_not_derivable_from_docs --> E_0005
    label_not_in_docs{{"label_not_in_docs"}}:::etype
    label_not_in_docs --> cause_label_not_derivable_from_docs
    label_not_in_docs --> cause_leading_zeros_stripped_in_label
    label_not_in_docs --> cause_code_not_printed_no_memory_for_site
    label_not_in_docs --> cause_same_site_name_different_code
    label_not_in_docs --> cause_memory_value_ignored
    label_not_in_docs --> cause_no_priority_line_response_hours_deadline
    label_not_in_docs --> cause_normal_labelled_p3
    label_not_in_docs --> cause_minority_id_for_a_name
    label_not_in_docs --> cause_id_derived_from_technician_name
    label_not_in_docs --> cause_code_not_printed_derived_from_site_name
    S_E_0002_1[/"mapping: learn_mapping from site_name to site_co…"/]:::sol
    E_0002 --> S_E_0002_1
    S_E_0002_2[/"none: No edit this round: technician_name is…"/]:::sol
    E_0002 --> S_E_0002_2
    S_E_0002_3[/"none: One case only, so it is a one-off and g…"/]:::sol
    E_0002 --> S_E_0002_3
    S_E_0003_1[/"rule: Change the card so Normal maps to P3."/]:::sol
    E_0003 --> S_E_0003_1
    S_E_0003_2[/"rule: When there is no Priority line, map a 4…"/]:::sol
    E_0003 --> S_E_0003_2
    S_E_0003_3[/"none: No edit: technician_name is not an appr…"/]:::sol
    E_0003 --> S_E_0003_3
    S_E_0003_4[/"none: A one-off, so no rule."/]:::sol
    E_0003 --> S_E_0003_4
    S_E_0004_1[/"rule: Rewrite the site_code card as a numbere…"/]:::sol
    E_0004 --> S_E_0004_1
    S_E_0004_2[/"none: The approved keys are near chance, and…"/]:::sol
    E_0004 --> S_E_0004_2
    S_E_0004_3[/"none: 47 of 60 labels keep their padding, so…"/]:::sol
    E_0004 --> S_E_0004_3
    S_E_0005_1[/"none: No edit: a strip tool would break about…"/]:::sol
    E_0005 --> S_E_0005_1
    S_E_0005_2[/"none: The labels look wrong or unsupported, a…"/]:::sol
    E_0005 --> S_E_0005_2
    S_E_0005_3[/"none: The labels are suspect and no rule is w…"/]:::sol
    E_0005 --> S_E_0005_3
    S_E_0005_4[/"none: Withdrawn: only 2 of 4 cases agree, so…"/]:::sol
    E_0005 --> S_E_0005_4
    C_0001(("C-0001<br/>senior, opened by the trainer")):::senior
    C_0001 --> E_0002
    C_0002(("C-0002<br/>senior, opened by the trainer")):::senior
    C_0002 --> E_0003
    C_0003(("C-0003<br/>senior, opened by the trainer")):::senior
    C_0003 --> E_0004
    C_0004(("C-0004<br/>senior, opened by the trainer")):::senior
    C_0004 --> E_0005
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

9 items · by kind {'fixing': 3, 'extractor': 1, 'data': 3, 'behaviour': 2} · by status {'candidate': 9} · senior operations {'applied': 14}.
0 items were opened by the trainer at least once; 4 were cited as used in a proposal; the trainer found 0 false on this problem.

## Cost

| Role | Calls | Cost | Model time |
| --- | --- | --- | --- |
| extractor | 1066 | $1.42 | 200 min |
| trainer | 46 | $2.32 | 9 min |
| senior | 19 | $1.49 | 6 min |

Total: $5.23 over 1131 model calls.

## Against the hidden truth (synthetic data only; no agent sees this)

- Planted label problems in training and validation: {'corrupt': 95, 'missing_doc': 24, 'unseen_key': 3}.
- Code flagged 112 cells; 78 of them are planted problems (precision 70%, recall 64%; caught by kind {'corrupt': 62, 'missing_doc': 16}).
- Of 71 planted wrong labels in training, the shipped bundle reproduces 2 and answers 61 with the true value instead.
- val: 82.1% against the labels (the most an honest bundle could score is 91.7%: the cells whose label is right and can be reached), 86.0% against the truth (ceiling 96.1%: the cells some document can answer). On cells with nothing planted the bundle scores 89.0%. Mapped code: 0.963 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 24, reproduced by the bundle: 0.
- test: 81.7% against the labels (the most an honest bundle could score is 90.7%: the cells whose label is right and can be reached), 87.6% against the truth (ceiling 97.2%: the cells some document can answer). On cells with nothing planted the bundle scores 89.4%. Mapped code: 0.914 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 35, reproduced by the bundle: 0.
- Suspect labels: the senior checked 10 cells blind and 1 were marked; 1 of those are truly wrong labels.
- Share of all labels that differ from the truth: 6.0%.

Accuracy against the truth on the test split, by planted scenario (cells that some document can answer):

| Scenario | Test cells | Right |
| --- | --- | --- |
| conflict | 6 | 100.0% |
| downtime in hours | 10 | 100.0% |
| draft | 15 | 100.0% |
| estimate differs from actual | 13 | 97.4% |
| follow-up from the remark | 17 | 98.0% |
| hours as colon | 9 | 100.0% |
| hours as decimal | 14 | 97.6% |
| hours as h_min | 5 | 100.0% |
| keyed | 6 | 0.0% |
| label corrupt | 35 | 92.4% |
| locale | 38 | 93.0% |
| parts cost not printed | 18 | 100.0% |
| planned differs from actual | 14 | 97.6% |
| priority from response time | 11 | 90.9% |
| report missing | 24 | 83.3% |
| total not printed | 16 | 89.6% |
| warranty not printed | 13 | 46.2% |

