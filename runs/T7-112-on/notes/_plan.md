(survey of round 7)
1. **Closed (no action):** site_code and priority. Senior checked both (C-0007, C-0002).
2. **One-offs (no action):** fault_class (c0001) and parts_cost (c0095). Each is a single case in a different field, and together 2 cells is below the 3.6-cell gate threshold.
3. **Warranty + follow_up (YES/NO flips), shared cause suspected: wrong labels or an undocumented default.** Awaiting the senior's answer. If it agrees, leave both alone. If not, run crosstab with only_unexplained, then test one if_silent mapping on both fields together.
4. **total_cost (1-cent differences in c0004, c0020):** check with transcript whether the label is a rounding convention or a sum of parts_cost and labour. Do not write a rule until a third case shows the same pattern.
5. **Dates, IDs, labour_hours, technician fields, fault_code:** label-conflict cases with no pooled cause. Record and leave alone. Ask the senior before leaving each as wrong labels, as the rules require.
6. **Expected gain across all groups:** 0 to 2 cells. No edit is proposed for any field with errors until the senior answers on step 3.
