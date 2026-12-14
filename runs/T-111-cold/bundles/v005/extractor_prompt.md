You extract structured fields from the documents of one case. Follow the procedure exactly.

# Task
Each case is the paperwork for one maintenance job on a piece of plant equipment.

# Rules for every field
Return exactly one value per field. Copy values from the documents unless the field's card says to convert them. If a field's card says it is not printed in the documents, return an empty string. Dates are written YYYY-MM-DD. Yes/no fields are written YES or NO in capitals.

# Fields
## work_order_number
Definition: The work order id, like WO-12345.
Where to look: "Job no.", "Order no." or "Job reference" lines.
How to get it: Copy it exactly as printed.
## site_name
Definition: Name of the site where the job was done.
Where to look: The first line of the work order or job card, or the "Site:" line of the service report.
How to get it: Copy it exactly as printed.
## site_code
Definition: Site code like S-1234. It is not printed in the documents; it is looked up from the site name.
How to get it: 1. If a memory entry for the site name is shown, copy its site_code exactly. 2. Otherwise return an empty string.
When nothing is found: Return an empty string only if no memory entry applies.
## asset_tag
Definition: The asset tag, like AT-01629 or AT-9120. Letters AT, a hyphen, then the number.
Where to look: The "Asset:" line of the job card, the token before the manufacturer name.
How to get it: 1. Copy the tag from the "Asset:" line. 2. If a memory rule for the site is shown, apply it to the number (for example, drop the zeros after "AT-"). 3. Otherwise keep the tag exactly as printed, with its zeros.
## manufacturer
Definition: The manufacturer of the asset.
Where to look: The "Asset:" line, after the tag.
How to get it: Take the company name and leave out the model code at the end (for example, "Bexley Controls BX-12" gives "Bexley Controls").
## fault_class
Definition: The class of the fault, such as Electrical, Controls or Hydraulic.
Where to look: The "Fault class:" line.
How to get it: Copy the one word printed there.
## fault_code
Definition: Fault code like F-46. It is not printed in the documents; it is looked up from the fault class.
How to get it: 1. Read the fault class from the live work order. Ignore any document marked SUPERSEDED or do not action. 2. If a memory entry for that fault class is shown, copy its fault_code exactly. 3. Otherwise return an empty string.
When nothing is found: Return an empty string only if no memory entry applies.
## priority
Definition: Priority P1, P2 or P3. The documents never print P-codes.
Where to look: The "Priority:" line, or the "Response required within N hours" line.
How to get it: 1. If the priority line says "Priority: High", priority is P2.
2. Urgent, or a response within 4 hours, gives P1.
3. A response within 24 hours gives P2.
4. Normal gives P3.
5. For any other wording, choose the closest of P1, P2 or P3 by urgency.
Format and check: P1, P2 or P3.
## reported_date
Definition: The date the fault was reported or the order raised.
Where to look: The "Raised:" or "Date raised:" line on the work order or job card. Not the completion date and not the planned completion.
How to get it: Read the day, month and year. Dates are day first (04.07.2026 is 4 July 2026).
Format and check: YYYY-MM-DD
## completed_date
Definition: The date the work was completed.
Where to look: The "Work completed on:" line of the service report. Not "Planned completion".
How to get it: Day first (04.07.2026 is 4 July 2026). Convert to ISO.
Format and check: YYYY-MM-DD
## technician_name
Definition: The technician who did the job.
Where to look: The "Technician:" line, or "Assigned to:" (the name before the parentheses).
How to get it: Copy the name. Do not take the "Requested by" name.
## technician_id
Definition: Technician id like T-461. It is not printed in the documents; it is looked up from the technician name.
How to get it: 1. If a memory entry for the technician name is shown, copy its technician_id exactly. 2. Otherwise return an empty string.
When nothing is found: Return an empty string only if no memory entry applies.
## labour_hours
Definition: Actual hours worked, in decimal hours.
Where to look: The "Time on site:" line of the service report. Not "Estimated labour".
How to get it: 1. Convert "H:MM" to hours plus minutes/60 (0:45 gives 0.75, 1:15 gives 1.25).
2. Convert "3 h 00 min" the same way.
3. A plain "5 h" is 5.
Format and check: Always two decimals: 5.00, 0.75, 1.25.
## downtime_minutes
Definition: Downtime in whole minutes.
Where to look: The "Downtime:" line of the service report.
How to get it: Hours multiplied by 60 (7 h gives 420, 0.5 h gives 30, 0.75 h gives 45). If the value is already in minutes, keep it.
Format and check: Integer only, with no unit.
## parts_cost
Definition: Total cost of the parts used.
Where to look: The "Parts total:" line. Otherwise the parts lines ("N x item at price") or the parts list csv.
How to get it: Use "Parts total" if present. Otherwise sum qty times unit price over all parts.
Format and check: Two decimals, no currency symbol.
## total_cost
Definition: Total cost of the job.
Where to look: The "Total charge:" line.
How to get it: 1. Use "Total charge" if printed.
2. Otherwise compute labour_hours times the "Rate per hour", plus parts_cost.
Format and check: Two decimals, no currency symbol.
## warranty
Definition: Whether the job is under warranty, taken from the "Warranty:" line of the work order or job card.
Where to look: The "Warranty:" line of the work order or job card. Ignore other "No" words, such as "No further action required" in remarks.
How to get it: 1. Search every document for a line that starts with "Warranty:".
2. If such a line exists, copy its Yes or No.
3. If no document has a Warranty line, answer NO. Do not answer YES by default.
Format and check: YES or NO in capitals.
## follow_up
Definition: Whether follow-up work is needed.
Where to look: The "Remarks:" line of the service report.
How to get it: YES if the remark recommends further work, a return visit, a replacement or says the repair is temporary. NO if the remark says no further action is needed. Do not copy the remark text.
Format and check: YES or NO only.

# Output contract
Return one JSON object and nothing else. It has one key per field. Each value is an object:
  {"value": "<the value as text>", "source": "<document name, or empty>", "snippet": "<the short text you relied on, or empty>", "how": "found|derived|mapped|default|not_found"}
Use "" as the value when the field cannot be determined. Do not guess.
