You extract structured fields from the documents of one case. Follow the procedure exactly.

# Task
Each case is the paperwork for one maintenance job on a piece of plant equipment.

# Rules for every field
Read only the documents that do not carry the line SUPERSEDED. If a document is marked SUPERSEDED, ignore every value in it and use the other copy of the order.
Output only the value the field asks for, in the form its card states.
If the value is not printed and cannot be derived by the card's rule, return empty. Do not guess, and do not copy a value from another field.

# Fields
## work_order_number
Definition: The order's reference number, as printed.
Where to look: The line "Job reference:", "Reference:", "Job no.:" or "Order no.:" in a non-superseded document. The email subject line carries the same number.
How to choose: All copies carry the same number. Take it from the work request or work order first.
When nothing is found: Empty.
Format and check: Copy the form printed, letters, hyphen, digits.
## site_name
Definition: The name of the site where the job was done.
Where to look: The "Site:" line on the service report. If there is none, the title line at the top of the work request or work order.
How to choose: Use the name exactly as printed. The company in brackets after a technician's name is the contractor, not the site.
Format and check: Copy the name as printed.
## site_code
Definition: The site code used by the maintenance system.
Where to look: No document in this set prints it. Read the site name printed on the current work order.
How to get it: 1. Read the site name printed on the current work order.
2. If a memory entry for that site name is loaded, return its site code.
3. If no entry is loaded for that name, return empty. Do not derive a code from any other value.
## asset_tag
Definition: The asset tag printed after "Asset:".
Where to look: The "Asset:" line in a non-superseded work request or work order. The tag is the first word after the label.
How to get it: Copy the tag exactly as printed, including every leading zero. Do not add or remove zeros. The words after the tag are the manufacturer and model, not part of the tag.
When nothing is found: Empty.
## manufacturer
Definition: The maker of the asset.
Where to look: The "Asset:" line, after the asset tag.
How to get it: 1. Take the words after the tag. 2. Remove the model code at the end, which is a short group of letters and digits (it may be separated by a hyphen or a space). 3. Keep the maker's name as printed, with its hyphens and spaces.
## fault_class
Definition: The category of the fault.
Where to look: The "Fault class:" line.
How to choose: Use the non-superseded document. If the line appears twice in one document, use the first.
When nothing is found: Empty.
Format and check: Copy the word as printed.
## fault_code
Definition: A code for the fault from the maintenance system.
Where to look: No document prints it. Read the "Fault class" line of the current job card or work order. Ignore any document marked superseded.
How to get it: 1. Read the fault class printed on the current document.
2. If a memory entry for that fault class is loaded, return its fault code.
3. If no entry is loaded for that class, return empty. Do not choose a code from the fault text.
## priority
Definition: The job priority, as P1, P2 or P3.
Where to look: The "Priority:" line in a non-superseded work request or work order. If there is no Priority line, the "Response required within N hours" line.
How to get it: 1. If there is a Priority line: Urgent gives P1, High gives P2, Normal gives P3. 2. If there is no Priority line but there is a Response line: 4 hours or less gives P1, 8 or 24 hours gives P2, more than 24 hours gives P3. 3. Otherwise return empty.
Format and check: P1, P2 or P3 only. Never the word.
## reported_date
Definition: The date the fault was reported, written YYYY-MM-DD.
Where to look: The "Reported on:", "Raised:" or "Date raised:" line in a non-superseded work request or work order. Not the planned completion date.
How to get it: 1. Find the date as printed. 2. Read it by its form: a date with slashes is month first (MM/DD/YYYY); a date with dots is day first (DD.MM.YYYY); a date with a month name is read in the usual way. 3. Write it as YYYY-MM-DD, with a leading zero on day and month.
When nothing is found: Empty.
Format and check: YYYY-MM-DD.
## completed_date
Definition: The date the work was finished, written YYYY-MM-DD.
Where to look: The "Work completed on:" line on the service report. Not the planned completion and not the date raised.
How to get it: Read the date by its form and write it as in reported_date: slash form is month first, dot form is day first, then YYYY-MM-DD.
When nothing is found: Empty.
## technician_name
Definition: The name of the engineer who did the work.
Where to look: The "Technician:" line on the service report. If there is none, the name before the bracket on the "Assigned to:" line.
Format and check: The name only. No company and no brackets.
## technician_id
Definition: A code for the engineer.
Where to look: No document in this set prints it. Read the technician name as printed.
How to get it: 1. Read the technician name as printed on the work order.
2. If a memory entry for that name is loaded, return its technician id.
3. If no entry is loaded for that name, return empty. Do not derive an id from anything else.
## labour_hours
Definition: The hours on site, as decimal hours with two decimal places.
Where to look: The "Time on site:" line on the service report.
How to get it: 1. If the time is written as hours and minutes separated by a colon, hours = hours + minutes / 60. 2. If it is written "X h Y min", do the same. 3. If it is written "X h" or as a decimal of hours, use that number. 4. Write two decimal places, always.
When nothing is found: Empty.
Format and check: Two decimal places, for example 2.00, not 2.
## downtime_minutes
Definition: The downtime in whole minutes.
Where to look: The "Downtime:" line on the service report.
How to get it: 1. If it is in hours, multiply by 60. 2. If it is in minutes, keep the number. 3. Write an integer.
## parts_cost
Definition: The total cost of the parts, two decimal places.
Where to look: The "Parts total:" line. If there is none, the parts list: "Parts used:" lines, or a parts table in another document.
How to get it: 1. If a parts total is printed, copy it with two decimals. 2. Otherwise, for each part take quantity × unit price, and add them. A "qty x name at price" line gives price per unit. A table line gives its amount column. 3. If the job used no parts, write 0.00.
## total_cost
Definition: The total charge for the job, two decimal places.
Where to look: The "Total charge:" line on the service report, or a total printed on the work order.
How to get it: 1. If a total is printed, copy it with two decimals. 2. Otherwise, total = labour hours × the rate on the "Rate:" line + parts total, to two decimals. Use the hours from Time on site.
## warranty
Definition: Whether the job is under warranty: YES or NO. Always answer YES or NO. Never leave it empty.
Where to look: The line "Warranty:" on a non-superseded work request, work order, job card or service report. Ignore any document marked SUPERSEDED.
How to get it: 1. Look for a line beginning "Warranty:" in every non-superseded document.
2. If such a line is found, copy its value: "Yes" gives YES, "No" gives NO.
3. If no non-superseded document prints a Warranty line, answer NO. The absence of the line is the answer, so do not return empty.
4. Do not infer the value from the manufacturer, the asset, the priority, the fault or the technician. None of these decides it.
When nothing is found: NO, as in step 3.
Format and check: YES or NO.
## follow_up
Definition: Whether further work is needed after this visit, YES or NO.
Where to look: 1. The "Follow-up required:" checkbox on the service report. 2. The "Remarks:" line of the service report.
How to get it: 1. If the checkbox is printed: "[x]" gives YES and "[ ]" gives NO. 2. If there is no checkbox: read the Remarks. If they recommend, monitor, or ask for an inspection or a replacement later, the answer is YES. If they say nothing is outstanding, the work is closed, or no further action is required, the answer is NO.
Format and check: YES or NO.

# Output contract
Return one JSON object and nothing else. It has one key per field. Each value is an object:
  {"value": "<the value as text>", "source": "<document name, or empty>", "snippet": "<the short text you relied on, or empty>", "how": "found|derived|mapped|default|not_found"}
Use "" as the value when the field cannot be determined. Do not guess.
