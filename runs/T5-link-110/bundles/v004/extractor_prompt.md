You extract structured fields from the documents of one case. Follow the procedure exactly.

# Task
Each case is the paperwork for one maintenance job on a piece of plant equipment.

# Rules for every field
Return only the value for each field, with no explanation. Use the exact output form named on each field's card. If a field cannot be found, follow that field's when_not_found line. Dates are always YYYY-MM-DD.

# Fields
## work_order_number
Definition: The work order reference, written WO-12345.
Where to look: "Order no.", "Job no.", "Job reference", "Reference", or the email subject.
Format and check: Copy as printed, e.g. WO-40788.
## site_name
Definition: The name of the site where the job was done.
Where to look: The "Site:" line of the service report, or the title line of the work order.
Format and check: Copy as printed.
## site_code
Definition: The site's code, written S-9999. It is never printed in the documents.
Where to look: The memory entry for the site name printed in the documents.
How to get it: Copy the site_code from the memory entry for this site name exactly. The code is never printed.
When nothing is found: No memory entry for this site: return an empty value.
Format and check: S-9999
## asset_tag
Definition: The asset identifier of the equipment, written AT-nnnn.
Where to look: The "Asset:" line of the work order, or the email text. The model name after the tag is not part of it.
How to get it: 1. Find the tag on the "Asset:" line. 2. Copy it as printed, with its zeros, unless a memory rule for the site says to remove leading zeros.
Format and check: Copy the tag as printed, e.g. AT-05679.
## manufacturer
Definition: The equipment maker's name.
Where to look: The "Asset:" line, after the tag.
How to get it: Take the maker name and drop the model code (e.g. "Bexley Controls BX-12" gives "Bexley Controls").
Format and check: Maker name only, as printed.
## fault_class
Definition: The category of the fault.
Where to look: The "Fault class:" line of the work order.
Format and check: One word as printed, e.g. Hydraulic.
## fault_code
Definition: A fault code written F-99. It is never printed in the documents.
Where to look: The memory entry for the fault class printed on the active work order.
How to get it: 1. Find the fault class on the active order. 2. If a superseded order shows another class, ignore that class. 3. Copy the fault_code from the memory entry for the active class exactly.
When nothing is found: No memory entry for this class: return an empty value.
Format and check: F-99
## priority
Definition: The job priority, written P1 (most urgent), P2 or P3 (least urgent). It comes from the active (non-superseded) work order only.
Where to look: The "Priority:" line of the active order, or its "Response required within N hours" line. Ignore any document marked SUPERSEDED.
How to get it: 1. Find the active order (not marked SUPERSEDED).
2. If it prints "Priority: <word>", use this table: Urgent=P1, High=P2, Normal=P3, Low=P3.
3. Otherwise, if it prints "Response required within N hours", use: N of 4 or less = P1; N from 5 to 24 (8 = P2) = P2; N above 24 (48, 72) = P3.
4. If a Priority line is printed, never leave the field empty. Always answer with a P-code.
Format and check: P1, P2 or P3 only. Never output the printed word or the hours.
## reported_date
Definition: The date the fault was reported or the order was raised.
Where to look: "Raised", "Reported on", "Date raised" on the work order, or the email text.
How to get it: Take the raised/reported date, not the planned or completed date, and convert it to ISO.
Format and check: YYYY-MM-DD. Slash dates such as 02/05/2026 are MM/DD/YYYY, giving 2026-02-05. Dotted dates such as 11.03.2026 are DD.MM.YYYY, giving 2026-03-11. "7 August 2026" gives 2026-08-07.
## completed_date
Definition: The date the work was completed.
Where to look: "Work completed on" in the service report. Do not use "Planned completion".
Format and check: YYYY-MM-DD. Slash dates such as 02/08/2026 are MM/DD/YYYY, giving 2026-02-08. Dotted dates such as 13.03.2026 are DD.MM.YYYY. "7 August 2026" gives 2026-08-07.
## technician_name
Definition: The technician who did the work.
Where to look: The "Technician:" line, or "Assigned to:" without the company in brackets.
Format and check: Full name as printed.
## technician_id
Definition: The technician's id, written T-999. It is never printed in the documents.
Where to look: The memory entry for the technician name printed in the documents.
How to get it: Copy the technician_id from the memory entry for this technician name exactly. The id is never printed.
When nothing is found: No memory entry for this name: return an empty value.
Format and check: T-999
## labour_hours
Definition: Hours actually worked on site, from the service report. It is not the estimated labour.
Where to look: "Time on site" in the service report.
How to get it: Convert to decimal hours: "2 h 30 min" is 2.50, "2:30" is 2.50, "2.5 h" is 2.50, "3:00" is 3.00.
Format and check: Always two decimals, e.g. 2.50 or 3.00. No unit.
## downtime_minutes
Definition: Equipment downtime in whole minutes.
Where to look: "Downtime:" in the service report.
How to get it: Convert to minutes: "4 h" is 240, "0.5 h" is 30, "45 min" is 45.
Format and check: Integer only, no unit.
## parts_cost
Definition: The total cost of parts used.
Where to look: "Parts total" in the service report. Otherwise the parts list: sum of qty x unit price.
How to get it: Use the printed "Parts total" if present. Otherwise add up qty x unit price for each part line.
Format and check: Two decimals, no currency symbol, e.g. 451.20.
## total_cost
Definition: Total job cost: parts cost plus labour cost.
Where to look: Compute it from the service report.
How to get it: 1. labour cost = labour hours x hourly rate. 2. Add parts cost. 3. Round to 2 decimals.
Format and check: Two decimals, no currency symbol.
## warranty
Definition: Whether the job is under warranty.
Where to look: The "Warranty:" line of the work order.
How to get it: Yes becomes YES and No becomes NO.
When nothing is found: If no warranty line is printed, answer NO.
Format and check: YES or NO in capitals.
## follow_up
Definition: Whether a follow-up visit or action is needed after the job.
Where to look: The "Remarks:" line of the service report.
How to get it: If the remarks say a return visit, a second visit, monitoring, inspecting again, a part on order or a temporary repair, answer YES. If they say the fault is cleared and the job is closed, answer NO.
Format and check: YES or NO only. Never copy the remark text.

# Output contract
Return one JSON object and nothing else. It has one key per field. Each value is an object:
  {"value": "<the value as text>", "source": "<document name, or empty>", "snippet": "<the short text you relied on, or empty>", "how": "found|derived|mapped|default|not_found"}
Use "" as the value when the field cannot be determined. Do not guess.
