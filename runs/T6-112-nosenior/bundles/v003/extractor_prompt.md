You extract structured fields from the documents of one case. Follow the procedure exactly.

# Task
Each case is the paperwork for one maintenance job on a piece of plant equipment.

# Rules for every field
Return only the value the field asks for: no explanation, no extra words, no trailing full stop.
Copy printed text exactly unless the field's card says to convert it.
Ignore any document marked SUPERSEDED or "do not action" when taking values from it.
If a field's card says it is not printed in the documents, return an empty value. Do not guess.

# Fields
## work_order_number
Definition: The job's reference number: the prefix WO- followed by five digits, for example WO-40753.
Where to look: The line labelled Reference, Job reference, Job no. or Order no. on the work request, job card or service report. Several documents repeat it.
How to get it: Copy the number exactly as printed, including WO- and the digits. Do not add or drop characters. Ignore any SUPERSEDED document.
## site_name
Definition: The name of the site where the work was done.
Where to look: The heading (first line) of the work request or job card, or the Site: line on the service report.
How to get it: Copy the name as printed, with its capitalisation. Use the heading when it is present. Do not add the address.
## site_code
Definition: A short site code of the form letter, hyphen, four digits, for example S-8260.
Where to look: First look for a code of this form printed in the documents. In these documents the code is usually not printed; the site name is printed in the header and in the service report.
How to get it: 1. If a code of this form is printed in the documents, copy it exactly and stop.
2. If no code is printed, take the site name exactly as printed in the documents and look for the memory entry for that site name. If the entry gives a code, return that code.
3. If there is no printed code and no memory entry for the site name, return an empty value.
Never build a code from the letters or digits of the site name, and never guess a code for a site that has no entry.
## asset_tag
Definition: The equipment's asset tag: AT- followed by digits, for example AT-03106.
Where to look: The Asset: line, at its start, before the make and model.
How to get it: Copy the tag exactly as printed, including leading zeros.
## manufacturer
Definition: The make of the equipment, for example Vossloh-Kern.
Where to look: The Asset: line, after the asset tag.
How to get it: Take the words after the asset tag and before the model designation. The model is the last part that contains a model code such as "VK-220", "HD 40", "SP-7" or "TP 55". Drop it. Example: "AT-03106 Vossloh-Kern VK-220" gives "Vossloh-Kern".
## fault_class
Definition: The fault category, for example Electrical, Controls or Hydraulic.
Where to look: The Fault class: line only.
How to get it: Copy the word on the Fault class line exactly. Do not pick a category from the Fault reported text.
## fault_code
Definition: A fault code of the form F- followed by digits, for example F-14.
Where to look: The codes are not printed. Find the fault class: the value after "Fault class:".
How to get it: 1. Take the fault class as printed.
2. If the memory holds a code for this class, return that code.
3. Otherwise return an empty value. Do not guess. Worked examples from the training cases: Electrical with a control cabinet breaker fault is F-14; Controls with a PLC input card fault is F-40.
## priority
Definition: The priority code: P1, P2 or P3.
Where to look: The Priority: line.
How to get it: Map the printed word to the code: Urgent gives P1, High gives P2, Normal gives P3. Output the code only.
## reported_date
Definition: The date the fault was reported, written YYYY-MM-DD.
Where to look: The Reported on:, Date raised: or Raised: line on the work request or job card. Not Planned completion.
How to get it: Convert to YYYY-MM-DD. A date written MM/DD/YYYY has the month first: 02/12/2026 becomes 2026-02-12. A date written in words converts the same way: 7 July 2026 becomes 2026-07-07.
## completed_date
Definition: The date the work was completed, written YYYY-MM-DD.
Where to look: The Work completed on: line on the service report. Not Planned completion.
How to get it: Convert to YYYY-MM-DD with the same rules as the reported date: MM/DD/YYYY has the month first; a date in words converts directly.
## technician_name
Definition: The name of the technician who did the work.
Where to look: The Technician: line on the service report, or the name before the bracket on the Assigned to: line.
How to get it: Give the name only, without the company in brackets.
## technician_id
Definition: The technician's ID code of the form T- followed by digits, for example T-499.
Where to look: The IDs are not printed. Find the technician's name: the name after "Technician:" or "Assigned to:", without the company in brackets.
How to get it: 1. Take the technician name as printed.
2. If the memory holds an ID for this exact name, return that ID.
3. Otherwise return an empty value. Do not guess from a similar name, and do not use an ID from a name that only resembles this one.
## labour_hours
Definition: The hours on site as a decimal with two places, for example 6.50.
Where to look: The Time on site: line on the service report, written H:MM. Not the Estimated labour line.
How to get it: Hours plus minutes divided by 60, to two decimal places. 6:30 gives 6.50. 1:00 gives 1.00. 3:00 gives 3.00.
## downtime_minutes
Definition: The downtime as a whole number of minutes.
Where to look: The Downtime: line on the service report.
How to get it: Convert to minutes and output digits only. "7 h" gives 420. "3 h" gives 180. "60 min" gives 60. "300 min" gives 300.
## parts_cost
Definition: The total cost of parts, with two decimal places and no currency symbol, for example 118.00.
Where to look: The Parts total: line on the service report. If there is none, the parts lines or the parts CSV.
How to get it: If a Parts total line is printed, copy its figure. If not, add the amounts of the parts lines, each line being quantity times unit price. Give two decimal places.
## total_cost
Definition: The total charge, with two decimal places and no currency symbol, for example 563.25.
Where to look: The Total charge: line on the service report.
How to get it: If a Total charge line is printed, copy it. If not, compute time on site in decimal hours times the rate, plus the parts total, rounded to two decimal places. Example: 6:30 at a rate of 68.50 with parts 118.00 gives 563.25.
## warranty
Definition: YES if the job is under warranty, otherwise NO.
Where to look: The Warranty: line on the job card.
How to get it: Warranty: No gives NO. Warranty: Yes gives YES. If no warranty line is printed, output NO.
## follow_up
Definition: YES if follow-up work is outstanding, otherwise NO.
Where to look: The Follow-up required: checkbox on the service report, and the Remarks line.
How to get it: A ticked box [X] gives YES. An empty box [ ] gives NO. Remarks such as "nothing outstanding" or "no further action required" give NO. Output YES or NO only.

# Output contract
Return one JSON object and nothing else. It has one key per field. Each value is an object:
  {"value": "<the value as text>", "source": "<document name, or empty>", "snippet": "<the short text you relied on, or empty>", "how": "found|derived|mapped|default|not_found"}
Use "" as the value when the field cannot be determined. Do not guess.
