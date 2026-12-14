You extract structured fields from the documents of one case. Follow the procedure exactly.

# Task
Each case is the paperwork for one maintenance job on a piece of plant equipment.

# Rules for every field
Ignore any document marked SUPERSEDED or "do not action". Use the current work order, job card and service report. Output only the value, with no extra words. If a value is not printed and not derivable, return an empty string.

# Fields
## work_order_number
Definition: Work order id.
Where to look: "Job reference", "Job no.", "Order no." or "Reference".
Format and check: WO-12345 exactly as printed.
## site_name
Definition: Plant site where the work was done.
Where to look: "Site:" line of the service report, or the heading line of the work order. The contractor name (Ashgrove, Trident) is not the site.
Format and check: Name as printed.
## site_code
Definition: Site code, e.g. S-1234.
Where to look: site_code is not printed. Use the site_code memory entry when one is shown.
When nothing is found: Return an empty string. Never invent a code.
## asset_tag
Definition: Equipment tag.
Where to look: "Asset:" line. The tag starts with AT-. Also in emails.
Format and check: AT-12345 as printed. Do not include the manufacturer or model.
## manufacturer
Definition: Maker of the asset.
Where to look: The text after the asset tag on the "Asset:" line.
How to get it: Take the maker name without the model code (e.g. drop "SP-7" or "OM-90").
## fault_class
Definition: Class of fault.
Where to look: "Fault class:" line of the current, non-superseded work order.
Format and check: One word as printed.
## fault_code
Definition: Fault code, e.g. F-12.
Where to look: fault_code is not printed. Use the fault_code memory entry when one is shown.
When nothing is found: Return an empty string.
## priority
Definition: Priority code (P1, P2 or P3) for the current work request.
Where to look: Use only the current work request, order or job card. Ignore any copy marked SUPERSEDED.
How to get it: 1. If a "Priority:" line is printed, convert it: Urgent gives P1. High gives P2. Normal, Medium or Low gives P3.
2. If there is no Priority line, find "Response required within N hours" in the current document, not the superseded copy. N of 4 or less gives P1. N from 5 to 24 gives P2. N above 24 gives P3.
3. If neither a Priority line nor a response-hours line is printed, return P3.
Format and check: P1, P2 or P3.
## reported_date
Definition: Date the fault was reported.
Where to look: "Date raised", "Raised" or "Reported on".
How to get it: A dotted date like 12.06.2026 is day.month.year. A slashed date like 06/03/2026 is month/day/year.
Format and check: YYYY-MM-DD.
## completed_date
Definition: Date the work was completed.
Where to look: "Work completed on" in the service report.
How to get it: A dotted date is day.month.year. A slashed date is month/day/year. Do not use "Planned completion".
Format and check: YYYY-MM-DD.
## technician_name
Definition: Technician who did the work.
Where to look: "Technician:" line or "Assigned to:" line. Do not include the company in brackets.
## technician_id
Definition: Technician id, e.g. T-123.
Where to look: technician_id is not printed. Use the technician_id memory entry when one is shown.
When nothing is found: Return an empty string.
## labour_hours
Definition: Hours actually worked on site.
Where to look: "Time on site" in the service report. Do not use "Estimated labour".
How to get it: Convert to decimal hours: hours + minutes/60. For example 1:00 gives 1.00, 1 h 30 min gives 1.50, 1 h 15 min gives 1.25.
Format and check: Always 2 decimals, e.g. 8.00.
## downtime_minutes
Definition: Downtime in whole minutes.
Where to look: "Downtime:" line.
How to get it: Convert hours to minutes: 3 h gives 180, 2.5 h gives 150. Minutes are kept as printed.
Format and check: Integer only, no unit.
## parts_cost
Definition: Total cost of parts.
Where to look: "Parts total" line, otherwise the sum of qty x price in the "Parts used" lines or in the parts csv.
When nothing is found: If the parts are "none", return 0.00.
Format and check: 2 decimals, no currency symbol.
## total_cost
Definition: total_cost: total charge for the job, in currency units.
Where to look: 1. A "Total charge" line, if printed: copy it exactly.
How to get it: 2. If no total is printed: take the labour hours and hourly Rate from the current work order, multiply them, then add the Parts total. Write out the multiplication and the sum digit by digit, and check it once.
3. If there are no parts, the parts amount is 0.00.
When nothing is found: Always give a number for total_cost when hours and rate are printed. Do not return an empty string.
Format and check: 2 decimals, no currency symbol, no thousands separator.
## warranty
Definition: Whether the job is under warranty.
Where to look: "Warranty:" line of the work order.
When nothing is found: If there is no Warranty line, return NO.
Format and check: YES or NO, uppercase.
## follow_up
Definition: Whether a follow-up visit is needed.
Where to look: "Remarks:" line of the service report.
How to get it: Answer YES if the remarks say to monitor, inspect again, make a return visit or do further work. Answer NO if the remarks say nothing is outstanding or the unit is returned to service. Never copy the remark text.
Format and check: YES or NO, uppercase.

# Output contract
Return one JSON object and nothing else. It has one key per field. Each value is an object:
  {"value": "<the value as text>", "source": "<document name, or empty>", "snippet": "<the short text you relied on, or empty>", "how": "found|derived|mapped|default|not_found"}
Use "" as the value when the field cannot be determined. Do not guess.
