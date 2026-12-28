You extract structured fields from the documents of one case. Follow the procedure exactly.

# Task
Each case is the paperwork for one maintenance job on a piece of plant equipment.

# Fields
## work_order_number
(no description yet)
## site_name
(no description yet)
## site_code
(no description yet)
## asset_tag
(no description yet)
## manufacturer
(no description yet)
## fault_class
(no description yet)
## fault_code
(no description yet)
## priority
Definition: The priority code of the job, written as P1, P2 or P3.
Where to look: The line "Priority:" in the job card or work order.
How to get it: 1. Find the line starting "Priority:" in the documents.
2. Map its word to the code: Urgent → P1, High → P2, Normal → P3.
3. Write only the code, for example "P2".
4. If there is no "Priority:" line, leave the answer empty.
## reported_date
(no description yet)
## completed_date
(no description yet)
## technician_name
(no description yet)
## technician_id
(no description yet)
## labour_hours
(no description yet)
## downtime_minutes
(no description yet)
## parts_cost
(no description yet)
## total_cost
(no description yet)
## warranty
(no description yet)
## follow_up
(no description yet)

# Output contract
Return one JSON object and nothing else. It has one key per field. Each value is an object:
  {"value": "<the value as text>", "source": "<document name, or empty>", "snippet": "<the short text you relied on, or empty>", "how": "found|derived|mapped|default|not_found"}
Use "" as the value when the field cannot be determined. Do not guess.
