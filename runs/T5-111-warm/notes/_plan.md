(survey of round 1)
Group 1, identifier mappings (kind: learn_mapping, first): site_code keyed on site_name (37 errors, all empty answers, label support "mapped") and technician_id keyed on technician_name (39 errors, all empty, "mapped"). Together these are about 76 cells. Both keys are visible in the documents, and technician_name and site_name are already mostly right. Apply only if the crosstabs show that the key determines the label. Check the header/board count mismatch before predicting a number.

Group 2, categorical derivations (kind: learn_mapping or keyed rule, second): fault_code (40 errors, all empty) and priority (22 errors, all empty). Both look like they follow fault_class, which is nearly always right. Use learn_mapping only if the crosstab is consistent. If it is mixed, write a keyed rule for the key that separates the cases, and do not force one mapping across all of them.

Group 3, asset_tag (16 errors, kind: post tool): the extractor writes zero-padded numbers (AT-09120 for AT-9120, AT-06004 for AT-6004). A post tool that strips leading zeros after the prefix, returning input unchanged otherwise, should fix about 8 cells. The one case where a digit differs (c0059) is a reading error. Leave it alone, and check first with doc_search that the unpadded form is the one the label uses.

Group 4, costs (kind: rule, then tool if it holds): labour_hours, parts_cost, total_cost and downtime_minutes are number mismatches or empties. Test whether total_cost equals parts_cost plus labour_hours times a rate, using the labelled cases. If it holds, a post tool to compute it is a better fix than prose. Otherwise, treat these as noise and leave them.

Group 5, warranty and follow_up (kind: rule, after the mappings): warranty has 8 empty outputs where the label is YES or NO and the support is direct, so the card's instruction to find the explicit statement is not being followed. Rewrite that step. The 10 label_not_in_docs cases may be derived from dates. follow_up looks like it depends on priority or fault_class, so check it after Group 2.

Group 6, dates (kind: none until checked): reported_date and completed_date have offsets of -1 to +139 days. Some are day/month swaps and some are plain errors. Check whether the label is the date that appears in the docs before writing any rule.

Leave alone (one-offs or label noise): work_order_number (4 cases with differe …[truncated]
