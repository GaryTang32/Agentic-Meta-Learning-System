# Run report: `G2-medium`

Problem `invoices-medium` · backend `claude-cli` · extractor `haiku`, trainer `sonnet`, senior `opus` · knowledge base `on` · flow `full` (moves chosen by the trainer, asking the senior on).

Built by `amls report` from the workspace records.

## Accuracy by sealed bundle

| Bundle | Round | Training raw | Training clean | Validation raw | Validation clean | Coverage | Cells that flipped | Spent so far |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v000 | 0 | 42.6% | 43.0% | 44.4% | 44.4% | 98.9% | 63 | $0.22 |
| v003 | 1 | 87.8% | 94.5% | 85.4% | 93.3% | 92.1% | 1 | $2.62 |
| v003 | 2 | 87.8% | 94.5% | 85.4% | 93.3% | 92.1% | 1 | $4.15 |
| v003 | 3 | 87.8% | 94.5% | 85.4% | 93.3% | 92.1% | 1 | $5.10 |

Locked test split, used 1 time(s): shipped bundle `v003` scores **84.1%** raw; the empty bundle scores 41.5%.

## Round 0

- Noise floor: 63 of 720 training cells flipped between two runs of the same bundle.
- Label audit: 64.4% of training labels have a path from the documents found by code ({'direct': 188, 'empty': 14, 'mapped': 71, 'normalised': 191, 'unexplained': 256}).

## Experiments

| ID | Round | Step | Target | KB | Fix types | Predicted fixed | Measured fixed / broken | Gain | Threshold | Verdict | Why |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E-0001 | 1 | bootstrap | all fields | on | rule | 60 | 207 / 2 | +235.5 | 11.2 | rejected | first try gained +232.5 and damaged invoice_number -1.5, currency -1.5; repair: still rejected after repair · target field currency lost 1.5 cells (allowed 1.2, noise ±0.5) |
| E-0002 | 1 | bootstrap | all fields | on | rule | 70 | 206 / 1 | +236.0 | 11.2 | rejected | first try gained +232.0 and damaged invoice_number -1.5, currency -1.5; repair: still rejected after repair · target field currency lost 1.5 cells (allowed 1.2, noise ±0.5) |
| E-0003 | 1 | bootstrap | all fields | on | rule | 100 | 222 / 1 | +251.5 | 11.2 | accepted |  |
| E-0004 | 1 | fix | vendor_code, payment_terms | on | mapping, rule | 14 | 64 / 0 | +64.0 | 2.0 | accepted |  |
| E-0005 | 1 | fix | invoice_number | on | keyed rule, tool | 7 | 10 / 0 | +10.0 | 2.0 | accepted | after asking the senior (C-0001) |
| E-0006 | 2 | fix | invoice_date | on | - | 0 | - | - | - | no_change | after asking the senior (C-0002) · the trainer proposed no edits |
| E-0007 | 2 | fix | payment_terms | on | - | 0 | - | - | - | no_change | after asking the senior (C-0003) · the trainer proposed no edits |
| E-0008 | 2 | fix | invoice_number | on | - | 0 | - | - | - | no_change | the trainer proposed no edits |
| E-0009 | 3 | fix | invoice_number | on | - | 0 | - | - | - | no_change | after a written rethink · after asking the senior (C-0004) · the trainer proposed no edits |

Totals: {"total": 9, "rejected": 2, "accepted": 3, "no_change": 4}. Repair turns: 2 offered, 0 accepted afterwards. Rethinks after a failure: 1 required, 1 written, 0 of the proposals that followed passed the gate. Skills the trainer loaded for itself: none. Mean of predicted minus measured fixes: -91.6 cells over 5 scored predictions.

## The trainer's moves

| Round | Step | Move | Fields | Chosen by | Why |
| --- | --- | --- | --- | --- | --- |
| 1 | 0 | bootstrap | - | code | the bundle is empty |
| 1 | 1 | bootstrap | - | trainer | The bundle has 0 card lines and every field has an empty card. I'll write a first card for each field so none is left to drift when others a |
| 1 | 2 | bootstrap | - | trainer | All 12 fields have empty cards and most show stable errors of the same kind, wrong candidates, format and labels not found in the documents. |
| 1 | 3 | fix | vendor_code, payment_terms | trainer | Both fields have many stable errors where the label is not in the documents, so a code-learned mapping from a visible key may fix them. They |
| 1 | 4 | fix | invoice_number | trainer | invoice_number has the most stable errors on the board (13 of 40 clean cells), and 8 of them are wrong_candidate, so the extractor is pickin |
| 2 | 0 | fix | invoice_date | trainer | invoice_date has the most stable errors (6 of 40) and no proposal yet. I'll check the label_not_in_docs cases for a day/month swap before wr |
| 2 | 1 | fix | payment_terms | trainer | Payment_terms has the largest remaining error count among open fields. I'll check whether the 4 errors share a visible convention or are lab |
| 2 | 2 | fix | invoice_number | trainer | Three stable errors on `invoice_number` are `wrong_candidate`, so the card can say which candidate wins. The last proposal on this field was |
| 2 | 3 | stop | - | trainer | Remaining errors are mostly `label_not_in_docs` (label noise) or single `wrong_candidate` cells in separate fields with no shared cause; `in |
| 3 | 0 | fix | invoice_number | trainer | Three stable wrong_candidate errors remain on invoice_number, so a rule for choosing among the candidate numbers may fix them. The 4 label_n |
| 3 | 1 | stop | - | trainer | The remaining stable errors are mostly `label_not_in_docs` or isolated one- or two-cell `wrong_candidate` cases, and the three fields with r |

0 of 11 moves were overruled by code.

## Consultations with the senior

| ID | Round | During | Topic | Rounds | Closed by | Cost | Proposal that followed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C-0001 | 1 | fixing invoice_number (round 1) | invoice_number labels not in docs | 1 | the trainer's step ending | $0.34 | E-0005 accepted |
| C-0002 | 2 | fixing invoice_date (round 2) | invoice_date swaps as label noise | 1 | the trainer's step ending | $0.24 | E-0006 no_change |
| C-0003 | 2 | fixing payment_terms (round 2) | payment_terms: no edit, labels suspect | 1 | the trainer's step ending | $0.33 | E-0007 no_change |
| C-0004 | 3 | fixing invoice_number (round 3) | invoice_number: no edit? | 1 | the trainer's step ending | $0.21 | E-0009 no_change |

4 proposals followed a consultation; 1 of them passed the gate. Code removed 0 edit block(s) the senior wrote. Total cost of consultations: $1.12.

## The learning method

- **Notes.** 44 notes, one per error cell: by suggested fix {'mapping': 12, 'none': 17, 'rule': 5, 'tool': 5, 'memory': 5}; now {'resolved': 23, 'failed': 2, 'open': 19}. Code dropped 0 edit(s) whose notes came from too few cases.
- **Test runs.** 2 small-sample test(s): {'code': 2}.
- **Code's check before the full run.** 6 proposal(s) checked; 1 had a problem (lint 0, evidence bar 1, a field broken on the small test 0) and the trainer had one turn to revise; 0 of those were then accepted by the gate.
- **Extraction plan.** The shipped bundle fills the fields in 1 model call(s) per case.
- **Lessons.** By author and status: {'trainer: retired': 1, 'trainer: candidate': 1, 'senior: candidate': 4, 'senior: note': 1}.
- **The senior.** Consultations opened by {'the trainer': 4}; 4 began with its own blind diagnosis; 4 ended with a direction; code escalated 0 time(s), 0 of them without waiting for the trainer to choose the field.

| Consultation | The senior's prediction | Experiment that followed | Verdict | Gain |
| --- | --- | --- | --- | --- |
| C-0001 | 5 of 7 bare-label cases print a bare number in at least one location, and 0 of 2 prefixed cases do. | E-0005 | accepted | 10.0 |
| C-0002 | The c0044 label's date turns up in a document other than doc2: 60%. No vendor holds 3 or more of the 5 swaps: 80%. | E-0006 | no_change | None |
| C-0003 | I expect 3 to 5 such cases, with at least 80% of their labels matching the vendor majority. A fallback edit would fix 2  | E-0007 | no_change | None |
| C-0004 | 1 fixed, 0 broken on training. Validation gain from 0 to 2 cells. | E-0009 | no_change | None |

Coaching notes now in the trainer's brief: Before opening a field, read its hint mix and key consistency. If most errors are label_not_in_docs and no key reaches 80% on the silent cases, record "ceiling" for that field in one line and move on. · Do not reopen a field that your last experiment closed below the evidence bar unless the reopen trigger you wrote for it has actually occurred. · When every remaining field is at its ceiling, stop and save the budget. A stop is an accepted result.

## Asking in place of guessing

Every fix proposal states its doubt, or none. Two decisions go to the senior whatever it states: proposing no edit, and leaving alone a cause that enough cases show. Of 6 fix proposals, 2 stated a doubt and 3 made such a decision; 4 needed the senior in all. 4 of those went to the senior, 1 only after code sent the answer back; 0 could not be asked because the round's allowance was used up. 1 proposal(s) were submitted with a doubt still open. Fields left as they are after the senior checked: invoice_date, invoice_number, payment_terms.
4 consultation(s), rounds in each: [1, 1, 1, 1] (limit 3); the longest message was 1993 characters.

## Patterns behind the errors

Every note of the run, counted by code by how the extractor's answer differs from the label. A pattern is the general form; the instances are what was seen. This run was made before the trainer was shown these rows; they are worked out from its notes.

| Field | Pattern | Cases | Instances seen | Turned right | Still open | Reading of what is open |
| --- | --- | --- | --- | --- | --- | --- |
| vendor_code | empty_answer | 12 | - | 11 | 1 | one-off: 1 case, left alone |
| payment_terms | empty_answer | 10 | - | 6 | 4 | left as labels in doubt |
| invoice_number | extra_at_start | 7 | INV- ×7 | 4 | 3 | open: 3 cases a fix could turn right (INV-) |
| invoice_date | day_month_exchanged | 5 | - | 0 | 5 | left as labels in doubt |
| invoice_number | another_value | 4 | - | 0 | 4 | left as labels in doubt |
| invoice_number | letter_for_digit | 4 | B→8 ×2, O→0 ×1, l→1 ×1 | 3 | 1 | one-off: 1 case, left alone (l→1) |
| payment_terms | characters_differ | 2 | 0→5 ×1, 3→4 ×1, 1→3 ×1, 4→0 ×1 | 0 | 2 | left as labels in doubt |
| invoice_date | date_differs | 1 | +65 days ×1 | 0 | 1 | left as labels in doubt |

Accepted fixes that rest on several instances of one pattern: `invoice_number` letter_for_digit (B→8 ×2, O→0 ×1).

Causes that a single open case shows at the end of the run (2): `vendor_code` c0016 empty_answer, cause "code not printed, maps from vendor name"; `invoice_number` c0031 letter_for_digit (l→1), cause "letter in place of digit".

## The journey graph

204 nodes and 491 relationships (LadybugDB 0.15.3), rebuilt from the records. The trainer wrote 6 journey entries: 21 solutions and 4 rival explanations, across 13 named causes, with 0 link(s) between causes. Reads of the graph by the trainer during the run: {'shown': 5}.

Error type against kind of fix, as the graph holds it for this run (a proposal with two kinds counts for both):

| Error type | Kind of fix | Tried | Accepted | Mean gain of the accepted |
| --- | --- | --- | --- | --- |
| label_not_in_docs | rule | 1 | 1 | +64.0 |
| label_not_in_docs | mapping | 1 | 1 | +64.0 |
| label_not_in_docs | tool | 1 | 1 | +10.0 |
| label_not_in_docs | keyed rule | 1 | 1 | +10.0 |
| label_not_in_docs | no edit proposed | 4 | 0 |  |
| wrong_candidate | tool | 1 | 1 | +10.0 |
| wrong_candidate | keyed rule | 1 | 1 | +10.0 |
| wrong_candidate | no edit proposed | 3 | 0 |  |

The journey as a graph: error types, the causes named under them, the experiments that addressed each cause, the solutions proposed, consultations and the bundle versions produced.

```mermaid
flowchart LR
    E_0001["E-0001 · bootstrap<br/>rejected +235.5"]:::no
    E_0002["E-0002 · bootstrap<br/>rejected +236.0"]:::no
    E_0003["E-0003 · bootstrap<br/>accepted +251.5"]:::ok
    E_0004["E-0004 · fix<br/>accepted +64.0"]:::ok
    E_0005["E-0005 · fix<br/>accepted +10.0"]:::ok
    E_0006["E-0006 · fix<br/>no_change "]:::no
    E_0007["E-0007 · fix<br/>no_change "]:::no
    E_0008["E-0008 · fix<br/>no_change "]:::no
    E_0009["E-0009 · fix<br/>no_change "]:::no
    quotes_E_0001["quotes/E-0001 · bootstrap<br/>accepted +173.5"]:::ok
    quotes_E_0002["quotes/E-0002 · fix<br/>accepted +59.0"]:::ok
    quotes_E_0003["quotes/E-0003 · fix<br/>accepted +15.0"]:::ok
    quotes_E_0004["quotes/E-0004 · fix<br/>accepted +13.0"]:::ok
    cause_code_not_printed_maps_from_vendor_name(["code not printed, maps from vendor name<br/>6 cases"]):::cause
    cause_code_not_printed_maps_from_vendor_name --> E_0004
    cause_maps_from_vendor_name(["maps from vendor name<br/>6 cases"]):::cause
    cause_maps_from_vendor_name --> E_0004
    cause_label_contradicts_dates(["label contradicts dates<br/>2 cases"]):::cause
    cause_label_contradicts_dates --> E_0007
    cause_label_contradicts_dates --> E_0004
    cause_terms_derived_from_due_minus_invoice_date(["terms derived from due minus invoice date<br/>6 cases"]):::cause
    cause_terms_derived_from_due_minus_invoice_date --> E_0004
    cause_no_terms_and_no_due_date(["no terms and no due date<br/>2 cases"]):::cause
    cause_no_terms_and_no_due_date --> E_0007
    cause_no_terms_and_no_due_date --> E_0004
    cause_stated_terms_contradict_label(["stated terms contradict label<br/>2 cases"]):::cause
    cause_stated_terms_contradict_label --> E_0007
    cause_stated_terms_contradict_label --> E_0004
    cause_label_not_in_documents(["label not in documents<br/>4 cases"]):::cause
    cause_label_not_in_documents --> E_0009
    cause_label_not_in_documents --> E_0008
    cause_label_not_in_documents --> E_0005
    cause_letter_in_place_of_digit(["letter in place of digit<br/>4 cases"]):::cause
    cause_letter_in_place_of_digit --> E_0009
    cause_letter_in_place_of_digit --> E_0008
    cause_letter_in_place_of_digit --> E_0005
    cause_prefix_dropped_in_label(["prefix dropped in label<br/>6 cases"]):::cause
    cause_prefix_dropped_in_label --> E_0009
    cause_prefix_dropped_in_label --> E_0008
    cause_prefix_dropped_in_label --> E_0005
    cause_label_unrelated_to_any_printed_date(["label unrelated to any printed date<br/>1 cases"]):::cause
    cause_label_unrelated_to_any_printed_date --> E_0006
    cause_label_swaps_day_and_month_on_dotted_date(["label swaps day and month on dotted date<br/>3 cases"]):::cause
    cause_label_swaps_day_and_month_on_dotted_date --> E_0006
    cause_label_swaps_day_and_month_on_slashed_date(["label swaps day and month on slashed date<br/>1 cases"]):::cause
    cause_label_swaps_day_and_month_on_slashed_date --> E_0006
    cause_label_swaps_day_and_month_on_written_date(["label swaps day and month on written date<br/>1 cases"]):::cause
    cause_label_swaps_day_and_month_on_written_date --> E_0006
    wrong_candidate{{"wrong_candidate"}}:::etype
    wrong_candidate --> cause_label_swaps_day_and_month_on_written_date
    wrong_candidate --> cause_label_swaps_day_and_month_on_slashed_date
    wrong_candidate --> cause_prefix_dropped_in_label
    wrong_candidate --> cause_letter_in_place_of_digit
    label_not_in_docs{{"label_not_in_docs"}}:::etype
    label_not_in_docs --> cause_label_swaps_day_and_month_on_dotted_date
    label_not_in_docs --> cause_label_unrelated_to_any_printed_date
    label_not_in_docs --> cause_letter_in_place_of_digit
    label_not_in_docs --> cause_label_not_in_documents
    label_not_in_docs --> cause_stated_terms_contradict_label
    label_not_in_docs --> cause_no_terms_and_no_due_date
    label_not_in_docs --> cause_terms_derived_from_due_minus_invoice_date
    label_not_in_docs --> cause_label_contradicts_dates
    label_not_in_docs --> cause_maps_from_vendor_name
    label_not_in_docs --> cause_code_not_printed_maps_from_vendor_name
    S_E_0004_1[/"mapping: learn_mapping from vendor_name to vendo…"/]:::sol
    E_0004 --> S_E_0004_1
    S_E_0004_2[/"rule: Card procedure: compute the day gap, ch…"/]:::sol
    E_0004 --> S_E_0004_2
    S_E_0004_3[/"none: Only 2 cases, so probably wrong labels."/]:::sol
    E_0004 --> S_E_0004_3
    S_E_0004_4[/"none: Only 2 cases and the label cannot be de…"/]:::sol
    E_0004 --> S_E_0004_4
    S_E_0004_5[/"none: Only 2 cases, so probably wrong labels."/]:::sol
    E_0004 --> S_E_0004_5
    S_E_0005_1[/"keyed rule: Memory rule for Meridian Fasteners GmbH…"/]:::sol
    E_0005 --> S_E_0005_1
    S_E_0005_2[/"tool: Post tool replaces O with 0 and B with…"/]:::sol
    E_0005 --> S_E_0005_2
    S_E_0005_3[/"none: The documents give no path to these lab…"/]:::sol
    E_0005 --> S_E_0005_3
    S_E_0006_1[/"none: Left alone as label noise. Three cases…"/]:::sol
    E_0006 --> S_E_0006_1
    S_E_0006_2[/"none: Left alone. The swap goes the opposite…"/]:::sol
    E_0006 --> S_E_0006_2
    S_E_0006_3[/"none: Left alone. A written month name leaves…"/]:::sol
    E_0006 --> S_E_0006_3
    S_E_0006_4[/"none: Left alone. The label date appears in n…"/]:::sol
    E_0006 --> S_E_0006_4
    S_E_0007_1[/"none: Wrong labels; the dates and documents p…"/]:::sol
    E_0007 --> S_E_0007_1
    S_E_0007_2[/"none: Unsupported labels; no vendor or global…"/]:::sol
    E_0007 --> S_E_0007_2
    S_E_0007_3[/"none: The extractor is right and the label is…"/]:::sol
    E_0007 --> S_E_0007_3
    S_E_0008_1[/"none: The documents give no path to the label…"/]:::sol
    E_0008 --> S_E_0008_1
    S_E_0008_2[/"none: Ironbridge is mixed, with 2 of 3 bare a…"/]:::sol
    E_0008 --> S_E_0008_2
    S_E_0008_3[/"none: Only one case is listed in this step, b…"/]:::sol
    E_0008 --> S_E_0008_3
    S_E_0009_1[/"none: Only one training case shows it, which…"/]:::sol
    E_0009 --> S_E_0009_1
    S_E_0009_2[/"none: Treated as wrong labels that cluster by…"/]:::sol
    E_0009 --> S_E_0009_2
    S_E_0009_3[/"none: No visible key, and c0111 is suspect be…"/]:::sol
    E_0009 --> S_E_0009_3
    C_0001(("C-0001<br/>senior, opened by the trainer")):::senior
    C_0001 --> E_0005
    C_0002(("C-0002<br/>senior, opened by the trainer")):::senior
    C_0002 --> E_0006
    C_0003(("C-0003<br/>senior, opened by the trainer")):::senior
    C_0003 --> E_0007
    C_0004(("C-0004<br/>senior, opened by the trainer")):::senior
    C_0004 --> E_0009
    v001[("v001")]:::bundle
    E_0003 --> v001
    v002[("v002")]:::bundle
    E_0004 --> v002
    v003[("v003")]:::bundle
    E_0005 --> v003
    classDef ok fill:#d8f5e9,stroke:#00b894,color:#191919
    classDef no fill:#f3f3f3,stroke:#9a9a9a,color:#191919
    classDef cause fill:#e3effd,stroke:#257de0,color:#191919
    classDef etype fill:#fff3d6,stroke:#f2a600,color:#191919
    classDef sol fill:#fde8de,stroke:#f47230,color:#191919
    classDef senior fill:#fbe6ef,stroke:#ee7fac,color:#191919
    classDef bundle fill:#ffffff,stroke:#666666,color:#191919
```

## Knowledge base

12 items · by kind {'data': 7, 'fixing': 3, 'behaviour': 2} · by status {'candidate': 8, 'unverified': 2, 'retired': 1, 'note': 1} · senior operations {'applied': 16}.
0 items were opened by the trainer at least once; 7 were cited as used in a proposal; the trainer found 0 false on this problem.

## Cost

| Role | Calls | Cost | Model time |
| --- | --- | --- | --- |
| extractor | 1320 | $1.33 | 199 min |
| trainer | 43 | $1.96 | 9 min |
| senior | 25 | $2.30 | 8 min |

Total: $5.59 over 1388 model calls.

## Against the hidden truth (synthetic data only; no agent sees this)

- Planted label problems in training and validation: {'corrupt': 79, 'unseen_key': 5, 'systematic': 12, 'unsupported': 3}.
- Code flagged 85 cells; 65 of them are planted problems (precision 76%, recall 66%; caught by kind {'corrupt': 58, 'systematic': 4, 'unseen_key': 3}).
- Of 61 planted wrong labels in training, the shipped bundle reproduces 0 and answers 59 with the true value instead.
- val: 85.4% against the labels (the most an honest bundle could score is 89.4%: the cells whose label is right and can be reached), 93.7% against the truth (ceiling 97.8%: the cells some document can answer). On cells with nothing planted the bundle scores 94.8%. Mapped code: 1.0 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 30, reproduced by the bundle: 0.
- test: 84.1% against the labels (the most an honest bundle could score is 87.2%: the cells whose label is right and can be reached), 91.9% against the truth (ceiling 95.3%: the cells some document can answer). On cells with nothing planted the bundle scores 96.1%. Mapped code: 0.963 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 29, reproduced by the bundle: 0.
- Suspect labels: the senior checked 14 cells blind and 12 were marked; 12 of those are truly wrong labels.
- Share of all labels that differ from the truth: 8.3%.

Accuracy against the truth on the test split, by planted scenario (cells that some document can answer):

| Scenario | Test cells | Right |
| --- | --- | --- |
| alias | 14 | 78.6% |
| conflict | 6 | 83.3% |
| corrected | 42 | 97.6% |
| keyed | 6 | 33.3% |
| label corrupt | 27 | 97.5% |
| label systematic | 2 | 100.0% |
| locale | 84 | 96.4% |
| missing_doc | 12 | 100.0% |
| ocr | 3 | 88.9% |
| void | 30 | 100.0% |

