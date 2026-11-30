# Run report: `N-high`

Problem `invoices-high` · backend `claude-cli` · extractor `haiku`, trainer `sonnet`, senior `opus` · knowledge base `on` · flow `full` (moves chosen by the trainer, asking the senior on).

Built by `amls report` from the workspace records.

## Accuracy by sealed bundle

| Bundle | Round | Training raw | Training clean | Validation raw | Validation clean | Coverage | Cells that flipped | Spent so far |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v000 | 0 | 38.3% | 38.3% | 40.5% | 40.5% | 100.0% | 92 | $0.23 |
| v003 | 1 | 77.3% | 81.2% | 71.5% | 75.5% | 95.0% | 1 | $1.85 |
| v005 | 2 | 79.4% | 85.4% | 73.2% | 77.1% | 93.7% | 2 | $3.30 |
| v005 | 3 | 79.4% | 85.4% | 73.2% | 77.1% | 93.7% | 2 | $4.21 |

Locked test split, used 1 time(s): shipped bundle `v005` scores **75.4%** raw; the empty bundle scores 41.4%.

## Round 0

- Noise floor: 92 of 720 training cells flipped between two runs of the same bundle.
- Label audit: 51.4% of training labels have a path from the documents found by code ({'direct': 166, 'empty': 11, 'normalised': 193, 'unexplained': 350}).

## Experiments

| ID | Round | Step | Target | KB | Fix types | Predicted fixed | Measured fixed / broken | Gain | Threshold | Verdict | Why |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E-0001 | 1 | bootstrap | all fields | on | rule | 90 | 154 / 0 | +200.0 | 13.6 | accepted |  |
| E-0002 | 1 | fix | vendor_code | on | mapping, rule | 8 | 50 / 0 | +51.0 | 2.0 | accepted after repair | first try gained +50.0 and damaged po_number -3.0; repair: accepted after repair |
| E-0003 | 1 | fix | invoice_number | on | - | 2 | - | - | - | no_change | the trainer proposed no edits |
| E-0004 | 1 | fix | vendor_name | on | - | 0 | - | - | - | no_change | the trainer proposed no edits |
| E-0005 | 1 | fix | payment_terms, currency | on | mapping, rule | 12 | 26 / 0 | +26.5 | 2.0 | accepted |  |
| E-0006 | 2 | fix | invoice_date | on | - | 0 | - | - | - | no_change | the trainer proposed no edits |
| E-0007 | 2 | fix | invoice_number | on | tool | 2 | 4 / 0 | +4.0 | 2.0 | accepted | after a written rethink |
| E-0008 | 2 | fix | vendor_name, vendor_code | on | rule, tool | 6 | 10 / 0 | +10.0 | 2.0 | accepted | after a written rethink |
| E-0009 | 2 | fix | invoice_date | on | - | 0 | - | - | - | no_change | after a written rethink · the trainer proposed no edits |
| E-0010 | 2 | fix | invoice_number | on | - | 0 | - | - | - | no_change | the trainer proposed no edits |
| E-0011 | 3 | fix | due_date | on | - | 0 | - | - | - | no_change | the trainer proposed no edits |
| E-0012 | 3 | fix | total_quantity | on | - | 0 | - | - | - | no_change | the trainer proposed no edits |
| E-0013 | 3 | fix | po_number | on | - | 0 | - | - | - | no_change | the trainer proposed no edits |
| E-0014 | 3 | fix | net_amount | on | - | 0 | - | - | - | no_change | the trainer proposed no edits |

Totals: {"total": 14, "accepted": 5, "no_change": 9}. Repair turns: 1 offered, 1 accepted afterwards. Rethinks after a failure: 3 required, 3 written, 2 of the proposals that followed passed the gate. Skills the trainer loaded for itself: none. Mean of predicted minus measured fixes: -25.2 cells over 5 scored predictions.

## The trainer's moves

| Round | Step | Move | Fields | Chosen by | Why |
| --- | --- | --- | --- | --- | --- |
| 1 | 0 | bootstrap | - | code | the bundle is empty |
| 1 | 1 | fix | vendor_code | trainer | vendor_code is wrong in all 40 clean cells and every label is "not in docs", so it is probably a code that maps from the vendor name. A lear |
| 1 | 2 | survey | - | trainer | More than three fields still have errors, and most are labelled label_not_in_docs (currency, payment_terms, vendor_name, po_number, due_date |
| 1 | 3 | fix | invoice_number | trainer | The 8 wrong_candidate errors, such as the INV- prefix on c0016 and the choice between two printed invoice numbers, can be fixed in the card. |
| 1 | 4 | fix | vendor_name | trainer | vendor_name has the most stable errors (15 of 40 clean cells), all `label_not_in_docs`, and it has had no proposal yet. The extractor seems  |
| 1 | 5 | fix | payment_terms, currency | trainer | Both fields have many stable errors, and every one is `label_not_in_docs`, so the labels probably follow the vendor. The vendor_code fix (E- |
| 2 | 0 | fix | invoice_date | trainer | invoice_date has 13 stable errors and no proposal yet. The round 1 survey found day and month swapped in about 5 of them, which a determinis |
| 2 | 1 | fix | invoice_number | trainer | invoice_number has 8 wrong_candidate errors, a choice between numbers printed in the documents that a card can settle. The invoice_date, pay |
| 2 | 2 | fix | vendor_name, vendor_code | trainer | Vendor name and code share one cause: the label is a canonical form that the documents print in several variants. A `pre` tool plus `learn_m |
| 2 | 3 | fix | invoice_date | trainer | invoice_date has the most stable errors (13 of 40 clean cells), and the last attempt proposed nothing. The survey found day and month swappe |
| 2 | 4 | fix | invoice_number | trainer | invoice_number has 8 `wrong_candidate` errors, which are the kind a card can fix by saying which candidate wins. Its last proposal, E-0007,  |
| 3 | 0 | fix | due_date | trainer | Untried field with the most stable errors. The first action is a probe (crosstab against payment_terms, plus a transcript) to test whether a |
| 3 | 1 | fix | total_quantity | trainer | Untried field with the most stable errors (8). I'll start the step with label_profile and a transcript probe to see whether the labels match |
| 3 | 2 | fix | po_number | trainer | po_number has the most stable errors of the untried fields (8 on 40 clean cells, 9 of them `label_not_in_docs`). The failed fields (invoice_ |
| 3 | 3 | fix | net_amount | trainer | Both fields have untried proposals and share the `wrong_candidate` hint (net_amount 4, gross_amount 2). One card rewrite can say which print |
| 3 | 4 | stop | - | trainer | The remaining invoice_number errors are unprefixed labels with no visible cue in the documents or in vendor, plus labels not found in the do |

0 of 16 moves were overruled by code.

## The learning method

- **Notes.** 111 notes, one per error cell: by suggested fix {'mapping': 17, 'tool': 15, 'none': 62, 'memory': 8, 'rule': 9}; now {'resolved': 33, 'open': 76, 'failed': 2}. Code dropped 1 edit(s) whose notes came from too few cases.
- **Test runs.** 0 small-sample test(s): none.
- **Code's check before the full run.** Not part of this run.
- **Extraction plan.** The shipped bundle fills the fields in 1 model call(s) per case.
- **Lessons.** By author and status: {'trainer: retired': 1, 'trainer: candidate': 3, 'senior: candidate': 8}.
- **The senior.** Consultations opened by nobody; 0 began with its own blind diagnosis; 0 ended with a direction; code escalated 0 time(s), 0 of them without waiting for the trainer to choose the field.

Coaching notes now in the trainer's brief: Before choosing a field, check whether its stable errors are mostly label_not_in_docs and a key crosstab has already failed. If so, the field is at its ceiling: skip it, and stop the round when every remaining field is like t …[truncated] · If your own note says "run X first", run X before you write the diagnosis. In E-0014 the diagnosis says no probe was run, even though the note named one. · When a probe tests whether a convention depends on a key, crosstab the key against the class of the label (which printed candidate it equals), never against values that are unique per document.

## Patterns behind the errors

Every note of the run, counted by code by how the extractor's answer differs from the label. A pattern is the general form; the instances are what was seen. This run was made before the trainer was shown these rows; they are worked out from its notes.

| Field | Pattern | Cases | Instances seen | Turned right | Still open | Reading of what is open |
| --- | --- | --- | --- | --- | --- | --- |
| vendor_code | empty_answer | 16 | - | 13 | 3 | one-off: 2 case, left alone |
| vendor_name | another_value | 14 | - | 2 | 12 | left as labels in doubt |
| currency | empty_answer | 11 | - | 8 | 3 | one-off: 1 case, left alone |
| payment_terms | empty_answer | 11 | - | 7 | 4 | open: 3 cases a fix could turn right |
| invoice_number | extra_at_start | 8 | INV- ×8 | 0 | 8 | open: 6 cases a fix could turn right (INV-) |
| po_number | empty_answer | 7 | - | 0 | 7 | left as labels in doubt |
| due_date | date_differs | 6 | +128 days ×1, -83 days ×1, +12 days ×1, -14 days ×1, -252 days ×1, -6 days ×1 | 0 | 6 | left as labels in doubt |
| invoice_date | day_month_exchanged | 6 | - | 0 | 6 | left as labels in doubt |
| total_quantity | number_differs | 6 | - | 0 | 6 | left as labels in doubt |
| invoice_date | date_differs | 5 | +46 days ×1, -19 days ×1, +77 days ×1, +2 days ×1, +143 days ×1 | 0 | 5 | left as labels in doubt |
| net_amount | number_differs | 4 | - | 0 | 4 | left as labels in doubt |
| due_date | empty_answer | 2 | - | 0 | 2 | one-off: 2 case, left alone |
| invoice_date | empty_answer | 2 | - | 0 | 2 | one-off: 1 case, left alone |
| invoice_number | another_value | 2 | - | 0 | 2 | left as labels in doubt |
| invoice_number | letter_for_digit | 2 | S→5 ×1, B→8 ×1 | 2 | 0 | all turned right |
| total_quantity | empty_answer | 2 | - | 0 | 2 | left as labels in doubt |
| currency | another_value | 1 | - | 0 | 1 | left as labels in doubt |
| invoice_number | characters_differ | 1 | 9→1 ×1, l→0 ×1 | 0 | 1 | left as labels in doubt |

Accepted fixes that rest on several instances of one pattern: `invoice_number` letter_for_digit (S→5 ×1, B→8 ×1).

Causes that a single open case shows at the end of the run (9): `vendor_code` c0016 empty_answer, cause "code not printed, vendor-keyed"; `vendor_code` c0025 empty_answer, cause "vendor-keyed"; `payment_terms` c0032 empty_answer, cause "no due date; vendor default"; `payment_terms` c0055 empty_answer, cause "no due date"; `payment_terms` c0061 empty_answer, cause "vendor default"; `currency` c0062 empty_answer, cause "no code printed, default by vendor"; `invoice_date` c0095 empty_answer, cause "email only, no invoice doc"; `due_date` c0032 empty_answer, cause "silent due date, vendor default terms".

## Knowledge base

17 items · by kind {'data': 7, 'fixing': 6, 'behaviour': 2, 'generalising': 2} · by status {'retired': 2, 'unverified': 2, 'candidate': 13} · senior operations {'applied': 21}.
0 items were opened by the trainer at least once; 6 were cited as used in a proposal; the trainer found 2 false on this problem (K-0001, K-0004).

## Cost

| Role | Calls | Cost | Model time |
| --- | --- | --- | --- |
| extractor | 1290 | $1.45 | 220 min |
| trainer | 68 | $2.36 | 13 min |
| senior | 8 | $0.95 | 4 min |

Total: $4.76 over 1366 model calls.

## Against the hidden truth (synthetic data only; no agent sees this)

- Planted label problems in training and validation: {'systematic': 22, 'missing_doc': 16, 'corrupt': 144, 'unseen_key': 5, 'unsupported': 4}.
- Code flagged 68 cells; 63 of them are planted problems (precision 93%, recall 33%; caught by kind {'corrupt': 58, 'missing_doc': 5}).
- Of 103 planted wrong labels in training, the shipped bundle reproduces 0 and answers 98 with the true value instead.
- val: 73.2% against the labels (the most an honest bundle could score is 80.8%: the cells whose label is right and can be reached), 89.6% against the truth (ceiling 98.3%: the cells some document can answer). On cells with nothing planted the bundle scores 90.3%. Mapped code: 0.815 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 63, reproduced by the bundle: 0.
- test: 75.4% against the labels (the most an honest bundle could score is 80.8%: the cells whose label is right and can be reached), 87.8% against the truth (ceiling 94.2%: the cells some document can answer). On cells with nothing planted the bundle scores 92.2%. Mapped code: 0.852 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 48, reproduced by the bundle: 0.
- Suspect labels: the senior checked 24 cells blind and 22 were marked; 21 of those are truly wrong labels.
- Share of all labels that differ from the truth: 14.9%.

Accuracy against the truth on the test split, by planted scenario (cells that some document can answer):

| Scenario | Test cells | Right |
| --- | --- | --- |
| alias | 14 | 78.6% |
| conflict | 8 | 75.0% |
| corrected | 42 | 97.6% |
| keyed | 6 | 0.0% |
| label corrupt | 46 | 92.8% |
| label systematic | 2 | 100.0% |
| locale | 83 | 95.6% |
| missing_doc | 18 | 96.3% |
| ocr | 9 | 77.8% |
| void | 38 | 93.9% |

