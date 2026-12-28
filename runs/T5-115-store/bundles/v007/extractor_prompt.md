You extract structured fields from the documents of one case. Follow the procedure exactly.

# Task
Each case is the paperwork for one maintenance job on a piece of plant equipment.

# Rules for every field
Return only the value for the field, with no words around it and no sentence copied from the documents.
Copy printed text exactly unless the field's card says to convert it.
If the card says a value is not printed in the documents, return an empty string.
Read each field only from the line that its card names. Do not take values from the email body, the requester, or the contractor name.

# Fields
## work_order_number
Definition: The job reference that identifies the work order. The same value normally appears on every document of the case.
Where to look: The "Job reference:", "Order no.:", "Job no.:" or "Reference:" line of the work request, job card or service report. The subject line of the email also carries it.
How to get it: Copy the reference exactly as printed, including its letters and dash, for example WO-40719 unchanged.
How to choose: The documents normally agree. If they do not, use the one on the work request.
When nothing is found: Empty string.
Format and check: As printed.
## site_name
Definition: The plant or site where the job was done.
Where to look: The "Site:" line of the service report. The name printed at the top of the work request or job card is also the site.
How to get it: Copy the full site name as printed, for example Corran Bay Terminal.
How to choose: Use the "Site:" line when it exists. Do not use the contractor's name (for example Ashgrove Maintenance or Corbel Engineering Ltd), the requester, or the email domain.
When nothing is found: Empty string.
Format and check: As printed.
## site_code
Definition: A short code for the site in the form S-nnnn. It is printed in some documents. Where it is not, the site's code is held in memory against the site name.
Where to look: Search the documents for an S- code. Then note the site name in the header or the service report.
How to get it: 1. If an S- code is printed in the documents, copy it. A printed code always wins.
2. If no S- code is printed, find the site name. If a memory entry gives the site code for that site name, copy that code.
3. Otherwise return an empty string.
This is a lookup: copy the memory value and do not build a code from the name.
When nothing is found: Empty string.
Format and check: S-nnnn.
## asset_tag
Definition: The tag number of the piece of equipment.
Where to look: The "Asset:" line of the work request or job card. The email may also name it.
How to get it: 1. Find the "Asset:" line and copy the tag exactly as printed.
2. If a site rule for asset_tag is in memory for this site, apply it to the copied tag. The site rule overrides the next step for this site only.
3. Otherwise keep the tag exactly as printed, letters, dash and all digits, including leading zeros.
How to choose: Use the tag on the "Asset:" line of the work request.
When nothing is found: Empty string.
Format and check: As printed, AT-nnnnn.
## manufacturer
Definition: The company that makes the equipment, as its name is printed on the Asset line. One company, one value.
Where to look: The text after the asset tag on the "Asset:" line.
How to get it: 1. Take the words after the asset tag on the "Asset:" line.
2. Drop the first word that contains a digit and everything after it. That is the model.
3. Drop any short all-capital code at the end of what is left: one to three capital letters with no digit (for example "CR", "TP", "HD"). Such a code is a model prefix or an abbreviation, not part of the company name.
4. Return the remaining words as the manufacturer. Return only one value, even if the Asset line or the rest of the document seems to show the name in two forms.
When nothing is found: Empty string.
Format and check: The company name as printed, without the model, without any trailing capital code, and without a second value. Example: the text "Sumida Pneumatics SP-7" gives "Sumida Pneumatics"; the text "Calder & Rowe CR" gives "Calder & Rowe".
## fault_class
Definition: The category of the fault.
Where to look: The "Fault class:" line of the work request or job card.
How to get it: Copy the word as printed, with the same capitalisation.
When nothing is found: Empty string.
Format and check: As printed.
## fault_code
Definition: The fault code in the form F-nn. It is printed on the active order only when a code is shown. Otherwise it follows from the fault class of the active order.
Where to look: Search the active order for a printed F- code. Ignore any document marked SUPERSEDED, and read the fault class from the active order only.
How to get it: 1. If the active order prints an F- code, copy it exactly.
2. If no F- code is printed, take the fault class printed on the active order and use the code that the memory entry for that class gives.
3. Do not build a code from the fault description or any other text.
When nothing is found: Empty string, only when there is no printed F- code and no fault class on the active order.
Format and check: F-nn, two digits after the hyphen.
## priority
Definition: The priority of the job: P1, P2 or P3.
Where to look: The work request, job card or work order that is not marked "SUPERSEDED" or "do not action". Use only the documents that are not superseded. The "Response required within N hours" line and the "Priority:" line are both read from them.
How to choose: 1. Ignore any document marked SUPERSEDED or "do not action". Read the response window and the Priority line only from the other documents.
2. If a response window is printed, use its hours with these bands, which are thresholds and not the nearest bucket: 2 hours or less → P1; more than 2 and up to 24 hours → P2; more than 24 and up to 72 hours → P3. For example, 4 hours and 8 hours → P2, and 48 hours → P3.
3. If there is no response window, use the "Priority:" word: High → P2; Normal → P3; Urgent → P1.
4. If both appear, the window decides.
When nothing is found: P2.
When nothing is found: P2.
Format and check: P1, P2 or P3 only.
## reported_date
Definition: The date the fault was reported.
Where to look: The "Raised:" or "Date raised:" line of the work request or job card, or "Reported on:" on the work request. The email may say "reported on".
How to get it: Convert to ISO form YYYY-MM-DD. Numeric dates are month first (MM/DD/YYYY). Written dates are day, month, year. Examples: 05/21/2026 → 2026-05-21; 4 June 2026 → 2026-06-04.
How to choose: Use the work request line first. Use the email date only if no other date is printed.
When nothing is found: Empty string.
Format and check: YYYY-MM-DD.
## completed_date
Definition: The date the work was completed.
Where to look: The "Work completed on:" line of the service report.
How to get it: Convert to ISO form YYYY-MM-DD. Numeric dates are month first. Written dates are day, month, year. Examples: 05/23/2026 → 2026-05-23; 9 June 2026 → 2026-06-09.
How to choose: Use the "Work completed on:" date. Do not use the planned completion date or the email date.
When nothing is found: Empty string.
Format and check: YYYY-MM-DD.
## technician_name
Definition: The name of the person who did the work.
Where to look: The "Technician:" line of the service report.
How to get it: Copy the name only, without brackets or the contractor name.
How to choose: If there is no "Technician:" line, use the name in the "Assigned to:" line before the bracketed contractor name.
When nothing is found: Empty string.
Format and check: As printed.
## technician_id
Definition: A code for the technician in the form T-nnn. It is printed in some documents. Where it is not, the technician's code is held in memory against the technician's name.
Where to look: Search the documents for a T- code. Then note the technician's name in the "Technician" or "Assigned to" line.
How to get it: 1. If a T- code is printed in the documents, copy it. A printed code always wins.
2. If no T- code is printed, find the technician's name. If a memory entry gives the technician code for that name, copy that code.
3. Otherwise return an empty string.
This is a lookup: copy the memory value and do not build a code from the name.
When nothing is found: Empty string.
Format and check: T-nnn.
## labour_hours
Definition: The hours the technician spent on site, as decimal hours with two decimal places.
Where to look: The "Time on site:" line of the service report. Do not use "Estimated labour:".
How to get it: 1. If the line gives hours with a unit "h", take the number.
2. If the line gives H:MM, take hours plus minutes divided by 60.
3. Write the result with two decimals. Examples: 2.5 h → 2.50; 6:30 → 6.50; 1:15 → 1.25.
When nothing is found: Empty string.
Format and check: 9.99 (two decimals).
## downtime_minutes
Definition: The time the equipment was down, in whole minutes.
Where to look: The "Downtime:" line of the service report.
How to get it: Convert to whole minutes. Examples: 1 h → 60; 180 min → 180; 1.5 h → 90.
When nothing is found: Empty string.
Format and check: Whole number of minutes.
## parts_cost
Definition: The total cost of the parts used, with two decimals.
Where to look: The parts table (its amount column) or a "Parts total:" line. A line "Parts used: none" means no parts.
How to get it: Add the amount column of the parts table. If there are no parts, the value is 0.00. Write two decimals.
When nothing is found: 0.00.
Format and check: 9.99 (two decimals).
## total_cost
Definition: The total cost of the job, with two decimals.
Where to look: The "Total charge:" line of the service report, if one is printed.
How to get it: Work it out: hours on site (from labour_hours) × the rate per hour on the "Rate:" line, plus parts_cost. Round to two decimals. Example: 2.5 h × 85.00 + 59.20 = 271.70. A printed "Total charge:" line should equal this sum.
When nothing is found: Empty string only when neither the rate nor the hours are printed.
Format and check: 9.99 with two decimals.
## warranty
Definition: Whether the job is covered by warranty: YES or NO.
Where to look: The "Warranty:" line of any document of the case. If no document prints such a line, the answer comes from the not-found rule below.
How to get it: 1. Look for a line that begins "Warranty:" in any document.
2. If that line says Yes, write YES. If it says No, write NO.
3. If no document prints a Warranty line, write YES.
When nothing is found: When no document prints a Warranty line, write YES. Do not write NO for a missing line: in the training record, silent cases are labelled YES in about 21 of 24 cases.
Format and check: YES or NO only.
## follow_up
Definition: Whether a follow-up visit is needed: YES or NO.
Where to look: The "Follow-up required:" line of the service report, which shows a checkbox. If there is no such line, read the "Remarks:" line.
How to get it: 1. If the checkbox is [x], write YES. If it is [ ], write NO.
2. If there is no checkbox, write YES when the remarks say a second visit is needed or a part is still to be fitted. Otherwise write NO.
How to choose: The checkbox decides when it is printed.
When nothing is found: NO.
Format and check: YES or NO only. Never copy the remark text.

# Output contract
Return one JSON object and nothing else. It has one key per field. Each value is an object:
  {"value": "<the value as text>", "source": "<document name, or empty>", "snippet": "<the short text you relied on, or empty>", "how": "found|derived|mapped|default|not_found"}
Use "" as the value when the field cannot be determined. Do not guess.
