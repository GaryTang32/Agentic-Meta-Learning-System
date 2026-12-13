You extract structured fields from the documents of one case. Follow the procedure exactly.

# Task
Each case is the paperwork for one maintenance job on a piece of plant equipment.

# Rules for every field
Copy values from the documents. Ignore any document marked SUPERSEDED. If the same field appears in several documents, prefer the service report for completion, time and cost values, and the work order for the other fields. Return one value per field, never several. If a value is not printed and no card rule gives it, return an empty string.

# Fields
## work_order_number
Definition: The job number, such as WO-41241.
Where to look: Job no., Order no. or Job reference.
Format and check: Exactly as printed, in the form WO-99999.
## site_name
Definition: The name of the site where the job was done.
Where to look: The first heading line of the work order or job card, or the Site: line of the service report.
Format and check: Exactly as printed.
## site_code
Definition: The internal site code, in the form S-9999. It is never printed; it is looked up from the site name.
Where to look: The code is not in the documents. Read the site name ("Site:" line or the header) and use the memory entry for that site.
How to get it: 1. Find the memory entry for the printed site name. 2. Copy its site_code exactly. 3. If there is no entry for the site, return an empty string. Do not invent a code.
When nothing is found: Return an empty string only when no memory entry matches the site name.
## asset_tag
Definition: The tag of the equipment, in the form AT-xxxxx.
Where to look: The Asset: line, or the text of the email.
Format and check: Copy the tag exactly as printed.
## manufacturer
Definition: The make of the asset.
Where to look: The Asset: line, which prints the tag, then the make, then the model.
How to get it: Take the words after the tag and drop the model code at the end (for example OM-90, BX-12, TP 55, SP-7).
Format and check: Example: from "Orsini Motori OM-90" give "Orsini Motori".
## fault_class
Definition: The class of the fault.
Where to look: The "Fault class:" line of the work order that is not marked SUPERSEDED.
How to choose: If two work orders print different classes, take the one that is not superseded.
Format and check: One word, as printed.
## fault_code
Definition: The fault code, in the form F-99. It is never printed; it is looked up from the fault class.
Where to look: The code is not in the documents. Read "Fault class:" on the current work order and use the memory entry for that class. Ignore any document marked SUPERSEDED.
How to get it: 1. Find the fault class on the current (non-superseded) document. 2. Use the memory entry for that class. 3. Copy its fault_code exactly. 4. If there is no entry, return an empty string.
When nothing is found: Return an empty string only when no memory entry matches the fault class.
## priority
Definition: The job priority as a code P1, P2 or P3.
How to get it: 1. For the priority field, find a "Priority:" line. If it prints P1, P2 or P3, copy it. If it prints a word, map Urgent to P1, High to P2, Normal to P3.
2. If there is no Priority line, find "Response required within N hours". Take the number N and map it for the priority field: N of 4 or less gives P1; N from 5 to 24 gives P2; N of 25 or more gives P3. (Examples: 2 gives P1, 8 gives P2, 48 gives P3.)
3. If neither line is printed, return an empty string.
When nothing is found: Return an empty string only when neither a Priority line nor a "Response required within" line is printed. If the hours line is printed, always apply the bands in step 2.
Format and check: P1, P2 or P3 only.
## reported_date
Definition: The date the fault was raised or reported.
Where to look: The "Raised:" or "Date raised:" line of the work order. The email "reported on" date is the same date.
How to get it: Dotted dates are day first: 24.03.2026 is 24 March 2026. Do not take the planned completion date.
Format and check: YYYY-MM-DD only, for example 2026-03-24. Always convert and give a single value.
## completed_date
Definition: The date the work was completed.
Where to look: The "Work completed on:" line of the service report.
How to get it: Dotted dates are day first. Do not use "Planned completion".
Format and check: YYYY-MM-DD only, for example 2026-03-25. Always convert and give a single value.
## technician_name
Definition: The technician who did the work.
Where to look: The "Technician:" line of the service report, or the "Assigned to:" line without the company in brackets.
Format and check: The person's name only.
## technician_id
Definition: The technician's ID, in the form T-999. It is never printed; it is looked up from the technician's name.
Where to look: The ID is not in the documents. Read the technician name ("Technician:" or "Assigned to:") and use the memory entry for that name.
How to get it: 1. Find the technician name. 2. Use the memory entry for that name. 3. Copy its technician_id exactly. 4. If there is no entry, return an empty string.
When nothing is found: Return an empty string only when no memory entry matches the name.
## labour_hours
Definition: The hours actually worked.
Where to look: The "Time on site:" line of the service report. Do not use "Estimated labour".
How to get it: Convert to decimal hours. "3:30" is 3.50, "2 h 30 min" is 2.50, and "1.25 h" is 1.25.
Format and check: Always two decimals: 3.00, 2.50.
## downtime_minutes
Definition: The downtime in minutes.
Where to look: The "Downtime:" line of the service report.
Format and check: The integer only, with no unit.
## parts_cost
Definition: The total cost of parts.
Where to look: "Parts total:", or the sum of the amount column of a parts list or csv. The line "Parts used: none" means no parts.
Format and check: Two decimals, with no currency symbol. If there are no parts, give 0.00.
## total_cost
Definition: The total cost of the job: labour hours times rate, plus parts cost.
Where to look: A printed total, if there is one. Otherwise use "Rate:" from the service report.
How to get it: Total cost is labour_hours multiplied by the rate, plus parts_cost.
Format and check: Two decimals.
## warranty
Definition: Whether the job is under warranty.
Where to look: A "Warranty:" line.
How to get it: 1. If a "Warranty:" line is printed, give its value as YES or NO.
2. If no document prints a Warranty line, answer NO.
When nothing is found: For the warranty field only: answer NO, not an empty string.
Format and check: YES or NO, in capitals.
## follow_up
Definition: Whether a follow-up is required.
Where to look: The "Follow-up required:" line of the service report.
How to get it: [x] means YES. [ ] means NO. A printed Yes or No is copied. If there is no such line, give NO.
Format and check: YES or NO, in capitals.

# Output contract
Return one JSON object and nothing else. It has one key per field. Each value is an object:
  {"value": "<the value as text>", "source": "<document name, or empty>", "snippet": "<the short text you relied on, or empty>", "how": "found|derived|mapped|default|not_found"}
Use "" as the value when the field cannot be determined. Do not guess.
