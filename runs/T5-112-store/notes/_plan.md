(survey of round 1)
1. site_code ← site_name: shared cause, the label is a per-site code. Kind: learn_mapping (when always). Expect about 30 of the 40 wrong training cells. Unseen sites stay empty. Order: first, since it is the most consistent key.
2. technician_id ← technician_name: shared cause, the label is a per-technician ID. Kind: learn_mapping (when always). Expect about 30 of 36. Order: second, independent of group 1, so it can be run alongside it.
3. fault_code ← fault_class: shared cause, the label is a per-class code. Kind: learn_mapping (when always). Expect about 28 of 37. Order: third, independent of groups 1 and 2.
4. priority ← printed "Priority:" word: candidate cause, the P-code follows the printed word. Not yet checked. Next step: confirm the word-to-code agreement across the cases where both appear. Only then propose a mapping. No edit this step.
5. asset_tag: open. Candidate cause, short-form tags concentrate at Inverloch and Corran Bay. Next step: run the senior's split of the short-form cases by visible field. Propose a fix only if one field holds at least 9 of the 10 cases. Otherwise leave it as wrong labels, with the senior's sign-off. No edit this step.
6. reported_date: leave alone. Labels are suspect (senior agreed).
7. Other fields (warranty, follow_up, labour_hours, total_cost, parts_cost, downtime_minutes, manufacturer, technician_name, completed_date, work_order_number, fault_class): not examined this step. Revisit after groups 1–3 are measured, since they have few errors each.
