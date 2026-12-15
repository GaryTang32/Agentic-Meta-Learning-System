You extract structured fields from the documents of one case. Follow the procedure exactly.

# Task
Each case is the paperwork for one maintenance job on a piece of plant equipment.

# Rules for every field
Write only the value the field asks for: no sentence from the documents, no quotes, no "Label:" prefix.
Copy identifiers exactly as printed, including leading zeros and hyphens.
The job's own paperwork (work order or job card) gives the asset, the site, the raised date and the request. The service report gives the work done: technician, time on site, rate, parts, downtime, remarks and the completion date.
A company name is never a site name or a person's name. Names in brackets after "Assigned to" or in the service report header are companies.
Dates: dotted dates are day first (DD.MM.YYYY). Dates written with a month name are day, month, year.
Leave a field empty only when no source line for it exists in any document.

# Fields
## work_order_number
Definition: The job's own reference number: "WO-" followed by five digits.
Where to look: The line labelled "Job no.", "Job reference" or "Order no." in any document. The same number normally appears in every document of the case.
How to get it: Copy the WO- number exactly as printed. If documents show different WO- numbers, prefer the one on the work order or job card (the document with the "Asset:" line).
## site_name
Definition: The customer site where the equipment is, as its name is printed.
Where to look: The "Site:" line of the service report, or the title line at the top of the work order or job card.
How to get it: Copy the full name as printed, without trailing punctuation.
How to choose: The site is the customer's location. It is not the company that did the work (the service provider named in the report header or after "Assigned to"). Prefer the "Site:" line when both exist.
## site_code
Definition: A short site code: a letter, a dash, four digits. It is a code for the customer site, not printed on the documents of most cases.
Where to look: First search every document for a code of this shape. If none is printed, use the site name to find the code (see how_to_get).
How to get it: 1. If a code of this shape is printed in a document, copy it exactly.
2. Otherwise, take the site name from the "Site:" line or title, and use the code mapped to that name in memory.
3. If the site name has no mapped code, leave the field empty. Do not invent a code, and do not use a number from another field.
## asset_tag
Definition: The plant asset's tag: two letters, a dash, digits.
Where to look: The "Asset:" line of the work order or job card.
How to get it: The tag is the first token after "Asset:". Copy it as printed, including every digit and any leading zero. The words after the tag are the manufacturer and model, not part of the tag.
Format and check: Two letters, dash, digits, as printed.
## manufacturer
Definition: The name of the equipment maker.
Where to look: The "Asset:" line, after the asset tag.
How to get it: Take the words after the asset tag and before the model code at the end. The model code is letters, a dash and digits (a worked example: "Asset: AT-00000 Acme Pumps P-1" gives "Acme Pumps"). Copy the maker name only.
## fault_class
Definition: The category of the fault: a short category word.
Where to look: The "Fault class:" line.
How to get it: Copy the word or words after "Fault class:" exactly as printed. Do not use the "Fault reported" sentence, which describes the fault but is not the class.
## fault_code
Definition: A short fault code: a letter, a dash, two digits. It is not printed in these documents; it is a fixed code for the fault class.
Where to look: Search every document for a code of this shape.
How to get it: 1. Find the fault class on the current document (the active work order or job card, not a superseded one).
2. If that class has a mapped code, write it.
3. Otherwise leave the field empty. Do not invent a code and do not derive one from the fault text.
## priority
Definition: The job's priority: P1 (most urgent) to P3 (routine). Written as P and one digit.
Where to look: The "Priority:" line if one is printed, and the response line on the job card ("Response required within N hours").
How to choose: Work through these in order and stop at the first that applies.
1. A "Priority:" line: Urgent → P1; Normal → P3. For another word, choose P1 for the most urgent and P3 for routine.
2. A response line: within 4 hours → P1; within 24 hours → P2.
3. Neither: write P3.
Format and check: P followed by one digit, for example P2.
## reported_date
Definition: The date the job was raised.
Where to look: The "Date raised:" or "Raised:" line of the work order or job card.
How to get it: Convert the printed date to YYYY-MM-DD. A dotted date is day first: "04.07.2026" is 2026-07-04. A date with a month name is day, month, year: "10 May 2026" is 2026-05-10.
Format and check: YYYY-MM-DD only. Never the printed form.
## completed_date
Definition: The date the work was actually done.
Where to look: The "Work completed on:" line of the service report.
How to get it: Convert the printed date to YYYY-MM-DD, using the same day-first rule as the raised date.
How to choose: Never use "Planned completion". That is a planned date, not the date the work was done.
Format and check: YYYY-MM-DD only.
## technician_name
Definition: The person who did the work.
Where to look: The "Technician:" line of the service report, or the "Assigned to:" line of the work order.
How to get it: Copy the person's name only. Drop any company name in brackets after it.
## technician_id
Definition: A technician code: a letter, a dash, three digits. It is not printed in these documents; it is a fixed code for the technician's name.
Where to look: Search every document for a code of this shape.
How to get it: 1. Find the technician's name on the current document (Technician or Assigned to).
2. If that name has a mapped code, write it.
3. Otherwise leave the field empty. Do not invent a code and do not derive one from anything else.
## labour_hours
Definition: The hours actually spent on site, in decimal hours with two decimal places.
Where to look: The "Time on site:" line of the service report. Ignore "Estimated labour": it is a plan, not the work done.
How to get it: 1. Read the Time on site value.
2. If it is H:MM, hours = H + MM/60. Minutes are not decimal: "1:15" gives 1.25.
3. If it is "N h" or "N h MM min", convert the same way: "3 h 00 min" gives 3.00.
4. Write two decimals: 5 gives 5.00.
Fallback only if there is no Time on site line: use the Estimated labour value, converted the same way.
Format and check: Decimal hours with two decimal places, for example 0.75 or 5.00.
## downtime_minutes
Definition: The downtime in whole minutes.
Where to look: The "Downtime:" line of the service report.
How to get it: Convert to minutes: "2 h" gives 120; "0.75 h" gives 45; "7 h" gives 420. Write an integer with no unit.
Format and check: Whole minutes, digits only.
## parts_cost
Definition: The total cost of parts used on the job, in currency units with two decimal places, before labour.
Where to look: The "Parts used:" lines of the service report, and a "Parts total:" line if one is printed.
How to get it: 1. If a "Parts total:" line is printed, copy its value.
2. Otherwise take each line under "Parts used:". A line has the form "N x Item at P": N is the quantity and P is the unit price. Line total = N × P. Add the line totals.
3. Example: "2 x Contactor 24V 40A at 88.00" is 2 × 88.00 = 176.00, not 88.00.
4. Write the sum with two decimals. A single line "1 x Filter at 12.50" gives 12.50.
Format and check: Two decimal places, no currency sign.
## total_cost
Definition: The total charge for the job, labour and parts together, with two decimal places.
Where to look: The "Total charge:" line of the service report. If none, the Rate line and the parts cost.
How to get it: 1. If a "Total charge:" line is printed, copy it.
2. Otherwise compute: labour_hours (the value you wrote for labour_hours) × the hourly Rate, plus the parts_cost value (the value you wrote for parts_cost, which is the sum of quantity × unit price over the parts lines, not a single unit price). Round to two decimals.
3. Example: labour_hours 1.25 at Rate 85.00 with 2 x Contactor at 88.00 gives 1.25 × 85.00 + 176.00 = 282.25.
Format and check: Two decimal places, no currency sign.
## warranty
Definition: Whether the job is under warranty: YES or NO.
Where to look: The "Warranty:" line of the job card or work order.
How to get it: If a Warranty line says yes, write YES. If it says no, write NO. If no document has a Warranty line, write YES: in the training cases, every case with no Warranty line is labelled YES.
Format and check: YES or NO, in capitals.
## follow_up
Definition: Whether further work is still needed after this job: YES or NO.
Where to look: The "Remarks:" line of the service report.
How to choose: Write YES when the remarks say work is still needed: a return visit, a temporary repair, a replacement or repair recommended for later. Write NO when the remarks say no further action is required, or that nothing is outstanding. If there is no Remarks line, write NO.
Format and check: YES or NO only. Never copy the remarks sentence.

# Output contract
Return one JSON object and nothing else. It has one key per field. Each value is an object:
  {"value": "<the value as text>", "source": "<document name, or empty>", "snippet": "<the short text you relied on, or empty>", "how": "found|derived|mapped|default|not_found"}
Use "" as the value when the field cannot be determined. Do not guess.
