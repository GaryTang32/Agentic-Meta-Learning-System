(survey of round 1)
1. **vendor_name and vendor_code (do first).** The name errors are all `label_not_in_docs`, and the extractor picks the wrong party or an abbreviated form (e.g. "KESTREL HYDR. INC." against "Kestrel Hydraulics Inc"). I suspect a canonical name that is printed in several forms, or a choice between vendor, bill-to and remit-to. Fix: first read the docs to find which candidate is correct. Then add a `pre` tool that writes the standard name and code, and use `learn_mapping` between name and code, which E-0002 already showed works. Everything keyed on vendor depends on this being right.

2. **payment_terms, currency, po_number, total_quantity (after step 1).** These are mostly empty outputs with labels the documents don't state. If `crosstab` against vendor_code or vendor_name shows consistent labels, use `learn_mapping` (`always` for terms and currency, `if_silent` for po_number). If a currency symbol or terms text is printed, give the card a step-by-step procedure instead. For total_quantity, check whether summing the line quantities, rather than reading a printed total, matches the labels. Where the labels are inconsistent per key, treat them as unfixable and leave them.

3. **invoice_date and due_date (after step 2).**
   - invoice_date: the day and month are swapped in about 5 of 13 errors (c0007, c0009, c0012, c0045, c0048). Check whether the format is ambiguous or follows a visible cue such as the vendor or the separator. If so, add a `post` or `pre` tool that parses dates deterministically.
   - due_date: probably invoice_date plus the terms days, so compute it with a tool once the terms are right. Run this after invoice_date and payment_terms.

4. **invoice_number (independent).**
   - The extractor adds an "INV-" prefix where 5 labels have none (c0013, c0016, c0022, c0029, c0042). Check for a visible cue, such as the label text next to the number, that decides when the prefix is kept.
   - It also confuses letters and digits (`203S3`, `2O728`), which a `post` tool can fix: in the digit positions, map O→0 and S→5.
   - c0045 (label 21230, extractor 20587) is probably a suspect label or a different candidate, so leave it.

5. **net_amount, tax_amount, gross_amount (independent).** The `wrong_candidate` cells are normalised mismatches, which suggests the extractor picks the wrong total line (e.g. a subtotal or a total with discount applied). …[truncated]
