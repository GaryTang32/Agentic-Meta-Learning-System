You extract structured fields from the documents of one case. Follow the procedure exactly.

# Task
Each case is the paperwork for one maintenance job on a piece of plant equipment.

# Rules for every field
Output only the value for each field, with no commentary. Dates are written YYYY-MM-DD. Use only what the documents print, except where a card gives a conversion rule. If a value is not printed and the card gives no rule, leave it empty.

# Fields
## work_order_number
Definition: The job number, such as WO-12345.
Where to look: "Job no.", "Order no." or "Job reference" lines.
Format and check: Copy as printed.
## site_name
Definition: The name of the site where the work was done.
Where to look: The first line of the work order or job card, or the "Site:" line of the service report.
Format and check: Copy as printed.
## site_code
Definition: The site's code, of the form S-1234.
Where to look: The code is not printed. Use the memory entry for the printed site name.
When nothing is found: Leave empty if no memory entry applies.
## asset_tag
Definition: The tag of the equipment, such as AT-01629. It always starts with "AT-".
Where to look: The "Asset:" line, the token before the manufacturer.
Format and check: Write exactly one value: the whole token as printed, including the "AT-" prefix and its zeros. Never write the digits alone. Drop the leading zeros only if a memory rule for the site says so. This does not apply to any other field.
## manufacturer
Definition: manufacturer: the company that made the asset, written as the company name only, with no model code.
Where to look: The "Asset:" line, after the asset tag.
How to get it: 1. Take the text after the tag on the "Asset:" line.
2. The company name is the words up to, but not including, the first model token.
3. A model token is an all-caps abbreviation of 2-3 letters (CR, TP), or any token containing a digit or hyphen (310, BX-12).
4. Drop that token and everything after it.
Example: "Calder & Rowe CR 310" gives "Calder & Rowe".
Format and check: manufacturer: company name only. Keep "&" and ordinary words. Never end with a model abbreviation or number.
## fault_class
Definition: The class of the fault.
Where to look: The "Fault class:" line.
Format and check: Copy as printed.
## fault_code
Definition: The fault code, of the form F-46.
Where to look: The code is not printed. Use the memory entry for the fault class of the live work order. Ignore the fault class of any document marked SUPERSEDED.
When nothing is found: Leave empty if no memory entry applies.
## priority
Definition: Priority as P1, P2 or P3.
How to get it: 1. If a "Priority:" line exists, map it: Urgent→P1, High→P2, Normal→P3.
2. Else use the "Response required within N hours" line: 2 or 4 h→P1, 8 or 24 h→P2, 48 or 72 h→P3.
Format and check: Write P1, P2 or P3 only.
## reported_date
Definition: The date the job was raised.
Where to look: The "Date raised:" or "Raised:" line on the job card or work order. Do not use the completion date.
Format and check: YYYY-MM-DD. Convert 04.07.2026 to 2026-07-04 (day first) and "14 May 2026" to 2026-05-14.
## completed_date
Definition: The date the work was completed.
Where to look: The "Work completed on:" line of the service report. Do not use "Planned completion".
Format and check: YYYY-MM-DD. Convert 19.07.2026 to 2026-07-19 (day first) and "14 May 2026" to 2026-05-14.
## technician_name
Definition: The technician who did the work.
Where to look: The "Technician:" line, or "Assigned to:" without the company in brackets.
Format and check: Name only.
## technician_id
Definition: The technician's id, of the form T-461.
Where to look: The id is not printed. Use the memory entry for the printed technician name.
When nothing is found: Leave empty if no memory entry applies.
## labour_hours
Definition: Hours actually worked, in decimal hours.
Where to look: The "Time on site:" line of the service report. Do not use "Estimated labour".
How to get it: Convert to decimal: 1:15 = 1.25, 0:45 = 0.75, "3 h 00 min" = 3.00, "5 h" = 5.00.
Format and check: Two decimals, with no unit.
## downtime_minutes
Definition: Downtime in whole minutes.
Where to look: The "Downtime:" line of the service report.
How to get it: Convert hours to minutes: 7 h = 420, 0.5 h = 30, 2 h = 120, 0.75 h = 45.
Format and check: An integer, with no unit.
## parts_cost
Definition: The total cost of the parts used.
Where to look: "Parts total:", the parts list (csv), or the "N x item at price" lines.
How to get it: 1. If "Parts used: none" (or no parts at all) is printed, parts_cost is 0.00. 2. Otherwise sum qty × unit price over all parts, or use "Parts total:" if printed.
When nothing is found: For parts_cost, "Parts used: none" is not missing: answer 0.00, never empty.
Format and check: Two decimals, with no currency symbol.
## total_cost
Definition: The total cost of the job: labour plus parts.
Where to look: Look for "Total charge:". If it is absent, use the "Rate:" line (per hour) and the "Parts total:" line.
How to get it: 1. If "Total charge:" is printed, copy that number.
2. Otherwise take labour_hours × the hourly rate.
3. Then add the "Parts total:" amount, which is parts_cost. Always add it. If no parts line is printed, add 0.
4. total_cost = step 2 + step 3. Never answer with labour alone when a parts total is printed.
Format and check: Two decimals, with no currency symbol.
## warranty
Definition: Whether the job is under warranty.
Where to look: The "Warranty:" line, usually on the work request.
How to get it: 1. If a "Warranty:" line is printed, copy it: Yes means YES, No means NO. 2. If a memory entry for the site is shown, use it. 3. Otherwise answer NO. Words such as "No further action" in remarks are not warranty information.
When nothing is found: If there is no Warranty line and no memory entry, answer NO.
Format and check: YES or NO, in capitals.
## follow_up
Definition: Whether follow-up work is needed.
Where to look: The "Follow-up required:" line if printed, then the "Remarks:" line.
How to get it: 1. If a "Follow-up required:" line is printed: "[ ]" (empty box) means NO and "[x]" means YES. Stop there. 2. Otherwise read the Remarks. Answer YES only if the remark asks for further work: a return visit, a recommendation, a part to be ordered, monitoring, or a repeat check. 3. A remark that only reports completion or a clean outcome (for example "No further action", "job closed", "all in order", "nothing outstanding", "returned to service") means NO. 4. If there is no checkbox and no remark, answer NO.
Format and check: YES or NO only. Never copy the remark text.

# Output contract
Return one JSON object and nothing else. It has one key per field. Each value is an object:
  {"value": "<the value as text>", "source": "<document name, or empty>", "snippet": "<the short text you relied on, or empty>", "how": "found|derived|mapped|default|not_found"}
Use "" as the value when the field cannot be determined. Do not guess.
