# Run report: `B-on-1`

Problem `shipments` · backend `claude-cli` · extractor `haiku`, trainer `sonnet`, senior `opus` · knowledge base `on` · flow `classic (from config.json)` (moves chosen by code, asking the senior off).

Built by `amls report` from the workspace records.

## Accuracy by sealed bundle

| Bundle | Round | Training raw | Training clean | Validation raw | Validation clean | Coverage | Cells that flipped | Spent so far |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v000 | 0 | 54.5% | 54.9% | 51.4% | 51.9% | 99.3% | 24 | $0.20 |
| v004 | 1 | 97.5% | 99.6% | 92.9% | 96.4% | 97.3% | 5 | $1.05 |
| v004 | 2 | 97.5% | 99.6% | 92.9% | 96.4% | 97.3% | 5 | $1.40 |

Locked test split, used 1 time(s): shipped bundle `v004` scores **92.3%** raw; the empty bundle scores 51.6%.

## Round 0

- Noise floor: 24 of 660 training cells flipped between two runs of the same bundle.
- Label audit: 85.9% of training labels have a path from the documents found by code ({'direct': 240, 'empty': 23, 'mapped': 98, 'normalised': 206, 'unexplained': 93}).

## Experiments

| ID | Round | Step | Target | KB | Fix types | Predicted fixed | Measured fixed / broken | Gain | Threshold | Verdict | Why |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E-0002 | 1 | bootstrap | all fields | on | rule | 100 | 187 / 12 | +182.0 | 6.9 | accepted |  |
| E-0003 | 1 | fix | carrier_code | on | mapping, rule | 50 | 56 / 1 | +56.0 | 2.0 | accepted |  |
| E-0004 | 1 | fix | incoterm | on | mapping, rule | 12 | 26 / 0 | +31.5 | 3.9 | accepted |  |
| E-0005 | 1 | fix | currency | on | mapping, rule | 10 | 17 / 0 | +17.0 | 3.5 | accepted |  |

Totals: {"total": 4, "accepted": 4}. Repair turns: 0 offered, 0 accepted afterwards. Rethinks after a failure: 0 required, 0 written, 0 of the proposals that followed passed the gate. Skills the trainer loaded for itself: none. Mean of predicted minus measured fixes: -28.5 cells over 4 scored predictions.

## Knowledge base

6 items · by kind {'data': 3, 'fixing': 1, 'behaviour': 1, 'generalising': 1} · by status {'unverified': 3, 'candidate': 2, 'proven': 1} · senior operations {'applied': 5}.
0 items were opened by the trainer at least once; 2 were cited as used in a proposal; the trainer found 0 false on this problem.

## Cost

| Role | Calls | Cost | Model time |
| --- | --- | --- | --- |
| extractor | 960 | $0.94 | 159 min |
| trainer | 5 | $0.28 | 2 min |
| senior | 3 | $0.36 | 1 min |

Total: $1.58 over 968 model calls.

## Against the hidden truth (synthetic data only; no agent sees this)

- Planted label problems in training and validation: {'corrupt': 24, 'unseen_key': 5, 'unsupported': 3}.
- Code flagged 27 cells; 24 of them are planted problems (precision 89%, recall 75%; caught by kind {'corrupt': 21, 'unsupported': 3}).
- Of 10 planted wrong labels in training, the shipped bundle reproduces 0 and answers 10 with the true value instead.
- val: 92.9% against the labels, 97.2% against the truth; 93.9% of cells are reachable, and on those the bundle scores 98.9%. Mapped code: 1.0 on seen keys, 0.0 on unseen keys.
- test: 92.3% against the labels, 94.8% against the truth; 94.5% of cells are reachable, and on those the bundle scores 97.7%. Mapped code: 0.889 on seen keys, 0.0 on unseen keys.

