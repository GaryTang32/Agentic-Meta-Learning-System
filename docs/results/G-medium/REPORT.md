# Run report: `G-medium`

Problem `invoices-medium` · backend `claude-cli` · extractor `haiku`, trainer `sonnet`, senior `opus` · knowledge base `on` · flow `full` (moves chosen by the trainer, asking the senior on).

Built by `amls report` from the workspace records.

## Accuracy by sealed bundle

| Bundle | Round | Training raw | Training clean | Validation raw | Validation clean | Coverage | Cells that flipped | Spent so far |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v000 | 0 | 43.8% | 44.2% | 45.4% | 45.5% | 98.9% | 54 | $0.20 |
| v003 | 1 | 88.2% | 94.9% | 85.2% | 93.4% | 92.0% | 0 | $3.31 |
| v003 | 2 | 88.2% | 94.9% | 85.2% | 93.4% | 92.0% | 0 | $4.91 |
| v003 | 3 | 88.2% | 94.9% | 85.2% | 93.4% | 92.0% | 0 | $5.27 |

Locked test split, used 1 time(s): shipped bundle `v003` scores **84.4%** raw; the empty bundle scores 43.1%.

## Round 0

- Noise floor: 54 of 720 training cells flipped between two runs of the same bundle.
- Label audit: 64.4% of training labels have a path from the documents found by code ({'direct': 188, 'empty': 14, 'mapped': 71, 'normalised': 191, 'unexplained': 256}).

## Experiments

| ID | Round | Step | Target | KB | Fix types | Predicted fixed | Measured fixed / broken | Gain | Threshold | Verdict | Why |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E-0001 | 1 | bootstrap | all fields | on | rule | 70 | 200 / 2 | +226.0 | 10.4 | accepted after repair | first try gained +220.5 and damaged invoice_number -1.5; repair: accepted after repair |
| E-0002 | 1 | fix | vendor_code, currency, payment_terms | on | mapping, rule | 25 | 79 / 0 | +80.0 | 2.0 | accepted | after asking the senior (C-0001) |
| E-0003 | 1 | fix | invoice_number | on | keyed rule, rule | 7 | 13 / 0 | +13.0 | 2.0 | accepted | after asking the senior (C-0002) |
| E-0004 | 1 | fix | net_amount, tax_amount, gross_amount | on | - | 0 | - | - | - | no_change | after asking the senior (C-0003) · the trainer proposed no edits |
| E-0005 | 1 | fix | invoice_date, due_date | on | - | 0 | - | - | - | no_change | the trainer proposed no edits |
| E-0006 | 2 | fix | invoice_date | on | - | 0 | - | - | - | no_change | after a written rethink · after asking the senior (C-0004) · the trainer proposed no edits |
| E-0007 | 2 | fix | payment_terms | on | - | 0 | - | - | - | no_change | after asking the senior (C-0005) · the trainer proposed no edits |
| E-0008 | 2 | fix | po_number | on | - | 0 | - | - | - | no_change | after asking the senior (C-0006) · the trainer proposed no edits |

Totals: {"total": 8, "accepted": 3, "no_change": 5}. Repair turns: 1 offered, 1 accepted afterwards. Rethinks after a failure: 1 required, 1 written, 0 of the proposals that followed passed the gate. Skills the trainer loaded for itself: none. Mean of predicted minus measured fixes: -63.33 cells over 3 scored predictions.

## The trainer's moves

| Round | Step | Move | Fields | Chosen by | Why |
| --- | --- | --- | --- | --- | --- |
| 1 | 0 | bootstrap | - | code | the bundle is empty |
| 1 | 1 | fix | vendor_code, currency, payment_terms | trainer | All three have label_not_in_docs errors (37, 14 and 14 stable). The values are probably set by the vendor rather than printed on the page, s |
| 1 | 2 | fix | invoice_number | trainer | The largest fixable error pool is invoice_number, with 8 wrong_candidate errors that a candidate-selection rule can address. No proposal has |
| 1 | 3 | fix | net_amount, tax_amount, gross_amount | trainer | The three amount fields have 12 stable errors together and no proposal yet. They most likely share a cause, either which candidate wins or h |
| 1 | 4 | fix | invoice_date, due_date | trainer | Both date fields have no proposal yet and show stable errors (6 and 4) with a similar mix of wrong-candidate and label-not-in-docs hints, so |
| 2 | 0 | fix | invoice_date | trainer | invoice_date has the most stable errors left (6 on 40 clean cells, hints split between wrong_candidate and label_not_in_docs). The last prop |
| 2 | 1 | fix | payment_terms | trainer | payment_terms has the most stable errors of the fields still open (4 on 38 clean cells, 8 on 56 in the brief). All of them are `label_not_in |
| 2 | 2 | fix | po_number | trainer | po_number has no proposal yet. Its errors include an empty output and a wrong candidate, which a card change could fix. The other open field |
| 2 | 3 | stop | - | trainer | The remaining errors are mostly labels that do not appear in the documents, and the fields with fixable-looking errors are closed. The open  |
| 3 | 0 | stop | - | trainer | The remaining stable errors are mostly `label_not_in_docs`, which the bundle cannot fix. The fields with the most errors (`invoice_date`, `p |

0 of 10 moves were overruled by code.

## Consultations with the senior

| ID | Round | During | Topic | Rounds | Closed by | Cost | Proposal that followed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C-0001 | 1 | fixing vendor_code, currency, payment_terms (round 1) | date arithmetic for payment_terms | 1 | the trainer's step ending | $0.40 | E-0002 accepted |
| C-0002 | 1 | fixing invoice_number (round 1) | invoice_number labels not in docs | 2 | the trainer's step ending | $0.37 | E-0003 accepted |
| C-0003 | 1 | fixing net_amount, tax_amount, gross_amount (round 1) | tax_amount labels not in documents | 1 | the trainer's step ending | $0.18 | E-0004 no_change |
| C-0004 | 2 | fixing invoice_date (round 2) | invoice_date swaps: rule or noise | 1 | the trainer's step ending | $0.27 | E-0006 no_change |
| C-0005 | 2 | fixing payment_terms (round 2) | payment_terms no edit | 1 | the trainer's step ending | $0.10 | E-0007 no_change |
| C-0006 | 2 | fixing po_number (round 2) | po_number no edit | 1 | the trainer's step ending | $0.16 | E-0008 no_change |

6 proposals followed a consultation; 2 of them passed the gate. Code removed 0 edit block(s) the senior wrote. Total cost of consultations: $1.48.

## The learning method

- **Notes.** 72 notes, one per error cell: by suggested fix {'mapping': 12, 'rule': 22, 'none': 31, 'memory': 7}; now {'resolved': 35, 'open': 36, 'failed': 1}. Code dropped 0 edit(s) whose notes came from too few cases.
- **Test runs.** 2 small-sample test(s): {'code': 2}.
- **Code's check before the full run.** 7 proposal(s) checked; 1 had a problem (lint 0, evidence bar 1, a field broken on the small test 0) and the trainer had one turn to revise; 0 of those were then accepted by the gate.
- **Extraction plan.** The shipped bundle fills the fields in 1 model call(s) per case.
- **Lessons.** By author and status: {'trainer: retired': 1, 'trainer: candidate': 1, 'senior: candidate': 4}.
- **The senior.** Consultations opened by {'the trainer': 6}; 6 began with its own blind diagnosis; 6 ended with a direction; code escalated 0 time(s), 0 of them without waiting for the trainer to choose the field.

| Consultation | The senior's prediction | Experiment that followed | Verdict | Gain |
| --- | --- | --- | --- | --- |
| C-0001 | 3 of 6 cases have both dates correct with a matching gap. | E-0002 | accepted | 80.0 |
| C-0002 | c0032 and c0029 come out unsupported, so 0 new cells are found. The experiment fixes 6 of the 8 targeted invoice_number  | E-0003 | accepted | 13.0 |
| C-0003 | The valid version matches the label in at least 85% of the matched amount cells across multi-version cases. Expected car | E-0004 | no_change | None |
| C-0004 | 0 of the 6 residual invoice_date errors are fixable without breaking currently correct cells. Fewer than 1 in 5 ambiguou | E-0006 | no_change | None |
| C-0005 | 2 fixed, 0 broken (3 fixed if c0007 is silent Brightwater). | E-0007 | no_change | None |
| C-0006 | c0074 will be the only failure among the email-only cases (0 other misses). Net po_number gain from any edit is at most  | E-0008 | no_change | None |

Coaching notes now in the trainer's brief: Before giving a residual error its own cause, test whether it is the output under the transformation the other residuals share, and report how many cases that transformation covers. · Before you close a field, write the stable-error count you reasoned from next to the count the brief reports. If they differ, name the cases you did not see. · When you call a pattern a convention, find the case where the pattern cannot come from misreading the page. If the pattern holds there too, call it label noise.

## Asking in place of guessing

Every fix proposal states its doubt, or none. Two decisions go to the senior whatever it states: proposing no edit, and leaving alone a cause that enough cases show. Of 7 fix proposals, 4 stated a doubt and 5 made such a decision; 7 needed the senior in all. 6 of those went to the senior, 1 only after code sent the answer back; 1 could not be asked because the round's allowance was used up. 4 proposal(s) were submitted with a doubt still open. Fields left as they are after the senior checked: gross_amount, invoice_date, net_amount, payment_terms, po_number, tax_amount.
6 consultation(s), rounds in each: [1, 2, 1, 1, 1, 1] (limit 3); the longest message was 2233 characters.

## Patterns behind the errors

Every note of the run, counted by code by how the extractor's answer differs from the label. A pattern is the general form; the instances are what was seen. This run was made before the trainer was shown these rows; they are worked out from its notes.

| Field | Pattern | Cases | Instances seen | Turned right | Still open | Reading of what is open |
| --- | --- | --- | --- | --- | --- | --- |
| vendor_code | empty_answer | 12 | - | 11 | 1 | one-off: 1 case, left alone |
| currency | empty_answer | 11 | - | 11 | 0 | all turned right |
| payment_terms | empty_answer | 10 | - | 6 | 4 | left as labels in doubt |
| invoice_number | extra_at_start | 6 | INV- ×6 | 5 | 1 | one-off: 1 case, left alone (INV-) |
| invoice_date | day_month_exchanged | 5 | - | 0 | 5 | left as labels in doubt |
| tax_amount | number_differs | 5 | - | 0 | 5 | left as labels in doubt |
| gross_amount | number_differs | 4 | - | 0 | 4 | left as labels in doubt |
| invoice_number | another_value | 4 | - | 0 | 4 | left as labels in doubt |
| invoice_number | letter_for_digit | 3 | B→8 ×2, O→0 ×1 | 3 | 0 | all turned right |
| net_amount | number_differs | 3 | - | 0 | 3 | left as labels in doubt |
| due_date | date_differs | 2 | -7 days ×1, +76 days ×1 | 0 | 2 | one-off: 1 case, left alone (-7 days) |
| due_date | empty_answer | 2 | - | 0 | 2 | one-off: 2 case, left alone |
| payment_terms | characters_differ | 2 | 0→5 ×1, 3→4 ×1, 1→3 ×1, 4→0 ×1 | 0 | 2 | left as labels in doubt |
| currency | another_value | 1 | - | 0 | 1 | left as labels in doubt |
| invoice_date | date_differs | 1 | +65 days ×1 | 0 | 1 | left as labels in doubt |
| po_number | another_value | 1 | - | 0 | 1 | left as labels in doubt |
| po_number | empty_answer | 1 | - | 0 | 1 | one-off: 1 case, left alone |

Accepted fixes that rest on several instances of one pattern: `invoice_number` letter_for_digit (B→8 ×2, O→0 ×1).

Causes that a single open case shows at the end of the run (6): `vendor_code` c0016 empty_answer, cause "code only via vendor name"; `invoice_number` c0016 extra_at_start (INV-), cause "bare number vendor convention"; `due_date` c0022 date_differs (-7 days), cause "terms override email date"; `due_date` c0032 empty_answer, cause "no due date printed, vendor default terms"; `due_date` c0055 empty_answer, cause "no due date printed, vendor default terms"; `po_number` c0074 empty_answer, cause "po only in email, missed".

## The journey graph

251 nodes and 651 relationships (LadybugDB 0.15.3), rebuilt from the records. The trainer wrote 7 journey entries: 24 solutions and 6 rival explanations, across 22 named causes, with 0 link(s) between causes. Reads of the graph by the trainer during the run: none.

Error type against kind of fix, as the graph holds it for this run (a proposal with two kinds counts for both):

| Error type | Kind of fix | Tried | Accepted | Mean gain of the accepted |
| --- | --- | --- | --- | --- |
| empty_output | no edit proposed | 1 | 0 |  |
| label_not_in_docs | rule | 2 | 2 | +46.5 |
| label_not_in_docs | keyed rule | 1 | 1 | +13.0 |
| label_not_in_docs | mapping | 1 | 1 | +80.0 |
| label_not_in_docs | no edit proposed | 5 | 0 |  |
| wrong_candidate | rule | 1 | 1 | +13.0 |
| wrong_candidate | keyed rule | 1 | 1 | +13.0 |
| wrong_candidate | no edit proposed | 4 | 0 |  |

The journey as a graph: error types, the causes named under them, the experiments that addressed each cause, the solutions proposed, consultations and the bundle versions produced.

```mermaid
flowchart LR
    E_0001["E-0001 · bootstrap<br/>accepted +226.0"]:::ok
    E_0002["E-0002 · fix<br/>accepted +80.0"]:::ok
    E_0003["E-0003 · fix<br/>accepted +13.0"]:::ok
    E_0004["E-0004 · fix<br/>no_change "]:::no
    E_0005["E-0005 · fix<br/>no_change "]:::no
    E_0006["E-0006 · fix<br/>no_change "]:::no
    E_0007["E-0007 · fix<br/>no_change "]:::no
    E_0008["E-0008 · fix<br/>no_change "]:::no
    quotes_E_0001["quotes/E-0001 · bootstrap<br/>accepted +173.5"]:::ok
    quotes_E_0002["quotes/E-0002 · fix<br/>accepted +59.0"]:::ok
    quotes_E_0003["quotes/E-0003 · fix<br/>accepted +15.0"]:::ok
    quotes_E_0004["quotes/E-0004 · fix<br/>accepted +13.0"]:::ok
    cause_code_only_via_vendor_name(["code only via vendor name<br/>12 cases"]):::cause
    cause_code_only_via_vendor_name --> E_0002
    cause_currency_not_printed_inferable_from_number_format_vendor(["currency not printed, inferable from number f…<br/>11 cases"]):::cause
    cause_currency_not_printed_inferable_from_number_format_vendor --> E_0002
    cause_label_contradicts_printed_currency(["label contradicts printed currency<br/>1 cases"]):::cause
    cause_label_contradicts_printed_currency --> E_0002
    cause_terms_derived_from_dates(["terms derived from dates<br/>8 cases"]):::cause
    cause_terms_derived_from_dates --> E_0007
    cause_terms_derived_from_dates --> E_0002
    cause_terms_not_derivable(["terms not derivable<br/>2 cases"]):::cause
    cause_terms_not_derivable --> E_0007
    cause_terms_not_derivable --> E_0002
    cause_stated_terms_conflict_with_label(["stated terms conflict with label<br/>2 cases"]):::cause
    cause_stated_terms_conflict_with_label --> E_0007
    cause_stated_terms_conflict_with_label --> E_0002
    cause_label_not_in_docs(["label not in docs<br/>4 cases"]):::cause
    cause_label_not_in_docs --> E_0003
    cause_letter_for_digit(["letter for digit<br/>3 cases"]):::cause
    cause_letter_for_digit --> E_0003
    cause_bare_number_vendor_convention(["bare number vendor convention<br/>5 cases"]):::cause
    cause_bare_number_vendor_convention --> E_0003
    cause_label_equals_gross_amount(["label equals gross amount<br/>1 cases"]):::cause
    cause_label_equals_gross_amount --> E_0004
    cause_label_not_in_documents(["label not in documents<br/>6 cases"]):::cause
    cause_label_not_in_documents --> E_0004
    cause_label_from_superseded_version(["label from superseded version<br/>1 cases"]):::cause
    cause_label_from_superseded_version --> E_0004
    cause_label_not_derivable(["label not derivable<br/>1 cases"]):::cause
    cause_label_not_derivable --> E_0006
    cause_label_not_derivable --> E_0005
    cause_label_swaps_day_and_month(["label swaps day and month<br/>5 cases"]):::cause
    cause_label_swaps_day_and_month --> E_0006
    cause_label_swaps_day_and_month --> E_0005
    cause_terms_override_email_date(["terms override email date<br/>1 cases"]):::cause
    cause_terms_override_email_date --> E_0005
    cause_no_due_date_printed_vendor_default_terms(["no due date printed, vendor default terms<br/>2 cases"]):::cause
    cause_no_due_date_printed_vendor_default_terms --> E_0005
    cause_label_inconsistent_with_documents(["label inconsistent with documents<br/>1 cases"]):::cause
    cause_label_inconsistent_with_documents --> E_0005
    cause_po_only_in_email_missed(["po only in email, missed<br/>1 cases"]):::cause
    cause_po_only_in_email_missed --> E_0008
    cause_label_is_account_number(["label is account number<br/>1 cases"]):::cause
    cause_label_is_account_number --> E_0008
    wrong_candidate{{"wrong_candidate"}}:::etype
    wrong_candidate --> cause_label_is_account_number
    wrong_candidate --> cause_label_swaps_day_and_month
    wrong_candidate --> cause_label_from_superseded_version
    wrong_candidate --> cause_label_equals_gross_amount
    wrong_candidate --> cause_bare_number_vendor_convention
    wrong_candidate --> cause_letter_for_digit
    empty_output{{"empty_output"}}:::etype
    empty_output --> cause_po_only_in_email_missed
    label_not_in_docs{{"label_not_in_docs"}}:::etype
    label_not_in_docs --> cause_label_inconsistent_with_documents
    label_not_in_docs --> cause_no_due_date_printed_vendor_default_terms
    label_not_in_docs --> cause_terms_override_email_date
    label_not_in_docs --> cause_label_swaps_day_and_month
    label_not_in_docs --> cause_label_not_derivable
    label_not_in_docs --> cause_label_not_in_documents
    label_not_in_docs --> cause_letter_for_digit
    label_not_in_docs --> cause_label_not_in_docs
    label_not_in_docs --> cause_stated_terms_conflict_with_label
    label_not_in_docs --> cause_terms_not_derivable
    label_not_in_docs --> cause_terms_derived_from_dates
    label_not_in_docs --> cause_label_contradicts_printed_currency
    label_not_in_docs --> cause_currency_not_printed_inferable_from_number_format_vendor
    label_not_in_docs --> cause_code_only_via_vendor_name
    S_E_0002_1[/"mapping: learn_mapping vendor_name to vendor_cod…"/]:::sol
    E_0002 --> S_E_0002_1
    S_E_0002_2[/"rule: A card rule using the number format, pl…"/]:::sol
    E_0002 --> S_E_0002_2
    S_E_0002_3[/"rule: A card procedure computing days from du…"/]:::sol
    E_0002 --> S_E_0002_3
    S_E_0002_4[/"none: Only 2 cases and nothing in the documen…"/]:::sol
    E_0002 --> S_E_0002_4
    S_E_0002_5[/"none: Only 2 cases, and the documents clearly…"/]:::sol
    E_0002 --> S_E_0002_5
    S_E_0002_6[/"none: One case, a suspect label."/]:::sol
    E_0002 --> S_E_0002_6
    S_E_0003_1[/"keyed rule: Memory rule on Meridian Fasteners GmbH:…"/]:::sol
    E_0003 --> S_E_0003_1
    S_E_0003_2[/"rule: Card step widened to l/I→1, B→8, O→0 in…"/]:::sol
    E_0003 --> S_E_0003_2
    S_E_0003_3[/"none: The four labels are unsupported by the…"/]:::sol
    E_0003 --> S_E_0003_3
    S_E_0004_1[/"none: No bundle change can produce a value ab…"/]:::sol
    E_0004 --> S_E_0004_1
    S_E_0004_2[/"none: One case with swapped labels. A rule wo…"/]:::sol
    E_0004 --> S_E_0004_2
    S_E_0004_3[/"none: Only 2 cells, below the evidence bar. T…"/]:::sol
    E_0004 --> S_E_0004_3
    S_E_0005_1[/"none: Leave alone: no visible feature explain…"/]:::sol
    E_0005 --> S_E_0005_1
    S_E_0005_2[/"none: One case only, so no edit."/]:::sol
    E_0005 --> S_E_0005_2
    S_E_0005_3[/"none: Below the evidence bar of 3 cases. Revi…"/]:::sol
    E_0005 --> S_E_0005_3
    S_E_0005_4[/"none: One case only, so no rule."/]:::sol
    E_0005 --> S_E_0005_4
    S_E_0005_5[/"none: Probably a wrong label, so no edit."/]:::sol
    E_0005 --> S_E_0005_5
    S_E_0006_1[/"none: No edit: a rule would break the correct…"/]:::sol
    E_0006 --> S_E_0006_1
    S_E_0006_2[/"none: Single case (c0044): left alone as a li…"/]:::sol
    E_0006 --> S_E_0006_2
    S_E_0007_1[/"none: An if_silent Brightwater mapping would…"/]:::sol
    E_0007 --> S_E_0007_1
    S_E_0007_2[/"none: Two cases, both marked conflicting, and…"/]:::sol
    E_0007 --> S_E_0007_2
    S_E_0007_3[/"none: One case with a suspect label."/]:::sol
    E_0007 --> S_E_0007_3
    S_E_0008_1[/"none: Only 1 case, and it looks case-specific…"/]:::sol
    E_0008 --> S_E_0008_1
    S_E_0008_2[/"none: The label looks wrong and only 1 case s…"/]:::sol
    E_0008 --> S_E_0008_2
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
    C_0006(("C-0006<br/>senior, opened by the trainer")):::senior
    C_0006 --> E_0008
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

11 items · by kind {'data': 4, 'fixing': 3, 'behaviour': 2, 'extractor': 1, 'generalising': 1} · by status {'unverified': 3, 'candidate': 7, 'retired': 1} · senior operations {'applied': 11, 'rejected by code': 1}.
0 items were opened by the trainer at least once; 3 were cited as used in a proposal; the trainer found 0 false on this problem.

## Cost

| Role | Calls | Cost | Model time |
| --- | --- | --- | --- |
| extractor | 960 | $0.96 | 145 min |
| trainer | 54 | $2.31 | 10 min |
| senior | 29 | $2.18 | 8 min |

Total: $5.45 over 1043 model calls.

## Against the hidden truth (synthetic data only; no agent sees this)

- Planted label problems in training and validation: {'corrupt': 79, 'systematic': 12, 'unseen_key': 5, 'unsupported': 3}.
- Code flagged 86 cells; 65 of them are planted problems (precision 76%, recall 66%; caught by kind {'corrupt': 58, 'systematic': 4, 'unseen_key': 3}).
- Of 61 planted wrong labels in training, the shipped bundle reproduces 0 and answers 58 with the true value instead.
- val: 85.2% against the labels (the most an honest bundle could score is 89.4%: the cells whose label is right and can be reached), 93.5% against the truth (ceiling 97.8%: the cells some document can answer). On cells with nothing planted the bundle scores 94.6%. Mapped code: 1.0 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 30, reproduced by the bundle: 0.
- test: 84.4% against the labels (the most an honest bundle could score is 87.2%: the cells whose label is right and can be reached), 92.4% against the truth (ceiling 95.3%: the cells some document can answer). On cells with nothing planted the bundle scores 96.1%. Mapped code: 0.963 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 29, reproduced by the bundle: 0.
- Suspect labels: the senior checked 9 cells blind and 7 were marked; 7 of those are truly wrong labels.
- Share of all labels that differ from the truth: 8.3%.

Accuracy against the truth on the test split, by planted scenario (cells that some document can answer):

| Scenario | Test cells | Right |
| --- | --- | --- |
| alias | 14 | 78.6% |
| conflict | 6 | 83.3% |
| corrected | 42 | 97.6% |
| keyed | 6 | 50.0% |
| label corrupt | 27 | 100.0% |
| label systematic | 2 | 100.0% |
| locale | 84 | 96.4% |
| missing_doc | 12 | 100.0% |
| ocr | 3 | 100.0% |
| void | 30 | 98.9% |

