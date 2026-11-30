# Run report: `D-classic-2`

Problem `shipments` · backend `claude-cli` · extractor `haiku`, trainer `sonnet`, senior `opus` · knowledge base `on` · flow `classic` (moves chosen by code, asking the senior off).

Built by `amls report` from the workspace records.

## Accuracy by sealed bundle

| Bundle | Round | Training raw | Training clean | Validation raw | Validation clean | Coverage | Cells that flipped | Spent so far |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v000 | 0 | 53.9% | 54.3% | 51.6% | 52.1% | 99.3% | 26 | $0.21 |
| v004 | 1 | 97.9% | 99.9% | 93.2% | 96.7% | 97.4% | 2 | $1.21 |
| v004 | 2 | 97.9% | 99.9% | 93.2% | 96.7% | 97.4% | 2 | $1.56 |

Locked test split, used 1 time(s): shipped bundle `v004` scores **92.6%** raw; the empty bundle scores 51.3%.

## Round 0

- Noise floor: 26 of 660 training cells flipped between two runs of the same bundle.
- Label audit: 85.9% of training labels have a path from the documents found by code ({'direct': 240, 'empty': 23, 'mapped': 98, 'normalised': 206, 'unexplained': 93}).

## Experiments

| ID | Round | Step | Target | KB | Fix types | Predicted fixed | Measured fixed / broken | Gain | Threshold | Verdict | Why |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E-0001 | 1 | bootstrap | all fields | on | rule | 110 | 190 / 1 | +201.0 | 7.2 | accepted |  |
| E-0002 | 1 | fix | carrier_code | on | mapping, rule | 50 | 56 / 0 | +55.5 | 2.0 | accepted after repair | first try gained +56.0 and damaged eta_date -2.0; repair: accepted after repair |
| E-0003 | 1 | fix | currency | on | mapping, rule | 15 | 16 / 2 | +16.5 | 4.0 | accepted |  |
| E-0004 | 1 | fix | incoterm | on | mapping, rule | 10 | 16 / 0 | +17.0 | 4.0 | accepted |  |

Totals: {"total": 4, "accepted": 4}. Repair turns: 1 offered, 1 accepted afterwards. Rethinks after a failure: 0 required, 0 written, 0 of the proposals that followed passed the gate. Skills the trainer loaded for itself: none. Mean of predicted minus measured fixes: -23.25 cells over 4 scored predictions.

## Knowledge base

6 items · by kind {'data': 3, 'fixing': 1, 'behaviour': 1, 'extractor': 1} · by status {'unverified': 4, 'proven': 1, 'note': 1} · senior operations {'applied': 5}.
1 items were opened by the trainer at least once; 1 were cited as used in a proposal; the trainer found 0 false on this problem.

## Cost

| Role | Calls | Cost | Model time |
| --- | --- | --- | --- |
| extractor | 1080 | $1.06 | 165 min |
| trainer | 8 | $0.32 | 2 min |
| senior | 3 | $0.35 | 1 min |

Total: $1.73 over 1091 model calls.

## Against the hidden truth (synthetic data only; no agent sees this)

- Planted label problems in training and validation: {'corrupt': 24, 'unseen_key': 5, 'unsupported': 3}.
- Code flagged 26 cells; 24 of them are planted problems (precision 92%, recall 75%; caught by kind {'corrupt': 21, 'unsupported': 3}).
- Of 10 planted wrong labels in training, the shipped bundle reproduces 0 and answers 10 with the true value instead.
- val: 93.2% against the labels, 97.5% against the truth; 93.9% of cells are reachable, and on those the bundle scores 99.2%. Mapped code: 1.0 on seen keys, 0.0 on unseen keys.
- test: 92.6% against the labels, 95.0% against the truth; 94.5% of cells are reachable, and on those the bundle scores 98.0%. Mapped code: 0.889 on seen keys, 0.0 on unseen keys.

