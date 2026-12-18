(survey of round 3)
1. asset_tag: post tool that normalises AT-0NNNN to AT-NNNN only when the value matches that pattern. Verify with doc_search on one case first. Order: first, since it is isolated and low-risk.
2. warranty: check crosstab on the key fields and label_profile before any card edit. If the YES/NO pattern holds for a visible key, write a keyed rule. Otherwise leave the labels alone. Order: second, and only after the check.
3. priority: check crosstab of priority against fault_class or downtime before writing a mapping. Order: third.
4. total_cost: candidate sum tool (parts_cost + labour_hours × rate) only after parts_cost and labour_hours are confirmed stable. Order: fourth, low priority.
5. Label-only cluster (site_name, manufacturer, technician_name, fault_class, dates, downtime, parts_cost, follow_up): no bundle edit. Record as suspect labels. Order: none.
