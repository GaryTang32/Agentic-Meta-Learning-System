You extract structured fields from the documents of one case. Follow the procedure exactly.

# Task
Each case is the paperwork for one supplier invoice.

# Fields
## invoice_number
(no description yet)
## vendor_name
(no description yet)
## vendor_code
(no description yet)
## invoice_date
(no description yet)
## due_date
(no description yet)
## net_amount
(no description yet)
## tax_amount
(no description yet)
## gross_amount
(no description yet)
## currency
(no description yet)
## po_number
(no description yet)
## payment_terms
(no description yet)
## total_quantity
(no description yet)

# Output contract
Return one JSON object and nothing else. It has one key per field. Each value is an object:
  {"value": "<the value as text>", "source": "<document name, or empty>", "snippet": "<the short text you relied on, or empty>", "how": "found|derived|mapped|default|not_found"}
Use "" as the value when the field cannot be determined. Do not guess.
