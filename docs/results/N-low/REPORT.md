# Run report: `N-low`

Problem `invoices-low` · backend `claude-cli` · extractor `haiku`, trainer `sonnet`, senior `opus` · knowledge base `on` · flow `full` (moves chosen by the trainer, asking the senior on).

Built by `amls report` from the workspace records.

## Accuracy by sealed bundle

| Bundle | Round | Training raw | Training clean | Validation raw | Validation clean | Coverage | Cells that flipped | Spent so far |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v000 | 0 | 46.0% | 46.1% | 49.2% | 49.3% | 99.7% | 100 | $0.21 |
| v002 | 1 | 93.2% | 97.2% | 89.5% | 94.2% | 95.6% | 0 | $1.51 |
| v002 | 2 | 93.2% | 97.2% | 89.5% | 94.2% | 95.6% | 0 | $2.02 |

Locked test split, used 1 time(s): shipped bundle `v002` scores **90.0%** raw; the empty bundle scores 47.7%.

## Round 0

- Noise floor: 100 of 720 training cells flipped between two runs of the same bundle.
- Label audit: 70.3% of training labels have a path from the documents found by code ({'direct': 198, 'empty': 13, 'mapped': 86, 'normalised': 209, 'unexplained': 214}).

## Experiments

| ID | Round | Step | Target | KB | Fix types | Predicted fixed | Measured fixed / broken | Gain | Threshold | Verdict | Why |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E-0001 | 1 | bootstrap | all fields | on | rule | 150 | 211 / 0 | +261.0 | 14.1 | accepted |  |
| E-0002 | 1 | fix | vendor_code, payment_terms, currency | on | mapping, rule | 35 | 79 / 0 | +79.0 | 2.0 | accepted |  |
| E-0003 | 1 | fix | invoice_number, po_number | on | rule, tool | 11 | 11 / 47 | -36.0 | 2.0 | rejected | target gain -36.0 cells is below the threshold 2.0 (noise ±0.0 cells) |
| E-0004 | 1 | fix | invoice_number | on | memory, rule | 8 | - | - | - | lint_failed | after a written rethink · memory vendor_name=Meridian Fasteners GmbH|invoice_number: evidence bar not met (0 agreeing of 9 training case |
| E-0005 | 1 | fix | due_date, payment_terms | on | - | 0 | - | - | - | no_change | the trainer proposed no edits |

Totals: {"total": 5, "accepted": 2, "rejected": 1, "lint_failed": 1, "no_change": 1}. Repair turns: 0 offered, 0 accepted afterwards. Rethinks after a failure: 1 required, 1 written, 0 of the proposals that followed passed the gate. Skills the trainer loaded for itself: none. Mean of predicted minus measured fixes: -35.0 cells over 3 scored predictions.

## The trainer's moves

| Round | Step | Move | Fields | Chosen by | Why |
| --- | --- | --- | --- | --- | --- |
| 1 | 0 | bootstrap | - | code | the bundle is empty |
| 1 | 1 | fix | vendor_code, payment_terms, currency | trainer | All three have labels that are not in the documents (39, 13 and 6 stable errors). That points to a learned mapping keyed on the printed vend |
| 1 | 2 | fix | invoice_number, po_number | trainer | Both fields fail mainly because the extractor picks the wrong candidate. invoice_number has the most stable errors on the board (8, all wron |
| 1 | 3 | fix | invoice_number | trainer | All 8 stable errors are the same cause: for Meridian Fasteners and Ironbridge Castings the label drops the "INV-" prefix, and every other ve |
| 1 | 4 | fix | due_date, payment_terms | trainer | Both fields show only label_not_in_docs errors (3 cells each), which suggests a shared cause: the due date follows from the invoice date plu |
| 2 | 0 | stop | - | trainer | Remaining errors are mostly label_not_in_docs or single cells. The one fixable field, invoice_number, is closed after two failed proposals,  |

0 of 6 moves were overruled by code.

## The learning method

- **Notes.** 53 notes, one per error cell: by suggested fix {'mapping': 12, 'tool': 9, 'memory': 6, 'none': 10, 'rule': 16}; now {'resolved': 26, 'open': 19, 'failed': 8}. Code dropped 1 edit(s) whose notes came from too few cases.
- **Test runs.** 0 small-sample test(s): none.
- **Code's check before the full run.** Not part of this run.
- **Extraction plan.** The shipped bundle fills the fields in 1 model call(s) per case.
- **Lessons.** By author and status: {'trainer: candidate': 1, 'trainer: failed': 1, 'senior: candidate': 2}.
- **The senior.** Consultations opened by nobody; 0 began with its own blind diagnosis; 0 ended with a direction; code escalated 0 time(s), 0 of them without waiting for the trainer to choose the field.

Coaching notes now in the trainer's brief: Before any rule that changes output format, run label_profile and count how many of all labels (not only the errors) have the target shape; write that count into your broken prediction. · On fields whose value is unique per case, crosstab consistency is always near 1/n; read the shape of the distribution per key instead of the consistency number. · Submit a key-conditioned card rule on its own; never bundle it with a memory entry whose value differs in every case, because the memory lint will discard the whole experiment.

## Patterns behind the errors

Every note of the run, counted by code by how the extractor's answer differs from the label. A pattern is the general form; the instances are what was seen. This run was made before the trainer was shown these rows; they are worked out from its notes.

| Field | Pattern | Cases | Instances seen | Turned right | Still open | Reading of what is open |
| --- | --- | --- | --- | --- | --- | --- |
| payment_terms | empty_answer | 12 | - | 9 | 3 | one-off: 1 case, left alone |
| vendor_code | empty_answer | 12 | - | 11 | 1 | one-off: 1 case, left alone |
| invoice_number | extra_at_start | 8 | INV- ×8 | 0 | 8 | open: 5 cases a fix could turn right (INV-) |
| currency | empty_answer | 6 | - | 6 | 0 | all turned right |
| po_number | empty_answer | 3 | - | 0 | 3 | left as labels in doubt |
| due_date | empty_answer | 2 | - | 0 | 2 | one-off: 2 case, left alone |
| due_date | date_differs | 1 | -117 days ×1 | 0 | 1 | left as labels in doubt |
| po_number | another_value | 1 | - | 0 | 1 | left as labels in doubt |

Causes that a single open case shows at the end of the run (4): `vendor_code` c0016 empty_answer, cause "code maps from vendor name"; `payment_terms` c0032 empty_answer, cause "no due date in docs"; `due_date` c0032 empty_answer, cause "no terms printed, default 60 days"; `due_date` c0055 empty_answer, cause "no terms printed, default 60 days".

## Knowledge base

9 items · by kind {'data': 4, 'fixing': 3, 'behaviour': 2} · by status {'candidate': 5, 'unverified': 3, 'failed': 1} · senior operations {'applied': 6, 'rejected by code': 2}.
0 items were opened by the trainer at least once; 3 were cited as used in a proposal; the trainer found 0 false on this problem.

## Cost

| Role | Calls | Cost | Model time |
| --- | --- | --- | --- |
| extractor | 840 | $0.88 | 132 min |
| trainer | 25 | $0.84 | 5 min |
| senior | 4 | $0.49 | 2 min |

Total: $2.21 over 869 model calls.

## Against the hidden truth (synthetic data only; no agent sees this)

- Planted label problems in training and validation: {'corrupt': 30, 'unsupported': 4, 'unseen_key': 5}.
- Code flagged 48 cells; 26 of them are planted problems (precision 54%, recall 67%; caught by kind {'corrupt': 22, 'unsupported': 1, 'unseen_key': 3}).
- Of 19 planted wrong labels in training, the shipped bundle reproduces 0 and answers 19 with the true value instead.
- val: 89.5% against the labels (the most an honest bundle could score is 94.7%: the cells whose label is right and can be reached), 91.8% against the truth (ceiling 97.8%: the cells some document can answer). On cells with nothing planted the bundle scores 93.9%. Mapped code: 1.0 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 11, reproduced by the bundle: 0.
- test: 90.0% against the labels (the most an honest bundle could score is 94.2%: the cells whose label is right and can be reached), 92.8% against the truth (ceiling 96.9%: the cells some document can answer). On cells with nothing planted the bundle scores 95.6%. Mapped code: 1.0 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 10, reproduced by the bundle: 0.
- Suspect labels: the senior checked 8 cells blind and 2 were marked; 2 of those are truly wrong labels.
- Share of all labels that differ from the truth: 2.8%.

Accuracy against the truth on the test split, by planted scenario (cells that some document can answer):

| Scenario | Test cells | Right |
| --- | --- | --- |
| alias | 6 | 100.0% |
| corrected | 42 | 97.6% |
| keyed | 6 | 0.0% |
| label corrupt | 10 | 100.0% |
| locale | 87 | 97.7% |
| missing_doc | 6 | 100.0% |
| ocr | 3 | 0.0% |
| void | 30 | 100.0% |

