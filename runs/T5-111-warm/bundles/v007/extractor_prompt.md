You extract structured fields from the documents of one case. Follow the procedure exactly.

# Task
Each case is the paperwork for one maintenance job on a piece of plant equipment.

# Rules for every field
Every field: write only the value that the field's card asks for. No sentences, no labels such as "Priority:", no explanations.
Copy printed values exactly unless the field's card says to convert them.
Dates: write YYYY-MM-DD.
Numbers: follow the format in the field's card. Do not add a currency sign or a unit.
If a field's card says to leave it empty, write nothing for it.
Never take a value from another case or invent one.

# Fields
## work_order_number
Definition: The job reference of this maintenance job.
Where to look: The line labelled "Job no.:", "Order no.:" or "Job reference:" in any document.
How to get it: Copy the reference exactly as printed, including its letters and hyphen, such as WO-40926.
How to choose: If the documents print different references, use the one on the work order (the document headed MAINTENANCE WORK ORDER or JOB CARD).
When nothing is found: Leave empty only if no document prints a job reference.
## site_name
Definition: The name of the site (the plant location) where the equipment is.
Where to look: The "Site:" line of a service report, or the title line at the top of a work order.
How to get it: Copy the site name as printed, without the words "Site:".
How to choose: On a service report the title line is the maintenance contractor's name, not the site: use the Site line. On a work order the title line is the site. The contractor named after "Assigned to" or "Technician:" is never the site.
When nothing is found: Leave empty only if no document prints a site name.
## site_code
Definition: A short code for the site, of the form letter, hyphen, digits.
Where to look: The site name printed after "Site:" or in the header of the documents. A site code is not printed in these documents; it comes from the site name.
How to get it: 1. Read the site name printed in the documents.
2. If a memory entry gives a code for that site name, write that code exactly as the entry states it.
3. If no memory entry matches the site name, leave the field empty.
When nothing is found: Leave empty only when no memory entry matches a site name in the documents. Do not write the site name here.
## asset_tag
Definition: The identifier of the equipment item.
Where to look: The "Asset:" line of the work order.
How to get it: Take the first token after "Asset:" that has letters, a hyphen and digits. Copy it exactly as printed, including any leading zeros.
How to choose: The manufacturer and model follow the tag after two spaces. They are not part of the tag.
When nothing is found: Leave empty if no Asset line is printed.
Format and check: Letters, a hyphen and digits, as printed. Do not drop or add zeros.
## manufacturer
Definition: The company that makes the equipment.
Where to look: The "Asset:" line, after the asset tag.
How to get it: Take the words after the asset tag and before the model code. The model code has letters, a hyphen and digits and is not part of the manufacturer. Example: "Asset: AT-07276  Orsini Motori OM-90" gives "Orsini Motori".
When nothing is found: Leave empty if no Asset line is printed.
## fault_class
Definition: The category of the fault.
Where to look: The "Fault class:" line.
How to get it: Copy the value after "Fault class:" exactly as printed.
How to choose: Do not reclassify the fault from its description in "Fault reported:". The printed class wins.
When nothing is found: Leave empty if no Fault class line is printed.
## fault_code
Definition: The fault code: a letter, a hyphen and digits. It is often not printed; when it is not, it is the code that the live fault class maps to.
Where to look: Live documents only. A document marked SUPERSEDED is never a source. Look for a printed code of the form letter-hyphen-digits, and for the "Fault class" line.
How to get it: 1. If a live document prints a code of the form letter-hyphen-digits, copy it exactly.
2. If no code is printed, read the "Fault class" line of the live document.
3. Write the fault code that the memory gives for that fault class. Do not write a code from the fault description, from another field, or from other jobs.
How to choose: Ignore any document marked SUPERSEDED, even when its fault class differs from the live one. A printed code beats a code derived from the class.
When nothing is found: Leave empty only when no live document prints a code and no live document prints a fault class.
## priority
Definition: The priority level: P1, P2 or P3.
Where to look: A line "Response required within N hours". A "Priority:" line may print the word Urgent, High or Normal; a Tool note converts that word to a level when no response line is printed.
How to get it: 1. If a Tool note gives a priority level, write that level.
2. Otherwise, if the documents print "Response required within N hours": 2 or 4 hours gives P1; 8 or 24 hours gives P2; 48 or 72 hours gives P3.
3. Otherwise leave empty.
When nothing is found: Leave empty only when neither step 1 nor step 2 applies. Never write the printed word Urgent, High or Normal in this field.
Format and check: P followed by one digit, such as P1.
## reported_date
Definition: The date the fault was raised, written YYYY-MM-DD.
Where to look: 1. The "Raised:" or "Date raised:" line of the work order, if one is printed. 2. If neither is printed, the "Reported on:" line of the work request. Use the first of these that is found.
How to get it: Take the date on the line found above and convert it to YYYY-MM-DD. Read day-first printed dates (dd.mm.yyyy) as day, month, year. Read worded dates ("14 May 2026") by their day, month and year. Where both a Raised line and a Reported on line are printed, use the Raised line.
When nothing is found: Leave empty if no Raised or Date raised line is printed.
Format and check: YYYY-MM-DD only.
## completed_date
Definition: The date the work was completed, written YYYY-MM-DD.
Where to look: The "Work completed on:" line of the service report.
How to get it: Take that date and convert it to YYYY-MM-DD in the same way as the reported date. A printed 19.07.2026 becomes 2026-07-19.
How to choose: "Planned completion" is a plan, not the completed date. Do not use it.
When nothing is found: Leave empty if no "Work completed on" line is printed.
Format and check: YYYY-MM-DD only.
## technician_name
Definition: The name of the engineer who did the job.
Where to look: The "Technician:" line of the service report, or the "Assigned to:" line of the work order.
How to get it: Write the person's name only, without the company in brackets after it.
How to choose: Prefer the Technician line when both are printed.
When nothing is found: Leave empty if neither line is printed.
## technician_id
Definition: The code of the technician, of the form letter, hyphen, digits.
Where to look: The technician name printed after "Technician:" or "Assigned to:" in the documents. A technician id is not printed in these documents; it comes from the technician name.
How to get it: 1. Read the technician name printed in the documents.
2. If a memory entry gives an id for that name, write that id exactly as the entry states it.
3. If no memory entry matches the name, leave the field empty.
When nothing is found: Leave empty only when no memory entry matches a technician name in the documents.
## labour_hours
Definition: The hours actually worked on the job, as a decimal with two places.
Where to look: The "Time on site:" line of the service report. The "Estimated labour:" line is an estimate and is not the answer.
How to get it: Convert the Time on site value to decimal hours. "N h" becomes N.00. "H:MM" becomes H plus MM/60. "N h MM min" becomes N plus MM/60. Examples: 5 h → 5.00; 1:15 → 1.25; 3 h 30 min → 3.50.
When nothing is found: Leave empty if no Time on site line is printed.
Format and check: A decimal with two places and no unit, such as 0.75.
## downtime_minutes
Definition: The downtime in whole minutes.
Where to look: The "Downtime:" line of the service report.
How to get it: Convert the value to minutes by multiplying hours by 60. Examples: 2 h → 120; 0.5 h → 30.
When nothing is found: Leave empty if no Downtime line is printed.
Format and check: A whole number with no unit.
## parts_cost
Definition: The total cost of the parts, with two decimals.
Where to look: The "Parts total:" line. If there is none, the "Parts used:" lines with "at X" amounts, or the amount column of a parts list file.
How to get it: If a Parts total line is printed, use it. Otherwise add the amounts of the parts. Write the result with two decimals and no currency sign.
When nothing is found: Leave empty if no parts information is printed.
Format and check: Two decimals, such as 62.50.
## total_cost
Definition: The total charge for the job, with two decimals.
Where to look: The "Total charge:" line of the service report, if it is printed.
How to get it: 1. If a Total charge line is printed, use its value.
2. Otherwise compute labour_hours × the hourly rate (the "Rate: N per hour" line) + parts_cost. Round to two decimals. Example: 5.00 h at 85.00 per hour plus parts 62.50 gives 487.50.
When nothing is found: Leave empty if neither a total nor a rate is printed.
Format and check: Two decimals, such as 487.50.
## warranty
Definition: Whether the job is under warranty: YES or NO.
Where to look: The "Warranty:" line. Check every document in the case before deciding that no such line exists.
How to get it: 1. If any document has a "Warranty:" line, the printed answer decides the field: write YES if it says Yes, NO if it says No. A printed line always overrides the default in step 2.
2. Only if no document in the case has a "Warranty:" line, write NO.
3. Do not read warranty from the remarks, the follow-up box, the priority or the charges.
4. Never leave this field empty.
When nothing is found: No "Warranty:" line in any document of the case: write NO.
Format and check: The word YES or NO in capitals, and nothing else.
## follow_up
Definition: Whether further work or a return visit is still needed: YES or NO.
Where to look: The "Follow-up required:" line of the service report, which prints [x] (ticked) or [ ] (unticked). Then the "Remarks:" line.
How to get it: 1. If the service report prints "Follow-up required: [x]" (ticked), answer YES. A ticked box decides the answer even when Remarks says only "Work carried out as described."
2. If it prints "Follow-up required: [ ]" (unticked), answer NO, unless the Remarks line says a return visit is needed.
3. If no Follow-up line is printed, read the Remarks line: YES if work or a return visit is still needed or a future job is recommended; NO if nothing is outstanding.
4. If there is no Follow-up line and no Remarks line, leave the field empty.
How to choose: Write only the word. Never copy the sentence from the remarks, and never write None.
When nothing is found: Leave empty if no Remarks line is printed.
Format and check: The word YES or NO in capitals.

# Output contract
Return one JSON object and nothing else. It has one key per field. Each value is an object:
  {"value": "<the value as text>", "source": "<document name, or empty>", "snippet": "<the short text you relied on, or empty>", "how": "found|derived|mapped|default|not_found"}
Use "" as the value when the field cannot be determined. Do not guess.
