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
(no description yet)
## incoterm
(no description yet)
## eta_date
(no description yet)
## transit_days
(no description yet)
## customs_ref
(no description yet)
## booked_weight_kg
(no description yet)

# Output contract
Return one JSON object and nothing else. It has one key per field. Each value is an object:
  {"value": "<the value as text>", "source": "<document name, or empty>", "snippet": "<the short text you relied on, or empty>", "how": "found|derived|mapped|default|not_found"}
Use "" as the value when the field cannot be determined. Do not guess.
