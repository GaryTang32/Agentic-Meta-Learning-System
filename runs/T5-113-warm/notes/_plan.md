(survey of round 1)
Provisional. Revise after the crosstab and error results return.
1. Mapping group (site_code ← site_name, technician_id ← technician_name, fault_code ← fault_class): learn_mapping, when="always", if the crosstabs show each key determines its code. Do first, since these are the largest error counts.
2. Format (asset_tag): post tool that strips extra leading zeros from the digits, tested on AT-09390 → AT-9390 and on a value it must leave alone. Independent of the others.
3. Warranty: a keyed rule or mapping if manufacturer or asset tag separates YES from NO. Otherwise ask the senior.
4. total_cost: a computed value from parts_cost and labour_hours. Only after labour_hours and parts_cost are checked. Order: last.
5. Priority, reported_date, completed_date, downtime_minutes, fault_class, technician_name, manufacturer, site_name: no edit until the crosstab and error results are read. Ask the senior before proposing no edit or treating any cause as wrong labels across three or more cases.
doubt: the board and the brief disagree on error counts (e.g. reported_date 2/40 on the board, 60/60 in the brief), so I do not yet know which counts the gate will use.
