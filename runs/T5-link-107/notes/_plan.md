(survey of round 1)
1. **site_code, fault_code, technician_id** (about 114 of the roughly 160 stable errors). The extractor returns an empty string because these codes are not printed in the documents. Each code follows a visible key at 90–100% consistency: site_name → site_code, fault_class → fault_code (the 82–92% cases are conditional), technician_name → technician_id.
   - Fix: three `learn_mapping` edits with `when="always"`. Also change each card's "return empty" wording so the memory value is used.
   - Do this first, in one move. The mappings depend on the key fields being right, and site_name, fault_class and technician_name already have only 2–5 errors each.
   - Leave the exceptions to the mappings alone (for example c0028's fault_code, which is marked conflicting) unless something visible in the documents explains them.

2. **asset_tag** (20 errors). The extractor copies the printed AT-08428, but the label is AT-8428. Labels hold 43 five-digit and 17 four-digit values, so stripping leading zeros is not a plain rule.
   - Before any fix, check with `doc_search` and `case` whether another visible form, or another document, prints the four-digit tag, and what separates the 17 four-digit cases from the rest.
   - If a visible condition separates them, write a `post` tool or card rule for that condition only. If none does, ask the senior.

3. **priority** (13 errors, mostly empty output). The labels are unexplained, but the work request prints "Response required within N hours". I suspect N maps to P1/P2/P3.
   - Check with `crosstab` or `doc_search` whether N separates the labels. If it does, fix with a card rule or a `pre` tool.

4. **warranty** (10 errors) and **follow_up** (9 errors). The extractor says NO where the label is YES.
   - The manufacturer key is only 75–100% consistent, with several manufacturers mixed, so I would not write a memory entry for it.
   - Look for a visible cue first, such as the service report's remarks, a warranty line, or a repeat visit. Write a card rule if one exists, and ask the senior before leaving either field as wrong labels.

5. **downtime_minutes, labour_hours, parts_cost, total_cost** (3–5 errors each).
   - The document prints downtime in hours, as in "0.75 h", and the label is in minutes. Most cells are already right.
   - The remaining errors are mixed and few per cause. Look for one shared pattern (hours to mi …[truncated]
