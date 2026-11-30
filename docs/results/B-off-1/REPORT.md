# Run report: `B-off-1`

Problem `shipments` · backend `claude-cli` · extractor `haiku`, trainer `sonnet`, senior `opus` · knowledge base `off` · flow `classic (from config.json)` (moves chosen by code, asking the senior off).

Built by `amls report` from the workspace records.

## Accuracy by sealed bundle

| Bundle | Round | Training raw | Training clean | Validation raw | Validation clean | Coverage | Cells that flipped | Spent so far |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v000 | 0 | 54.2% | 54.6% | 51.3% | 51.8% | 99.3% | 16 | $0.20 |
| v004 | 1 | 95.8% | 97.7% | 91.7% | 95.2% | 97.4% | 2 | $1.16 |
| v005 | 2 | 97.9% | 99.9% | 93.0% | 96.5% | 97.4% | 2 | $1.40 |
| v005 | 3 | 97.9% | 99.9% | 93.0% | 96.5% | 97.4% | 2 | $1.40 |

Locked test split, used 1 time(s): shipped bundle `v005` scores **93.0%** raw; the empty bundle scores 51.5%.

## Round 0

- Noise floor: 16 of 660 training cells flipped between two runs of the same bundle.
- Label audit: 85.9% of training labels have a path from the documents found by code ({'direct': 240, 'empty': 23, 'mapped': 98, 'normalised': 206, 'unexplained': 93}).

## Experiments

| ID | Round | Step | Target | KB | Fix types | Predicted fixed | Measured fixed / broken | Gain | Threshold | Verdict | Why |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E-0002 | 1 | bootstrap | all fields | off | rule | 110 | 193 / 1 | +195.0 | 5.6 | accepted |  |
| E-0003 | 1 | fix | carrier_code | off | mapping, rule | 50 | 56 / 1 | +56.0 | 2.0 | accepted |  |
| E-0004 | 1 | fix | currency | off | mapping, rule | 9 | 17 / 1 | +17.0 | 2.8 | accepted |  |
| E-0005 | 1 | fix | incoterm | off | mapping, rule | 11 | 15 / 9 | +7.0 | 3.2 | accepted after repair | first try gained +11.5 and damaged eta_date -2.0; repair: accepted after repair |
| E-0006 | 2 | fix | incoterm | off | rule | 6 | 14 / 0 | +14.0 | 2.8 | accepted |  |

Totals: {"total": 5, "accepted": 5}. Repair turns: 1 offered, 1 accepted afterwards. Rethinks after a failure: 0 required, 0 written, 0 of the proposals that followed passed the gate. Skills the trainer loaded for itself: none. Mean of predicted minus measured fixes: -21.8 cells over 5 scored predictions.

## Knowledge base

0 items · by kind {} · by status {} · senior operations {}.
0 items were opened by the trainer at least once; 0 were cited as used in a proposal; the trainer found 0 false on this problem.

## Cost

| Role | Calls | Cost | Model time |
| --- | --- | --- | --- |
| extractor | 1291 | $1.21 | 200 min |
| trainer | 8 | $0.36 | 2 min |

Total: $1.57 over 1299 model calls.

## Against the hidden truth (synthetic data only; no agent sees this)

- Planted label problems in training and validation: {'corrupt': 24, 'unseen_key': 5, 'unsupported': 3}.
- Code flagged 26 cells; 24 of them are planted problems (precision 92%, recall 75%; caught by kind {'corrupt': 21, 'unsupported': 3}).
- Of 10 planted wrong labels in training, the shipped bundle reproduces 0 and answers 10 with the true value instead.
- val: 93.0% against the labels, 97.3% against the truth; 93.9% of cells are reachable, and on those the bundle scores 99.0%. Mapped code: 1.0 on seen keys, 0.0 on unseen keys.
- test: 93.0% against the labels, 95.5% against the truth; 94.5% of cells are reachable, and on those the bundle scores 98.4%. Mapped code: 0.889 on seen keys, 0.0 on unseen keys.

