(survey of round 2)
1. **asset_tag** (11 stable errors). The cases shown are mostly a padding difference: "AT-2397" vs the extractor's "AT-02397", plus some different values (c0035, c0062, c0065). The labels mix 4-digit and 5-digit forms, so the form may depend on a visible key such as site, manufacturer, or the document layout. Next: run `label_profile` and `crosstab shapes=true` against site_code and site_name. If a key separates the padding, write a keyed format rule or a post tool that strips padding for that key only. If nothing separates it, leave it as unlearnable. Do this first, because it has the most errors and the clearest mechanism.

2. **warranty** (8 stable errors) and **follow_up** (7 of 8 errors are "label_not_in_docs", all YES where the extractor said NO). These look like one cause: the extractor defaults to NO and the label is derived from something visible. Next: run `crosstab` of warranty and follow_up against priority, fault_class, the cost fields, and each always-printed field, and record the best consistency. I will also open two transcripts per field. If a derived rule holds, use a `learn_mapping` or a card step list; if not, ask the senior before leaving it alone, since 3 or more cases are involved. Do this second. c0012 for follow_up is direct-supported, so I will check that transcript for a misread line.

3. **priority** (4 errors) and **site_code** (5 errors). Most of these are empty_answer, where the extractor returned nothing for a label that exists (priority c0065, c0079, c0090; site_code c0041, c0058, c0112). Next: open two transcripts per field to see whether the line is missing from the documents or was missed by the extractor. If it was missed, change the card's `where_to_look` and `when_not_found`. If the value is derived from a visible key, add a memory mapping; site_code S-5433 recurs across three cases, so a site_name-to-site_code mapping may cover it. Do this third.

4. **Labels marked conflicting or unsupported** (the field set is below). I will leave these alone and ask the senior once, as a single batch, before closing them. Each has 2 to 6 stable errors and I see no visible key:
   - work_order_number
   - site_name
   - manufacturer
   - fault_class
   - fault_code
   - technician_name
   - technician_id
   - the cost fields
   - labour_hours
   - downtime_minutes

   Checks before the senior question: `crosstab` each  …[truncated]
