# Run report: `D-dyn-2`

Problem `shipments` · backend `claude-cli` · extractor `haiku`, trainer `sonnet`, senior `opus` · knowledge base `on` · flow `dynamic` (moves chosen by the trainer, asking the senior on).

Built by `amls report` from the workspace records.

## Accuracy by sealed bundle

| Bundle | Round | Training raw | Training clean | Validation raw | Validation clean | Coverage | Cells that flipped | Spent so far |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v000 | 0 | 54.3% | 54.6% | 51.2% | 51.7% | 99.3% | 25 | $0.21 |
| v003 | 1 | 97.8% | 99.8% | 93.2% | 96.7% | 97.4% | 3 | $1.30 |
| v003 | 2 | 97.8% | 99.8% | 93.2% | 96.7% | 97.4% | 3 | $1.53 |

Locked test split, used 1 time(s): shipped bundle `v003` scores **92.7%** raw; the empty bundle scores 51.5%.

## Round 0

- Noise floor: 25 of 660 training cells flipped between two runs of the same bundle.
- Label audit: 85.9% of training labels have a path from the documents found by code ({'direct': 240, 'empty': 23, 'mapped': 98, 'normalised': 206, 'unexplained': 93}).

## Experiments

| ID | Round | Step | Target | KB | Fix types | Predicted fixed | Measured fixed / broken | Gain | Threshold | Verdict | Why |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E-0001 | 1 | bootstrap | all fields | on | rule | 120 | 188 / 0 | +200.5 | 7.1 | accepted |  |
| E-0002 | 1 | fix | carrier_code | on | mapping, rule | 50 | 56 / 1 | +53.0 | 2.0 | rejected | first try gained +56.0 and damaged eta_date -3.5; repair: still rejected after repair · target field eta_date lost 3.0 cells (allowed 2.5, noise ±1.0) |
| E-0003 | 1 | fix | carrier_code | on | mapping, rule | 50 | 56 / 0 | +56.0 | 2.0 | accepted | after a written rethink |
| E-0004 | 1 | fix | currency, incoterm | on | mapping, rule | 22 | 32 / 0 | +32.0 | 5.5 | accepted |  |

Totals: {"total": 4, "accepted": 3, "rejected": 1}. Repair turns: 1 offered, 0 accepted afterwards. Rethinks after a failure: 1 required, 1 written, 1 of the proposals that followed passed the gate. Skills the trainer loaded for itself: none. Mean of predicted minus measured fixes: -22.5 cells over 4 scored predictions.

## The trainer's moves

| Round | Step | Move | Fields | Chosen by | Why |
| --- | --- | --- | --- | --- | --- |
| 1 | 0 | bootstrap | - | code | the bundle is empty |
| 1 | 1 | fix | carrier_code | trainer | The whole field fails from one cause, the extractor returning empty when the code is a consistent mapping from carrier_name. A single mappin |
| 1 | 2 | fix | carrier_code | trainer | carrier_code has 37 stable errors out of 37 clean cells, and all are labelled label_not_in_docs. That points to a code that cannot be read f |
| 1 | 3 | fix | currency, incoterm | trainer | Both fields have the most stable errors on the board (9 and 10), and every one is labelled `label_not_in_docs`. That points to the same fix  |
| 1 | 4 | stop | - | trainer | The remaining stable errors (booking_ref, carrier_code, ship_date, customs_ref) are all labels that do not appear in the documents, so nothi |

0 of 5 moves were overruled by code.

## Knowledge base

6 items · by kind {'data': 3, 'fixing': 2, 'behaviour': 1} · by status {'unverified': 4, 'candidate': 2} · senior operations {'applied': 5}.
0 items were opened by the trainer at least once; 2 were cited as used in a proposal; the trainer found 0 false on this problem.

## Cost

| Role | Calls | Cost | Model time |
| --- | --- | --- | --- |
| extractor | 1080 | $1.03 | 163 min |
| trainer | 13 | $0.44 | 2 min |
| senior | 2 | $0.22 | 1 min |

Total: $1.70 over 1095 model calls.

## Against the hidden truth (synthetic data only; no agent sees this)

- Planted label problems in training and validation: {'corrupt': 24, 'unsupported': 3, 'unseen_key': 5}.
- Code flagged 26 cells; 24 of them are planted problems (precision 92%, recall 75%; caught by kind {'corrupt': 21, 'unsupported': 3}).
- Of 10 planted wrong labels in training, the shipped bundle reproduces 0 and answers 10 with the true value instead.
- val: 93.2% against the labels, 97.5% against the truth; 93.9% of cells are reachable, and on those the bundle scores 99.2%. Mapped code: 1.0 on seen keys, 0.0 on unseen keys.
- test: 92.7% against the labels, 95.2% against the truth; 94.5% of cells are reachable, and on those the bundle scores 98.1%. Mapped code: 0.889 on seen keys, 0.0 on unseen keys.

