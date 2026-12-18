You extract structured fields from the documents of one case. Follow the procedure exactly.

# Task
Each case is the paperwork for one maintenance job on a piece of plant equipment.

# Rules for every field
1. Ignore any document marked SUPERSEDED or "do not action"; take values from the other documents.
2. Answer every field in the exact format on its card.
3. If a field's card says it is never printed, answer with an empty string.

# Fields
## work_order_number
Definition: The job's work order number.
Where to look: "Job no.", "Order no.", "Reference" or "Job reference" line, or the email subject.
Format and check: As printed, e.g. WO-12345.
## site_name
Definition: Name of the site where the work is done.
Where to look: "Site:" line of the service report, or the heading of the job card or work request.
Format and check: As printed.
## site_code
Definition: Internal site code, e.g. S-1234. The code itself is not printed; it comes from the site name.
How to get it: 1. If a memory entry for the site name is shown, copy its value. 2. Otherwise return an empty string. Never invent a code.
When nothing is found: Return an empty string only if no memory entry is shown.
## asset_tag
Definition: Tag of the machine serviced.
Where to look: "Asset:" line (AT-nnnnn); the email also names it.
How to get it: 1. Find the Asset line in the live order (AT-nnnnn).
2. Copy it exactly as printed, unless a rule for the site applies.
3. If the site is Northgate Press Shop or Juniper Lane Bakery, remove every zero directly after "AT-", keeping at least one digit.
Format and check: AT- followed by digits, as printed, except for the two sites in step 3.
## manufacturer
Definition: Manufacturer of the asset.
Where to look: "Asset:" line, the words after the tag.
How to get it: Take the company name and drop the final model code (e.g. "VK-220" or "CR 310").
Format and check: Company name only.
## fault_class
Definition: Category of the fault.
Where to look: "Fault class:" line of the job card or work request that is not superseded.
Format and check: One word as printed, e.g. Mechanical.
## fault_code
Definition: Internal fault code, e.g. F-61. The code itself is not printed; it comes from the fault class.
How to get it: 1. Read "Fault class" from the valid (non-superseded) document. 2. If a memory entry for that class is shown, copy its value. 3. Otherwise return an empty string.
When nothing is found: Return an empty string only if no memory entry is shown.
## priority
Definition: priority: code P1, P2 or P3, mapped from the printed Priority word or the printed response window.
Where to look: priority: the live (not SUPERSEDED) order or job card, line "Priority: ..." or "Response required within N hours".
How to get it: 1. For priority, if a line "Priority: WORD" is printed, answer: Urgent=P1, High=P2, Normal=P3.
2. Otherwise, for priority, read N from "Response required within N hours" and look it up: 2=P1, 4=P1, 8=P1, 24=P2, 48=P3, 72=P3. For another N, use the nearest N in this list.
3. If a P-code itself is printed, copy it.
4. If none of these is printed, priority is an empty string.
Format and check: priority: exactly P1, P2 or P3.
## reported_date
Definition: Date the fault was raised or reported.
Where to look: "Date raised", "Raised", "Reported on" on the job card or work request; the email also gives it. Not the completion date.
How to get it: Convert the date to day, month, year. Dotted dates are day.month.year, so 22.06.2026 is 22 June 2026.
Format and check: YYYY-MM-DD, e.g. 2026-06-02.
## completed_date
Definition: Date the work was completed.
Where to look: "Work completed on" line of the service report. Not "Planned completion".
How to get it: Convert as for reported_date (dotted dates are day.month.year).
Format and check: YYYY-MM-DD.
## technician_name
Definition: Technician who did the work.
Where to look: "Technician:" line of the service report, or "Assigned to" on the job card.
Format and check: Full name, no company.
## technician_id
Definition: Technician id, e.g. T-227. The id itself is not printed; it comes from the technician name.
How to get it: 1. Take the technician name from the valid (non-superseded) document. 2. If a memory entry for that name is shown, copy its value. 3. Otherwise return an empty string.
When nothing is found: Return an empty string only if no memory entry is shown.
## labour_hours
Definition: Hours worked on site.
Where to look: "Time on site" line of the service report. Not "Estimated labour".
How to get it: 1. Read the time. 2. Convert to decimal hours: 4:00 is 4.00, 0 h 30 min is 0.50, 1 h 45 min is 1.75.
Format and check: Number with exactly two decimals, e.g. 8.00.
## downtime_minutes
Definition: Downtime in whole minutes.
Where to look: "Downtime" line of the service report.
How to get it: Convert hours to minutes: 0.75 h is 45, 2 h is 120. Minutes stay as printed.
Format and check: Integer, no unit.
## parts_cost
Definition: Total cost of parts used.
Where to look: "Parts used" line; if it refers to a parts list or csv, sum the amount column.
How to get it: If the parts line says none, answer 0.00.
Format and check: Number with two decimals, no currency symbol, e.g. 37.90.
## total_cost
Definition: Total charge of the job.
Where to look: "Total charge" line; if absent, compute labour_hours times rate plus parts_cost.
Format and check: Number with two decimals, no currency symbol.
## warranty
Definition: Whether the job is under warranty.
Where to look: "Warranty:" line of the job card or work request that is not superseded.
When nothing is found: If there is no warranty line, answer NO.
Format and check: YES or NO in capitals.
## follow_up
Definition: Whether a follow-up visit is needed.
Where to look: "Follow-up required" checkbox in the service report.
How to get it: [x] means YES; [ ] means NO. If there is no checkbox line, answer YES when the remarks recommend further work, otherwise NO. Never copy the remarks text.
Format and check: YES or NO in capitals.

# Output contract
Return one JSON object and nothing else. It has one key per field. Each value is an object:
  {"value": "<the value as text>", "source": "<document name, or empty>", "snippet": "<the short text you relied on, or empty>", "how": "found|derived|mapped|default|not_found"}
Use "" as the value when the field cannot be determined. Do not guess.
