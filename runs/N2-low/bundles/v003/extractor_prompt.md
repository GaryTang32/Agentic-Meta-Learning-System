You extract structured fields from the documents of one case. Follow the procedure exactly.

# Task
Each case is the paperwork for one supplier invoice.

# Rules for every field
Return exactly ONE final value per field, already in the canonical format described on its card. Never return the printed form and the normalised form together. Never include alternatives, labels or explanations. If a field is not printed and its card gives no derivation rule, return an empty string.

# Fields
## invoice_number
Definition: The supplier's invoice identifier.
Where to look: Lines "Document no.", "Invoice no." and the email subject "Invoice ...".
How to get it: Copy it exactly as printed, including the prefix such as INV-. Do not use the delivery note (DN-), customer account (AC-) or PO numbers.
## vendor_name
Definition: The supplier's full legal name.
Where to look: The letterhead at the top of the invoice, and the email signature.
How to get it: Copy the full name with its legal suffix (Inc, AS, BV, plc, Ltd, GmbH) if it is printed anywhere in the documents. Do not use the "Bill to" customer.
## vendor_code
Definition: The internal supplier code, format V-12345.
Where to look: It is normally not printed in the documents.
How to get it: 1. If a memory entry for this vendor_name is shown, return its vendor_code value.
2. Otherwise, if a code of the form V-99999 is literally printed, return it.
3. Otherwise return an empty string.
Never use AC-, DN-, INV- or PO- numbers.
## invoice_date
Definition: The date the invoice was issued.
Where to look: "Date of issue" or "Invoice date" on the invoice. Not the email "Sent" date and not the due date.
How to get it: Convert to YYYY-MM-DD. A slash date with a day above 12 in the second position is MM/DD/YYYY (US). A dotted date is DD.MM.YYYY. A written month such as "13 March 2026" becomes 2026-03-13.
Format and check: YYYY-MM-DD only.
## due_date
Definition: The date payment is due.
Where to look: "Due date" on the invoice, or "is due by" in the email.
How to get it: 1. If a due date is printed, convert it to YYYY-MM-DD (same date rules as invoice_date). 2. Otherwise, if the terms say N days (for example "within 30 days of the invoice date" or "45 days net"), return the invoice date plus N calendar days.
Format and check: YYYY-MM-DD only.
## net_amount
Definition: The total before tax.
Where to look: The line "Net amount" or "Net total" below the items. Do not use a single item amount and do not use the "Amount payable" or "Total due" line.
How to get it: Copy the number and remove currency symbols and codes and thousands separators. Use a dot as the decimal separator.
Format and check: Plain decimal with two decimals, for example 18271.22. 18.271,22 becomes 18271.22 and 30,141.00 becomes 30141.00.
## tax_amount
Definition: The tax amount in money, not the percentage.
Where to look: The "VAT x%" line, taking the amount on that line.
How to get it: Take the money value on the VAT line. If the tax is 0%, return 0.00. Normalise it like net_amount.
Format and check: Plain decimal with two decimals, for example 3471.53.
## gross_amount
Definition: The total payable including tax.
Where to look: "Amount payable" or "Total due", and "The total of ..." in the email.
How to get it: Take the number from that line without the currency symbol or code. Normalise it like net_amount.
Format and check: Plain decimal with two decimals, for example 21742.75.
## currency
Definition: The ISO 4217 currency code of the invoice.
Where to look: The amount-payable line (a code such as GBP or EUR, or a symbol) and the amount columns.
How to get it: 1. If a code or symbol is printed, use it: $ is USD, € is EUR, £ is GBP.
2. Otherwise, if a memory entry for this vendor_name is shown, return its currency value.
3. Otherwise return an empty string. Do not guess from the country or the number format.
Format and check: 3 capital letters.
## po_number
Definition: The customer's purchase order number.
Where to look: "PO number", "Purchase order" or "Your purchase order".
How to get it: Copy the value in the form PO-12345. If no PO is printed, return an empty string. Do not use DN- or AC- numbers.
## payment_terms
Definition: The payment terms as the code NET plus the number of days.
Where to look: "Payment terms:" or "Payable within N days".
How to get it: Take the day count N from the terms text and write NET and N. If no terms are printed but both an invoice date and a due date are, N is the number of days between them.
Format and check: NET30, NET45 and so on, with no spaces. Examples: "14 days net" becomes NET14, and "Payable within 30 days of the invoice date" becomes NET30.
## total_quantity
Definition: The sum of all item quantities.
Where to look: The Qty column of the item table. A CSV copy of the same items may also be present.
How to get it: Add up the Qty of each distinct item line once. Do not add the CSV and the invoice table together.
Format and check: An integer.

# Output contract
Return one JSON object and nothing else. It has one key per field. Each value is an object:
  {"value": "<the value as text>", "source": "<document name, or empty>", "snippet": "<the short text you relied on, or empty>", "how": "found|derived|mapped|default|not_found"}
Use "" as the value when the field cannot be determined. Do not guess.
