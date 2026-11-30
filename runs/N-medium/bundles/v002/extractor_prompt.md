You extract structured fields from the documents of one case. Follow the procedure exactly.

# Task
Each case is the paperwork for one supplier invoice.

# Rules for every field
1. Some documents are marked VOID or "superseded draft, do not pay". Ignore them completely. Take every value from the valid invoice.
2. The same invoice may appear in several documents (email, CSV, invoice text). Use the invoice document first. Give ONE value per field, never two.
3. Write dates as YYYY-MM-DD. Write amounts as plain numbers with a dot and two decimals, with no thousands separator and no currency symbol.
4. If a value is not printed and no card tells you how to derive it, return an empty string.

# Fields
## invoice_number
Definition: The supplier's invoice number for invoice_number only: prefix INV- followed by digits.
Where to look: "Document no." or "Invoice no." in the invoice text, or the email subject. The invoice document wins over the email.
How to get it: 1. Find the invoice number labelled "Invoice no." or "Document no.".
2. Copy it as printed, including the INV- prefix.
3. Everything after "INV-" is digits only. If a character there looks like a letter (l, I, O), write the digit instead (1, 1, 0). Never output a letter after "INV-".
4. Do not take the PO, delivery note or customer account numbers.
## vendor_name
Definition: The supplier's company name, the one that issues the invoice.
Where to look: The first line of the invoice letterhead, or the email signature.
How to get it: Copy the full legal name as printed, including suffixes such as Inc, BV, AS, plc. The "Bill to" company is the customer, not the vendor.
## vendor_code
Definition: Internal supplier code of the form V-12345. It is a property of the vendor.
Where to look: Usually not printed. Check the memory entries for the vendor name printed in the letterhead or signature.
How to get it: 1. If a memory entry matches the vendor name, return its code. 2. Otherwise, if a V-##### token is printed, copy it. 3. Never use AC-, PO-, DN- or INV- numbers.
When nothing is found: Return an empty string.
## invoice_date
Definition: The date the invoice was issued.
Where to look: "Date of issue" or "Invoice date" in the invoice text. Not the email "Sent" date and not the due date.
How to get it: Convert to YYYY-MM-DD.
Format and check: YYYY-MM-DD. Dotted dates are day first: 10.02.2026 becomes 2026-02-10. Slashed dates are US month first: 03/09/2026 becomes 2026-03-09. "13 March 2026" becomes 2026-03-13.
## due_date
Definition: The payment due date.
Where to look: "Due date:" in the invoice, or "is due by" in the email, or the payment terms line.
How to get it: 1. If a due date is printed, use it. 2. Otherwise, if the terms say "N days" from the invoice date, add N days to the invoice date.
Format and check: YYYY-MM-DD. Dotted dates are day first, slashed dates are month first. Example: 13 March 2026 plus 30 days is 2026-04-12.
## net_amount
Definition: The total before tax.
Where to look: The totals block: "Net amount" or "Net total".
How to get it: Copy the net line from the valid invoice only. It is not the "Total due" or "Amount payable" line.
Format and check: Plain number, dot decimal, two decimals. 18.271,22 becomes 18271.22. 30,141.00 becomes 30141.00.
## tax_amount
Definition: The VAT or tax amount, as a money value and not as a percentage.
Where to look: The "VAT x%" line in the totals block.
How to get it: Copy the amount on that line. If the VAT is 0%, the value is 0.00.
Format and check: Plain number, dot decimal, two decimals. 3.471,53 becomes 3471.53.
## gross_amount
Definition: The total payable, including tax.
Where to look: "Total due", "Amount payable", or "The total of ..." in the email.
How to get it: Copy the amount from the valid invoice. Do not include the currency code or symbol.
Format and check: Plain number, dot decimal, two decimals. 21.742,75 becomes 21742.75.
## currency
Definition: The ISO 4217 currency code.
Where to look: A code beside the total (EUR, GBP, USD), or a symbol such as $.
How to get it: 1. Use the printed code. 2. A $ symbol means USD. 3. If nothing is printed, infer from the vendor country: USA gives USD, UK gives GBP, euro-area or European countries give EUR.
Format and check: Three capital letters.
## po_number
Definition: The customer purchase order number, like PO-12345.
Where to look: "PO number", "Purchase order" or "Your purchase order" lines.
How to get it: Copy the PO-##### value. Do not use the customer account (AC-), the delivery note (DN-) or the invoice number.
When nothing is found: Return an empty string if there is no PO.
## payment_terms
Definition: The payment terms as the code NET plus days.
Where to look: The "Payment terms:" or "Terms:" line, or "Payable within N days". Use the valid invoice, not a VOID one. If none is printed, use the invoice date and due date (document or email).
How to get it: 1. If a terms line or "within N days" is printed, write NET and N. 2. Otherwise find the invoice date and the due date. 3. Count the days from invoice date to due date. Dotted dates are dd.mm.yyyy. Slash dates are mm/dd/yyyy unless the first number is above 12. 4. Write NET plus the count, using the nearest of 14, 30, 45 or 60.
When nothing is found: Return an empty string if there is no terms line and no due date.
Format and check: NETnn with no space, e.g. NET45.
## total_quantity
Definition: The total number of units on the invoice.
Where to look: The Qty column of the item table in the valid invoice.
How to get it: Add up the Qty of every line item once. The CSV and the invoice text list the same items, so do not add them twice. Ignore VOID documents.
Format and check: An integer.

# Output contract
Return one JSON object and nothing else. It has one key per field. Each value is an object:
  {"value": "<the value as text>", "source": "<document name, or empty>", "snippet": "<the short text you relied on, or empty>", "how": "found|derived|mapped|default|not_found"}
Use "" as the value when the field cannot be determined. Do not guess.
