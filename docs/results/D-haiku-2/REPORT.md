# Run report: `D-haiku-2`

Problem `shipments` · backend `claude-cli` · extractor `haiku`, trainer `haiku`, senior `opus` · knowledge base `on` · flow `dynamic` (moves chosen by the trainer, asking the senior on).

Built by `amls report` from the workspace records.

## Accuracy by sealed bundle

| Bundle | Round | Training raw | Training clean | Validation raw | Validation clean | Coverage | Cells that flipped | Spent so far |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v000 | 0 | 54.2% | 54.5% | 51.3% | 51.8% | 99.3% | 19 | $0.20 |
| v004 | 1 | 93.8% | 95.5% | 90.0% | 93.4% | 97.5% | 0 | $0.83 |
| v006 | 2 | 97.1% | 99.5% | 93.3% | 96.9% | 97.1% | 0 | $1.79 |
| v006 | 3 | 97.1% | 99.5% | 93.3% | 96.9% | 97.1% | 0 | $2.14 |

Locked test split, used 1 time(s): shipped bundle `v006` scores **92.3%** raw; the empty bundle scores 51.1%.

## Round 0

- Noise floor: 19 of 660 training cells flipped between two runs of the same bundle.
- Label audit: 85.9% of training labels have a path from the documents found by code ({'direct': 240, 'empty': 23, 'mapped': 98, 'normalised': 206, 'unexplained': 93}).

## Experiments

| ID | Round | Step | Target | KB | Fix types | Predicted fixed | Measured fixed / broken | Gain | Threshold | Verdict | Why |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E-0001 | 1 | bootstrap | all fields | on | rule | 60 | 161 / 0 | +172.0 | 6.2 | accepted |  |
| E-0002 | 1 | fix | carrier_code | on | mapping, rule | 45 | 56 / 0 | +56.0 | 2.0 | accepted |  |
| E-0003 | 1 | fix | currency | on | mapping, rule | 14 | 16 / 1 | +16.5 | 2.4 | accepted |  |
| E-0004 | 1 | fix | incoterm | on | mapping, rule | 20 | 15 / 0 | +15.0 | 3.2 | accepted |  |
| E-0005 | 1 | fix | eta_date | on | rule, tool | 22 | - | - | - | lint_failed | tool eta_from_departure: bad test ['Sailing date: March 30, 2026\nEstimated transit time: 21-25 days', 'Comput |
| E-0006 | 2 | fix | eta_date | on | - | 18 | - | - | - | no_change | after a written rethink · after asking the senior (C-0001) · the trainer proposed no edits |
| E-0007 | 2 | fix | eta_date | on | rule, tool | 16 | 15 / 0 | +17.0 | 2.0 | accepted | after a written rethink · after asking the senior (C-0002) |
| E-0008 | 2 | fix | eta_date | on | rule, tool | 4 | 8 / 4 | +7.0 | 2.0 | accepted |  |

Totals: {"total": 8, "accepted": 6, "lint_failed": 1, "no_change": 1}. Repair turns: 0 offered, 0 accepted afterwards. Rethinks after a failure: 2 required, 2 written, 1 of the proposals that followed passed the gate. Skills the trainer loaded for itself: none. Mean of predicted minus measured fixes: -18.67 cells over 6 scored predictions.

## The trainer's moves

| Round | Step | Move | Fields | Chosen by | Why |
| --- | --- | --- | --- | --- | --- |
| 1 | 0 | bootstrap | - | code | the bundle is empty |
| 1 | 1 | survey | - | trainer | Eleven fields carry stable errors, more than three, and the hints point to a few shared causes: most flagged errors are labels not stated in |
| 1 | 2 | fix | carrier_code | trainer | The largest single error block (57/57 wrong) has one cause: the code is not printed but is a near-deterministic function of the printed carr |
| 1 | 3 | fix | currency | trainer | The crosstab confirms the survey's currency mapping on the current cases (98% consistency on the silent cases, every visible error covered b |
| 1 | 4 | fix | incoterm | trainer | The 35 unprinted incoterm labels score zero now, so a carrier_name default with `when="if_silent"` cannot lose a cell there. Carrier predict |
| 1 | 5 | fix | eta_date | trainer | The 18 visible eta_date errors all have labels absent from the documents, and c0008 shows the label equals sailing date plus the upper trans |
| 2 | 0 | fix | eta_date | trainer | The 18 unexplained ETAs appear to follow one rule, and the rule can be checked in code. Each proposal so far has failed on a lint or measure |
| 2 | 1 | fix | eta_date | trainer | The three hand checks match the derivation, including the amendment rule in c0016. I can write one pre tool and one card change, and test th |
| 2 | 2 | fix | eta_date | trainer | Two of the six errors reproduce exactly from printed fields, and both come from the computed-ETA tool: one uses the superseded departure, th |
| 2 | 3 | stop | - | code, overruling the trainer | overruled: the reply named no move ·  |

1 of 10 moves were overruled by code.

## Consultations with the senior

| ID | Round | During | Topic | Rounds | Closed by | Cost | Proposal that followed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C-0001 | 2 | choosing the next move (round 2) | eta_date after failed E-0005 | 1 | the trainer's step ending | $0.06 | E-0006 no_change |
| C-0002 | 2 | choosing the next move (round 2) | eta_date after two failed proposals | 1 | the trainer's step ending | $0.22 | E-0007 accepted |

2 proposals followed a consultation; 1 of them passed the gate. Code removed 0 edit block(s) the senior wrote. Total cost of consultations: $0.28.

## Knowledge base

8 items · by kind {'data': 4, 'fixing': 2, 'behaviour': 1, 'extractor': 1} · by status {'candidate': 5, 'unverified': 2, 'proven': 1} · senior operations {'applied': 9, 'rejected by code': 1}.
1 items were opened by the trainer at least once; 4 were cited as used in a proposal; the trainer found 1 false on this problem (K-0006).

## Cost

| Role | Calls | Cost | Model time |
| --- | --- | --- | --- |
| extractor | 1290 | $1.30 | 199 min |
| trainer | 44 | $0.15 | 13 min |
| senior | 9 | $0.86 | 3 min |

Total: $2.31 over 1343 model calls.

## Against the hidden truth (synthetic data only; no agent sees this)

- Planted label problems in training and validation: {'unseen_key': 5, 'corrupt': 24, 'unsupported': 3}.
- Code flagged 29 cells; 24 of them are planted problems (precision 83%, recall 75%; caught by kind {'corrupt': 21, 'unsupported': 3}).
- Of 10 planted wrong labels in training, the shipped bundle reproduces 0 and answers 10 with the true value instead.
- val: 93.3% against the labels, 97.6% against the truth; 93.9% of cells are reachable, and on those the bundle scores 99.4%. Mapped code: 1.0 on seen keys, 0.0 on unseen keys.
- test: 92.3% against the labels, 94.8% against the truth; 94.5% of cells are reachable, and on those the bundle scores 97.7%. Mapped code: 0.889 on seen keys, 0.0 on unseen keys.

