You extract structured fields from the documents of one case. Follow the procedure exactly.

# Task
Each case is the paperwork for one maintenance job on a piece of plant equipment.

# Rules for every field
Return only the value for each field, with no explanation. Use the exact label format given on each card. Dates are always YYYY-MM-DD. If a value is not printed and the card gives no default, return an empty string.

# Fields
## work_order_number
Definition: The work order id, like WO-40704.
Where to look: "Order no.", "Reference", "Job no." or "Job reference"; the same id appears on every document.
Format and check: WO-12345
## site_name
Definition: Name of the site where the job took place.
Where to look: The first line of the work order, or the "Site:" line of the service report.
Format and check: Copy as printed.
## site_code
Definition: Internal site code like S-1234. It is not printed in the documents; it is supplied by a memory entry keyed on the site name.
How to get it: 1. If a memory entry for the printed site name is shown, copy its code exactly. 2. Otherwise return an empty string.
When nothing is found: Return an empty string. Do not invent one.
## asset_tag
Definition: The asset tag of the equipment, written AT- followed by the number.
Where to look: The "Asset:" line, the token starting with AT-.
How to get it: 1. Copy the AT- token from the "Asset:" line. 2. If a memory rule for the site is shown, apply it. Otherwise keep the digits exactly as printed, including leading zeros.
Format and check: AT- plus digits, e.g. AT-05719.
## manufacturer
Definition: The equipment manufacturer.
Where to look: The "Asset:" line: the text after the tag, without the model code (e.g. "Bexley Controls BX-12" gives "Bexley Controls").
Format and check: Manufacturer name only.
## fault_class
Definition: The category of the fault.
Where to look: The "Fault class:" line of the work order.
Format and check: One word as printed, e.g. Electrical.
## fault_code
Definition: Internal fault code like F-27. It is not printed in the documents; it is supplied by a memory entry keyed on the fault class.
How to get it: 1. If a memory entry for the printed fault class is shown, copy its code exactly. 2. Otherwise return an empty string.
When nothing is found: Return an empty string. Do not invent one.
## priority
Definition: Priority code P1, P2 or P3 for the work order.
How to get it: 1. If a P-code (P1, P2 or P3) is printed, use it.
2. Otherwise, if a line "Priority: <word>" is printed, map the word: Urgent = P1, High = P2, Normal = P3.
3. Otherwise, if a line "Response required within N hours" is printed in the current (not SUPERSEDED) document, map N by band: N of 4 or fewer = P1; N from 5 to 24 = P2; N above 24 = P3.
4. If none of these appear, return an empty string.
Format and check: P1, P2 or P3 only
## reported_date
Definition: The date the fault was reported or the order raised.
Where to look: "Raised", "Reported on" or "Date raised" on the work order. Do not use the planned completion date.
Format and check: YYYY-MM-DD. Convert printed forms: 07/11/2026 is month/day/year and becomes 2026-07-11; "3 February 2026" becomes 2026-02-03.
## completed_date
Definition: The date the work was completed.
Where to look: "Work completed on" in the service report. Do not use "Planned completion".
Format and check: YYYY-MM-DD. Convert printed forms: 05/08/2026 is month/day/year and becomes 2026-05-08; "7 February 2026" becomes 2026-02-07.
## technician_name
Definition: The technician who did the job.
Where to look: The "Technician:" line of the service report, or "Assigned to:" without the company in brackets.
Format and check: First name and last name.
## technician_id
Definition: Internal technician id like T-557. It is not printed in the documents; it is supplied by a memory entry keyed on the technician name.
How to get it: 1. If a memory entry for the printed technician name is shown, copy its id exactly. 2. Otherwise return an empty string.
When nothing is found: Return an empty string. Do not invent one.
## labour_hours
Definition: Hours actually worked on site, in decimal hours.
How to get it: 1. Take "Time on site" from the service report, not "Estimated labour". 2. Convert to decimal hours: "2 h 30 min" and "2:30" both give 2.5; "1 h 15 min" gives 1.25. 3. Write with exactly two decimals.
Format and check: Always two decimals: 2.50, 0.75, 1.25, 3.00.
## downtime_minutes
Definition: Equipment downtime in whole minutes.
Where to look: "Downtime:" in the service report.
How to get it: If given in minutes, copy the number. If given in hours ("2.5 h"), multiply by 60 (150).
Format and check: Integer, no unit.
## parts_cost
Definition: The total cost of parts used.
Where to look: "Parts total" in the service report, else the sum of the amount column of the parts list (csv), else the sum of qty x price of the parts lines.
Format and check: Number with two decimals, no currency symbol.
## total_cost
Definition: The total charge for the job, in currency units. Not a memory field.
How to get it: 1. If a line "Total charge" is printed, copy that number for total_cost and stop.
2. Otherwise compute total_cost in steps. Write each result to two decimals.
 a. hours = labour_hours (a printed time like 6:30 means 6 + 30/60 = 6.50).
 b. labour = hours x hourly rate.
 c. total_cost = labour + parts total (the printed parts cost).
3. Always include both the labour part and the parts part. Never return only the parts total or only the labour.
4. Check the sum once more before answering.
Format and check: Number with two decimals, no currency symbol.
## warranty
Definition: Whether the job is under warranty.
Where to look: A "Warranty:" line on the work order.
How to get it: Write YES or NO, uppercase. If no warranty line is printed, write NO.
Format and check: YES or NO
## follow_up
Definition: Whether follow-up work is needed.
Where to look: The "Remarks:" line of the service report.
How to get it: Write YES only if the remarks say further work, a return visit or a follow-up is needed. Remarks such as "closed", "nothing outstanding", "all in order" or "returned to service" mean NO. If there are no remarks, write NO.
Format and check: Exactly YES or NO, nothing else.

# Output contract
Return one JSON object and nothing else. It has one key per field. Each value is an object:
  {"value": "<the value as text>", "source": "<document name, or empty>", "snippet": "<the short text you relied on, or empty>", "how": "found|derived|mapped|default|not_found"}
Use "" as the value when the field cannot be determined. Do not guess.
