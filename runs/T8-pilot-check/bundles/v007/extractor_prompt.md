You extract structured fields from the documents of one case. Follow the procedure exactly.

# Task
Each case is the paperwork for one maintenance job on a piece of plant equipment.

# Fields
## work_order_number
(no description yet)
## site_name
(no description yet)
## site_code
Definition: The site code of the site the work was done at.
Where to look: The site name, printed as "Site:" on the work request, service report or job card, and as the header of the work order.
How to get it: 1. If a site code is printed in the documents, copy it.
2. If no site code is printed, take the site name as printed and look up its standard code in the memory for this field.
3. Copy the code exactly as it appears in memory. Do not invent one.
4. If the site name matches no memory entry, return an empty answer.
## asset_tag
Definition: The asset tag: the letters AT- followed by the asset number, as printed on the asset line of the job card or service report, or in the email.
Where to look: The "Asset:" line of the job card or service report. The email and any superseded card repeat the same tag.
How to get it: 1. Copy the tag exactly as printed on the asset line.
2. Read the site name printed in the documents.
3. If the site is Kirkstead Sawmill or Inverloch Distillery, delete every zero between "AT-" and the first non-zero digit, keeping at least one digit. Worked example: AT-00468 is written AT-468.
4. For any other site, keep the printed tag unchanged, zeros included.
## manufacturer
(no description yet)
## fault_class
(no description yet)
## fault_code
Definition: The code of the fault, as recorded in the fault code list.
Where to look: The fault class, printed as "Fault class:" on the work request, job card or work order.
How to get it: 1. If a fault code (an F- code) is printed in the documents, copy it.
2. If no fault code is printed, take the fault class as printed and look up its code in the memory for this field.
3. Copy the code exactly as it appears in memory. Do not invent one.
4. If the class matches no memory entry, return an empty answer.
## priority
Definition: The urgency code as a P-code: P1, P2 or P3. Write the code, never the word.
Where to look: The line starting "Priority:" in the live job card or the work order. Ignore any document marked SUPERSEDED or do not action.
How to get it: 1. Find the "Priority:" line in the live document.
2. If the value is Urgent, write P1. If High, write P2. If Normal, write P3.
3. If the line is missing or holds any other value, write nothing.
Note: your value for this field is passed through the tool(s) priority_word_to_code after you answer.
## reported_date
Definition: The date the fault was raised or reported on the job.
How to get it: 1. Find the line "Date raised:" or "Reported on:" in a document that is not marked SUPERSEDED.
2. Copy the date on that line. Do not use a planned completion date or a completion date.
3. Write the date as YYYY-MM-DD, with a four-digit year and zero-padded month and day.
Format and check: YYYY-MM-DD, for example 2026-05-06.
Note: your value for this field is passed through the tool(s) date_words_to_iso_reported after you answer.
## completed_date
Definition: The date the repair work was completed.
How to get it: 1. Find the line "Work completed on:" in the service report or completion record.
2. Copy the date on that line. Do not use a planned completion date or the date raised.
3. Write the date as YYYY-MM-DD, with a four-digit year and zero-padded month and day.
Format and check: YYYY-MM-DD, for example 2026-05-09.
Note: your value for this field is passed through the tool(s) date_words_to_iso_completed after you answer.
## technician_name
(no description yet)
## technician_id
Definition: The identifier of the technician who did the work.
Where to look: The technician's name, printed as "Technician:" or "Assigned to:" on the documents.
How to get it: 1. If a technician ID (a T- code) is printed in the documents, copy it.
2. If no ID is printed, take the technician's name as printed and look up its ID in the memory for this field.
3. Copy the ID exactly as it appears in memory. Do not invent one.
4. If the name matches no memory entry, return an empty answer.
## labour_hours
Definition: Hours on site for the job, as a decimal number of hours written with exactly two decimal places (for example 5.00 or 0.50). No unit.
How to get it: 1. Find the line "Time on site" in the service report. Ignore estimates in emails and job cards.
  2. If the time is written as hours and minutes ("1 h 30 min", "2 h 30 min") or as h:mm, convert it to decimal hours before writing.
  3. Write the decimal number with two places. A post tool pads a plain number to two places, but write two places yourself.
Format and check: Decimal number with exactly two decimal places, such as "1.50" or "5.00".
Note: your value for this field is passed through the tool(s) pad_labour_hours after you answer.
## downtime_minutes
(no description yet)
## parts_cost
(no description yet)
## total_cost
(no description yet)
## warranty
Definition: warranty: YES if the work is under warranty or guarantee, otherwise NO. Always write YES or NO, in uppercase. Never leave it empty.
Where to look: Current documents only: work request, job card, service report, parts list, customer email. Do not read warranty from a document marked SUPERSEDED, because that banner refers to the order, not to warranty.
How to get it: 1. Search each current document for the words warranty, guarantee, under cover, covered, no charge, credit.
2. If a current document states that this work is under warranty, guarantee or cover, write YES.
3. If a current document states that it is not, write NO.
4. Do not infer warranty from a response time (for example a line saying a response is required within a number of hours), from a recommendation (for example advice to replace a part later), or from a superseded document.
5. If no current document states either, write NO.
When nothing is found: No current document states warranty, guarantee or cover: write NO. Never write an empty value.
Format and check: YES or NO, uppercase, nothing else.
Note: your value for this field is passed through the tool(s) warranty_silent_default after you answer.
## follow_up
Definition: follow_up is YES only when the documents ask for a return visit or further work. In every other case it is NO.
Where to look: The remarks of the live job card and of the service report. Ignore any document marked SUPERSEDED or "do not action".
How to get it: 1. Read the remarks of the live job card and the service report.
2. Look for a request for further work: a return visit, a revisit, parts to follow, a part awaited, a ticked follow-up box, or an instruction to check again or monitor. If one is present, answer YES.
3. If none is present, answer NO. Closing remarks mean NO: wording such as "closed", "cleared", "returned to service", "nothing outstanding", "all in order" or "tested under load".
4. Do not leave the field empty and do not write a phrase. Answer the code.
How to choose: If a request for further work and a closing remark both appear, the request wins and the answer is YES.
When nothing is found: Answer NO. Silence in the documents means NO.
Format and check: Exactly YES or NO, in capitals.
Note: your value for this field is passed through the tool(s) follow_up_form after you answer.

# Output contract
Return one JSON object and nothing else. It has one key per field. Each value is an object:
  {"value": "<the value as text>", "source": "<document name, or empty>", "snippet": "<the short text you relied on, or empty>", "how": "found|derived|mapped|default|not_found"}
Use "" as the value when the field cannot be determined. Do not guess.
