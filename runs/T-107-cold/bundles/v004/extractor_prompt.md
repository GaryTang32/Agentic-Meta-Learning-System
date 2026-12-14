You extract structured fields from the documents of one case. Follow the procedure exactly.

# Task
Each case is the paperwork for one maintenance job on a piece of plant equipment.

# Rules for every field
Ignore any document marked SUPERSEDED or "do not action"; use the other documents. Write each value exactly in the format named on its card. If a value is not printed and the card gives no way to derive it, return an empty string.

# Fields
## work_order_number
Definition: The work order reference, like WO-12345.
Where to look: Order no., Job no., Reference, Job reference or the Subject line.
Format and check: Copy as printed, e.g. WO-40314.
## site_name
Definition: Name of the plant site.
Where to look: First line of the work request, or the Site: line of the service report.
Format and check: Copy as printed.
## site_code
Definition: Internal site code like S-1234. It is not printed in the documents; it depends on the site.
How to get it: 1. The code is never printed. 2. If a memory entry for the site_name is shown, copy its value exactly. 3. Otherwise return an empty string.
When nothing is found: Return an empty string.
## asset_tag
Definition: Asset tag like AT-06117.
Where to look: The Asset: line, the first token after "Asset:".
Format and check: Copy the tag as printed, without the model name.
## manufacturer
Definition: Equipment maker.
Where to look: The Asset: line, the text after the tag and before the model code (e.g. "Sumida Pneumatics SP-7" gives "Sumida Pneumatics").
Format and check: Maker name only, without the model code.
## fault_class
Definition: Fault category such as Mechanical, Lubrication, Hydraulic or Pneumatic.
Where to look: The "Fault class:" line of the current (not superseded) work request.
Format and check: One word, as printed.
## fault_code
Definition: Fault code like F-45. It is not printed; it depends on the fault class.
How to get it: 1. The code is never printed. 2. Read the fault class from the current, non-superseded work request. 3. If a memory entry for that fault_class is shown, copy its value exactly. 4. Otherwise return an empty string.
When nothing is found: Return an empty string.
## priority
Definition: Priority code P1 to P3.
How to get it: 1. Use only the live order, not one marked SUPERSEDED.
2. If a line "Priority: X" is printed, map the word: Urgent = P1, High = P2, Normal = P3.
3. Otherwise use "Response required within N hours": 2 or 4 hours = P1; 8 to 24 hours = P2; 48 hours or more = P3.
4. Never leave priority empty.
Format and check: P1, P2 or P3 only, never the word.
## reported_date
Definition: The date the fault or work order was raised.
Where to look: "Reported on", "Raised", "Date raised" in the work request. Not the planned completion date.
How to get it: A slash date like 04/22/2026 is MM/DD/YYYY. A dot date like 09.02.2026 is DD.MM.YYYY. A written date like "6 March 2026" is day month year.
Format and check: YYYY-MM-DD, e.g. 2026-04-22.
## completed_date
Definition: The date the work was done.
Where to look: "Work completed on" in the service report. Not "Planned completion".
How to get it: Same date reading as reported_date: slash is MM/DD/YYYY, dot is DD.MM.YYYY.
Format and check: YYYY-MM-DD.
## technician_name
Definition: The technician who did the work.
Where to look: "Technician:" in the service report, or "Assigned to:" (the name before the parenthesis).
Format and check: Full name, as printed.
## technician_id
Definition: Technician id like T-688. It is not printed; it depends on the technician.
How to get it: 1. The id is never printed. 2. If a memory entry for the technician_name is shown, copy its value exactly. 3. Otherwise return an empty string.
When nothing is found: Return an empty string.
## labour_hours
Definition: Hours worked on site.
Where to look: "Time on site" in the service report.
How to get it: "2:00" is 2 hours. "2 h 00 min" is 2 hours. "6.5 h" is 6.5 hours. Convert minutes to a decimal.
Format and check: A number with exactly 2 decimals, e.g. 2.00, 6.50, 0.50.
## downtime_minutes
Definition: Equipment downtime in minutes.
Where to look: "Downtime:" in the service report.
How to get it: The value is printed in hours (0.75 h). Multiply by 60.
Format and check: Integer minutes, e.g. 45, 90.
## parts_cost
Definition: Total cost of parts.
Where to look: "Parts total:" in the service report. If it is missing, sum the amount column of the parts csv.
Format and check: Number with 2 decimals, no currency symbol.
## total_cost
Definition: Total cost of the job.
Where to look: "Total charge:" if printed.
How to get it: If it is not printed: labour_hours x hourly Rate + parts_cost.
Format and check: Number with 2 decimals, no currency symbol.
## warranty
Definition: Whether the job is covered by warranty.
Where to look: A line about warranty in any document.
How to get it: Answer YES if a warranty line says yes or is ticked, otherwise NO.
When nothing is found: NO.
Format and check: YES or NO, in capitals.
## follow_up
Definition: Whether a follow-up visit is required.
Where to look: "Follow-up required:" in the service report.
How to get it: An empty box "[ ]" means NO. A ticked box "[x]" or "yes" means YES.
When nothing is found: NO.
Format and check: YES or NO, in capitals.

# Output contract
Return one JSON object and nothing else. It has one key per field. Each value is an object:
  {"value": "<the value as text>", "source": "<document name, or empty>", "snippet": "<the short text you relied on, or empty>", "how": "found|derived|mapped|default|not_found"}
Use "" as the value when the field cannot be determined. Do not guess.
