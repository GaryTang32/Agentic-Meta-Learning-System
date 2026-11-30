# Run report: `T-102-cold`

Problem `workorders` · backend `claude-cli` · extractor `haiku`, trainer `sonnet`, senior `opus` · knowledge base `on` · flow `full` (moves chosen by the trainer, asking the senior on).

Built by `amls report` from the workspace records.

## Accuracy by sealed bundle

| Bundle | Round | Training raw | Training clean | Validation raw | Validation clean | Coverage | Cells that flipped | Spent so far |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v000 | 0 | 49.5% | 49.6% | 48.0% | 48.3% | 99.6% | 7 | $0.26 |
| v002 | 1 | 83.6% | 87.8% | 81.0% | 85.6% | 94.9% | 24 | $1.31 |
| v003 | 2 | 85.6% | 90.5% | 83.2% | 88.2% | 94.3% | 8 | $3.16 |
| v003 | 3 | 85.6% | 90.5% | 83.2% | 88.2% | 94.3% | 8 | $5.25 |
| v004 | 4 | 87.5% | 92.7% | 84.8% | 90.5% | 94.0% | 18 | $6.45 |
| v004 | 5 | 87.5% | 92.7% | 84.8% | 90.5% | 94.0% | 18 | $7.52 |

Locked test split, used 1 time(s): shipped bundle `v004` scores **85.2%** raw; the empty bundle scores 49.5%.

## Round 0

- Noise floor: 7 of 1080 training cells flipped between two runs of the same bundle.
- Label audit: 54.6% of training labels have a path from the documents found by code ({'direct': 472, 'mapped': 58, 'normalised': 60, 'unexplained': 490}).

## Experiments

| ID | Round | Step | Target | KB | Fix types | Predicted fixed | Measured fixed / broken | Gain | Threshold | Verdict | Why |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E-0001 | 1 | bootstrap | all fields | on | rule | 100 | 203 / 0 | +205.5 | 5.4 | accepted |  |
| E-0002 | 1 | fix | site_code, technician_id, fault_code | on | mapping, rule | 100 | 164 / 1 | +164.0 | 2.0 | accepted |  |
| E-0003 | 2 | fix | warranty | on | memory, rule | 7 | 17 / 2 | +17.0 | 2.0 | accepted | after asking the senior (C-0001) |
| E-0004 | 2 | fix | priority, asset_tag | on | keyed rule, rule | 17 | - | - | - | lint_failed | after asking the senior (C-0002) · keyed rule site_name=Juniper Lane Bakery|asset_tag: contains 1 values that are each the answer to a single tra |
| E-0005 | 3 | fix | priority | on | rule | 30 | 40 / 1 | +39.5 | 4.4 | rejected | after a written rethink · after asking the senior (C-0003) · first try gained +44.0 and damaged total_cost -5.0; repair: still rejected after repair · target field total_cost lost 4.5 cells (allowed 3.3, noise ±1.3) |
| E-0006 | 3 | fix | priority | on | group, rule, tool | 36 | 38 / 9 | +35.0 | 5.1 | rejected | after a written rethink · after asking the senior (C-0004) · first try gained +52.5 and damaged parts_cost -3.0, total_cost -5.5; repair: still rejected after repair · target field parts_cost lost 4.5 cells (allowed 2.2, noise ±0.9) |
| E-0007 | 4 | fix | asset_tag | on | keyed rule, rule | 14 | 20 / 1 | +20.0 | 2.0 | accepted | after a written rethink · after asking the senior (C-0005) |
| E-0008 | 5 | fix | technician_id | on | - | 0 | - | - | - | no_change | after asking the senior (C-0006) · the trainer proposed no edits |

Totals: {"total": 8, "accepted": 4, "lint_failed": 1, "rejected": 2, "no_change": 1}. Repair turns: 2 offered, 0 accepted afterwards. Rethinks after a failure: 3 required, 3 written, 1 of the proposals that followed passed the gate. Skills the trainer loaded for itself: none. Mean of predicted minus measured fixes: -32.5 cells over 6 scored predictions.

## The trainer's moves

| Round | Step | Move | Fields | Chosen by | Why |
| --- | --- | --- | --- | --- | --- |
| 1 | 0 | bootstrap | - | code | the bundle is empty |
| 1 | 1 | fix | site_code, technician_id, fault_code | trainer | All three fields come back empty on every case. The docs never print the value, but the label looks derivable from a visible key. Site code  |
| 2 | 0 | fix | warranty | trainer | Warranty has 43 of 60 labels directly supported by the documents but 19 stable errors, including 4 empty outputs and a wrong candidate. A ca |
| 2 | 1 | fix | priority, asset_tag | trainer | Priority has 34 stable errors and asset_tag has 17, and every one is hinted `label_not_in_docs`. These two fields hold nearly all the remain |
| 3 | 0 | fix | priority | trainer | A printed Priority word exists in about half the cases and the extractor returns empty, so a word-to-code rule may be learnable. I will writ |
| 3 | 1 | fix | priority | code | proposals for priority have failed 2 times in a row and it still has 52 stable errors, so code takes it to the senior for a direction and gi |
| 4 | 0 | fix | asset_tag | trainer | The label shape is almost pure per site_name, so a keyed rule for Juniper Lane Bakery and Fenwick Cold Store should fix about 10 cells. |
| 4 | 1 | stop | - | trainer | The open errors are labels that do not appear in the documents, or single cells below the measurement noise. The one large block, priority,  |
| 5 | 0 | fix | technician_id | trainer | Priority is closed and its repeated rejections came from collateral loss on cost fields. technician_id is the largest open block, and a mapp |
| 5 | 1 | stop | - | trainer | The only large error block is priority, whose labels the documents do not state; it and technician_id are closed after senior review. The re |

0 of 10 moves were overruled by code.

## Consultations with the senior

| ID | Round | During | Topic | Rounds | Closed by | Cost | Proposal that followed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C-0001 | 2 | fixing warranty (round 2) | warranty labels not in documents | 1 | the trainer's step ending | $0.11 | E-0003 accepted |
| C-0002 | 2 | fixing priority, asset_tag (round 2) | asset_tag unexplained labels | 1 | the trainer's step ending | $0.14 | E-0004 lint_failed |
| C-0003 | 3 | choosing the next move (round 3) | priority and asset_tag: leave as unexplained labels? | 1 | the trainer's step ending | $0.06 | E-0005 rejected |
| C-0004 | 3 | fixing priority (round 3) | escalated by code: Proposals for priority have failed 1 time(s) in a r | 1 | the trainer's step ending | $0.13 | E-0006 rejected |
| C-0005 | 4 | choosing the next move (round 4) | asset_tag and technician_id: stop or fix? | 1 | the trainer's step ending | $0.06 | E-0007 accepted |
| C-0006 | 5 | fixing technician_id (round 5) | minority technician labels | 1 | the trainer's step ending | $0.33 | E-0008 no_change |

6 proposals followed a consultation; 2 of them passed the gate. Code removed 0 edit block(s) the senior wrote. Total cost of consultations: $0.83.

## The learning method

- **Notes.** 104 notes, one per error cell: by suggested fix {'mapping': 51, 'none': 12, 'rule': 29, 'memory': 7, 'tool': 5}; now {'resolved': 60, 'open': 44}. Code dropped 0 edit(s) whose notes came from too few cases.
- **Test runs.** 5 small-sample test(s): {'code': 5}.
- **Code's check before the full run.** 6 proposal(s) checked; 3 had a problem (lint 1, evidence bar 0, a field broken on the small test 2) and the trainer had one turn to revise; 1 of those were then accepted by the gate.
- **Extraction plan.** The shipped bundle fills the fields in 1 model call(s) per case.
- **Lessons.** By author and status: {'trainer: candidate': 3, 'senior: candidate': 9, 'trainer: failed': 2}.
- **The senior.** Consultations opened by {'the trainer': 5, 'code': 1}; 4 began with its own blind diagnosis; 6 ended with a direction; code escalated 1 time(s), 1 of them without waiting for the trainer to choose the field.

| Consultation | The senior's prediction | Experiment that followed | Verdict | Gain |
| --- | --- | --- | --- | --- |
| C-0001 | No approved key beats the no-line subset's base rate by more than 15 points, so 0 of the 14 no-line cells can be derived | E-0003 | accepted | 17.0 |
| C-0002 | At most 1 of the 60 labels keeps a leading zero after "AT-", and that one would be the suspect c0023. An unkeyed strip r | E-0004 | lint_failed | None |
| C-0003 | No key reaches ≥80% consistency for priority. Severity words appear in ≤5 of the 34 error cases. 0 of 1 asset_tag labels | E-0005 | rejected | 39.5 |
| C-0004 | At least 4 of the roughly 5 total_cost cells broken in E-0005 come from documents with hour or response-time wording. Th | E-0006 | rejected | 35.0 |
| C-0005 | At least 10 of the 17 asset_tag errors share one systematic difference from the label. Fewer than 6 refutes this, and th | E-0007 | accepted | 20.0 |
| C-0006 | technician_id: 4 fixed, 0 broken. Every other field stays within ±1.3 cells. | E-0008 | no_change | None |

Coaching notes now in the trainer's brief: When a form names an untested rival key, run its crosstab in the same step before choosing "no change" or "stop"; one call settles it. · Count the affected cells from the errors tool, not from the notes you wrote; this round the notes listed 3 cases where the errors tool lists 4. · When a residual error's label equals another key's majority value, file it as suspected label swap and move on rather than searching for a rule.

## Asking in place of guessing

Every fix proposal states its doubt, or none. Two decisions go to the senior whatever it states: proposing no edit, and leaving alone a cause that enough cases show. Of 7 fix proposals, 2 stated a doubt and 2 made such a decision; 3 needed the senior in all. 3 of those went to the senior, 2 only after code sent the answer back; 0 could not be asked because the round's allowance was used up. 1 proposal(s) were submitted with a doubt still open. Fields left as they are after the senior checked: technician_id.
6 consultation(s), rounds in each: [1, 1, 1, 1, 1, 1] (limit 3); the longest message was 1999 characters.

## Patterns behind the errors

Every note of the run, counted by code by how the extractor's answer differs from the label. A pattern is the general form; the instances are what was seen. In this run the trainer was shown these rows before each fix and told to write the fix for the pattern, to count several instances together, and to leave a cause that fewer than 2 open cases show.

| Field | Pattern | Cases | Instances seen | Turned right | Still open | Reading of what is open |
| --- | --- | --- | --- | --- | --- | --- |
| priority | empty_answer | 29 | - | 1 | 28 | open: 25 cases a fix could turn right |
| asset_tag | another_value | 17 | - | 14 | 3 | left as labels in doubt |
| technician_id | empty_answer | 16 | - | 11 | 5 | open: 3 cases a fix could turn right |
| fault_code | empty_answer | 12 | - | 12 | 0 | all turned right |
| site_code | empty_answer | 12 | - | 12 | 0 | all turned right |
| warranty | empty_answer | 12 | - | 10 | 2 | one-off: 1 case, left alone |
| priority | characters_differ | 5 | 1→2 ×5 | 0 | 5 | open: 4 cases a fix could turn right (1→2) |
| technician_id | characters_differ | 1 | 0→7 ×1, 6→1 ×1 | 0 | 1 | left as labels in doubt |

## The journey graph

272 nodes and 837 relationships (LadybugDB 0.15.3), rebuilt from the records. The trainer wrote 7 journey entries: 22 solutions and 6 rival explanations, across 13 named causes, with 2 link(s) between causes. Reads of the graph by the trainer during the run: {'shown': 6, 'trace': 1}.

Error type against kind of fix, as the graph holds it for this run (a proposal with two kinds counts for both):

| Error type | Kind of fix | Tried | Accepted | Mean gain of the accepted |
| --- | --- | --- | --- | --- |
| empty_output | rule | 1 | 1 | +17.0 |
| empty_output | memory | 1 | 1 | +17.0 |
| label_not_in_docs | rule | 6 | 3 | +67.0 |
| label_not_in_docs | mapping | 1 | 1 | +164.0 |
| label_not_in_docs | memory | 1 | 1 | +17.0 |
| label_not_in_docs | keyed rule | 2 | 1 | +20.0 |
| label_not_in_docs | tool | 1 | 0 |  |
| label_not_in_docs | group | 1 | 0 |  |
| label_not_in_docs | no edit proposed | 1 | 0 |  |
| wrong_candidate | rule | 1 | 1 | +17.0 |
| wrong_candidate | memory | 1 | 1 | +17.0 |

The journey as a graph: error types, the causes named under them, the experiments that addressed each cause, the solutions proposed, consultations and the bundle versions produced.

```mermaid
flowchart LR
    E_0001["E-0001 · bootstrap<br/>accepted +205.5"]:::ok
    E_0002["E-0002 · fix<br/>accepted +164.0"]:::ok
    E_0003["E-0003 · fix<br/>accepted +17.0"]:::ok
    E_0004["E-0004 · fix<br/>lint_failed "]:::no
    E_0005["E-0005 · fix<br/>rejected +39.5"]:::no
    E_0006["E-0006 · fix<br/>rejected +35.0"]:::no
    E_0007["E-0007 · fix<br/>accepted +20.0"]:::ok
    E_0008["E-0008 · fix<br/>no_change "]:::no
    cause_site_code_not_printed_derivable_from_site_name(["site code not printed, derivable from site na…<br/>12 cases"]):::cause
    cause_site_code_not_printed_derivable_from_site_name --> E_0002
    cause_id_not_printed_determined_by_technician_name(["id not printed, determined by technician name<br/>14 cases"]):::cause
    cause_id_not_printed_determined_by_technician_name --> E_0008
    cause_id_not_printed_determined_by_technician_name --> E_0002
    cause_minority_label_for_the_same_technician(["minority label for the same technician<br/>3 cases"]):::cause
    cause_minority_label_for_the_same_technician --> E_0008
    cause_minority_label_for_the_same_technician --> E_0002
    cause_fault_code_derived_from_fault_class(["fault code derived from fault class<br/>6 cases"]):::cause
    cause_fault_code_derived_from_fault_class --> E_0002
    cause_no_warranty_line_label_no(["no warranty line, label no<br/>7 cases"]):::cause
    cause_no_warranty_line_label_no --> E_0003
    cause_yes_label_not_in_documents(["yes label not in documents<br/>5 cases"]):::cause
    cause_yes_label_not_in_documents --> E_0003
    cause_response_hours_not_mapped(["response hours not mapped<br/>15 cases"]):::cause
    cause_response_hours_not_mapped --> E_0006
    cause_response_hours_not_mapped --> E_0005
    cause_response_hours_not_mapped --> E_0004
    cause_priority_word_high_conflicting_labels(["priority word high conflicting labels<br/>11 cases"]):::cause
    cause_priority_word_high_conflicting_labels --> E_0006
    cause_priority_word_high_conflicting_labels --> E_0005
    cause_priority_word_high_conflicting_labels --> E_0004
    cause_priority_word_normal_unmapped(["priority word normal unmapped<br/>5 cases"]):::cause
    cause_priority_word_normal_unmapped --> E_0006
    cause_priority_word_normal_unmapped --> E_0005
    cause_priority_word_urgent_unmapped(["priority word urgent unmapped<br/>3 cases"]):::cause
    cause_priority_word_urgent_unmapped --> E_0006
    cause_priority_word_urgent_unmapped --> E_0005
    cause_leading_zeros_dropped_in_label(["leading zeros dropped in label<br/>14 cases"]):::cause
    cause_leading_zeros_dropped_in_label --> E_0007
    cause_leading_zeros_dropped_in_label --> E_0004
    cause_label_tag_not_in_documents(["label tag not in documents<br/>3 cases"]):::cause
    cause_label_tag_not_in_documents --> E_0007
    cause_label_tag_not_in_documents --> E_0004
    empty_output{{"empty_output"}}:::etype
    empty_output --> cause_no_warranty_line_label_no
    label_not_in_docs{{"label_not_in_docs"}}:::etype
    label_not_in_docs --> cause_label_tag_not_in_documents
    label_not_in_docs --> cause_leading_zeros_dropped_in_label
    label_not_in_docs --> cause_priority_word_urgent_unmapped
    label_not_in_docs --> cause_priority_word_normal_unmapped
    label_not_in_docs --> cause_priority_word_high_conflicting_labels
    label_not_in_docs --> cause_response_hours_not_mapped
    label_not_in_docs --> cause_yes_label_not_in_documents
    label_not_in_docs --> cause_no_warranty_line_label_no
    label_not_in_docs --> cause_fault_code_derived_from_fault_class
    label_not_in_docs --> cause_minority_label_for_the_same_technician
    label_not_in_docs --> cause_id_not_printed_determined_by_technician_name
    label_not_in_docs --> cause_site_code_not_printed_derivable_from_site_name
    S_E_0002_1[/"mapping: learn_mapping from site_name to site_co…"/]:::sol
    E_0002 --> S_E_0002_1
    S_E_0002_2[/"mapping: learn_mapping from technician_name to t…"/]:::sol
    E_0002 --> S_E_0002_2
    S_E_0002_3[/"mapping: learn_mapping from fault_class to fault…"/]:::sol
    E_0002 --> S_E_0002_3
    S_E_0002_4[/"none: A one-off with no visible explanation,…"/]:::sol
    E_0002 --> S_E_0002_4
    S_E_0003_1[/"rule: Card procedure with a NO default when s…"/]:::sol
    E_0003 --> S_E_0003_1
    S_E_0003_2[/"memory: An if_silent memory entry for Vossloh-K…"/]:::sol
    E_0003 --> S_E_0003_2
    S_E_0004_1[/"keyed rule: Two site-keyed memory rules that strip…"/]:::sol
    E_0004 --> S_E_0004_1
    S_E_0004_2[/"rule: A card procedure that maps hours to P1,…"/]:::sol
    E_0004 --> S_E_0004_2
    S_E_0004_3[/"rule: High = P2 in the card, with c0009 left…"/]:::sol
    E_0004 --> S_E_0004_3
    S_E_0004_4[/"none: Three unrelated labels; the senior agre…"/]:::sol
    E_0004 --> S_E_0004_4
    S_E_0005_1[/"rule: Hours bands: 4 or fewer = P1, 5 to 24 =…"/]:::sol
    E_0005 --> S_E_0005_1
    S_E_0005_2[/"rule: High = P2 in the word table."/]:::sol
    E_0005 --> S_E_0005_2
    S_E_0005_3[/"rule: Urgent = P1 in the word table."/]:::sol
    E_0005 --> S_E_0005_3
    S_E_0005_4[/"none: The two labels conflict, so Normal retu…"/]:::sol
    E_0005 --> S_E_0005_4
    S_E_0006_1[/"tool: A pre tool maps the hours in the live (…"/]:::sol
    E_0006 --> S_E_0006_1
    S_E_0006_2[/"tool: The same tool maps High to P2."/]:::sol
    E_0006 --> S_E_0006_2
    S_E_0006_3[/"tool: The same tool maps Normal to P3."/]:::sol
    E_0006 --> S_E_0006_3
    S_E_0006_4[/"tool: The same tool maps Urgent to P1."/]:::sol
    E_0006 --> S_E_0006_4
    S_E_0007_1[/"keyed rule: Two site-keyed memory rules that delete…"/]:::sol
    E_0007 --> S_E_0007_1
    S_E_0007_2[/"none: Left alone as likely wrong labels."/]:::sol
    E_0007 --> S_E_0007_2
    S_E_0008_1[/"none: No entry clears the agreement bar. A cr…"/]:::sol
    E_0008 --> S_E_0008_1
    S_E_0008_2[/"none: Three different technicians with one ce…"/]:::sol
    E_0008 --> S_E_0008_2
    C_0001(("C-0001<br/>senior, opened by the trainer")):::senior
    C_0001 --> E_0003
    C_0002(("C-0002<br/>senior, opened by the trainer")):::senior
    C_0002 --> E_0004
    C_0003(("C-0003<br/>senior, opened by the trainer")):::senior
    C_0003 --> E_0005
    C_0004(("C-0004<br/>senior, opened by code")):::senior
    C_0004 --> E_0006
    C_0005(("C-0005<br/>senior, opened by the trainer")):::senior
    C_0005 --> E_0007
    C_0006(("C-0006<br/>senior, opened by the trainer")):::senior
    C_0006 --> E_0008
    v001[("v001")]:::bundle
    E_0001 --> v001
    v002[("v002")]:::bundle
    E_0002 --> v002
    v003[("v003")]:::bundle
    E_0003 --> v003
    v004[("v004")]:::bundle
    E_0007 --> v004
    classDef ok fill:#d8f5e9,stroke:#00b894,color:#191919
    classDef no fill:#f3f3f3,stroke:#9a9a9a,color:#191919
    classDef cause fill:#e3effd,stroke:#257de0,color:#191919
    classDef etype fill:#fff3d6,stroke:#f2a600,color:#191919
    classDef sol fill:#fde8de,stroke:#f47230,color:#191919
    classDef senior fill:#fbe6ef,stroke:#ee7fac,color:#191919
    classDef bundle fill:#ffffff,stroke:#666666,color:#191919
```

## Knowledge base

14 items · by kind {'fixing': 7, 'data': 4, 'generalising': 1, 'behaviour': 2} · by status {'candidate': 12, 'failed': 2} · senior operations {'applied': 26}.
1 items were opened by the trainer at least once; 7 were cited as used in a proposal; the trainer found 0 false on this problem.

## Cost

| Role | Calls | Cost | Model time |
| --- | --- | --- | --- |
| extractor | 1740 | $2.01 | 291 min |
| trainer | 67 | $3.11 | 13 min |
| senior | 32 | $2.91 | 10 min |

Total: $8.04 over 1839 model calls.

## Against the hidden truth (synthetic data only; no agent sees this)

- Planted label problems in training and validation: {'corrupt': 85, 'missing_doc': 30, 'unseen_key': 3}.
- Code flagged 97 cells; 90 of them are planted problems (precision 93%, recall 76%; caught by kind {'corrupt': 65, 'missing_doc': 22, 'unseen_key': 3}).
- Of 55 planted wrong labels in training, the shipped bundle reproduces 0 and answers 50 with the true value instead.
- val: 84.8% against the labels (the most an honest bundle could score is 91.7%: the cells whose label is right and can be reached), 89.9% against the truth (ceiling 97.2%: the cells some document can answer). On cells with nothing planted the bundle scores 92.5%. Mapped code: 1.0 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 30, reproduced by the bundle: 0.
- test: 85.2% against the labels (the most an honest bundle could score is 91.5%: the cells whose label is right and can be reached), 90.6% against the truth (ceiling 97.2%: the cells some document can answer). On cells with nothing planted the bundle scores 93.1%. Mapped code: 1.0 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 31, reproduced by the bundle: 0.
- Suspect labels: the senior checked 12 cells blind and 5 were marked; 5 of those are truly wrong labels.
- Share of all labels that differ from the truth: 5.4%.

Accuracy against the truth on the test split, by planted scenario (cells that some document can answer):

| Scenario | Test cells | Right |
| --- | --- | --- |
| conflict | 6 | 100.0% |
| downtime in hours | 13 | 100.0% |
| draft | 15 | 66.7% |
| estimate differs from actual | 17 | 100.0% |
| follow-up from the remark | 16 | 100.0% |
| hours as colon | 8 | 100.0% |
| hours as decimal | 7 | 100.0% |
| hours as h_min | 13 | 100.0% |
| keyed | 5 | 100.0% |
| label corrupt | 31 | 93.5% |
| locale | 48 | 99.3% |
| parts cost not printed | 16 | 93.8% |
| planned differs from actual | 14 | 100.0% |
| priority from response time | 12 | 11.1% |
| report missing | 24 | 91.7% |
| total not printed | 13 | 94.9% |
| warranty not printed | 18 | 87.0% |

