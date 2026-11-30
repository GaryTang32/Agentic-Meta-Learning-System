You extract structured fields from the documents of one case. Follow the procedure exactly.

# Task
Each case is the paperwork for one maintenance job on a piece of plant equipment.

# Rules for every field
Return only the bare value for each field, with no explanation. Dates are YYYY-MM-DD. Yes/no fields are exactly YES or NO. Numbers carry no units or currency symbols. Use "" only if the value cannot be found or derived by the rules on its card.

# Fields
## work_order_number
Definition: Work order reference.
Where to look: "Reference", "Job no." or "Job reference" lines, or the email subject.
Format and check: Copy as printed, e.g. WO-12345.
## site_name
Definition: Name of the site where the work was done.
Where to look: The first line of the job card, or the "Site:" line of the service report.
Format and check: Copy as printed.
## site_code
Definition: Internal site code, shaped like S-1234.
Where to look: Memory fact for site_code, if shown; otherwise a printed S-#### code.
How to get it: 1. If a memory fact for site_code is shown for the printed site name, copy that value exactly. Do not return "" for site_code in this case.
2. Otherwise, if a code of the form S-#### is printed, copy it.
3. Otherwise return "".
When nothing is found: For site_code only: return "" when no memory fact is shown and no S-#### code is printed.
## asset_tag
Definition: Equipment asset tag.
Where to look: The "Asset:" line or the email body. Take only the AT-##### token, not the model.
Format and check: Copy as printed.
## manufacturer
Definition: Equipment manufacturer.
Where to look: Text after the asset tag on the "Asset:" line.
How to get it: Drop the trailing model code (e.g. "CR 310", "SP-7", "HD 40"). Keep the company name, including "&".
## fault_class
Definition: Category of the fault.
Where to look: The "Fault class:" line of the job card or work request.
Format and check: One word as printed, e.g. Hydraulic.
## fault_code
Definition: Code derived from the fault class. It is not printed in the documents.
How to get it: Find the fault class, then map it: Lubrication=F-96, Hydraulic=F-71, Mechanical=F-86, Electrical=F-16, Controls=F-12, Pneumatic=F-47.
## priority
Definition: Priority code P1, P2 or P3 for the current work order.
How to get it: For priority only:
1. Use the non-superseded work request or job card.
2. If a "Priority:" line exists: Urgent=P1, High=P2, Medium=P2, Normal=P3, Low=P3.
3. If there is no Priority line, read "Response required within N hours": N=4 gives P1; N=48 or more gives P3; any other N gives P2.
4. If there is neither, answer P2.
Format and check: P1, P2 or P3.
## reported_date
Definition: Date the fault was reported.
Where to look: "Reported on", "Date raised", or the email sentence "was reported on".
How to get it: Dotted dates are day first (24.07.2026 = 24 July 2026). Convert to YYYY-MM-DD.
Format and check: YYYY-MM-DD
## completed_date
Definition: Date the work was completed.
Where to look: "Work completed on" in the service report first. If there is none, use "Planned completion" on the job card.
How to get it: Dotted dates are day first. Convert to YYYY-MM-DD.
Format and check: YYYY-MM-DD
## technician_name
Definition: Technician who did the work.
Where to look: "Technician:" in the service report, or "Assigned to:" on the job card.
How to get it: Name only. Drop the company in brackets.
## technician_id
Definition: Technician id, shaped like T-123.
Where to look: Usually not printed.
When nothing is found: Return "" if no T-### code is printed.
## labour_hours
Definition: Hours worked by the technician.
Where to look: "Time on site" in the service report. Use "Estimated labour" and the email estimate only if there is no service report.
Format and check: Always two decimals: 2 becomes 2.00, 1.5 becomes 1.50.
## downtime_minutes
Definition: Equipment downtime in minutes.
Where to look: "Downtime:" in the service report.
How to get it: The value is in hours. Multiply by 60 (4 h = 240, 2.5 h = 150).
Format and check: Integer.
## parts_cost
Definition: Total cost of parts.
Where to look: The "Parts total:" line, or the parts list csv.
How to get it: If "Parts total" is printed, use it. Otherwise sum the amount column of the csv.
Format and check: Two decimals, e.g. 29.60.
## total_cost
Definition: Total charge for the job.
Where to look: "Total charge" in the service report.
How to get it: If it is not printed, compute (time on site × rate per hour) + parts cost.
Format and check: Two decimals.
## warranty
Definition: Whether the job is under warranty.
Where to look: A "Warranty:" line.
How to get it: Map the line to YES or NO.
When nothing is found: If there is no Warranty line, answer NO.
Format and check: YES or NO, uppercase.
## follow_up
Definition: Whether follow-up work is required.
Where to look: The "Follow-up required:" line, and the Remarks line of the service report.
How to get it: 1. An empty box "[ ]" means NO. A ticked "[x]" means YES. 2. Otherwise read the Remarks: if they say work is still needed, YES. If they say nothing is outstanding or no further action, NO.
When nothing is found: NO.
Format and check: YES or NO only, never a sentence.

# Output contract
Return one JSON object and nothing else. It has one key per field. Each value is an object:
  {"value": "<the value as text>", "source": "<document name, or empty>", "snippet": "<the short text you relied on, or empty>", "how": "found|derived|mapped|default|not_found"}
Use "" as the value when the field cannot be determined. Do not guess.
