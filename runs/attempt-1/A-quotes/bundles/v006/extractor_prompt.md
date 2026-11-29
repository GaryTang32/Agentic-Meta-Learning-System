You extract structured fields from the documents of one case. Follow the procedure exactly.

# Task
Each case is the paperwork for one supplier quotation.

# Fields
## quote_number
(no description yet)
## supplier_name
(no description yet)
## supplier_code
Definition: Internal supplier code of the form SUP-NNNN. It is normally NOT printed in the documents.
How to get it: 1. Look for a memory entry matching the supplier name in the documents; if one exists, copy its value exactly.
2. Otherwise, if a code like SUP-1234 is printed in the documents, copy it.
3. Otherwise return empty.
Format and check: SUP- followed by 4 digits, for example SUP-1234.
## quote_date
(no description yet)
## total_amount
(no description yet)
## currency
Definition: ISO 4217 code of the currency of the quoted prices (e.g. USD, EUR, GBP).
How to get it: 1. If a code (USD, EUR, GBP) or symbol ($, €, £) is printed next to prices or totals in any document, return that code.
2. If no currency is printed, return an empty value. Do not guess from the country or city.
3. If a memory entry for the supplier applies, use it.
Format and check: Three uppercase letters.
## payment_terms
Definition: Payment terms of the quotation, as a short code: NET30, NET45, NET60 or COD.
Where to look: Lines such as "Payment:", "Terms of payment:" or "Payment terms:" near the totals. If there are several revisions, use the latest one.
When nothing is found: If no payment terms are printed in any document, use the supplier default from memory if one is loaded. Only return an empty value if there is no memory entry either.
Format and check: Return a code, not the phrase. "Net 45" or "within 45 days" gives NET45. "cash on delivery" gives COD. The number of days is written after NET with no space.
Note: your value for this field is passed through the tool(s) normalize_payment_terms after you answer.
## valid_until
Definition: The date until which the quotation is valid, from the latest revision of the quote.
How to get it: 1. Use the latest revision (highest revision number or latest issue date). 2. If it prints "Valid until: DATE", copy that date. 3. If it says "valid for N days from the date of issue", add N days to that revision's issue date.
Format and check: YYYY-MM-DD, for example 2026-02-04.
Note: your value for this field is passed through the tool(s) valid_until_iso after you answer.
## lead_time_days
Definition: Delivery lead time of the quotation, as a single whole number of days.
Where to look: The "Delivery" line or sentence in the quotation, such as "Delivery: 2-4 weeks after receipt of order" or "Delivery within 7 weeks of order".
How to get it: 1. Find the delivery statement. 2. If it is in weeks, multiply by 7. 3. If it gives a range, use the upper (longer) end only. 4. Answer with digits only, with no unit and no range.
When nothing is found: Leave empty.
Format and check: Integer number of days, for example 28.
Note: your value for this field is passed through the tool(s) lead_time_upper_bound after you answer.
## rfq_reference
(no description yet)

# Output contract
Return one JSON object and nothing else. It has one key per field. Each value is an object:
  {"value": "<the value as text>", "source": "<document name, or empty>", "snippet": "<the short text you relied on, or empty>", "how": "found|derived|mapped|default|not_found"}
Use "" as the value when the field cannot be determined. Do not guess.
