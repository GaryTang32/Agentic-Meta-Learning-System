# Run report: `N-medium`

Problem `invoices-medium` · backend `claude-cli` · extractor `haiku`, trainer `sonnet`, senior `opus` · knowledge base `on` · flow `full` (moves chosen by the trainer, asking the senior on).

Built by `amls report` from the workspace records.

## Accuracy by sealed bundle

| Bundle | Round | Training raw | Training clean | Validation raw | Validation clean | Coverage | Cells that flipped | Spent so far |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v000 | 0 | 44.9% | 45.4% | 42.3% | 42.4% | 98.9% | 95 | $0.22 |
| v002 | 1 | 86.5% | 92.5% | 84.5% | 91.9% | 92.7% | 13 | $1.66 |
| v002 | 2 | 86.5% | 92.5% | 84.5% | 91.9% | 92.7% | 13 | $2.27 |

Locked test split, used 1 time(s): shipped bundle `v002` scores **83.8%** raw; the empty bundle scores 43.1%.

## Round 0

- Noise floor: 95 of 720 training cells flipped between two runs of the same bundle.
- Label audit: 64.4% of training labels have a path from the documents found by code ({'direct': 188, 'empty': 14, 'mapped': 71, 'normalised': 191, 'unexplained': 256}).

## Experiments

| ID | Round | Step | Target | KB | Fix types | Predicted fixed | Measured fixed / broken | Gain | Threshold | Verdict | Why |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E-0001 | 1 | bootstrap | all fields | on | rule | 150 | 188 / 0 | +236.5 | 13.8 | accepted after repair | first try gained +230.5 and damaged invoice_number -2.5; repair: accepted after repair |
| E-0002 | 1 | fix | vendor_code, payment_terms | on | mapping, rule | 25 | 63 / 0 | +64.0 | 2.0 | accepted |  |
| E-0003 | 1 | fix | invoice_number | on | - | 0 | - | - | - | no_change | the trainer proposed no edits |
| E-0004 | 1 | fix | invoice_number | on | memory, rule | 5 | - | - | - | lint_failed | after a written rethink · memory vendor_name=Meridian Fasteners GmbH|invoice_number: evidence bar not met (0 agreeing of 9 training case |
| E-0005 | 1 | fix | invoice_date, due_date | on | - | 0 | - | - | - | no_change | the trainer proposed no edits |

Totals: {"total": 5, "accepted": 2, "no_change": 2, "lint_failed": 1}. Repair turns: 1 offered, 1 accepted afterwards. Rethinks after a failure: 1 required, 1 written, 0 of the proposals that followed passed the gate. Skills the trainer loaded for itself: none. Mean of predicted minus measured fixes: -38.0 cells over 2 scored predictions.

## The trainer's moves

| Round | Step | Move | Fields | Chosen by | Why |
| --- | --- | --- | --- | --- | --- |
| 1 | 0 | bootstrap | - | code | the bundle is empty |
| 1 | 1 | fix | vendor_code, payment_terms | trainer | Both fields fail with the same hint: the label is not in the documents (37 of 37 and 15 of 40 cells). That points to a mapping from a visibl |
| 1 | 2 | fix | invoice_number | trainer | invoice_number has the most stable errors on the board (11 of 40 clean cells). Seven of them are `wrong_candidate`, which a card can change  |
| 1 | 3 | fix | invoice_number | trainer | Seven of the 11 stable errors are the extractor printing "INV-20177" where the label is "20177". The pattern points to vendor: Meridian look |
| 1 | 4 | fix | invoice_date, due_date | trainer | Both date fields have stable errors, mostly labels not found in the documents, and neither has had a proposal. A single date-format or deriv |
| 2 | 0 | survey | - | trainer | Most remaining errors are `label_not_in_docs`, and the two fields with the most errors (`invoice_number`, `invoice_date`) have already faile |
| 2 | 1 | stop | - | trainer | The remaining errors are suspect or unsupported labels. In c0063 and c0111 the extractor's dates agree with the documents, and a rule to mat |

0 of 7 moves were overruled by code.

## The learning method

- **Notes.** 44 notes, one per error cell: by suggested fix {'mapping': 12, 'tool': 11, 'none': 12, 'rule': 7, 'memory': 2}; now {'resolved': 17, 'open': 27}. Code dropped 0 edit(s) whose notes came from too few cases.
- **Test runs.** 0 small-sample test(s): none.
- **Code's check before the full run.** Not part of this run.
- **Extraction plan.** The shipped bundle fills the fields in 1 model call(s) per case.
- **Lessons.** By author and status: {'trainer: retired': 1, 'senior: candidate': 2}.
- **The senior.** Consultations opened by nobody; 0 began with its own blind diagnosis; 0 ended with a direction; code escalated 0 time(s), 0 of them without waiting for the trainer to choose the field.

Coaching notes now in the trainer's brief: Before proposing a memory or mapping entry, read the crosstab consistency for that key and field; if the label value itself does not repeat under the key (here 11%), a stored entry cannot pass, so write a conditional rule instead. · Set the predicted fix count to the full size of the error class your mechanism explains, minus the suspect labels, not to the number of cases you inspected; your forecasts have run about 38 cells low. · When the same field gets no_change or lint_failed twice, move to another field and record what printed cue you would need to see before returning.

## Patterns behind the errors

Every note of the run, counted by code by how the extractor's answer differs from the label. A pattern is the general form; the instances are what was seen. This run was made before the trainer was shown these rows; they are worked out from its notes.

| Field | Pattern | Cases | Instances seen | Turned right | Still open | Reading of what is open |
| --- | --- | --- | --- | --- | --- | --- |
| vendor_code | empty_answer | 12 | - | 11 | 1 | one-off: 1 case, left alone |
| payment_terms | empty_answer | 10 | - | 6 | 4 | left as labels in doubt |
| invoice_number | extra_at_start | 7 | INV- ×7 | 0 | 7 | open: 7 cases a fix could turn right (INV-) |
| invoice_date | day_month_exchanged | 5 | - | 0 | 5 | open: 5 cases a fix could turn right |
| invoice_number | another_value | 4 | - | 0 | 4 | left as labels in doubt |
| due_date | empty_answer | 2 | - | 0 | 2 | one-off: 2 case, left alone |
| payment_terms | characters_differ | 2 | 0→5 ×1, 3→4 ×1, 1→3 ×1, 4→0 ×1 | 0 | 2 | left as labels in doubt |
| due_date | date_differs | 1 | +76 days ×1 | 0 | 1 | left as labels in doubt |
| invoice_date | date_differs | 1 | +65 days ×1 | 0 | 1 | left as labels in doubt |

Causes that a single open case shows at the end of the run (3): `vendor_code` c0016 empty_answer, cause "code not printed, maps from vendor"; `due_date` c0032 empty_answer, cause "terms not printed, vendor default"; `due_date` c0055 empty_answer, cause "terms not printed, vendor default".

## Knowledge base

8 items · by kind {'data': 4, 'fixing': 3, 'behaviour': 1} · by status {'candidate': 4, 'unverified': 3, 'retired': 1} · senior operations {'applied': 7}.
0 items were opened by the trainer at least once; 2 were cited as used in a proposal; the trainer found 0 false on this problem.

## Cost

| Role | Calls | Cost | Model time |
| --- | --- | --- | --- |
| extractor | 840 | $0.87 | 128 min |
| trainer | 30 | $1.12 | 6 min |
| senior | 4 | $0.47 | 1 min |

Total: $2.46 over 874 model calls.

## Against the hidden truth (synthetic data only; no agent sees this)

- Planted label problems in training and validation: {'corrupt': 79, 'systematic': 12, 'unseen_key': 5, 'unsupported': 3}.
- Code flagged 79 cells; 60 of them are planted problems (precision 76%, recall 61%; caught by kind {'corrupt': 53, 'systematic': 4, 'unseen_key': 3}).
- Of 61 planted wrong labels in training, the shipped bundle reproduces 0 and answers 58 with the true value instead.
- val: 84.5% against the labels (the most an honest bundle could score is 89.4%: the cells whose label is right and can be reached), 92.6% against the truth (ceiling 97.8%: the cells some document can answer). On cells with nothing planted the bundle scores 93.9%. Mapped code: 1.0 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 30, reproduced by the bundle: 0.
- test: 83.8% against the labels (the most an honest bundle could score is 87.2%: the cells whose label is right and can be reached), 91.6% against the truth (ceiling 95.3%: the cells some document can answer). On cells with nothing planted the bundle scores 95.8%. Mapped code: 0.963 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 29, reproduced by the bundle: 0.
- Suspect labels: the senior checked 8 cells blind and 6 were marked; 6 of those are truly wrong labels.
- Share of all labels that differ from the truth: 8.3%.

Accuracy against the truth on the test split, by planted scenario (cells that some document can answer):

| Scenario | Test cells | Right |
| --- | --- | --- |
| alias | 14 | 78.6% |
| conflict | 6 | 94.4% |
| corrected | 42 | 97.6% |
| keyed | 6 | 0.0% |
| label corrupt | 27 | 96.3% |
| label systematic | 2 | 100.0% |
| locale | 84 | 97.2% |
| missing_doc | 12 | 100.0% |
| ocr | 3 | 66.7% |
| void | 30 | 100.0% |

