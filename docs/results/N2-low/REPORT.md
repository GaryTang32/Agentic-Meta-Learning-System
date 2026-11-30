# Run report: `N2-low`

Problem `invoices-low` · backend `claude-cli` · extractor `haiku`, trainer `sonnet`, senior `opus` · knowledge base `on` · flow `full` (moves chosen by the trainer, asking the senior on).

Built by `amls report` from the workspace records.

## Accuracy by sealed bundle

| Bundle | Round | Training raw | Training clean | Validation raw | Validation clean | Coverage | Cells that flipped | Spent so far |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v000 | 0 | 46.5% | 46.6% | 46.9% | 47.0% | 99.7% | 83 | $0.22 |
| v003 | 1 | 94.3% | 98.7% | 90.5% | 95.2% | 95.4% | 2 | $1.36 |
| v003 | 2 | 94.3% | 98.7% | 90.5% | 95.2% | 95.4% | 2 | $1.54 |

Locked test split, used 1 time(s): shipped bundle `v003` scores **90.8%** raw; the empty bundle scores 45.1%.

## Round 0

- Noise floor: 83 of 720 training cells flipped between two runs of the same bundle.
- Label audit: 70.3% of training labels have a path from the documents found by code ({'direct': 198, 'empty': 13, 'mapped': 86, 'normalised': 209, 'unexplained': 214}).

## Experiments

| ID | Round | Step | Target | KB | Fix types | Predicted fixed | Measured fixed / broken | Gain | Threshold | Verdict | Why |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E-0001 | 1 | bootstrap | all fields | on | rule | None | 225 / 1 | +265.5 | 12.9 | accepted |  |
| E-0002 | 1 | fix | vendor_code, currency | on | mapping, rule | 35 | 71 / 0 | +71.0 | 2.0 | accepted |  |
| E-0003 | 1 | fix | invoice_number | on | - | 0 | - | - | - | no_change | the trainer proposed no edits |
| E-0004 | 1 | fix | invoice_number | on | memory | 7 | 9 / 0 | +9.0 | 2.0 | accepted | after a written rethink |
| E-0005 | 1 | fix | po_number | on | - | 0 | - | - | - | no_change | the trainer proposed no edits |

Totals: {"total": 5, "accepted": 3, "no_change": 2}. Repair turns: 0 offered, 0 accepted afterwards. Rethinks after a failure: 1 required, 1 written, 1 of the proposals that followed passed the gate. Skills the trainer loaded for itself: none. Mean of predicted minus measured fixes: -19.0 cells over 2 scored predictions.

## The trainer's moves

| Round | Step | Move | Fields | Chosen by | Why |
| --- | --- | --- | --- | --- | --- |
| 1 | 0 | bootstrap | - | code | the bundle is empty |
| 1 | 1 | fix | vendor_code, currency | trainer | Both fields fail because the label is not stated in the documents (vendor_code 39 of 39 cells, currency 13 of 40). That points to a memory m |
| 1 | 2 | fix | invoice_number | trainer | invoice_number has the most stable errors on the board (8), and all of them are wrong_candidate, so the extractor is picking the wrong numbe |
| 1 | 3 | fix | invoice_number | trainer | invoice_number has the most stable errors (8 of 40 clean cells), and all of them are wrong_candidate, meaning the extractor picks the wrong  |
| 1 | 4 | fix | po_number | trainer | po_number has the most stable errors on the board (4 of 40): one wrong-candidate choice that the card can fix, and three label-not-in-docs c |

0 of 5 moves were overruled by code.

## The learning method

- **Notes.** 36 notes, one per error cell: by suggested fix {'mapping': 12, 'rule': 18, 'tool': 2, 'none': 4}; now {'resolved': 29, 'open': 5, 'failed': 2}. Code dropped 0 edit(s) whose notes came from too few cases.
- **Test runs.** 3 small-sample test(s): {'code': 3}.
- **Code's check before the full run.** 4 proposal(s) checked; 1 had a problem (lint 0, evidence bar 0, a field broken on the small test 1) and the trainer had one turn to revise; 0 of those were then accepted by the gate.
- **Extraction plan.** The shipped bundle fills the fields in 1 model call(s) per case.
- **Lessons.** By author and status: {'trainer: candidate': 2, 'senior: candidate': 3}.
- **The senior.** Consultations opened by nobody; 0 began with its own blind diagnosis; 0 ended with a direction; code escalated 0 time(s), 0 of them without waiting for the trainer to choose the field.

Coaching notes now in the trainer's brief: Before writing any format or normalisation rule, run a crosstab of label shape against the visible entity key, and look at the correct cells as well as the errors. · Predict the fixed-cell count as the whole error class your diagnosis explains minus the suspect labels, not the number of cases you inspected; your last two predictions were low by 2 and by 36 cells. · When a field's residual errors are all label_not_in_docs or conflicting, propose no edit and move on to the field with the largest fixable class.

## Patterns behind the errors

Every note of the run, counted by code by how the extractor's answer differs from the label. A pattern is the general form; the instances are what was seen. This run was made before the trainer was shown these rows; they are worked out from its notes.

| Field | Pattern | Cases | Instances seen | Turned right | Still open | Reading of what is open |
| --- | --- | --- | --- | --- | --- | --- |
| currency | empty_answer | 12 | - | 12 | 0 | all turned right |
| vendor_code | empty_answer | 12 | - | 11 | 1 | one-off: 1 case, left alone |
| invoice_number | extra_at_start | 8 | INV- ×8 | 6 | 2 | one-off: 2 case, left alone (INV-) |
| po_number | empty_answer | 3 | - | 0 | 3 | left as labels in doubt |
| po_number | another_value | 1 | - | 0 | 1 | left as labels in doubt |

Causes that a single open case shows at the end of the run (3): `vendor_code` c0016 empty_answer, cause "vendor code mapped from vendor name"; `invoice_number` c0016 extra_at_start (INV-), cause "label drops inv- prefix"; `invoice_number` c0111 extra_at_start (INV-), cause "label drops inv- prefix".

## Knowledge base

10 items · by kind {'data': 4, 'fixing': 4, 'behaviour': 2} · by status {'candidate': 7, 'unverified': 3} · senior operations {'applied': 7}.
0 items were opened by the trainer at least once; 2 were cited as used in a proposal; the trainer found 0 false on this problem.

## Cost

| Role | Calls | Cost | Model time |
| --- | --- | --- | --- |
| extractor | 848 | $0.87 | 136 min |
| trainer | 18 | $0.67 | 3 min |
| senior | 2 | $0.19 | 1 min |

Total: $1.73 over 868 model calls.

## Against the hidden truth (synthetic data only; no agent sees this)

- Planted label problems in training and validation: {'corrupt': 30, 'unseen_key': 5, 'unsupported': 4}.
- Code flagged 50 cells; 28 of them are planted problems (precision 56%, recall 72%; caught by kind {'corrupt': 23, 'unseen_key': 4, 'unsupported': 1}).
- Of 19 planted wrong labels in training, the shipped bundle reproduces 0 and answers 19 with the true value instead.
- val: 90.5% against the labels (the most an honest bundle could score is 94.7%: the cells whose label is right and can be reached), 93.2% against the truth (ceiling 97.8%: the cells some document can answer). On cells with nothing planted the bundle scores 95.2%. Mapped code: 1.0 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 11, reproduced by the bundle: 0.
- test: 90.8% against the labels (the most an honest bundle could score is 94.2%: the cells whose label is right and can be reached), 93.6% against the truth (ceiling 96.9%: the cells some document can answer). On cells with nothing planted the bundle scores 96.2%. Mapped code: 1.0 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 10, reproduced by the bundle: 0.
- Suspect labels: the senior checked 4 cells blind and 1 were marked; 1 of those are truly wrong labels.
- Share of all labels that differ from the truth: 2.8%.

Accuracy against the truth on the test split, by planted scenario (cells that some document can answer):

| Scenario | Test cells | Right |
| --- | --- | --- |
| alias | 6 | 100.0% |
| corrected | 42 | 96.8% |
| keyed | 6 | 50.0% |
| label corrupt | 10 | 100.0% |
| locale | 87 | 96.2% |
| missing_doc | 6 | 83.3% |
| ocr | 3 | 55.6% |
| void | 30 | 100.0% |

