# Run report: `T-102-warm`

Problem `workorders` · backend `claude-cli` · extractor `haiku`, trainer `sonnet`, senior `opus` · knowledge base `on` · flow `full` (moves chosen by the trainer, asking the senior on).

Built by `amls report` from the workspace records.

## Accuracy by sealed bundle

| Bundle | Round | Training raw | Training clean | Validation raw | Validation clean | Coverage | Cells that flipped | Spent so far |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v000 | 0 | 49.4% | 49.5% | 48.0% | 48.4% | 99.6% | 15 | $0.26 |
| v002 | 1 | 83.3% | 87.7% | 80.9% | 85.5% | 94.9% | 11 | $1.14 |
| v004 | 2 | 90.5% | 95.7% | 89.1% | 94.7% | 94.3% | 11 | $3.32 |
| v005 | 3 | 92.4% | 98.1% | 90.3% | 96.5% | 93.8% | 5 | $8.60 |
| v005 | 4 | 92.4% | 98.1% | 90.3% | 96.5% | 93.8% | 5 | $8.95 |

Locked test split, used 1 time(s): shipped bundle `v005` scores **90.1%** raw; the empty bundle scores 49.4%.

## Round 0

- Noise floor: 15 of 1080 training cells flipped between two runs of the same bundle.
- Label audit: 54.6% of training labels have a path from the documents found by code ({'direct': 472, 'mapped': 58, 'normalised': 60, 'unexplained': 490}).

## Experiments

| ID | Round | Step | Target | KB | Fix types | Predicted fixed | Measured fixed / broken | Gain | Threshold | Verdict | Why |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E-0001 | 1 | bootstrap | all fields | on | rule | 100 | 199 / 0 | +204.0 | 5.5 | accepted |  |
| E-0002 | 1 | fix | fault_code, priority, technician_id | on | mapping, rule | 90 | 159 / 0 | +161.0 | 2.0 | accepted |  |
| E-0003 | 2 | fix | site_code | on | mapping, rule | 56 | 57 / 0 | +57.0 | 2.0 | accepted |  |
| E-0004 | 2 | fix | warranty, asset_tag | on | memory, rule, tool | 14 | 37 / 17 | +20.0 | 2.0 | accepted | after asking the senior (C-0001) |
| E-0005 | 3 | fix | asset_tag | on | rule, tool | 11 | 17 / 0 | +18.5 | 3.2 | accepted after repair | after asking the senior (C-0002) · first try gained +17.0 and damaged parts_cost -2.0, total_cost -3.5; repair: accepted after repair |
| E-0006 | 3 | fix | technician_id | on | - | 0 | - | - | - | no_change | after asking the senior (C-0003) · the trainer proposed no edits |

Totals: {"total": 6, "accepted": 5, "no_change": 1}. Repair turns: 1 offered, 1 accepted afterwards. Rethinks after a failure: 0 required, 0 written, 0 of the proposals that followed passed the gate. Skills the trainer loaded for itself: none. Mean of predicted minus measured fixes: -39.6 cells over 5 scored predictions.

## The trainer's moves

| Round | Step | Move | Fields | Chosen by | Why |
| --- | --- | --- | --- | --- | --- |
| 1 | 0 | bootstrap | - | code | the bundle is empty |
| 1 | 1 | fix | fault_code, priority, technician_id | trainer | All three are wrong in every cell (40 of 40) and the labels are not found in the documents, so they look like codes that map from a visible  |
| 2 | 0 | fix | site_code | trainer | Every site_code cell is wrong (38 of 38 clean cells) and the hint is label_not_in_docs. That points to a code that maps from site_name, whic |
| 2 | 1 | fix | warranty, asset_tag | trainer | These two fields hold most of the remaining stable errors (warranty 19, asset_tag 17). Both are mostly `label_not_in_docs`, and warranty als |
| 3 | 0 | fix | asset_tag | trainer | Asset_tag has the most stable errors (16 of 40, 13 of them reading errors), and E-0004 broke 17 cells, so following the senior's coaching th |
| 3 | 1 | fix | technician_id | trainer | technician_id has the most stable errors left (6, against 3 for asset_tag). A single field keeps one cause per move. I will write the notes  |
| 4 | 0 | stop | - | trainer | Every remaining error is either a one-off or labelled label_not_in_docs, with 3 or fewer stable errors in each field. That is under the evid |

0 of 7 moves were overruled by code.

## Consultations with the senior

| ID | Round | During | Topic | Rounds | Closed by | Cost | Proposal that followed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C-0001 | 2 | fixing warranty, asset_tag (round 2) | asset_tag zero-strip and unexplained labels | 1 | the trainer's step ending | $0.37 | E-0004 accepted |
| C-0002 | 3 | fixing asset_tag (round 3) | site_name as guard for zero-stripping | 1 | the trainer's step ending | $0.12 | E-0005 accepted |
| C-0003 | 3 | fixing technician_id (round 3) | leave same-name-different-id as label noise | 1 | the trainer's step ending | $0.18 | E-0006 no_change |

3 proposals followed a consultation; 2 of them passed the gate. Code removed 0 edit block(s) the senior wrote. Total cost of consultations: $0.67.

## The learning method

- **Notes.** 89 notes, one per error cell: by suggested fix {'mapping': 54, 'none': 10, 'rule': 1, 'tool': 21, 'memory': 3}; now {'resolved': 76, 'open': 13}. Code dropped 0 edit(s) whose notes came from too few cases.
- **Test runs.** 2 small-sample test(s): {'code': 2}.
- **Code's check before the full run.** 3 proposal(s) checked; 2 had a problem (lint 1, evidence bar 0, a field broken on the small test 1) and the trainer had one turn to revise; 1 of those were then accepted by the gate.
- **Extraction plan.** The shipped bundle fills the fields in 1 model call(s) per case.
- **Lessons.** By author and status: {'trainer: candidate': 3, 'senior: candidate': 5, 'trainer: retired': 1}.
- **The senior.** Consultations opened by {'the trainer': 3}; 3 began with its own blind diagnosis; 3 ended with a direction; code escalated 0 time(s), 0 of them without waiting for the trainer to choose the field.

| Consultation | The senior's prediction | Experiment that followed | Verdict | Gain |
| --- | --- | --- | --- | --- |
| C-0001 | The layout header or the date format separates the two groups with at most 1 exception. A rule guarded on it fixes 12 of | E-0004 | accepted | 20.0 |
| C-0002 | I expect "label = print" in 36 or more of the 40 cases. I expect removing the tool to fix 11 to 13 of the 13 reading err | E-0005 | accepted | 18.5 |
| C-0003 | Tariq Haddad → T-421: 3 fixed, 0 broken. Second-name search: 0 of 2 cases show a cue (60% confidence). | E-0006 | no_change | None |

Coaching notes now in the trainer's brief: Before planning a mapping or memory value, read the key's agreement from a code-run crosstab over all training cases. A count from the cases you opened misled you in E-0006. · When choosing the condition for a partial transformation, crosstab label shape against every candidate key and pick the winner. Do not take the first correlation you notice. · When every minority label of a mapped field is another key's majority value, record the field as at its ceiling and move to the next field in the same step.

## Asking in place of guessing

Every fix proposal states its doubt, or none. Two decisions go to the senior whatever it states: proposing no edit, and leaving alone a cause that enough cases show. Of 5 fix proposals, 2 stated a doubt and 2 made such a decision; 3 needed the senior in all. 3 of those went to the senior, 2 only after code sent the answer back; 0 could not be asked because the round's allowance was used up. 2 proposal(s) were submitted with a doubt still open. Fields left as they are after the senior checked: technician_id.
3 consultation(s), rounds in each: [1, 1, 1] (limit 3); the longest message was 1992 characters.

## Patterns behind the errors

Every note of the run, counted by code by how the extractor's answer differs from the label. A pattern is the general form; the instances are what was seen. In this run the trainer was shown these rows before each fix and told to write the fix for the pattern, to count several instances together, and to leave a cause that fewer than 2 open cases show.

| Field | Pattern | Cases | Instances seen | Turned right | Still open | Reading of what is open |
| --- | --- | --- | --- | --- | --- | --- |
| asset_tag | another_value | 24 | - | 21 | 3 | left as labels in doubt |
| technician_id | empty_answer | 16 | - | 11 | 5 | open: 3 cases a fix could turn right |
| fault_code | empty_answer | 12 | - | 12 | 0 | all turned right |
| priority | empty_answer | 12 | - | 10 | 2 | left as labels in doubt |
| site_code | empty_answer | 12 | - | 12 | 0 | all turned right |
| warranty | empty_answer | 12 | - | 10 | 2 | left as labels in doubt |
| technician_id | characters_differ | 1 | 0→7 ×1, 6→1 ×1 | 0 | 1 | left as labels in doubt |

## The journey graph

326 nodes and 865 relationships (LadybugDB 0.15.3), rebuilt from the records. The trainer wrote 5 journey entries: 34 solutions and 10 rival explanations, across 32 named causes, with 0 link(s) between causes. Reads of the graph by the trainer during the run: {'shown': 4}.

Error type against kind of fix, as the graph holds it for this run (a proposal with two kinds counts for both):

| Error type | Kind of fix | Tried | Accepted | Mean gain of the accepted |
| --- | --- | --- | --- | --- |
| empty_output | rule | 1 | 1 | +20.0 |
| empty_output | tool | 1 | 1 | +20.0 |
| empty_output | memory | 1 | 1 | +20.0 |
| label_not_in_docs | rule | 4 | 4 | +64.1 |
| label_not_in_docs | tool | 2 | 2 | +19.2 |
| label_not_in_docs | mapping | 2 | 2 | +109.0 |
| label_not_in_docs | memory | 1 | 1 | +20.0 |
| label_not_in_docs | no edit proposed | 1 | 0 |  |
| reading | rule | 1 | 1 | +18.5 |
| reading | tool | 1 | 1 | +18.5 |
| wrong_candidate | rule | 1 | 1 | +20.0 |
| wrong_candidate | tool | 1 | 1 | +20.0 |
| wrong_candidate | memory | 1 | 1 | +20.0 |

The journey as a graph: error types, the causes named under them, the experiments that addressed each cause, the solutions proposed, consultations and the bundle versions produced.

```mermaid
flowchart LR
    E_0001["E-0001 · bootstrap<br/>accepted +204.0"]:::ok
    E_0002["E-0002 · fix<br/>accepted +161.0"]:::ok
    E_0003["E-0003 · fix<br/>accepted +57.0"]:::ok
    E_0004["E-0004 · fix<br/>accepted +20.0"]:::ok
    E_0005["E-0005 · fix<br/>accepted +18.5"]:::ok
    E_0006["E-0006 · fix<br/>no_change "]:::no
    invoices_medium_E_0001["invoices-medium/E-0001 · bootstrap<br/>accepted +249.0"]:::ok
    invoices_medium_E_0002["invoices-medium/E-0002 · fix<br/>accepted +64.0"]:::ok
    invoices_medium_E_0003["invoices-medium/E-0003 · fix<br/>accepted +7.0"]:::ok
    invoices_medium_E_0004["invoices-medium/E-0004 · fix<br/>rejected +3.0"]:::no
    invoices_medium_E_0005["invoices-medium/E-0005 · fix<br/>no_change "]:::no
    invoices_medium_E_0006["invoices-medium/E-0006 · fix<br/>no_change "]:::no
    invoices_medium_E_0007["invoices-medium/E-0007 · fix<br/>no_change "]:::no
    quotes_E_0001["quotes/E-0001 · bootstrap<br/>accepted +173.5"]:::ok
    cause_code_derived_from_fault_description(["code derived from fault description<br/>12 cases"]):::cause
    cause_code_derived_from_fault_description --> E_0002
    cause_response_hours_map_to_code(["response hours map to code<br/>6 cases"]):::cause
    cause_response_hours_map_to_code --> E_0002
    cause_priority_word_maps_to_code(["priority word maps to code<br/>5 cases"]):::cause
    cause_priority_word_maps_to_code --> E_0002
    cause_id_mapped_from_technician_name(["id mapped from technician name<br/>14 cases"]):::cause
    cause_id_mapped_from_technician_name --> E_0006
    cause_id_mapped_from_technician_name --> E_0002
    cause_same_name_different_id(["same name, different id<br/>3 cases"]):::cause
    cause_same_name_different_id --> E_0006
    cause_site_code_not_printed_maps_from_site_name(["site code not printed, maps from site name<br/>6 cases"]):::cause
    cause_site_code_not_printed_maps_from_site_name --> E_0003
    cause_maps_from_site_name(["maps from site name<br/>6 cases"]):::cause
    cause_maps_from_site_name --> E_0003
    cause_warranty_not_stated_default_no(["warranty not stated, default no<br/>7 cases"]):::cause
    cause_warranty_not_stated_default_no --> E_0004
    cause_warranty_not_stated_label_from_manufacturer(["warranty not stated, label from manufacturer<br/>3 cases"]):::cause
    cause_warranty_not_stated_label_from_manufacturer --> E_0004
    cause_warranty_not_stated_off_majority_yes(["warranty not stated, off-majority yes<br/>2 cases"]):::cause
    cause_warranty_not_stated_off_majority_yes --> E_0004
    cause_leading_zeros_kept(["leading zeros kept<br/>15 cases"]):::cause
    cause_leading_zeros_kept --> E_0005
    cause_leading_zeros_kept --> E_0004
    cause_label_not_in_documents(["label not in documents<br/>3 cases"]):::cause
    cause_label_not_in_documents --> E_0005
    cause_label_not_in_documents --> E_0004
    cause_tool_strips_zeros_on_wrong_layout(["tool strips zeros on wrong layout<br/>6 cases"]):::cause
    cause_tool_strips_zeros_on_wrong_layout --> E_0005
    invoices_medium_cause_vendor_code_not_printed_follows_vendor_name(["vendor code not printed, follows vendor name<br/>6 cases"]):::cause
    invoices_medium_cause_vendor_code_not_printed_follows_vendor_name --> invoices_medium_E_0002
    invoices_medium_cause_follows_vendor_name(["follows vendor name<br/>6 cases"]):::cause
    invoices_medium_cause_follows_vendor_name --> invoices_medium_E_0002
    invoices_medium_cause_terms_derived_from_dates(["terms derived from dates<br/>7 cases"]):::cause
    invoices_medium_cause_terms_derived_from_dates --> invoices_medium_E_0002
    invoices_medium_cause_terms_with_no_date_or_text_evidence(["terms with no date or text evidence<br/>3 cases"]):::cause
    invoices_medium_cause_terms_with_no_date_or_text_evidence --> invoices_medium_E_0007
    invoices_medium_cause_terms_with_no_date_or_text_evidence --> invoices_medium_E_0002
    invoices_medium_cause_printed_terms_disagree_with_label(["printed terms disagree with label<br/>2 cases"]):::cause
    invoices_medium_cause_printed_terms_disagree_with_label --> invoices_medium_E_0007
    invoices_medium_cause_printed_terms_disagree_with_label --> invoices_medium_E_0002
    invoices_medium_cause_label_not_in_documents(["label not in documents<br/>6 cases"]):::cause
    invoices_medium_cause_label_not_in_documents --> invoices_medium_E_0003
    invoices_medium_cause_prefix_dropped_in_label(["prefix dropped in label<br/>7 cases"]):::cause
    invoices_medium_cause_prefix_dropped_in_label --> invoices_medium_E_0003
    invoices_medium_cause_label_not_derivable(["label not derivable<br/>1 cases"]):::cause
    invoices_medium_cause_label_not_derivable --> invoices_medium_E_0006
    invoices_medium_cause_label_not_derivable --> invoices_medium_E_0004
    invoices_medium_cause_label_day_month_swapped(["label day/month swapped<br/>5 cases"]):::cause
    invoices_medium_cause_label_day_month_swapped --> invoices_medium_E_0006
    invoices_medium_cause_label_day_month_swapped --> invoices_medium_E_0004
    invoices_medium_cause_email_due_date_conflicts_with_terms(["email due date conflicts with terms<br/>1 cases"]):::cause
    invoices_medium_cause_email_due_date_conflicts_with_terms --> invoices_medium_E_0004
    invoices_medium_cause_no_due_date_or_terms_printed_default_60_days(["no due date or terms printed, default 60 days<br/>2 cases"]):::cause
    invoices_medium_cause_no_due_date_or_terms_printed_default_60_days --> invoices_medium_E_0004
    invoices_medium_cause_label_not_derivable_from_documents(["label not derivable from documents<br/>6 cases"]):::cause
    invoices_medium_cause_label_not_derivable_from_documents --> invoices_medium_E_0005
    invoices_medium_cause_label_not_derivable_from_documents --> invoices_medium_E_0004
    invoices_medium_cause_label_taken_from_superseded_document(["label taken from superseded document<br/>2 cases"]):::cause
    invoices_medium_cause_label_taken_from_superseded_document --> invoices_medium_E_0005
    invoices_medium_cause_vendor_name_printed_in_short_form_memory_key_not_matched(["vendor name printed in short form, memory key…<br/>2 cases"]):::cause
    invoices_medium_cause_vendor_name_printed_in_short_form_memory_key_not_matched --> invoices_medium_E_0007
    invoices_medium_cause_due_date_derived_from_invoice_date_plus_days(["due date derived from invoice date plus days<br/>0 cases"]):::cause
    invoices_medium_cause_due_date_derived_from_invoice_date_plus_days --> invoices_medium_E_0004
    invoices_medium_cause_net_gross_label_swap(["net gross label swap<br/>0 cases"]):::cause
    invoices_medium_cause_net_gross_label_swap --> invoices_medium_E_0005
    wrong_candidate{{"wrong_candidate"}}:::etype
    wrong_candidate --> invoices_medium_cause_net_gross_label_swap
    wrong_candidate --> invoices_medium_cause_label_taken_from_superseded_document
    wrong_candidate --> invoices_medium_cause_label_day_month_swapped
    wrong_candidate --> invoices_medium_cause_prefix_dropped_in_label
    reading{{"reading"}}:::etype
    reading --> cause_tool_strips_zeros_on_wrong_layout
    reading --> cause_leading_zeros_kept
    empty_output{{"empty_output"}}:::etype
    empty_output --> cause_warranty_not_stated_default_no
    label_not_in_docs{{"label_not_in_docs"}}:::etype
    label_not_in_docs --> invoices_medium_cause_due_date_derived_from_invoice_date_plus_days
    label_not_in_docs --> invoices_medium_cause_vendor_name_printed_in_short_form_memory_key_not_matched
    label_not_in_docs --> invoices_medium_cause_label_not_derivable_from_documents
    label_not_in_docs --> invoices_medium_cause_no_due_date_or_terms_printed_default_60_days
    label_not_in_docs --> invoices_medium_cause_email_due_date_conflicts_with_terms
    label_not_in_docs --> invoices_medium_cause_label_day_month_swapped
    label_not_in_docs --> invoices_medium_cause_label_not_derivable
    label_not_in_docs --> invoices_medium_cause_label_not_in_documents
    label_not_in_docs --> invoices_medium_cause_printed_terms_disagree_with_label
    label_not_in_docs --> invoices_medium_cause_terms_with_no_date_or_text_evidence
    label_not_in_docs --> invoices_medium_cause_terms_derived_from_dates
    label_not_in_docs --> invoices_medium_cause_follows_vendor_name
    label_not_in_docs --> invoices_medium_cause_vendor_code_not_printed_follows_vendor_name
    label_not_in_docs --> cause_label_not_in_documents
    label_not_in_docs --> cause_leading_zeros_kept
    label_not_in_docs --> cause_warranty_not_stated_off_majority_yes
    label_not_in_docs --> cause_warranty_not_stated_label_from_manufacturer
    label_not_in_docs --> cause_warranty_not_stated_default_no
    label_not_in_docs --> cause_maps_from_site_name
    label_not_in_docs --> cause_site_code_not_printed_maps_from_site_name
    label_not_in_docs --> cause_same_name_different_id
    label_not_in_docs --> cause_id_mapped_from_technician_name
    label_not_in_docs --> cause_priority_word_maps_to_code
    label_not_in_docs --> cause_response_hours_map_to_code
    label_not_in_docs --> cause_code_derived_from_fault_description
    S_E_0002_1[/"mapping: learn_mapping keyed on fault_class, plu…"/]:::sol
    E_0002 --> S_E_0002_1
    S_E_0002_2[/"mapping: learn_mapping keyed on technician_name,…"/]:::sol
    E_0002 --> S_E_0002_2
    S_E_0002_3[/"rule: Numbered card procedure: hours → P-code."/]:::sol
    E_0002 --> S_E_0002_3
    S_E_0002_4[/"rule: Fallback in the same card: Urgent → P1,…"/]:::sol
    E_0002 --> S_E_0002_4
    S_E_0003_1[/"mapping: learn_mapping site_name to site_code, w…"/]:::sol
    E_0003 --> S_E_0003_1
    S_E_0004_1[/"tool: A pre tool that writes the zero-strippe…"/]:::sol
    E_0004 --> S_E_0004_1
    S_E_0004_2[/"none: Three different one-offs. Nothing visib…"/]:::sol
    E_0004 --> S_E_0004_2
    S_E_0004_3[/"rule: A card default of NO when the documents…"/]:::sol
    E_0004 --> S_E_0004_3
    S_E_0004_4[/"memory: if_silent memory values for Vossloh-Ker…"/]:::sol
    E_0004 --> S_E_0004_4
    S_E_0004_5[/"none: Likely noisy labels. Two cases, with no…"/]:::sol
    E_0004 --> S_E_0004_5
    S_E_0005_1[/"tool: The pre tool fires only when Juniper La…"/]:::sol
    E_0005 --> S_E_0005_1
    S_E_0005_2[/"tool: Same edit as above; the 12 cases are co…"/]:::sol
    E_0005 --> S_E_0005_2
    S_E_0005_3[/"none: Three labels cannot be derived from the…"/]:::sol
    E_0005 --> S_E_0005_3
    S_E_0006_1[/"none: No memory entry. The agreement bar is n…"/]:::sol
    E_0006 --> S_E_0006_1
    S_E_0006_2[/"none: Left as probable label noise after the…"/]:::sol
    E_0006 --> S_E_0006_2
    invoices_medium_S_E_0002_1[/"mapping: learn_mapping from vendor_name to vendo…"/]:::sol
    invoices_medium_E_0002 --> invoices_medium_S_E_0002_1
    invoices_medium_S_E_0002_2[/"mapping: Covered by the same mapping."/]:::sol
    invoices_medium_E_0002 --> invoices_medium_S_E_0002_2
    invoices_medium_S_E_0002_3[/"rule: Numbered procedure in the card: day gap…"/]:::sol
    invoices_medium_E_0002 --> invoices_medium_S_E_0002_3
    invoices_medium_S_E_0002_4[/"none: The documents do not support the labels…"/]:::sol
    invoices_medium_E_0002 --> invoices_medium_S_E_0002_4
    invoices_medium_S_E_0002_5[/"none: The extractor agrees with every visible…"/]:::sol
    invoices_medium_E_0002 --> invoices_medium_S_E_0002_5
    invoices_medium_S_E_0003_1[/"keyed rule: Memory rule for Meridian Fasteners GmbH…"/]:::sol
    invoices_medium_E_0003 --> invoices_medium_S_E_0003_1
    invoices_medium_S_E_0003_2[/"none: Four cases show it. No label can be der…"/]:::sol
    invoices_medium_E_0003 --> invoices_medium_S_E_0003_2
    invoices_medium_S_E_0004_1[/"none: Left alone. The swaps contradict the do…"/]:::sol
    invoices_medium_E_0004 --> invoices_medium_S_E_0004_1
    invoices_medium_S_E_0004_2[/"none: A one-off with a suspect label."/]:::sol
    invoices_medium_E_0004 --> invoices_medium_S_E_0004_2
    invoices_medium_S_E_0004_3[/"rule: An ordered card procedure: printed due…"/]:::sol
    invoices_medium_E_0004 --> invoices_medium_S_E_0004_3
    invoices_medium_S_E_0004_4[/"none: A one-off with a suspect label."/]:::sol
    invoices_medium_E_0004 --> invoices_medium_S_E_0004_4
    invoices_medium_S_E_0005_1[/"none: No rule. The labels cannot be derived f…"/]:::sol
    invoices_medium_E_0005 --> invoices_medium_S_E_0005_1
    invoices_medium_S_E_0005_2[/"none: No rule. Two cases that conflict with t…"/]:::sol
    invoices_medium_E_0005 --> invoices_medium_S_E_0005_2
    invoices_medium_S_E_0005_3[/"none: One case only, so it is left alone."/]:::sol
    invoices_medium_E_0005 --> invoices_medium_S_E_0005_3
    invoices_medium_S_E_0006_1[/"none: Left alone as copied label noise. The r…"/]:::sol
    invoices_medium_E_0006 --> invoices_medium_S_E_0006_1
    invoices_medium_S_E_0006_2[/"none: A one-off with an underivable label. No…"/]:::sol
    invoices_medium_E_0006 --> invoices_medium_S_E_0006_2
    invoices_medium_S_E_0007_1[/"none: Only about 3 cells are reachable, below…"/]:::sol
    invoices_medium_E_0007 --> invoices_medium_S_E_0007_1
    invoices_medium_S_E_0007_2[/"none: The labels are unsupported and the Brig…"/]:::sol
    invoices_medium_E_0007 --> invoices_medium_S_E_0007_2
    invoices_medium_S_E_0007_3[/"none: Every visible source agrees with the ex…"/]:::sol
    invoices_medium_E_0007 --> invoices_medium_S_E_0007_3
    C_0001(("C-0001<br/>senior, opened by the trainer")):::senior
    C_0001 --> E_0004
    C_0002(("C-0002<br/>senior, opened by the trainer")):::senior
    C_0002 --> E_0005
    C_0003(("C-0003<br/>senior, opened by the trainer")):::senior
    C_0003 --> E_0006
    v001[("v001")]:::bundle
    E_0001 --> v001
    v002[("v002")]:::bundle
    E_0002 --> v002
    v003[("v003")]:::bundle
    E_0003 --> v003
    v004[("v004")]:::bundle
    E_0004 --> v004
    v005[("v005")]:::bundle
    E_0005 --> v005
    classDef ok fill:#d8f5e9,stroke:#00b894,color:#191919
    classDef no fill:#f3f3f3,stroke:#9a9a9a,color:#191919
    classDef cause fill:#e3effd,stroke:#257de0,color:#191919
    classDef etype fill:#fff3d6,stroke:#f2a600,color:#191919
    classDef sol fill:#fde8de,stroke:#f47230,color:#191919
    classDef senior fill:#fbe6ef,stroke:#ee7fac,color:#191919
    classDef bundle fill:#ffffff,stroke:#666666,color:#191919
```

## Knowledge base

20 items · by kind {'data': 7, 'fixing': 8, 'behaviour': 3, 'generalising': 1, 'extractor': 1} · by status {'candidate': 11, 'proven': 1, 'unverified': 7, 'retired': 1} · senior operations {'applied': 18, 'rejected by code': 2}.
0 items were opened by the trainer at least once; 8 were cited as used in a proposal; the trainer found 1 false on this problem (K-0016).

## Cost

| Role | Calls | Cost | Model time |
| --- | --- | --- | --- |
| extractor | 1380 | $1.68 | 242 min |
| trainer | 47 | $2.27 | 9 min |
| senior | 19 | $5.21 | 19 min |

Total: $9.17 over 1446 model calls.

## Against the hidden truth (synthetic data only; no agent sees this)

- Planted label problems in training and validation: {'corrupt': 85, 'missing_doc': 30, 'unseen_key': 3}.
- Code flagged 100 cells; 93 of them are planted problems (precision 93%, recall 79%; caught by kind {'corrupt': 70, 'missing_doc': 20, 'unseen_key': 3}).
- Of 55 planted wrong labels in training, the shipped bundle reproduces 0 and answers 53 with the true value instead.
- val: 90.3% against the labels (the most an honest bundle could score is 91.7%: the cells whose label is right and can be reached), 95.9% against the truth (ceiling 97.2%: the cells some document can answer). On cells with nothing planted the bundle scores 98.3%. Mapped code: 1.0 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 30, reproduced by the bundle: 0.
- test: 90.1% against the labels (the most an honest bundle could score is 91.5%: the cells whose label is right and can be reached), 95.9% against the truth (ceiling 97.2%: the cells some document can answer). On cells with nothing planted the bundle scores 98.3%. Mapped code: 1.0 on seen keys, 0.0 on unseen keys. Wrong labels in this split: 31, reproduced by the bundle: 0.
- Suspect labels: the senior checked 10 cells blind and 5 were marked; 5 of those are truly wrong labels.
- Share of all labels that differ from the truth: 5.4%.

Accuracy against the truth on the test split, by planted scenario (cells that some document can answer):

| Scenario | Test cells | Right |
| --- | --- | --- |
| conflict | 6 | 100.0% |
| downtime in hours | 13 | 100.0% |
| draft | 15 | 100.0% |
| estimate differs from actual | 17 | 100.0% |
| follow-up from the remark | 16 | 97.9% |
| hours as colon | 8 | 100.0% |
| hours as decimal | 7 | 100.0% |
| hours as h_min | 13 | 100.0% |
| keyed | 5 | 100.0% |
| label corrupt | 31 | 100.0% |
| locale | 48 | 100.0% |
| parts cost not printed | 16 | 100.0% |
| planned differs from actual | 14 | 100.0% |
| priority from response time | 12 | 97.2% |
| report missing | 24 | 98.6% |
| total not printed | 13 | 97.4% |
| warranty not printed | 18 | 87.0% |

