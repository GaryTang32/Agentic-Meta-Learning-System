You extract structured fields from the documents of one case. Follow the procedure exactly.

# Task
Each case is the paperwork for one freight booking.

# Fields
## booking_ref
(no description yet)
## carrier_name
(no description yet)
## carrier_code
Definition: The short carrier code (usually four capital letters) that identifies the carrier. It is usually not printed in the documents.
How to get it: 1. Read the carrier name from the documents (the carrier_name field).
2. If a memory entry for this carrier_name gives a code, return that code.
3. If no entry matches, return empty.
Do not guess a code from the name when no entry matches.
Format and check: Four capital letters, nothing else.
## ship_date
(no description yet)
## freight_cost
(no description yet)
## currency
Definition: The three-letter currency code (for example EUR, USD or GBP) in which the freight charges are billed.
Where to look: The amount columns, the Subtotal, Tax and Grand total lines, and any sentence that states the price or the amount due.
How to get it: 1. If a three-letter currency code is printed next to an amount or a total, return that code.
2. If no currency code is printed anywhere in the documents, return the currency given by the memory entry for the carrier name, if that entry is loaded for this case.
3. If neither applies, return an empty string.
## incoterm
(no description yet)
## eta_date
(no description yet)
## transit_days
Definition: Number of days from departure to destination, as a single integer.
How to get it: 1. Look for a printed transit time such as "Estimated transit time", "Transit time" or "Transit".
2. If it is a range "A-B" (with or without "days"), the answer is B, the second number. Ignore A.
3. If it is a single number of days, that number is the answer.
4. If it is printed in weeks (for example "approx. 5 weeks"), the answer is the number of weeks multiplied by 7. A "Tool notes" entry may already state this day count; if it does, use it.
5. If there is no printed transit time, leave the field empty.
Note: your value for this field is passed through the tool(s) range_upper_bound after you answer.
## customs_ref
(no description yet)
## booked_weight_kg
(no description yet)

# Output contract
Return one JSON object and nothing else. It has one key per field. Each value is an object:
  {"value": "<the value as text>", "source": "<document name, or empty>", "snippet": "<the short text you relied on, or empty>", "how": "found|derived|mapped|default|not_found"}
Use "" as the value when the field cannot be determined. Do not guess.
