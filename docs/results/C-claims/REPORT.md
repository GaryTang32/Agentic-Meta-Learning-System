# Run report: `C-claims`

Problem `claims` · backend `claude-cli` · extractor `haiku`, trainer `sonnet`, senior `opus` · knowledge base `on` · flow `dynamic` (moves chosen by the trainer, asking the senior on).

Built by `amls report` from the workspace records.

## Accuracy by sealed bundle

| Bundle | Round | Training raw | Training clean | Validation raw | Validation clean | Coverage | Cells that flipped | Spent so far |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v000 | 0 | 39.8% | 39.8% | 39.0% | 39.0% | 99.9% | 13 | $0.22 |
| v003 | 1 | 95.8% | 99.8% | 96.0% | 99.9% | 96.1% | 1 | $1.08 |
| v003 | 2 | 95.8% | 99.8% | 96.0% | 99.9% | 96.1% | 1 | $1.27 |

Locked test split, used 1 time(s): shipped bundle `v003` scores **93.6%** raw; the empty bundle scores 38.7%.

## Round 0

- Noise floor: 13 of 660 training cells flipped between two runs of the same bundle.
- Label audit: 63.0% of training labels have a path from the documents found by code ({'direct': 221, 'empty': 68, 'mapped': 58, 'normalised': 69, 'unexplained': 244}).

## Experiments

| ID | Round | Step | Target | KB | Fix types | Predicted fixed | Measured fixed / broken | Gain | Threshold | Verdict | Why |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E-0001 | 1 | bootstrap | all fields | on | rule | 150 | 294 / 0 | +302.5 | 5.1 | accepted |  |
| E-0002 | 1 | fix | adjuster_code | on | mapping, rule | 45 | 59 / 0 | +59.0 | 2.0 | accepted |  |
| E-0003 | 1 | fix | settled_amount | on | rule, tool | 8 | 8 / 0 | +10.5 | 2.2 | accepted |  |
| E-0004 | 1 | fix | broker_ref, status, settled_amount | on | - | 0 | - | - | - | no_change | the trainer proposed no edits |

Totals: {"total": 4, "accepted": 3, "no_change": 1}. Repair turns: 0 offered, 0 accepted afterwards. Rethinks after a failure: 0 required, 0 written, 0 of the proposals that followed passed the gate. Skills the trainer loaded for itself: none. Mean of predicted minus measured fixes: -52.67 cells over 3 scored predictions.

## The trainer's moves

| Round | Step | Move | Fields | Chosen by | Why |
| --- | --- | --- | --- | --- | --- |
| 1 | 0 | bootstrap | - | code | the bundle is empty |
| 1 | 1 | fix | adjuster_code | trainer | adjuster_code is absent from the documents but maps from the visible adjuster_name at 93–100% consistency, so a learn_mapping memory entry ( |
| 1 | 2 | fix | settled_amount | trainer | It has the most stable errors left (9 of 40 clean cells), and all of them are labels not found in the documents. I'll check whether a visibl |
| 1 | 3 | fix | broker_ref, status, settled_amount | trainer | These three fields hold most of the remaining stable errors (5, 3 and 4). All of them are hinted `label_not_in_docs`, so the documents do no |
| 1 | 4 | stop | - | trainer | The remaining stable errors are almost all labels that do not appear in the documents, and E-0004 found no edit for broker_ref, status or se |

0 of 5 moves were overruled by code.

## Knowledge base

7 items · by kind {'data': 3, 'fixing': 2, 'behaviour': 2} · by status {'candidate': 3, 'unverified': 3, 'note': 1} · senior operations {'applied': 5}.
0 items were opened by the trainer at least once; 2 were cited as used in a proposal; the trainer found 0 false on this problem.

## Cost

| Role | Calls | Cost | Model time |
| --- | --- | --- | --- |
| extractor | 840 | $0.86 | 132 min |
| trainer | 10 | $0.40 | 2 min |
| senior | 2 | $0.20 | 1 min |

Total: $1.46 over 852 model calls.

## Against the hidden truth (synthetic data only; no agent sees this)

- Planted label problems in training and validation: {'corrupt': 22, 'unsupported': 7, 'unseen_key': 3}.
- Code flagged 39 cells; 31 of them are planted problems (precision 80%, recall 97%; caught by kind {'corrupt': 21, 'unsupported': 7, 'unseen_key': 3}).
- Of 16 planted wrong labels in training, the shipped bundle reproduces 0 and answers 16 with the true value instead.
- val: 96.0% against the labels, 97.8% against the truth; 96.7% of cells are reachable, and on those the bundle scores 99.3%. Mapped code: 1.0 on seen keys, 0.0 on unseen keys.
- test: 93.6% against the labels, 96.4% against the truth; 95.5% of cells are reachable, and on those the bundle scores 98.1%. Mapped code: 1.0 on seen keys, 0.0 on unseen keys.

