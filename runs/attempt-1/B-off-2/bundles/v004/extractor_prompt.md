You extract structured fields from the documents of one case. Follow the procedure exactly.

# Task
Each case is the paperwork for one freight booking.

# Rules for every field
Documents of one booking may include several versions: an original confirmation, "Amendment 1", "Amendment 2" (each says it replaces an earlier one), plus emails. The final version is the one with the highest amendment number, whatever its issue date. Answer with the bare value only, with no extra words. Dates are written DD/MM/YYYY with zero padding. Leave a field empty if it is not in the documents and the card gives no rule to derive it.

# Fields
## booking_ref
(no description yet)
## carrier_name
Definition: Company name in the letterhead at the top of the confirmation.
Where to look: The first line of the confirmation document. A CSV file has no name, so use the .txt documents.
Format and check: Exactly as printed.
## carrier_code
Definition: The carrier's 4-letter code. It is usually not printed in the documents; it is supplied by a memory entry keyed on the carrier name.
How to get it: 1. If a memory entry for the carrier name is shown, copy its value exactly. 2. Otherwise, return a 4-capital-letter carrier code only if one is printed. Never use the container number or the booking reference.
When nothing is found: Leave empty.
## ship_date
Definition: Departure date of the final version of the booking.
Where to look: The "Vessel departure", "Departure date" or "Sailing date" line of the highest-numbered amendment, or of the original if there are no amendments.
How to choose: 1. Find the highest-numbered amendment. 2. Take its departure line. Ignore the "replaces ... departure" sentence and the "Document issued" date.
Format and check: DD/MM/YYYY, for example 05/03/2026 for "March 5, 2026" or "2026.03.05".
## freight_cost
Definition: The total amount payable on the final version of the booking.
How to choose: Take the TOTAL, "Amount due" or "Grand total" line (including tax) of the highest-numbered amendment, or of the only confirmation. Do not use a line item or subtotal.
Format and check: Digits with a dot and 2 decimals, no currency symbol and no thousands comma, for example 181096.58.
## currency
Definition: 3-letter currency code of the amounts.
How to get it: 1. If a 3-letter currency code is printed next to the amounts, use it.
2. Otherwise map a printed symbol: $ to USD, € to EUR, £ to GBP.
3. If neither is printed, use the memory entry for the carrier name shown in the documents.
When nothing is found: Use the carrier memory entry if one is loaded. Leave empty only if there is no code, no symbol and no memory entry.
Format and check: Three capital letters. Never return the symbol.
## incoterm
Definition: The 3-letter Incoterms code.
How to get it: 1. Look for an "Incoterm" or "Terms of delivery" line. If present, drop any city and map the words: Ex Works=EXW, Free on Board=FOB, Delivered at Place=DAP, Cost Insurance and Freight=CIF. A printed 3-letter code is copied as is.
2. If no such line exists, use the memory entry for the carrier if one is loaded.
3. Otherwise leave empty.
When nothing is found: If no incoterm is printed and no memory entry applies, leave empty.
Format and check: Three capital letters, for example EXW.
## eta_date
Definition: Arrival date at the destination for the final version of the booking.
How to get it: 1. Take the "ETA destination" line from the highest-numbered amendment (or the original if none). 2. If it is missing, add the transit_days value to the final ship_date. 3. If the line gives two dates or a range, use the later one.
Format and check: DD/MM/YYYY.
## transit_days
Definition: Transit time in days.
How to get it: 1. Read the "transit time" line. 2. A range such as "19-22 days" gives the upper number. 3. Weeks are multiplied by 7, so "approx. 5 weeks" is 35.
When nothing is found: If no transit time is printed and an ETA is printed, return the ETA minus the departure date in days.
Format and check: Integer only, for example 22.
## customs_ref
(no description yet)
## booked_weight_kg
Definition: Gross weight in kg of the ORIGINAL booking confirmation (the one that is not marked Amendment).
How to choose: 1. If there are amendments, use the document with no "Amendment" heading and ignore the weights in the amendments. 2. If there is only one confirmation, use its weight.
Format and check: Digits only, no comma and no unit, for example 9500.

# Output contract
Return one JSON object and nothing else. It has one key per field. Each value is an object:
  {"value": "<the value as text>", "source": "<document name, or empty>", "snippet": "<the short text you relied on, or empty>", "how": "found|derived|mapped|default|not_found"}
Use "" as the value when the field cannot be determined. Do not guess.
