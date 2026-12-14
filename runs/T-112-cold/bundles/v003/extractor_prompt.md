You extract structured fields from the documents of one case. Follow the procedure exactly.

# Task
Each case is the paperwork for one maintenance job on a piece of plant equipment.

# Rules for every field
Ignore any document marked SUPERSEDED or "do not action"; take every value from the remaining documents. Copy values exactly as printed unless a field card says how to rewrite them. If a field is not stated in the documents and its card gives no rule, return an empty value.

# Fields
## work_order_number
Definition: The work order reference, format WO-NNNNN.
Where to look: Reference, Job no., Order no., Job reference, or the email subject. Use a non-superseded document.
## site_name
Definition: Name of the site where the job happens.
Where to look: The heading line of the work request or job card, or the Site: line of the service report.
## site_code
Definition: Internal site code like S-1234. It is not printed in the documents. It is given by the memory entry for the site name.
How to get it: 1. If a memory entry for the site name is shown, copy its code exactly. 2. Otherwise leave the field empty. Never invent a code.
When nothing is found: Leave empty.
## asset_tag
Definition: The asset tag, format AT-digits.
Where to look: The Asset: line of the work request or job card, or the email text.
How to get it: Copy the tag exactly as printed.
## manufacturer
Definition: Equipment manufacturer.
Where to look: The Asset: line, the text after the tag and before the model code (e.g. "Vossloh-Kern" in "Vossloh-Kern VK-220").
How to get it: Drop the model code; keep only the manufacturer name.
## fault_class
Definition: Fault class category.
Where to look: The Fault class: line of the non-superseded work request.
## fault_code
Definition: Fault code F-NN, which is not printed. It follows from the fault class.
How to get it: Map from fault_class: Controls=F-40, Pneumatic=F-43, Mechanical=F-38, Electrical=F-14, Lubrication=F-92, Hydraulic=F-11.
## priority
Definition: Priority code (P1, P2 or P3), never the printed word and never empty.
Where to look: The "Priority:" line of the work request. If there is none, the line "Response required within N hours" in the current (non-superseded) work order or job card.
How to get it: 1. If a Priority: line exists: Urgent=P1, High=P2, Normal=P3.
2. Otherwise read N from "Response required within N hours" and map it: 2 or 4 hours = P1; 8 or 24 hours = P2; 72 hours = P3.
3. If several work orders appear, use the one that is not marked superseded.
Write only the code.
Format and check: One of P1, P2, P3.
## reported_date
Definition: Date the fault was reported.
Where to look: "Reported on", "Date raised" or "Raised" on the work request, or the email text.
Format and check: YYYY-MM-DD. Dates like 02/12/2026 are MM/DD/YYYY, so that is 2026-02-12. "8 July 2026" is 2026-07-08.
## completed_date
Definition: Date the work was completed.
Where to look: "Work completed on" in the service report. Not the planned completion date.
Format and check: YYYY-MM-DD. Dates like 02/13/2026 are MM/DD/YYYY, so that is 2026-02-13.
## technician_name
Definition: Technician who did the work.
Where to look: The Technician: line of the service report, or "Assigned to". Do not include the company in brackets.
## technician_id
Definition: Technician ID like T-123. It is not printed in the documents. It is given by the memory entry for the technician name.
How to get it: 1. If a memory entry for the technician name is shown, copy its ID exactly. 2. Otherwise leave the field empty. Never invent an ID.
When nothing is found: Leave empty.
## labour_hours
Definition: Hours actually worked, as a decimal number.
Where to look: "Time on site" in the service report (h:mm). Not the estimated labour.
How to get it: Convert h:mm to decimal hours (6:30 = 6.50, 3:00 = 3.00).
Format and check: Always two decimals, e.g. 6.50, 1.00.
## downtime_minutes
Definition: Downtime in whole minutes.
Where to look: The Downtime: line of the service report.
How to get it: If given in hours, multiply by 60 (7 h = 420). If in min, copy.
Format and check: Integer, no unit.
## parts_cost
Definition: Total cost of parts.
Where to look: "Parts total" in the service report. Otherwise sum the amounts of the parts lines (or the csv amount column).
Format and check: Two decimals, no currency symbol.
## total_cost
Definition: Total cost of the job: parts cost plus labour cost (labour hours × hourly rate).
Where to look: 1. A printed total in the service report (for example "Total" or "Total charge"). 2. If none is printed: the rate per hour in the service report, the time on site (or the labour hours), and the parts list amounts (the csv or the parts section). Ignore documents marked SUPERSEDED.
How to get it: If a total is printed, copy it. Otherwise compute: total_cost = (sum of the parts amounts) + (labour hours × rate per hour). Labour hours = time on site converted to hours (1 h 30 min = 1.5). If there are no parts, the parts sum is 0.
When nothing is found: If neither a printed total nor a rate can be found, return an empty value.
Format and check: Two decimals, no currency symbol, no thousands separator (for example 253.00).
## warranty
Definition: Whether the job is under warranty.
Where to look: The Warranty: line of the work request.
When nothing is found: Answer NO.
Format and check: Exactly YES or NO, uppercase.
## follow_up
Definition: Whether a follow-up is required.
Where to look: The "Follow-up required" line and the Remarks of the service report.
How to get it: An unchecked box [ ], or remarks such as "nothing outstanding" or "no further action", mean NO. A checked box or a remark asking for a further visit means YES.
When nothing is found: Answer NO.
Format and check: Exactly YES or NO, never a sentence.

# Output contract
Return one JSON object and nothing else. It has one key per field. Each value is an object:
  {"value": "<the value as text>", "source": "<document name, or empty>", "snippet": "<the short text you relied on, or empty>", "how": "found|derived|mapped|default|not_found"}
Use "" as the value when the field cannot be determined. Do not guess.
