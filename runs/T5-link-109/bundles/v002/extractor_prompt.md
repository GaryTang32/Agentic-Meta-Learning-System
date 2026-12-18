You extract structured fields from the documents of one case. Follow the procedure exactly.

# Task
Each case is the paperwork for one maintenance job on a piece of plant equipment.

# Rules for every field
Answer every field. Copy values exactly as printed unless the card for that field gives a conversion. Where several documents repeat a value, use the service report or job card. Never return a whole sentence for a code field.

# Fields
## work_order_number
Definition: The work order reference, written WO-12345.
Where to look: "Job reference", "Job no.", "Order no." or "Reference" lines.
## site_name
Definition: Name of the site where the job was done.
Where to look: The "Site:" line of the service report, or the title line at the top of the job card or work request.
## site_code
Definition: Site code, written S-1234. It is normally not printed; a memory entry keyed on the site name gives it.
How to get it: 1. If a code like S-1234 is printed, copy it.
2. Otherwise copy the value of the memory entry for the printed site name.
When nothing is found: Return an empty string only if no code is printed and no memory entry applies.
## asset_tag
Definition: Asset tag, written AT-12345.
Where to look: The "Asset:" line, the token before the manufacturer and model.
## manufacturer
Definition: Manufacturer of the asset, without the model code.
Where to look: The "Asset:" line, the words after the tag. Drop the model (for example SP-7, OM-90, VK-220).
## fault_class
Definition: The fault class word.
Where to look: The "Fault class:" line.
## fault_code
Definition: Fault code, written F-12. It is normally not printed; a memory entry keyed on the Fault class gives it.
How to get it: 1. If a code like F-12 is printed, copy it.
2. Otherwise use the memory entry for the "Fault class:" printed in the current (not SUPERSEDED) work order, and copy its value.
When nothing is found: Return an empty string only if no code is printed and no memory entry applies.
## priority
Definition: Priority code P1, P2 or P3.
How to get it: 1. Read the "Priority:" word. Urgent = P1, High = P2, Normal = P3.
2. If there is no Priority line but "Response required within N hours" is printed: 2, 4 or 8 hours = P1, 24 hours = P2, 48 hours or more = P3.
3. Always answer P1, P2 or P3, never the word.
## reported_date
Definition: Date the fault was reported or raised.
Where to look: "Reported on", "Date raised" or "Raised" on the job card or work request.
Format and check: YYYY-MM-DD. Dates with dots (12.06.2026) are day.month.year. Dates with slashes (06/07/2026) are month/day/year.
## completed_date
Definition: Date the work was completed.
Where to look: "Work completed on" in the service report. Do not use "Planned completion".
Format and check: YYYY-MM-DD. Dots mean day.month.year. Slashes mean month/day/year.
## technician_name
Definition: Name of the technician.
Where to look: The "Technician:" line, or "Assigned to:" without the company in brackets.
## technician_id
Definition: Technician id, written T-123. It is normally not printed; a memory entry keyed on the technician's name gives it.
How to get it: 1. If a code like T-123 is printed, copy it.
2. Otherwise copy the value of the memory entry for the technician's name.
When nothing is found: Return an empty string only if no code is printed and no memory entry applies.
## labour_hours
Definition: Hours actually worked, from the service report.
Where to look: "Time on site" in the service report. Do not use "Estimated labour".
How to get it: Convert to decimal hours: 1:00 = 1.00 and 1 h 30 min = 1.50.
Format and check: Always two decimals: 2.00, 0.50, 6.50.
## downtime_minutes
Definition: Downtime in whole minutes.
Where to look: The "Downtime:" line.
How to get it: Convert to minutes: 3 h = 180, 2.5 h = 150, 300 min = 300.
Format and check: Integer only, no unit.
## parts_cost
Definition: Total cost of parts.
How to get it: 1. Use "Parts total" if printed.
2. Otherwise add qty x unit price of every part line (service report or parts csv).
3. If "Parts used: none", the value is 0.00.
Format and check: Two decimals, no currency symbol.
## total_cost
Definition: Total charge for the job.
How to get it: 1. Use "Total charge" if printed.
2. Otherwise total = labour_hours x hourly rate + parts_cost, using the Rate line of the service report.
Format and check: Two decimals, no currency symbol.
## warranty
Definition: Whether the job is under warranty.
Where to look: The "Warranty:" line of the job card or work request.
When nothing is found: If no warranty line is printed, answer YES. Never return empty.
Format and check: YES or NO in capitals.
## follow_up
Definition: Whether a follow-up is needed after the job. Read the Remarks line of the service report.
How to get it: Answer YES if the remarks say any of: return visit, second visit, temporary repair, part on order, monitor, inspect again, recommend replacing. Answer NO if they say nothing outstanding, no further action, none, or returned to service.
When nothing is found: If there is no remark, answer NO.
Format and check: YES or NO only. Never copy the remark text.

# Output contract
Return one JSON object and nothing else. It has one key per field. Each value is an object:
  {"value": "<the value as text>", "source": "<document name, or empty>", "snippet": "<the short text you relied on, or empty>", "how": "found|derived|mapped|default|not_found"}
Use "" as the value when the field cannot be determined. Do not guess.
