You extract structured fields from the documents of one case. Follow the procedure exactly.

# Task
Each case is the paperwork for one maintenance job on a piece of plant equipment.

# Rules for every field
Copy each value as printed in the documents, unless the field's card says to convert it. Output only the value: no words, no units, no explanation. Dates are YYYY-MM-DD. Money and hours have two decimal places. Minutes are whole numbers. Where a field's card gives no rule for when the value is not found, write an empty value and do not invent one.

# Fields
## work_order_number
Definition: The job's own reference number, in the form WO- followed by digits.
Where to look: The header of the work order or job card ("Order no.", "Job no.", "Reference"), and the "Job reference" line of the service report.
Format and check: Keep the WO- prefix and the digits exactly as printed.
## site_name
Definition: The plant or site where the equipment is, by its name.
Where to look: The "Site:" line of the service report. If there is none, the title line at the top of the work order or job card.
How to choose: Do not use the name of the contractor company, which appears in the report header or in brackets after the technician. The site is the place where the equipment is.
Format and check: The name exactly as printed.
## site_code
Definition: The site code: one letter, a hyphen, then four digits.
Where to look: 1. Search every document for a code of this form, in any header, line or footer.
How to get it: 1. If a code of this form is printed in any document, copy it exactly.
2. If none is printed, check whether a memory note for site_code is shown for this site name. If one is, copy its value exactly.
3. If neither applies, write an empty value.
When nothing is found: Write an empty value when no code is printed and no memory note supplies one. Do not derive a code from the site name yourself.
## asset_tag
Definition: The equipment's asset tag, in the form AT- followed by digits.
Where to look: The "Asset:" line of the work order or job card. The same tag appears in the emails and the service report.
How to choose: If the tag differs between documents, use the one on the work order or job card.
Format and check: Copy exactly as printed, including every digit and any leading zero. Do not shorten it.
## manufacturer
Definition: The maker of the equipment.
Where to look: The "Asset:" line of the work order or job card, which reads: tag, then maker, then model.
How to get it: Take the words after the asset tag and before the model. The model is the final part, a code with letters and digits, often with a hyphen. Drop it. The maker can be two or three words and may contain "&", a hyphen or a full stop. Example shape: "AT-00000 Make Name Model-12" gives "Make Name".
## fault_class
Definition: The category of the fault, one word or short phrase.
Where to look: The "Fault class:" line of the work order or job card.
How to get it: Copy it exactly. Do not use the free text under "Fault reported".
## fault_code
Definition: A fault code in the form letter, hyphen, two digits (for example F-30). It is often not printed; when it is not, the value supplied by memory for this case is used.
Where to look: Search every document for a code of the form letter, hyphen, two digits. If a code is printed, copy it exactly.
How to get it: 1. Search every document for a code of the form letter, hyphen, two digits.
2. If one is printed, copy it exactly and stop.
3. If none is printed, look for a fault_code entry in the memory for this case. If one is supplied, copy its value exactly.
4. If there is no printed code and no supplied value, write an empty value. Do not derive a code from the fault text.
When nothing is found: Write an empty value. Do not derive a code from the fault class or the fault text.
## priority
Definition: The priority, as P1, P2 or P3. P1 is the most urgent.
Where to look: First the "Priority:" line of the work order. If there is none, the "Response required within N hours" line.
How to get it: 1. If a "Priority:" line is printed: the most urgent word (Urgent or similar) gives P1, a routine word (Normal or similar) gives P3, and anything between gives P2.
2. If there is no priority line but a response window is printed: 8 hours or less gives P2, 72 hours or more gives P3, and a window between these gives P2.
Format and check: P1, P2 or P3 only.
## reported_date
Definition: The date the fault was reported or the job was raised.
Where to look: The "Raised:", "Date raised:" or "Reported on:" line of the work order or job request. If there is none, the date in the email body after "was reported on".
How to get it: Convert to YYYY-MM-DD. A date with a month name is day, month name, year: "12 March 2026" gives 2026-03-12. A dotted date is day.month.year: "05.02.2026" gives 2026-02-05.
Format and check: YYYY-MM-DD only.
## completed_date
Definition: The date the work was completed.
Where to look: The "Work completed on:" line of the service report.
How to get it: Convert to YYYY-MM-DD with the same rules as reported_date: month names are day first, dotted dates are day.month.year.
How to choose: Not "Planned completion", which is the plan, and not the date the job was raised.
Format and check: YYYY-MM-DD only.
## technician_name
Definition: The name of the person who did the work.
Where to look: The "Technician:" line of the service report. If there is none, the "Assigned to:" line of the work order.
How to get it: Take the name only. Drop any company name in brackets.
## technician_id
Definition: The technician code: the characters T- followed by digits.
Where to look: 1. Search every document for a code of this form, in any header, line or footer.
How to get it: 1. If a code of this form is printed in any document, copy it exactly.
2. If none is printed, check whether a memory note for technician_id is shown for this technician name. If one is, copy its value exactly.
3. If neither applies, write an empty value.
When nothing is found: Write an empty value when no code is printed and no memory note supplies one. Do not derive a code from the technician's name yourself.
## labour_hours
Definition: The hours on site, as decimal hours with two decimal places.
Where to look: The "Time on site:" line of the service report. Not "Estimated labour", which is the plan.
How to get it: Convert to decimal hours. "3 h" gives 3.00. "6 h 30 min" gives 6.50, since 30 minutes is 0.5 hours. "2 h 15 min" gives 2.25. "1:30" means 1 hour 30 minutes and gives 1.50.
Format and check: Two decimal places, no unit.
## downtime_minutes
Definition: The downtime in whole minutes.
Where to look: The "Downtime:" line of the service report.
How to get it: If the line is in minutes, copy the number. If it is in hours, multiply by 60: "2.5 h" gives 150, "0.5 h" gives 30.
Format and check: A whole number, no unit.
## parts_cost
Definition: The total cost of the parts used, with two decimal places.
Where to look: The "Parts total:" line of the service report. If there is none, the amount column of the parts list.
How to get it: If a total line is printed, copy its number. If only a parts list is printed, add the amount column. If the parts line says "none", the value is 0.00.
Format and check: Two decimal places, no currency sign.
## total_cost
Definition: The total charge for the job, labour plus parts, with two decimal places.
Where to look: The "Total charge:" line of the service report, if printed.
How to get it: If there is no total line, compute labour_hours × the rate per hour (the "Rate:" line), then add parts_cost. Round to two decimal places. The computed total matched the label in every training case checked.
Format and check: Two decimal places, no currency sign.
## warranty
Definition: Whether the job is under warranty: YES or NO.
Where to look: The "Warranty:" line of the work order or job card.
How to get it: If printed Yes, write YES. If printed No, write NO.
When nothing is found: If there is no warranty line, write NO. Most jobs are NO.
Format and check: YES or NO only.
## follow_up
Definition: Whether a follow-up visit is needed: YES or NO.
Where to look: The "Follow-up required:" checkbox of the service report, and the "Remarks:" line.
How to get it: 1. If the checkbox is ticked (for example [x]), write YES.
2. If the checkbox is empty ([ ]), write NO.
3. If there is no checkbox, read the remarks. If they say a part is on order or a second visit is needed, write YES. Otherwise write NO.
Format and check: YES or NO only. Do not write a sentence.

# Output contract
Return one JSON object and nothing else. It has one key per field. Each value is an object:
  {"value": "<the value as text>", "source": "<document name, or empty>", "snippet": "<the short text you relied on, or empty>", "how": "found|derived|mapped|default|not_found"}
Use "" as the value when the field cannot be determined. Do not guess.
