# Run report: `N2-medium`

Problem `invoices-medium` · backend `claude-cli` · extractor `haiku`, trainer `sonnet`, senior `opus` · knowledge base `on` · flow `full` (moves chosen by the trainer, asking the senior on).

Built by `amls report` from the workspace records.

## Accuracy by sealed bundle

| Bundle | Round | Training raw | Training clean | Validation raw | Validation clean | Coverage | Cells that flipped | Spent so far |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v000 | 0 | 45.0% | 45.4% | 45.8% | 45.9% | 98.9% | 76 | $0.22 |
| v003 | 1 | 88.0% | 94.7% | 84.7% | 93.2% | 91.9% | 1 | $1.60 |
| v003 | 2 | 88.0% | 94.7% | 84.7% | 93.2% | 91.9% | 1 | $2.89 |
| v003 | 3 | 88.0% | 94.7% | 84.7% | 93.2% | 91.9% | 1 | $3.37 |

Locked test split, used 1 time(s): shipped bundle `v003` scores **84.1%** raw; the empty bundle scores 41.9%.

## Round 0

- Noise floor: 76 of 720 training cells flipped between two runs of the same bundle.
- Label audit: 64.4% of training labels have a path from the documents found by code ({'direct': 188, 'empty': 14, 'mapped': 71, 'normalised': 191, 'unexplained': 256}).

## Experiments

| ID | Round | Step | Target | KB | Fix types | Predicted fixed | Measured fixed / broken | Gain | Threshold | Verdict | Why |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E-0001 | 1 | bootstrap | all fields | on | rule | 150 | 198 / 0 | +235.5 | 12.3 | accepted after repair | first try gained +229.0 and damaged invoice_number -1.5; repair: accepted after repair |
| E-0002 | 1 | fix | vendor_code, currency | on | mapping, rule | 40 | 67 / 0 | +67.0 | 2.0 | accepted |  |
| E-0003 | 1 | fix | invoice_number | on | memory | 5 | 6 / 0 | +6.5 | 2.0 | accepted |  |
| E-0004 | 1 | fix | invoice_date, due_date | on | - | 0 | - | - | - | no_change | the trainer proposed no edits |
| E-0005 | 1 | fix | net_amount, tax_amount, gross_amount | on | - | 0 | - | - | - | no_change | the trainer proposed no edits |
| E-0006 | 2 | fix | invoice_date | on | - | 0 | - | - | - | no_change | after a written rethink · the trainer proposed no edits |
| E-0007 | 2 | fix | invoice_date | on | - | 0 | - | - | - | no_change | after a written rethink · after asking the senior (C-0001) · the trainer proposed no edits |
| E-0008 | 2 | fix | payment_terms | on | - | 0 | - | - | - | no_change | the trainer proposed no edits |
| E-0009 | 2 | fix | payment_terms | on | - | 0 | - | - | - | no_change | after a written rethink · the trainer proposed no edits |
| E-0010 | 2 | fix | payment_terms | on | - | 0 | - | - | - | no_change | after a written rethink · after asking the senior (C-0002) · the trainer proposed no edits |
| E-0011 | 3 | fix | invoice_number | on | - | 0 | - | - | - | no_change | the trainer proposed no edits |
| E-0012 | 3 | fix | po_number | on | - | 0 | - | - | - | no_change | the trainer proposed no edits |

Totals: {"total": 12, "accepted": 3, "no_change": 9}. Repair turns: 1 offered, 1 accepted afterwards. Rethinks after a failure: 4 required, 4 written, 0 of the proposals that followed passed the gate. Skills the trainer loaded for itself: none. Mean of predicted minus measured fixes: -25.33 cells over 3 scored predictions.

## The trainer's moves

| Round | Step | Move | Fields | Chosen by | Why |
| --- | --- | --- | --- | --- | --- |
| 1 | 0 | bootstrap | - | code | the bundle is empty |
| 1 | 1 | fix | vendor_code, currency | trainer | Both fields have stable errors whose labels are not in the documents (vendor_code 37 of 37, currency 14 of 38). A mapping learned from a vis |
| 1 | 2 | fix | invoice_number | trainer | invoice_number has the most stable errors on the board (11 of 40 clean cells), and 7 of them are `wrong_candidate`, where the extractor pick |
| 1 | 3 | fix | invoice_date, due_date | trainer | Both date fields have stable errors and no proposal yet. They probably share a cause, the label format or the choice between document versio |
| 1 | 4 | fix | net_amount, tax_amount, gross_amount | trainer | These three amount fields have 12 stable errors between them and are linked by net + tax = gross. One selection rule or arithmetic check may |
| 2 | 0 | fix | invoice_date | trainer | invoice_date has the most stable errors left (6 on 40 clean cells), and the earlier no_change on it skipped the crosstab the senior asked fo |
| 2 | 1 | fix | invoice_date | code | proposals for invoice_date have failed 2 times in a row and it still has 11 stable errors, so code takes it to the senior for a direction an |
| 2 | 2 | fix | payment_terms | trainer | payment_terms has the most stable errors of any open field (8 of 56 clean cells) and has had no proposal yet. All six error hints are label_ |
| 2 | 3 | fix | payment_terms | trainer | payment_terms has the most stable errors left (4 of 38 clean cells) apart from the closed invoice_date. The last attempt, E-0008, proposed n |
| 2 | 4 | fix | payment_terms | code | proposals for payment_terms have failed 2 times in a row and it still has 8 stable errors, so code takes it to the senior for a direction an |
| 3 | 0 | fix | invoice_number | trainer | invoice_number has 3 stable wrong_candidate errors, the only error type here that a card can fix by saying which candidate wins. Its last pr |
| 3 | 1 | fix | po_number | trainer | po_number has 4 stable errors in the training cells (2 on the visible clean ones) and no proposal yet. Most other fields have already had a  |
| 3 | 2 | stop | - | trainer | The remaining stable errors are mostly labels not found in the documents. Every field with errors has already had a no_change proposal, and  |

0 of 13 moves were overruled by code.

## Consultations with the senior

| ID | Round | During | Topic | Rounds | Closed by | Cost | Proposal that followed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C-0001 | 2 | fixing invoice_date (round 2) | escalated by code: Proposals for invoice_date have failed 1 time(s) in | 1 | the trainer's step ending | $0.24 | E-0007 no_change |
| C-0002 | 2 | fixing payment_terms (round 2) | escalated by code: Proposals for payment_terms have failed 1 time(s) i | 1 | the trainer's step ending | $0.10 | E-0010 no_change |

2 proposals followed a consultation; 0 of them passed the gate. Code removed 0 edit block(s) the senior wrote. Total cost of consultations: $0.34.

## The learning method

- **Notes.** 66 notes, one per error cell: by suggested fix {'mapping': 12, 'rule': 23, 'none': 29, 'memory': 2}; now {'resolved': 26, 'failed': 4, 'open': 36}. Code dropped 0 edit(s) whose notes came from too few cases.
- **Test runs.** 2 small-sample test(s): {'code': 2}.
- **Code's check before the full run.** 11 proposal(s) checked; 0 had a problem (lint 0, evidence bar 0, a field broken on the small test 0) and the trainer had one turn to revise; 0 of those were then accepted by the gate.
- **Extraction plan.** The shipped bundle fills the fields in 1 model call(s) per case.
- **Lessons.** By author and status: {'trainer: candidate': 2, 'senior: candidate': 4}.
- **The senior.** Consultations opened by {'code': 2}; 2 began with its own blind diagnosis; 2 ended with a direction; code escalated 2 time(s), 2 of them without waiting for the trainer to choose the field.

| Consultation | The senior's prediction | Experiment that followed | Verdict | Gain |
| --- | --- | --- | --- | --- |
| C-0001 | Agreement among the correct ambiguous cases: 95% or higher. At most 1 of the 6 errors is card-fixable, from c0074 or c00 | E-0007 | no_change | None |
| C-0002 | 3 of the 4 non-conflicting cases will be explained by one mechanism, either vendor majority or the gap between the two d | E-0010 | no_change | None |

Coaching notes now in the trainer's brief: Before you write a "next time, test X with threshold N" note, count how many cases the key has; if fewer than N, decide now instead of deferring. · When your own note or the coaching names a test, make it your first tool call on that field; a no_change filed without it counts as unfinished work. · Before choosing stop, list each field's stable errors minus those marked conflicting or unsupported; work on the largest remainder, and stop only if every remainder is 1 or less.

## Patterns behind the errors

Every note of the run, counted by code by how the extractor's answer differs from the label. A pattern is the general form; the instances are what was seen. This run was made before the trainer was shown these rows; they are worked out from its notes.

| Field | Pattern | Cases | Instances seen | Turned right | Still open | Reading of what is open |
| --- | --- | --- | --- | --- | --- | --- |
| vendor_code | empty_answer | 12 | - | 11 | 1 | one-off: 1 case, left alone |
| currency | empty_answer | 11 | - | 11 | 0 | all turned right |
| invoice_number | extra_at_start | 7 | INV- ×7 | 4 | 3 | open: 3 cases a fix could turn right (INV-) |
| invoice_date | day_month_exchanged | 5 | - | 0 | 5 | left as labels in doubt |
| tax_amount | number_differs | 5 | - | 0 | 5 | left as labels in doubt |
| gross_amount | number_differs | 4 | - | 0 | 4 | left as labels in doubt |
| invoice_number | another_value | 4 | - | 0 | 4 | left as labels in doubt |
| net_amount | number_differs | 3 | - | 0 | 3 | left as labels in doubt |
| due_date | date_differs | 2 | -7 days ×1, +76 days ×1 | 0 | 2 | one-off: 1 case, left alone (-7 days) |
| due_date | empty_answer | 2 | - | 0 | 2 | one-off: 2 case, left alone |
| payment_terms | characters_differ | 2 | 0→4 ×1, 6→1 ×1, 1→6 ×1, 4→0 ×1 | 0 | 2 | left as labels in doubt |
| payment_terms | empty_answer | 2 | - | 0 | 2 | one-off: 2 case, left alone |
| currency | another_value | 1 | - | 0 | 1 | left as labels in doubt |
| invoice_date | date_differs | 1 | +65 days ×1 | 0 | 1 | left as labels in doubt |
| po_number | another_value | 1 | - | 0 | 1 | left as labels in doubt |
| po_number | empty_answer | 1 | - | 0 | 1 | one-off: 1 case, left alone |

Causes that a single open case shows at the end of the run (7): `vendor_code` c0016 empty_answer, cause "code not printed, vendor maps to code"; `due_date` c0022 date_differs (-7 days), cause "terms override email due-by"; `due_date` c0032 empty_answer, cause "no due date or terms, default 60 days"; `due_date` c0055 empty_answer, cause "no due date or terms, default 60 days"; `payment_terms` c0032 empty_answer, cause "terms silent, label is default"; `payment_terms` c0055 empty_answer, cause "terms silent, label is default"; `po_number` c0074 empty_answer, cause "po only in email, not extracted".

## Knowledge base

11 items · by kind {'data': 6, 'fixing': 3, 'behaviour': 2} · by status {'candidate': 9, 'unverified': 2} · senior operations {'applied': 14}.
1 items were opened by the trainer at least once; 7 were cited as used in a proposal; the trainer found 0 false on this problem.

## Cost

| Role | Calls | Cost | Model time |
| --- | --- | --- | --- |
| extractor | 960 | $1.00 | 155 min |
| trainer | 43 | $1.44 | 8 min |
| senior | 16 | $1.55 | 5 min |

Total: $3.98 over 1019 model calls.

## Against the hidden truth (synthetic data only; no agent sees this)

- Planted label problems in training and validation: {'corrupt': 79, 'unsupported': 3, 'unseen_key': 5, 'systematic': 12}.
- Code flagged 87 cells; 65 of them are planted problems (precision 75%, recall 66%; caught by kind {'corrupt': 58, 'unseen_key': 3, 'systematic': 4}).
- Of 61 planted wrong labels in training, the shipped bundle reproduces 0 and answers 59 with the true value instead.
- val: 84.7% against the labels (the most an honest bundle could score is 89.4%: the cells whose label is right and can be reached), 92.9% against the truth (ceiling 97.8%: the cells some document can answer). On cells with nothing planted the bundle scores 94.1%. Mapped code: 1.0 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 30, reproduced by the bundle: 0.
- test: 84.1% against the labels (the most an honest bundle could score is 87.2%: the cells whose label is right and can be reached), 92.0% against the truth (ceiling 95.3%: the cells some document can answer). On cells with nothing planted the bundle scores 95.8%. Mapped code: 0.963 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 29, reproduced by the bundle: 0.
- Suspect labels: the senior checked 11 cells blind and 9 were marked; 9 of those are truly wrong labels.
- Share of all labels that differ from the truth: 8.3%.

Accuracy against the truth on the test split, by planted scenario (cells that some document can answer):

| Scenario | Test cells | Right |
| --- | --- | --- |
| alias | 14 | 78.6% |
| conflict | 6 | 83.3% |
| corrected | 42 | 96.8% |
| keyed | 6 | 33.3% |
| label corrupt | 27 | 98.8% |
| label systematic | 2 | 100.0% |
| locale | 84 | 96.0% |
| missing_doc | 12 | 100.0% |
| ocr | 3 | 100.0% |
| void | 30 | 100.0% |

