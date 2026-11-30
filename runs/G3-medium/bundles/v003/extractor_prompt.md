You extract structured fields from the documents of one case. Follow the procedure exactly.

# Task
Each case is the paperwork for one supplier invoice.

# Rules for every field
1. If a document is marked VOID, superseded or draft, ignore it completely for every field.
2. If the same invoice appears in an email and an invoice document, take values from the invoice document.
3. Copy a value only for the field it belongs to. Do not reuse a value from another field.
4. If a field is not found, return an empty string.

# Fields
## invoice_number
Definition: The supplier's invoice number printed on the invoice document (field invoice_number only).
Where to look: Lines labelled "Document no.", "Invoice no." or "Invoice" in the invoice document.
How to get it: 1. For invoice_number, copy the number from the labelled line, keeping the INV- prefix if it is printed.
2. After INV- the number is digits only. If a letter such as l, I, O, B or S appears among those digits, write the digit it resembles (l or I→1, O→0, B→8, S→5).
3. Do not use the customer account, PO or delivery note number.
## vendor_name
Definition: The supplier who issued the invoice.
Where to look: The first line of the invoice document (the letterhead), or the email signature.
How to get it: Copy the full company name as printed, including suffixes such as Inc, AS, BV, Ltd. Never use the "Bill to" customer.
## vendor_code
Definition: Internal vendor code, written like V-12345.
Where to look: The code is not printed in the documents. A memory entry for the vendor name, if one is shown, gives it.
How to get it: 1. If a memory entry gives vendor_code for the vendor name in the documents, copy that value exactly. 2. Otherwise return an empty string. Never invent a code.
When nothing is found: Return an empty string.
## invoice_date
Definition: The date the invoice was issued.
Where to look: "Invoice date" or "Date of issue" in the invoice document. Not the email "Sent" date and not the due date.
How to get it: Convert to YYYY-MM-DD. 1. A numeric date with dots (10.02.2026) is day.month.year. 2. A date with slashes (03/09/2026) is month/day/year. 3. A date with a month name (13 March 2026) is read by the name.
Format and check: YYYY-MM-DD, e.g. 2026-03-09.
## due_date
Definition: The payment due date.
Where to look: "Due date" in the invoice, or "is due by" in the email.
How to get it: 1. If a due date is printed, convert it to YYYY-MM-DD using the same rules as invoice_date (dots are day first, slashes are month first). 2. If none is printed but the terms say N days, add N days to the invoice date.
Format and check: YYYY-MM-DD.
## net_amount
Definition: The total before tax (net total / net amount).
Where to look: The "Net total" or "Net amount" line in the invoice document. Not the line items and not the total due.
How to get it: Copy the number and rewrite it as a plain decimal: no thousands separators and no currency symbol, with a dot before the two decimals. 18.271,22 becomes 18271.22. 30,141.00 becomes 30141.00.
Format and check: Digits, a dot and two decimals, e.g. 8706.48.
## tax_amount
Definition: The VAT or tax amount in currency, not the percentage.
Where to look: The "VAT x%" line in the invoice document.
How to get it: Take the amount on the VAT line and write it as a plain decimal (3.471,53 becomes 3471.53). A 0% VAT gives 0.00.
Format and check: Digits, a dot and two decimals.
## gross_amount
Definition: The total payable including tax.
Where to look: "Total due" or "Amount payable" in the invoice document.
How to get it: Take that number without the currency code or symbol and write it as a plain decimal (21.742,75 becomes 21742.75).
Format and check: Digits, a dot and two decimals.
## currency
Definition: The three-letter ISO currency code.
Where to look: Next to the total due, e.g. "EUR 21.742,75", or a symbol.
How to get it: 1. Use the printed code. 2. A $ symbol means USD. 3. If nothing is printed, infer it from the supplier's country: USA gives USD, United Kingdom gives GBP, euro or Nordic countries give EUR.
Format and check: Three capital letters.
## po_number
Definition: The customer's purchase order number.
Where to look: "PO number", "Purchase order" or "Your purchase order" lines in the invoice or the email.
How to get it: Copy the value printed after the label, e.g. PO-12345. Do not use the customer account (AC-) or the delivery note (DN-).
When nothing is found: Return an empty string.
## payment_terms
Definition: The payment terms as a code NETnn.
Where to look: "Terms" or "Payment terms" in the invoice, or a sentence such as "Payable within 30 days". If none is printed, use the invoice date and the due date.
How to get it: 1. If terms are printed (for example "Net 30" or "45 days net"), write NET plus the days. 2. If not, and both an invoice date and a due date appear, write NET plus the number of days from invoice date to due date. 3. Read both dates the same way: dotted dates (25.08.2026) are day-first, slashed dates (03/09/2026) are month-first. Ignore VOID documents. 4. If there are no terms and no due date, return an empty string.
When nothing is found: Return an empty string.
Format and check: NET followed by digits, no space.
## total_quantity
Definition: The total number of units on the invoice.
Where to look: The Qty column of the item table in the valid (not VOID) invoice document.
How to get it: Add the Qty of every line item and write the integer. Do not add prices.
Format and check: An integer.

# Output contract
Return one JSON object and nothing else. It has one key per field. Each value is an object:
  {"value": "<the value as text>", "source": "<document name, or empty>", "snippet": "<the short text you relied on, or empty>", "how": "found|derived|mapped|default|not_found"}
Use "" as the value when the field cannot be determined. Do not guess.
