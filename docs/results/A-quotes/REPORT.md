# Run report: `A-quotes`

Problem `quotes` · backend `claude-cli` · extractor `haiku`, trainer `sonnet`, senior `opus` · knowledge base `on` · flow `classic (from config.json)` (moves chosen by code, asking the senior off).

Built by `amls report` from the workspace records.

## Accuracy by sealed bundle

| Bundle | Round | Training raw | Training clean | Validation raw | Validation clean | Coverage | Cells that flipped | Spent so far |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v000 | 0 | 52.8% | 52.9% | 49.7% | 50.5% | 99.2% | 37 | $0.18 |
| v004 | 1 | 96.2% | 100.0% | 91.3% | 94.5% | 96.2% | 0 | $1.27 |
| v004 | 2 | 96.2% | 100.0% | 91.3% | 94.5% | 96.2% | 0 | $1.54 |

Locked test split, used 1 time(s): shipped bundle `v004` scores **96.3%** raw; the empty bundle scores 52.4%.

## Round 0

- Noise floor: 37 of 600 training cells flipped between two runs of the same bundle.
- Label audit: 75.8% of training labels have a path from the documents found by code ({'direct': 210, 'empty': 17, 'mapped': 84, 'normalised': 144, 'unexplained': 145}).
- Model gap on the empty bundle: the cheap extractor scores 49.7% on validation, a stronger extractor (`sonnet`) scores 66.7%.

## Experiments

| ID | Round | Step | Target | KB | Fix types | Predicted fixed | Measured fixed / broken | Gain | Threshold | Verdict | Why |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E-0001 | 1 | bootstrap | all fields | on | rule | 85 | 155 / 0 | +173.5 | 8.6 | accepted |  |
| E-0002 | 1 | fix | supplier_code | on | mapping, rule | 45 | 59 / 0 | +59.0 | 2.0 | accepted |  |
| E-0003 | 1 | fix | payment_terms | on | mapping, rule | 14 | 15 / 0 | +15.0 | 2.0 | accepted |  |
| E-0004 | 1 | fix | currency | on | mapping, rule | 10 | 13 / 0 | +13.0 | 2.0 | accepted |  |

Totals: {"total": 4, "accepted": 4}. Repair turns: 0 offered, 0 accepted afterwards. Rethinks after a failure: 0 required, 0 written, 0 of the proposals that followed passed the gate. Skills the trainer loaded for itself: none. Mean of predicted minus measured fixes: -22.0 cells over 4 scored predictions.

## Knowledge base

5 items · by kind {'data': 3, 'fixing': 1, 'behaviour': 1} · by status {'candidate': 5} · senior operations {'applied': 5}.
0 items were opened by the trainer at least once; 0 were cited as used in a proposal; the trainer found 0 false on this problem.

## Cost

| Role | Calls | Cost | Model time |
| --- | --- | --- | --- |
| extractor | 1110 | $1.31 | 209 min |
| trainer | 6 | $0.24 | 1 min |
| senior | 3 | $0.27 | 1 min |

Total: $1.82 over 1119 model calls.

## Against the hidden truth (synthetic data only; no agent sees this)

- Planted label problems in training and validation: {'corrupt': 31, 'unseen_key': 6, 'unsupported': 6}.
- Code flagged 34 cells; 30 of them are planted problems (precision 88%, recall 70%; caught by kind {'corrupt': 28, 'unsupported': 2}).
- Of 19 planted wrong labels in training, the shipped bundle reproduces 0 and answers 18 with the true value instead.
- val: 91.3% against the labels, 95.3% against the truth; 92.7% of cells are reachable, and on those the bundle scores 98.6%. Mapped code: 1.0 on seen keys, 0.0 on unseen keys.
- test: 96.3% against the labels, 97.7% against the truth; 96.7% of cells are reachable, and on those the bundle scores 99.7%. Mapped code: 1.0 on seen keys, 0.0 on unseen keys.

