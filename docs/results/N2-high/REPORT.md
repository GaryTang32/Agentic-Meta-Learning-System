# Run report: `N2-high`

Problem `invoices-high` · backend `claude-cli` · extractor `haiku`, trainer `sonnet`, senior `opus` · knowledge base `on` · flow `full` (moves chosen by the trainer, asking the senior on).

Built by `amls report` from the workspace records.

## Accuracy by sealed bundle

| Bundle | Round | Training raw | Training clean | Validation raw | Validation clean | Coverage | Cells that flipped | Spent so far |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v000 | 0 | 38.0% | 38.0% | 43.0% | 43.0% | 100.0% | 77 | $0.23 |
| v004 | 1 | 79.7% | 86.1% | 74.2% | 78.3% | 93.3% | 4 | $1.99 |
| v004 | 2 | 79.7% | 86.1% | 74.2% | 78.3% | 93.3% | 4 | $3.62 |
| v004 | 3 | 79.7% | 86.1% | 74.2% | 78.3% | 93.3% | 4 | $4.15 |

Locked test split, used 1 time(s): shipped bundle `v004` scores **76.3%** raw; the empty bundle scores 40.7%.

## Round 0

- Noise floor: 77 of 720 training cells flipped between two runs of the same bundle.
- Label audit: 51.4% of training labels have a path from the documents found by code ({'direct': 166, 'empty': 11, 'normalised': 193, 'unexplained': 350}).

## Experiments

| ID | Round | Step | Target | KB | Fix types | Predicted fixed | Measured fixed / broken | Gain | Threshold | Verdict | Why |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E-0001 | 1 | bootstrap | all fields | on | rule | 45 | 167 / 0 | +204.0 | 12.4 | accepted |  |
| E-0002 | 1 | fix | vendor_code, payment_terms, currency | on | mapping, rule | 25 | 27 / 2 | +28.5 | 2.0 | accepted |  |
| E-0003 | 1 | fix | invoice_number | on | memory, tool | 7 | 14 / 0 | +14.0 | 2.0 | accepted |  |
| E-0004 | 1 | fix | vendor_name, vendor_code | on | rule, tool | 10 | 31 / 1 | +37.0 | 3.7 | accepted |  |
| E-0005 | 1 | fix | net_amount, tax_amount, gross_amount | on | - | 0 | - | - | - | no_change | the trainer proposed no edits |
| E-0006 | 2 | fix | invoice_date, due_date | on | - | 0 | - | - | - | no_change | the trainer proposed no edits |
| E-0007 | 2 | fix | invoice_date, due_date | on | - | 0 | - | - | - | no_change | after a written rethink · the trainer proposed no edits |
| E-0008 | 2 | fix | invoice_date | on | - | 0 | - | - | - | no_change | after a written rethink · after asking the senior (C-0001) · the trainer proposed no edits |
| E-0009 | 2 | fix | due_date | on | - | 0 | - | - | - | no_change | after a written rethink · after asking the senior (C-0002) · the trainer proposed no edits |
| E-0010 | 2 | fix | po_number, total_quantity | on | - | 0 | - | - | - | no_change | the trainer proposed no edits |

Totals: {"total": 10, "accepted": 4, "no_change": 6}. Repair turns: 0 offered, 0 accepted afterwards. Rethinks after a failure: 3 required, 3 written, 0 of the proposals that followed passed the gate. Skills the trainer loaded for itself: none. Mean of predicted minus measured fixes: -38.0 cells over 4 scored predictions.

## The trainer's moves

| Round | Step | Move | Fields | Chosen by | Why |
| --- | --- | --- | --- | --- | --- |
| 1 | 0 | bootstrap | - | code | the bundle is empty |
| 1 | 1 | fix | vendor_code, payment_terms, currency | trainer | All three have errors whose labels are not in the documents (vendor_code 40/40 errors, payment_terms 17, currency 16). The likely shared cau |
| 1 | 2 | fix | invoice_number | trainer | invoice_number has the largest share of errors that a card can fix: 9 of its 14 stable errors are the extractor picking the wrong candidate. |
| 1 | 3 | survey | - | trainer | More than three fields still have errors, and most of them are tagged label_not_in_docs. I want to see which fields share a cause, such as l |
| 1 | 4 | fix | vendor_name, vendor_code | trainer | These two fields have the most stable errors (15 and 24 of 40 clean cells), and every one is hinted `label_not_in_docs`. That points to a sh |
| 1 | 5 | fix | net_amount, tax_amount, gross_amount | trainer | These three fields share one cause: picking the wrong candidate among the amounts printed on the page (7 wrong_candidate cells across them). |
| 2 | 0 | fix | invoice_date, due_date | trainer | These two fields have the most stable errors that no experiment has targeted yet (13 and 8). The survey traced both to date-format and date- |
| 2 | 1 | fix | invoice_date, due_date | trainer | invoice_date has the most stable errors (13 of 40) and due_date has 8. Both fields have shown a no_change result and share the date-format a |
| 2 | 2 | fix | invoice_date | code | proposals for invoice_date have failed 2 times in a row and it still has 29 stable errors, so code takes it to the senior for a direction an |
| 2 | 3 | fix | due_date | code | proposals for due_date have failed 2 times in a row and it still has 12 stable errors, so code takes it to the senior for a direction and gi |
| 2 | 4 | fix | po_number, total_quantity | trainer | po_number and total_quantity have no proposals yet and 8 stable errors each, so they are the largest untargeted errors left; the date fields |
| 3 | 0 | stop | - | trainer | The remaining errors are mostly labels that cannot be derived from the documents, and the closed or no-edit fields have no new evidence to j |

0 of 12 moves were overruled by code.

## Consultations with the senior

| ID | Round | During | Topic | Rounds | Closed by | Cost | Proposal that followed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C-0001 | 2 | fixing invoice_date (round 2) | escalated by code: Proposals for invoice_date have failed 1 time(s) in | 1 | the trainer's step ending | $0.21 | E-0008 no_change |
| C-0002 | 2 | fixing due_date (round 2) | escalated by code: Proposals for due_date have failed 1 time(s) in a r | 1 | the trainer's step ending | $0.32 | E-0009 no_change |

2 proposals followed a consultation; 0 of them passed the gate. Code removed 0 edit block(s) the senior wrote. Total cost of consultations: $0.53.

## The learning method

- **Notes.** 131 notes, one per error cell: by suggested fix {'mapping': 12, 'tool': 9, 'memory': 15, 'none': 67, 'rule': 28}; now {'resolved': 46, 'open': 83, 'failed': 2}. Code dropped 0 edit(s) whose notes came from too few cases.
- **Test runs.** 3 small-sample test(s): {'code': 3}.
- **Code's check before the full run.** 9 proposal(s) checked; 0 had a problem (lint 0, evidence bar 0, a field broken on the small test 0) and the trainer had one turn to revise; 0 of those were then accepted by the gate.
- **Extraction plan.** The shipped bundle fills the fields in 1 model call(s) per case.
- **Lessons.** By author and status: {'trainer: candidate': 3, 'senior: candidate': 4}.
- **The senior.** Consultations opened by {'code': 2}; 2 began with its own blind diagnosis; 2 ended with a direction; code escalated 2 time(s), 2 of them without waiting for the trainer to choose the field.

| Consultation | The senior's prediction | Experiment that followed | Verdict | Gain |
| --- | --- | --- | --- | --- |
| C-0001 | At least 5 of the 6 swap cases are consistent with the extractor's reading and not with the label's reading. I expect 0  | E-0008 | no_change | None |
| C-0002 | Only 2–3 training cases will qualify as having no printed due date and no printed terms. At most 1 of them (c0032) is a  | E-0009 | no_change | None |

Coaching notes now in the trainer's brief: After a field gets a no-edit verdict, do not target it again unless you bring one new piece of evidence (a crosstab, a key, a tool result) that the last diagnosis did not have. · When errors share an exact transformation (swapped parts, a constant shift, a dropped prefix), count that pattern across the field's full error list, not just the sample shown, before deciding whether they are noise or a fixable cause. · Before marking a KB item false, check whether its applies-when condition actually held on your cases (for example, the crosstab consistency it requires). An item applied outside its condition has not been contradicted.

## Patterns behind the errors

Every note of the run, counted by code by how the extractor's answer differs from the label. A pattern is the general form; the instances are what was seen. This run was made before the trainer was shown these rows; they are worked out from its notes.

| Field | Pattern | Cases | Instances seen | Turned right | Still open | Reading of what is open |
| --- | --- | --- | --- | --- | --- | --- |
| vendor_code | empty_answer | 24 | - | 21 | 3 | one-off: 2 case, left alone |
| currency | empty_answer | 11 | - | 8 | 3 | one-off: 1 case, left alone |
| payment_terms | empty_answer | 11 | - | 7 | 4 | open: 3 cases a fix could turn right |
| vendor_name | another_value | 11 | - | 1 | 10 | left as labels in doubt |
| net_amount | number_differs | 7 | - | 0 | 7 | left as labels in doubt |
| po_number | empty_answer | 7 | - | 0 | 7 | left as labels in doubt |
| due_date | date_differs | 6 | +128 days ×1, -83 days ×1, +12 days ×1, -14 days ×1, -252 days ×1, -6 days ×1 | 0 | 6 | left as labels in doubt |
| invoice_date | day_month_exchanged | 6 | - | 0 | 6 | open: 5 cases a fix could turn right |
| invoice_number | extra_at_start | 6 | INV- ×6 | 5 | 1 | one-off: 1 case, left alone (INV-) |
| tax_amount | number_differs | 6 | - | 0 | 6 | left as labels in doubt |
| total_quantity | number_differs | 6 | - | 0 | 6 | left as labels in doubt |
| gross_amount | number_differs | 5 | - | 0 | 5 | left as labels in doubt |
| invoice_date | date_differs | 5 | +46 days ×1, -19 days ×1, +77 days ×1, +2 days ×1, +143 days ×1 | 0 | 5 | left as labels in doubt |
| invoice_number | letter_for_digit | 3 | S→5 ×1, B→8 ×2 | 3 | 0 | all turned right |
| due_date | empty_answer | 2 | - | 0 | 2 | one-off: 2 case, left alone |
| invoice_date | empty_answer | 2 | - | 0 | 2 | one-off: 2 case, left alone |
| invoice_number | another_value | 2 | - | 0 | 2 | one-off: 1 case, left alone |
| net_amount | empty_answer | 2 | - | 0 | 2 | left as labels in doubt |

Accepted fixes that rest on several instances of one pattern: `invoice_number` letter_for_digit (S→5 ×1, B→8 ×2).

Causes that a single open case shows at the end of the run (12): `vendor_code` c0016 empty_answer, cause "vendor code not printed, maps from vendor name"; `vendor_code` c0025 empty_answer, cause "maps from vendor name"; `payment_terms` c0032 empty_answer, cause "no due date; vendor default"; `payment_terms` c0055 empty_answer, cause "no due date"; `currency` c0061 empty_answer, cause "no currency printed, infer from number format"; `invoice_number` c0056 another_value, cause "ocr_letter_in_digits"; `invoice_number` c0109 characters_differ (9→1, l→0), cause "ocr_letter_in_digits"; `invoice_number` c0016 extra_at_start (INV-), cause "prefix_dropped_in_label".

## Knowledge base

12 items · by kind {'data': 5, 'fixing': 4, 'behaviour': 2, 'generalising': 1} · by status {'candidate': 10, 'unverified': 2} · senior operations {'applied': 13}.
0 items were opened by the trainer at least once; 4 were cited as used in a proposal; the trainer found 2 false on this problem (K-0001, K-0006).

## Cost

| Role | Calls | Cost | Model time |
| --- | --- | --- | --- |
| extractor | 960 | $1.04 | 159 min |
| trainer | 51 | $2.02 | 10 min |
| senior | 13 | $1.28 | 5 min |

Total: $4.34 over 1024 model calls.

## Against the hidden truth (synthetic data only; no agent sees this)

- Planted label problems in training and validation: {'corrupt': 144, 'missing_doc': 16, 'unsupported': 4, 'systematic': 22, 'unseen_key': 5}.
- Code flagged 72 cells; 63 of them are planted problems (precision 88%, recall 33%; caught by kind {'corrupt': 56, 'missing_doc': 7}).
- Of 103 planted wrong labels in training, the shipped bundle reproduces 0 and answers 98 with the true value instead.
- val: 74.2% against the labels (the most an honest bundle could score is 80.8%: the cells whose label is right and can be reached), 91.4% against the truth (ceiling 98.3%: the cells some document can answer). On cells with nothing planted the bundle scores 91.1%. Mapped code: 0.852 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 63, reproduced by the bundle: 0.
- test: 76.3% against the labels (the most an honest bundle could score is 80.8%: the cells whose label is right and can be reached), 88.8% against the truth (ceiling 94.2%: the cells some document can answer). On cells with nothing planted the bundle scores 94.4%. Mapped code: 0.889 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 48, reproduced by the bundle: 0.
- Suspect labels: the senior checked 16 cells blind and 16 were marked; 16 of those are truly wrong labels.
- Share of all labels that differ from the truth: 14.9%.

Accuracy against the truth on the test split, by planted scenario (cells that some document can answer):

| Scenario | Test cells | Right |
| --- | --- | --- |
| alias | 14 | 100.0% |
| conflict | 8 | 75.0% |
| corrected | 42 | 97.6% |
| keyed | 6 | 50.0% |
| label corrupt | 46 | 93.5% |
| label systematic | 2 | 100.0% |
| locale | 83 | 96.4% |
| missing_doc | 18 | 98.2% |
| ocr | 9 | 88.9% |
| void | 38 | 93.9% |

