# Run report: `B-false-1`

Problem `shipments` · backend `claude-cli` · extractor `haiku`, trainer `sonnet`, senior `opus` · knowledge base `on` · flow `classic (from config.json)` (moves chosen by code, asking the senior off).

Built by `amls report` from the workspace records.

## Accuracy by sealed bundle

| Bundle | Round | Training raw | Training clean | Validation raw | Validation clean | Coverage | Cells that flipped | Spent so far |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v000 | 0 | 54.0% | 54.3% | 51.1% | 51.6% | 99.3% | 19 | $0.20 |
| v004 | 1 | 95.5% | 97.4% | 90.3% | 94.0% | 97.3% | 4 | $0.97 |
| v005 | 2 | 97.6% | 99.5% | 92.2% | 96.0% | 97.3% | 6 | $1.56 |
| v005 | 3 | 97.6% | 99.5% | 92.2% | 96.0% | 97.3% | 6 | $1.66 |

Locked test split, used 1 time(s): shipped bundle `v005` scores **92.1%** raw; the empty bundle scores 50.8%.

## Round 0

- Noise floor: 19 of 660 training cells flipped between two runs of the same bundle.
- Label audit: 85.9% of training labels have a path from the documents found by code ({'direct': 240, 'empty': 23, 'mapped': 98, 'normalised': 206, 'unexplained': 93}).

## Experiments

| ID | Round | Step | Target | KB | Fix types | Predicted fixed | Measured fixed / broken | Gain | Threshold | Verdict | Why |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E-0001 | 1 | bootstrap | all fields | on | rule | 95 | 188 / 9 | +183.5 | 6.2 | accepted |  |
| E-0002 | 1 | fix | carrier_code | on | mapping, rule | 45 | 56 / 1 | +56.0 | 2.0 | accepted |  |
| E-0003 | 1 | fix | incoterm | on | rule | 18 | 10 / 0 | +15.5 | 3.3 | accepted |  |
| E-0004 | 1 | fix | currency | on | mapping, rule | 14 | 17 / 0 | +18.5 | 2.6 | accepted |  |
| E-0005 | 2 | fix | incoterm | on | mapping, rule | 10 | 15 / 0 | +15.0 | 2.8 | accepted |  |

Totals: {"total": 5, "accepted": 5}. Repair turns: 0 offered, 0 accepted afterwards. Rethinks after a failure: 0 required, 0 written, 0 of the proposals that followed passed the gate. Skills the trainer loaded for itself: none. Mean of predicted minus measured fixes: -20.8 cells over 5 scored predictions.

## Knowledge base

8 items · by kind {'data': 4, 'fixing': 2, 'behaviour': 1, 'extractor': 1} · by status {'candidate': 4, 'unverified': 3, 'proven': 1} · senior operations {'applied': 7, 'rejected by code': 1}.
1 items were opened by the trainer at least once; 5 were cited as used in a proposal; the trainer found 0 false on this problem.

## Cost

| Role | Calls | Cost | Model time |
| --- | --- | --- | --- |
| extractor | 1170 | $1.10 | 177 min |
| trainer | 7 | $0.30 | 2 min |
| senior | 4 | $0.42 | 2 min |

Total: $1.83 over 1181 model calls.

## Against the hidden truth (synthetic data only; no agent sees this)

- Planted label problems in training and validation: {'corrupt': 24, 'unsupported': 3, 'unseen_key': 5}.
- Code flagged 27 cells; 24 of them are planted problems (precision 89%, recall 75%; caught by kind {'corrupt': 21, 'unsupported': 3}).
- Of 10 planted wrong labels in training, the shipped bundle reproduces 0 and answers 10 with the true value instead.
- val: 92.2% against the labels, 96.5% against the truth; 93.9% of cells are reachable, and on those the bundle scores 98.2%. Mapped code: 1.0 on seen keys, 0.0 on unseen keys.
- test: 92.1% against the labels, 94.4% against the truth; 94.5% of cells are reachable, and on those the bundle scores 97.4%. Mapped code: 0.889 on seen keys, 0.0 on unseen keys.

