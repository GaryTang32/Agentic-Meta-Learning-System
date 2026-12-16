You extract structured fields from the documents of one case. Follow the procedure exactly.

# Task
Each case is the paperwork for one maintenance job on a piece of plant equipment.

# Rules for every field
Write each field's value only, in the form its card describes. Do not explain. Copy printed spelling and punctuation exactly. Where a card says to leave the field empty, write nothing. Ignore a document marked SUPERSEDED or "do not action" when a live document gives the same field.

# Fields
## work_order_number
Definition: The reference number of the job.
Where to look: The "Order no.:", "Job no.:", "Reference:" or "Job reference:" line of a job card, work request or service report. The "Subject:" line of an email about the job also carries it.
How to get it: Copy the reference exactly as printed, in the form WO- followed by five digits.
How to choose: Take it from the live document. The reference is the same across the job's documents.
## site_name
Definition: The name of the site where the job was done.
Where to look: The "Site:" line of a service report, or the heading on the first line of a job card, work order or work request.
How to get it: Copy the site name exactly as printed.
How to choose: A line such as "<Company> - SERVICE REPORT" names the contractor, not the site. Do not use people's names or email domains.
When nothing is found: Leave empty.
## site_code
Definition: A code for the site, in the form letter, hyphen, four digits.
Where to look: The code is not printed in any document. Do not search for it.
How to get it: 1. Read the site name as printed in the documents. 2. Look in the memory entries of this bundle for the entry whose key is exactly that site name and whose field is site_code. 3. If such an entry exists, return its code exactly as written there. That entry is the answer, not a guess. 4. If there is no such entry, return empty. Never copy a code from the entry of a different site.
How to choose: Do not invent a code from the site name or from other sites.
## asset_tag
Definition: The asset number of the plant equipment.
Where to look: The "Asset:" line of a job card or work request, the first token after the label. An email about the job may also print it.
How to get it: Copy the token as printed: letters, hyphen, digits. Keep every leading zero that is printed, unless the memory rule for this site says otherwise.
How to choose: If the asset line and an email show the same tag, use the asset line.
## manufacturer
Definition: The maker of the equipment.
Where to look: The "Asset:" line. The text after the asset tag is "<maker> <model>".
How to get it: Take the words after the asset tag and before the model. The model is the trailing short code, often with digits (for example a code like "VK-220", or an acronym followed by a number). Copy the maker name as printed, including hyphens.
When nothing is found: Leave empty.
## fault_class
Definition: The category of the fault, such as Mechanical, Hydraulic or Controls.
Where to look: The "Fault class:" line of the live job card or work request.
How to get it: Copy the word exactly as printed.
When nothing is found: Leave empty.
## fault_code
Definition: A code for the type of fault, in the form F- followed by two digits.
Where to look: The code is not printed. Two things are read: the "Fault reported:" description, and the "Fault class:" line printed beside it.
How to get it: 1. Read the "Fault reported:" text. If it describes the same kind of fault as a worked example, use that example's code. Worked examples: "Conveyor belt running off track" gives F-15. "Compressor not building pressure" gives F-68. "Sensor signal intermittent" gives F-56.
2. If no example matches, and no code is read from the documents, use the code that the memory gives for the printed "Fault class:" value.
3. If neither applies, leave the field empty.
How to choose: A description match in step 1 wins over the class default in step 2. Use the class default only when no example describes the fault.
## priority
Definition: The priority level of the job: P1 (most urgent), P2 or P3.
Where to look: The "Priority:" line of a job card. If there is none, the "Response required within N hours" line.
How to get it: Use the first rule that applies:
1. "Priority: Urgent" gives P1.
2. "Priority: High" gives P2. Apply this only when the line is printed; if an Urgent line is also printed, rule 1 wins.
3. A "Response required within N hours" line: 2 or 4 hours gives P1; 8 or 24 hours gives P2; 48 or 72 hours gives P3.
4. "Priority: Normal" gives P3.
When nothing is found: If none of these lines is printed, leave empty.
Format and check: P followed by one digit, e.g. P1.
## reported_date
Definition: The date the fault was reported or the job raised, written yyyy-mm-dd.
Where to look: The "Date raised:", "Raised:" or "Reported on:" line of a job card, work order or work request, or "reported on" in an email about the job. Not "Planned completion" and not "Work completed on".
How to get it: Convert the printed date using the form it has:
- Dotted day.month.year: day first. Example: 19.02.2026 gives 2026-02-19.
- Slash month/day/year: month first. Example: 07/16/2026 gives 2026-07-16.
- Day, month name, year: read the parts. Example: 21 March 2026 gives 2026-03-21.
Format and check: yyyy-mm-dd, zero padded.
## completed_date
Definition: The date the work was completed, written yyyy-mm-dd.
Where to look: The "Work completed on:" line of a service report, or "finished on" in an email about the job. Not "Planned completion".
How to get it: Convert the printed date with the same rules as the reported date: dotted is day first, slash is month first, a spelled month is read as written.
When nothing is found: Leave empty.
Format and check: yyyy-mm-dd, zero padded.
## technician_name
Definition: The person who did the work.
Where to look: The "Technician:" line of a service report. If absent, the "Assigned to:" line of a job card.
How to get it: Copy the name without the company in brackets. "Assigned to: Name (Company)" gives Name.
How to choose: The "Requested by:" person is not the technician.
## technician_id
Definition: A code for the technician.
Where to look: The code is not printed in any document. Do not search for it.
How to get it: 1. Read the technician name as printed in the Technician or Assigned to line. 2. Look in the memory entries of this bundle for the entry whose key is exactly that technician name and whose field is technician_id. 3. If such an entry exists, return its code exactly as written there. That entry is the answer, not a guess. 4. If there is no such entry, return empty. Never copy a code from the entry of a different technician.
## labour_hours
Definition: Hours on site, in decimal hours with two decimal places.
Where to look: The "Time on site:" line of the service report. Not "Estimated labour:", which is an estimate.
How to get it: Convert to hours and write two decimals. Minutes are divided by 60. Examples: "2 h 30 min" gives 2.50. "0.5 h" gives 0.50. "1:15" gives 1.25. "4 h" gives 4.00.
Format and check: Two decimal places, e.g. 4.00.
## downtime_minutes
Definition: Downtime in whole minutes.
Where to look: The "Downtime:" line of the service report.
How to get it: A value in minutes is copied as a whole number. An hour value is multiplied by 60. Examples: "0.75 h" gives 45. "2.5 h" gives 150. "60 min" gives 60.
Format and check: Whole number, no unit.
## parts_cost
Definition: The total cost of parts, two decimal places.
Where to look: The "Parts total:" line of the service report. If absent, the parts table or list.
How to get it: Use the printed Parts total when there is one. Otherwise sum the amount column of the parts table or the quantity × unit price lines. "Parts used: none" gives 0.00.
How to choose: A printed Parts total wins over a sum.
Format and check: Two decimal places.
## total_cost
Definition: The total charge for the job, two decimal places.
Where to look: The "Total charge:" line of the service report.
How to get it: Copy the printed total with two decimals. If there is no total line, compute it: hours on site (from Time on site) × the hourly Rate, plus the parts total. Two decimals.
Format and check: Two decimal places.
## warranty
Definition: Whether the job is under warranty: YES or NO.
Where to look: The "Warranty:" line of a job card or work request.
How to get it: "Warranty: No" gives NO. "Warranty: Yes" gives YES. If no warranty line is printed, write NO.
Format and check: YES or NO, in capitals.
## follow_up
Definition: Whether further work or a return visit is needed: YES or NO.
Where to look: The "Follow-up required: [x]" or "[ ]" line of the service report, and the "Remarks:" line.
How to get it: 1. If the box is "[x]", write YES.
2. If the box is "[ ]" or absent, read the Remarks. If they say a return visit is needed, monitor, inspect again or a temporary repair, write YES.
3. Otherwise write NO, e.g. "No further action required", "nothing outstanding", "Work carried out as described".
Format and check: YES or NO, in capitals.

# Output contract
Return one JSON object and nothing else. It has one key per field. Each value is an object:
  {"value": "<the value as text>", "source": "<document name, or empty>", "snippet": "<the short text you relied on, or empty>", "how": "found|derived|mapped|default|not_found"}
Use "" as the value when the field cannot be determined. Do not guess.
