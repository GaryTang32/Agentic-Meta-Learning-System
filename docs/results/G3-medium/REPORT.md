# Run report: `G3-medium`

Problem `invoices-medium` · backend `claude-cli` · extractor `haiku`, trainer `sonnet`, senior `opus` · knowledge base `on` · flow `full` (moves chosen by the trainer, asking the senior on).

Built by `amls report` from the workspace records.

## Accuracy by sealed bundle

| Bundle | Round | Training raw | Training clean | Validation raw | Validation clean | Coverage | Cells that flipped | Spent so far |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v000 | 0 | 42.7% | 43.1% | 44.6% | 44.7% | 98.9% | 79 | $0.22 |
| v003 | 1 | 87.8% | 94.5% | 85.4% | 91.4% | 92.8% | 5 | $3.32 |
| v003 | 2 | 87.8% | 94.5% | 85.4% | 91.4% | 92.8% | 5 | $4.54 |
| v003 | 3 | 87.8% | 94.5% | 85.4% | 91.4% | 92.8% | 5 | $4.92 |

Locked test split, used 1 time(s): shipped bundle `v003` scores **83.2%** raw; the empty bundle scores 41.9%.

## Round 0

- Noise floor: 79 of 720 training cells flipped between two runs of the same bundle.
- Label audit: 64.4% of training labels have a path from the documents found by code ({'direct': 188, 'empty': 14, 'mapped': 71, 'normalised': 191, 'unexplained': 256}).

## Experiments

| ID | Round | Step | Target | KB | Fix types | Predicted fixed | Measured fixed / broken | Gain | Threshold | Verdict | Why |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E-0001 | 1 | bootstrap | all fields | on | rule | 90 | 209 / 1 | +249.0 | 12.6 | accepted after repair | first try gained +245.0 and damaged invoice_number -2.0; repair: accepted after repair |
| E-0002 | 1 | fix | vendor_code, payment_terms | on | mapping, rule | 15 | 64 / 0 | +64.0 | 2.0 | accepted | after asking the senior (C-0001) |
| E-0003 | 1 | fix | invoice_number | on | keyed rule | 6 | 7 / 0 | +7.0 | 2.0 | accepted | after asking the senior (C-0002) |
| E-0004 | 1 | fix | invoice_date, due_date | on | rule | 3 | 3 / 0 | +3.0 | 6.0 | rejected | after asking the senior (C-0003) · target gain +3.0 cells is below the threshold 6.0 (noise ±3.0 cells) |
| E-0005 | 1 | fix | net_amount, tax_amount, gross_amount | on | - | 0 | - | - | - | no_change | the trainer proposed no edits |
| E-0006 | 2 | fix | invoice_date | on | - | 0 | - | - | - | no_change | after a written rethink · after asking the senior (C-0004) · the trainer proposed no edits |
| E-0007 | 2 | fix | payment_terms, vendor_code | on | - | 0 | - | - | - | no_change | after asking the senior (C-0005) · the trainer proposed no edits |

Totals: {"total": 7, "accepted": 3, "rejected": 1, "no_change": 3}. Repair turns: 1 offered, 1 accepted afterwards. Rethinks after a failure: 1 required, 1 written, 0 of the proposals that followed passed the gate. Skills the trainer loaded for itself: none. Mean of predicted minus measured fixes: -42.25 cells over 4 scored predictions.

## The trainer's moves

| Round | Step | Move | Fields | Chosen by | Why |
| --- | --- | --- | --- | --- | --- |
| 1 | 0 | bootstrap | - | code | the bundle is empty |
| 1 | 1 | fix | vendor_code, payment_terms | trainer | Both fields fail with the label not in the documents (vendor_code 37 of 37 cells, payment_terms 15 of 40). That points to a code that maps f |
| 1 | 2 | fix | invoice_number | trainer | invoice_number has the most stable errors (11 of 40 clean cells), and 7 of them are wrong_candidate. That is a choice between candidates in  |
| 1 | 3 | survey | - | trainer | Nine fields still have stable errors, mostly "label_not_in_docs", and no field except invoice_number, vendor_code and payment_terms has been |
| 1 | 4 | fix | invoice_date, due_date | trainer | Both date fields show day/month swaps, and their cards have not been touched yet. One date-format procedure, or a keyed rule if a visible ke |
| 1 | 5 | fix | net_amount, tax_amount, gross_amount | trainer | These three fields fail for a shared reason (choosing among net, tax and gross candidates, with the net + tax = gross relation to check), ha |
| 2 | 0 | fix | invoice_date | trainer | invoice_date has the most stable errors left (6 of 40 clean cells). Most of them swap day and month, and due_date shares that date-format ca |
| 2 | 1 | fix | payment_terms, vendor_code | trainer | Both fields have errors where the label is not in the documents (6 of 6 for payment_terms, 7 of 7 for vendor_code), which points to a mappin |
| 2 | 2 | stop | - | trainer | Every open field has 4 or fewer stable errors, mostly labels absent from the documents, and the two fields with enough errors are closed. No |
| 3 | 0 | stop | - | trainer | Training accuracy is 95%, and the remaining errors are mostly `label_not_in_docs` or open mechanisms of 1-5 cells, which cannot clear the 6- |

0 of 10 moves were overruled by code.

## Consultations with the senior

| ID | Round | During | Topic | Rounds | Closed by | Cost | Proposal that followed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C-0001 | 1 | fixing vendor_code, payment_terms (round 1) | payment_terms labels unsupported | 1 | the trainer's step ending | $0.22 | E-0002 accepted |
| C-0002 | 1 | fixing invoice_number (round 1) | label-not-in-docs invoice_number | 1 | the trainer's step ending | $0.23 | E-0003 accepted |
| C-0003 | 1 | fixing invoice_date, due_date (round 1) | invoice_date day/month swapped labels | 1 | the trainer's step ending | $0.31 | E-0004 rejected |
| C-0004 | 2 | fixing invoice_date (round 2) | invoice_date swaps: noise or rule? | 1 | the trainer's step ending | $0.17 | E-0006 no_change |
| C-0005 | 2 | fixing payment_terms, vendor_code (round 2) | pre tool for vendor name variants | 1 | the trainer's step ending | $0.21 | E-0007 no_change |

5 proposals followed a consultation; 2 of them passed the gate. Code removed 0 edit block(s) the senior wrote. Total cost of consultations: $1.13.

## The learning method

- **Notes.** 59 notes, one per error cell: by suggested fix {'mapping': 12, 'rule': 16, 'none': 28, 'memory': 1, 'tool': 2}; now {'resolved': 21, 'failed': 6, 'open': 32}. Code dropped 0 edit(s) whose notes came from too few cases.
- **Test runs.** 3 small-sample test(s): {'code': 3}.
- **Code's check before the full run.** 6 proposal(s) checked; 1 had a problem (lint 0, evidence bar 0, a field broken on the small test 1) and the trainer had one turn to revise; 1 of those were then accepted by the gate.
- **Extraction plan.** The shipped bundle fills the fields in 1 model call(s) per case.
- **Lessons.** By author and status: {'trainer: candidate': 2, 'trainer: failed': 1, 'senior: candidate': 4}.
- **The senior.** Consultations opened by {'the trainer': 5}; 5 began with its own blind diagnosis; 5 ended with a direction; code escalated 0 time(s), 0 of them without waiting for the trainer to choose the field.

| Consultation | The senior's prediction | Experiment that followed | Verdict | Gain |
| --- | --- | --- | --- | --- |
| C-0001 | 3 of the 4 cases contain a second document whose terms match the label. | E-0002 | accepted | 64.0 |
| C-0002 | The keyed rule fixes 6 of the 7 prefix errors and breaks 0 cells. | E-0003 | accepted | 7.0 |
| C-0003 | At least 70% of payment_terms labels are one value (NET60). A payment_terms fix would also turn 2 due_date cells right ( | E-0004 | rejected | 3.0 |
| C-0004 | No vendor shows 2 or more swapped with 0 correct. Cells a keyed invoice_date edit would fix net: 0. | E-0006 | no_change | None |
| C-0005 | About 3 short-name cells across both fields (2 vendor_code + 1 vendor_name), so the tool is dropped. 5 of the 7 vendor_c | E-0007 | no_change | None |

Coaching notes now in the trainer's brief: Before you close a field on an estimated ceiling (yours or the senior's), run the one `errors` or `crosstab` call that counts it and quote that number in the claim. · Before dropping a mechanism as below the gate threshold, list every field it could reach and add up their cells. Pool any that one edit can serve into a single experiment. · When you stop with budget left, name each below-threshold mechanism still on file and its cell count, so the next round can pool them instead of rediscovering them.

## Asking in place of guessing

Every fix proposal states its doubt, or none. Two decisions go to the senior whatever it states: proposing no edit, and leaving alone a cause that enough cases show. Of 6 fix proposals, 5 stated a doubt and 3 made such a decision; 5 needed the senior in all. 4 of those went to the senior, 3 only after code sent the answer back; 1 could not be asked because the round's allowance was used up. 2 proposal(s) were submitted with a doubt still open. Fields left as they are after the senior checked: invoice_date, payment_terms, vendor_code.
5 consultation(s), rounds in each: [1, 1, 1, 1, 1] (limit 3); the longest message was 1993 characters.

## Patterns behind the errors

Every note of the run, counted by code by how the extractor's answer differs from the label. A pattern is the general form; the instances are what was seen. In this run the trainer was shown these rows before each fix and told to write the fix for the pattern, to count several instances together, and to leave a cause that fewer than 2 open cases show.

| Field | Pattern | Cases | Instances seen | Turned right | Still open | Reading of what is open |
| --- | --- | --- | --- | --- | --- | --- |
| vendor_code | empty_answer | 14 | - | 11 | 3 | open: 3 cases a fix could turn right |
| payment_terms | empty_answer | 10 | - | 6 | 4 | one-off: 1 case, left alone |
| invoice_number | extra_at_start | 7 | INV- ×7 | 4 | 3 | open: 3 cases a fix could turn right (INV-) |
| invoice_date | day_month_exchanged | 5 | - | 0 | 5 | left as labels in doubt |
| tax_amount | number_differs | 5 | - | 0 | 5 | left as labels in doubt |
| gross_amount | number_differs | 4 | - | 0 | 4 | left as labels in doubt |
| invoice_number | another_value | 4 | - | 0 | 4 | left as labels in doubt |
| net_amount | number_differs | 3 | - | 0 | 3 | left as labels in doubt |
| due_date | date_differs | 2 | -7 days ×1, +76 days ×1 | 0 | 2 | one-off: 1 case, left alone (-7 days) |
| due_date | empty_answer | 2 | - | 0 | 2 | open: 2 cases a fix could turn right |
| payment_terms | characters_differ | 2 | 0→5 ×1, 3→4 ×1, 1→3 ×1, 4→0 ×1 | 0 | 2 | left as labels in doubt |
| invoice_date | date_differs | 1 | +65 days ×1 | 0 | 1 | left as labels in doubt |

One-offs at the end of the run, left alone by rule (2): `vendor_code` c0016 empty_answer, cause "vendor code not printed, follows vendor name"; `due_date` c0022 date_differs (-7 days), cause "email due date conflicts with terms".

## The journey graph

226 nodes and 542 relationships (LadybugDB 0.15.3), rebuilt from the records. The trainer wrote 6 journey entries: 19 solutions and 5 rival explanations, across 18 named causes, with 0 link(s) between causes. Reads of the graph by the trainer during the run: {'shown': 5}.

Error type against kind of fix, as the graph holds it for this run (a proposal with two kinds counts for both):

| Error type | Kind of fix | Tried | Accepted | Mean gain of the accepted |
| --- | --- | --- | --- | --- |
| label_not_in_docs | rule | 2 | 1 | +64.0 |
| label_not_in_docs | mapping | 1 | 1 | +64.0 |
| label_not_in_docs | keyed rule | 1 | 1 | +7.0 |
| label_not_in_docs | no edit proposed | 3 | 0 |  |
| wrong_candidate | keyed rule | 1 | 1 | +7.0 |
| wrong_candidate | no edit proposed | 2 | 0 |  |
| wrong_candidate | rule | 1 | 0 |  |

The journey as a graph: error types, the causes named under them, the experiments that addressed each cause, the solutions proposed, consultations and the bundle versions produced.

```mermaid
flowchart LR
    E_0001["E-0001 · bootstrap<br/>accepted +249.0"]:::ok
    E_0002["E-0002 · fix<br/>accepted +64.0"]:::ok
    E_0003["E-0003 · fix<br/>accepted +7.0"]:::ok
    E_0004["E-0004 · fix<br/>rejected +3.0"]:::no
    E_0005["E-0005 · fix<br/>no_change "]:::no
    E_0006["E-0006 · fix<br/>no_change "]:::no
    E_0007["E-0007 · fix<br/>no_change "]:::no
    quotes_E_0001["quotes/E-0001 · bootstrap<br/>accepted +173.5"]:::ok
    quotes_E_0002["quotes/E-0002 · fix<br/>accepted +59.0"]:::ok
    quotes_E_0003["quotes/E-0003 · fix<br/>accepted +15.0"]:::ok
    quotes_E_0004["quotes/E-0004 · fix<br/>accepted +13.0"]:::ok
    cause_vendor_code_not_printed_follows_vendor_name(["vendor code not printed, follows vendor name<br/>6 cases"]):::cause
    cause_vendor_code_not_printed_follows_vendor_name --> E_0002
    cause_follows_vendor_name(["follows vendor name<br/>6 cases"]):::cause
    cause_follows_vendor_name --> E_0002
    cause_terms_derived_from_dates(["terms derived from dates<br/>7 cases"]):::cause
    cause_terms_derived_from_dates --> E_0002
    cause_terms_with_no_date_or_text_evidence(["terms with no date or text evidence<br/>3 cases"]):::cause
    cause_terms_with_no_date_or_text_evidence --> E_0007
    cause_terms_with_no_date_or_text_evidence --> E_0002
    cause_printed_terms_disagree_with_label(["printed terms disagree with label<br/>2 cases"]):::cause
    cause_printed_terms_disagree_with_label --> E_0007
    cause_printed_terms_disagree_with_label --> E_0002
    cause_label_not_in_documents(["label not in documents<br/>6 cases"]):::cause
    cause_label_not_in_documents --> E_0003
    cause_prefix_dropped_in_label(["prefix dropped in label<br/>7 cases"]):::cause
    cause_prefix_dropped_in_label --> E_0003
    cause_label_not_derivable(["label not derivable<br/>1 cases"]):::cause
    cause_label_not_derivable --> E_0006
    cause_label_not_derivable --> E_0004
    cause_label_day_month_swapped(["label day/month swapped<br/>5 cases"]):::cause
    cause_label_day_month_swapped --> E_0006
    cause_label_day_month_swapped --> E_0004
    cause_email_due_date_conflicts_with_terms(["email due date conflicts with terms<br/>1 cases"]):::cause
    cause_email_due_date_conflicts_with_terms --> E_0004
    cause_no_due_date_or_terms_printed_default_60_days(["no due date or terms printed, default 60 days<br/>2 cases"]):::cause
    cause_no_due_date_or_terms_printed_default_60_days --> E_0004
    cause_label_not_derivable_from_documents(["label not derivable from documents<br/>6 cases"]):::cause
    cause_label_not_derivable_from_documents --> E_0005
    cause_label_not_derivable_from_documents --> E_0004
    cause_label_taken_from_superseded_document(["label taken from superseded document<br/>2 cases"]):::cause
    cause_label_taken_from_superseded_document --> E_0005
    cause_vendor_name_printed_in_short_form_memory_key_not_matched(["vendor name printed in short form, memory key…<br/>2 cases"]):::cause
    cause_vendor_name_printed_in_short_form_memory_key_not_matched --> E_0007
    cause_due_date_derived_from_invoice_date_plus_days(["due date derived from invoice date plus days<br/>0 cases"]):::cause
    cause_due_date_derived_from_invoice_date_plus_days --> E_0004
    cause_net_gross_label_swap(["net gross label swap<br/>0 cases"]):::cause
    cause_net_gross_label_swap --> E_0005
    wrong_candidate{{"wrong_candidate"}}:::etype
    wrong_candidate --> cause_net_gross_label_swap
    wrong_candidate --> cause_label_taken_from_superseded_document
    wrong_candidate --> cause_label_day_month_swapped
    wrong_candidate --> cause_prefix_dropped_in_label
    label_not_in_docs{{"label_not_in_docs"}}:::etype
    label_not_in_docs --> cause_due_date_derived_from_invoice_date_plus_days
    label_not_in_docs --> cause_vendor_name_printed_in_short_form_memory_key_not_matched
    label_not_in_docs --> cause_label_not_derivable_from_documents
    label_not_in_docs --> cause_no_due_date_or_terms_printed_default_60_days
    label_not_in_docs --> cause_email_due_date_conflicts_with_terms
    label_not_in_docs --> cause_label_day_month_swapped
    label_not_in_docs --> cause_label_not_derivable
    label_not_in_docs --> cause_label_not_in_documents
    label_not_in_docs --> cause_printed_terms_disagree_with_label
    label_not_in_docs --> cause_terms_with_no_date_or_text_evidence
    label_not_in_docs --> cause_terms_derived_from_dates
    label_not_in_docs --> cause_follows_vendor_name
    label_not_in_docs --> cause_vendor_code_not_printed_follows_vendor_name
    S_E_0002_1[/"mapping: learn_mapping from vendor_name to vendo…"/]:::sol
    E_0002 --> S_E_0002_1
    S_E_0002_2[/"mapping: Covered by the same mapping."/]:::sol
    E_0002 --> S_E_0002_2
    S_E_0002_3[/"rule: Numbered procedure in the card: day gap…"/]:::sol
    E_0002 --> S_E_0002_3
    S_E_0002_4[/"none: The documents do not support the labels…"/]:::sol
    E_0002 --> S_E_0002_4
    S_E_0002_5[/"none: The extractor agrees with every visible…"/]:::sol
    E_0002 --> S_E_0002_5
    S_E_0003_1[/"keyed rule: Memory rule for Meridian Fasteners GmbH…"/]:::sol
    E_0003 --> S_E_0003_1
    S_E_0003_2[/"none: Four cases show it. No label can be der…"/]:::sol
    E_0003 --> S_E_0003_2
    S_E_0004_1[/"none: Left alone. The swaps contradict the do…"/]:::sol
    E_0004 --> S_E_0004_1
    S_E_0004_2[/"none: A one-off with a suspect label."/]:::sol
    E_0004 --> S_E_0004_2
    S_E_0004_3[/"rule: An ordered card procedure: printed due…"/]:::sol
    E_0004 --> S_E_0004_3
    S_E_0004_4[/"none: A one-off with a suspect label."/]:::sol
    E_0004 --> S_E_0004_4
    S_E_0005_1[/"none: No rule. The labels cannot be derived f…"/]:::sol
    E_0005 --> S_E_0005_1
    S_E_0005_2[/"none: No rule. Two cases that conflict with t…"/]:::sol
    E_0005 --> S_E_0005_2
    S_E_0005_3[/"none: One case only, so it is left alone."/]:::sol
    E_0005 --> S_E_0005_3
    S_E_0006_1[/"none: Left alone as copied label noise. The r…"/]:::sol
    E_0006 --> S_E_0006_1
    S_E_0006_2[/"none: A one-off with an underivable label. No…"/]:::sol
    E_0006 --> S_E_0006_2
    S_E_0007_1[/"none: Only about 3 cells are reachable, below…"/]:::sol
    E_0007 --> S_E_0007_1
    S_E_0007_2[/"none: The labels are unsupported and the Brig…"/]:::sol
    E_0007 --> S_E_0007_2
    S_E_0007_3[/"none: Every visible source agrees with the ex…"/]:::sol
    E_0007 --> S_E_0007_3
    C_0001(("C-0001<br/>senior, opened by the trainer")):::senior
    C_0001 --> E_0002
    C_0002(("C-0002<br/>senior, opened by the trainer")):::senior
    C_0002 --> E_0003
    C_0003(("C-0003<br/>senior, opened by the trainer")):::senior
    C_0003 --> E_0004
    C_0004(("C-0004<br/>senior, opened by the trainer")):::senior
    C_0004 --> E_0006
    C_0005(("C-0005<br/>senior, opened by the trainer")):::senior
    C_0005 --> E_0007
    v001[("v001")]:::bundle
    E_0001 --> v001
    v002[("v002")]:::bundle
    E_0002 --> v002
    v003[("v003")]:::bundle
    E_0003 --> v003
    classDef ok fill:#d8f5e9,stroke:#00b894,color:#191919
    classDef no fill:#f3f3f3,stroke:#9a9a9a,color:#191919
    classDef cause fill:#e3effd,stroke:#257de0,color:#191919
    classDef etype fill:#fff3d6,stroke:#f2a600,color:#191919
    classDef sol fill:#fde8de,stroke:#f47230,color:#191919
    classDef senior fill:#fbe6ef,stroke:#ee7fac,color:#191919
    classDef bundle fill:#ffffff,stroke:#666666,color:#191919
```

## Knowledge base

12 items · by kind {'data': 5, 'fixing': 5, 'behaviour': 1, 'generalising': 1} · by status {'candidate': 8, 'unverified': 3, 'failed': 1} · senior operations {'applied': 11}.
0 items were opened by the trainer at least once; 7 were cited as used in a proposal; the trainer found 0 false on this problem.

## Cost

| Role | Calls | Cost | Model time |
| --- | --- | --- | --- |
| extractor | 1088 | $1.12 | 165 min |
| trainer | 44 | $2.12 | 9 min |
| senior | 22 | $1.86 | 6 min |

Total: $5.10 over 1154 model calls.

## Against the hidden truth (synthetic data only; no agent sees this)

- Planted label problems in training and validation: {'unseen_key': 5, 'corrupt': 79, 'unsupported': 3, 'systematic': 12}.
- Code flagged 78 cells; 59 of them are planted problems (precision 76%, recall 60%; caught by kind {'unseen_key': 3, 'corrupt': 56}).
- Of 61 planted wrong labels in training, the shipped bundle reproduces 0 and answers 59 with the true value instead.
- val: 85.4% against the labels (the most an honest bundle could score is 89.4%: the cells whose label is right and can be reached), 93.5% against the truth (ceiling 97.8%: the cells some document can answer). On cells with nothing planted the bundle scores 94.8%. Mapped code: 1.0 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 30, reproduced by the bundle: 0.
- test: 83.2% against the labels (the most an honest bundle could score is 87.2%: the cells whose label is right and can be reached), 91.3% against the truth (ceiling 95.3%: the cells some document can answer). On cells with nothing planted the bundle scores 95.1%. Mapped code: 0.963 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 29, reproduced by the bundle: 0.
- Suspect labels: the senior checked 8 cells blind and 7 were marked; 7 of those are truly wrong labels.
- Share of all labels that differ from the truth: 8.3%.

Accuracy against the truth on the test split, by planted scenario (cells that some document can answer):

| Scenario | Test cells | Right |
| --- | --- | --- |
| alias | 14 | 69.0% |
| conflict | 6 | 77.8% |
| corrected | 42 | 92.9% |
| keyed | 6 | 50.0% |
| label corrupt | 27 | 100.0% |
| label systematic | 2 | 100.0% |
| locale | 84 | 94.8% |
| missing_doc | 12 | 100.0% |
| ocr | 3 | 100.0% |
| void | 30 | 98.9% |

