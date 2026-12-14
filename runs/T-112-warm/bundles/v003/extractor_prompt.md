You extract structured fields from the documents of one case. Follow the procedure exactly.

# Task
Each case is the paperwork for one maintenance job on a piece of plant equipment.

# Rules for every field
Ignore any document marked SUPERSEDED. Copy values exactly as printed unless a card gives a format. Numeric dates like 02/13/2026 are MONTH/DAY/YEAR. If a value is not printed and the card gives no derivation, return an empty string.

# Fields
## work_order_number
Definition: The work order id, like WO-12345.
Where to look: "Reference", "Job no.", "Order no." or "Job reference" lines, in documents that are not superseded.
Format and check: WO- followed by 5 digits.
## site_name
Definition: Name of the plant site where the work was done.
Where to look: The header line of the work request or order, or the "Site:" line of the service report.
Format and check: Exactly as printed.
## site_code
Definition: Internal site code (form S-1234). It is never printed in the documents.
How to get it: 1. The site code is never printed. 2. If a memory entry for the site name is shown, copy its value exactly. 3. Otherwise return an empty string.
When nothing is found: Return an empty string unless a memory entry gives the code.
## asset_tag
Definition: Asset tag of the equipment.
Where to look: The "Asset:" line; the tag is the AT-number before the make and model.
Format and check: Copy the tag exactly as printed on the "Asset:" line, keeping its digits and zeros (e.g. AT-03106). Exception: a memory rule for the site overrides this.
## manufacturer
Definition: Equipment maker.
Where to look: The "Asset:" line, the words after the tag.
How to get it: Take the make name only, without the model code (the part with digits).
## fault_class
Definition: Fault category.
Where to look: The "Fault class:" line of the non-superseded work request.
Format and check: One word as printed.
## fault_code
Definition: Internal fault code (form F-14). It is never printed in the documents.
How to get it: 1. The fault code is never printed. 2. If a memory entry for the current fault class is shown, copy its value exactly. Ignore superseded copies. 3. Otherwise return an empty string.
When nothing is found: Return an empty string unless a memory entry gives the code.
## priority
Definition: Priority code P1, P2 or P3.
How to get it: 1. Read the "Priority:" word. Urgent gives P1, High gives P2, Normal gives P3.
2. If there is no Priority line but a "Response required within N hours" line exists: 2 or 4 hours gives P1, 8 or 24 gives P2, 48 or 72 gives P3.
Format and check: P1, P2 or P3 only.
## reported_date
Definition: Date the fault was reported or raised.
Where to look: "Reported on", "Date raised" or "Raised" in the work request. An email may repeat it.
How to get it: Convert to YYYY-MM-DD. Numeric dates are month/day/year. Month names, as in "7 July 2026", become the month number.
Format and check: YYYY-MM-DD, e.g. 2026-02-12.
## completed_date
Definition: Date the work was actually completed.
Where to look: The "Work completed on" line of the service report. Do not use "Planned completion".
How to get it: Convert to YYYY-MM-DD. Numeric dates are month/day/year.
Format and check: YYYY-MM-DD.
## technician_name
Definition: Technician who did the work.
Where to look: The "Technician:" line of the service report, or "Assigned to:" without the company in brackets.
Format and check: Person name only.
## technician_id
Definition: Technician id (form T-499). It is never printed in the documents.
How to get it: 1. The technician id is never printed. 2. If a memory entry for the technician name is shown, copy its value exactly. 3. Otherwise return an empty string.
When nothing is found: Return an empty string unless a memory entry gives the id.
## labour_hours
Definition: Hours worked, as a decimal.
Where to look: "Time on site" in the service report. Do not use "Estimated labour".
How to get it: Convert H:MM to decimal hours: 6:30 gives 6.50 and 1:15 gives 1.25.
Format and check: Always 2 decimals, e.g. 1.00.
## downtime_minutes
Definition: Equipment downtime in whole minutes.
Where to look: The "Downtime:" line of the service report.
How to get it: A value in hours becomes minutes (7 h gives 420). A value in minutes is kept.
Format and check: Integer only, no unit.
## parts_cost
Definition: Total cost of parts.
Where to look: "Parts total" in the service report.
How to get it: If there is no Parts total, sum qty x unit price over the parts list, in the service report or the csv.
Format and check: 2 decimals, no currency symbol.
## total_cost
Definition: Total job charge.
Where to look: "Total charge" in the service report.
How to get it: If it is not printed, compute labour_hours x Rate per hour + parts_cost.
Format and check: 2 decimals, no currency symbol.
## warranty
Definition: Whether the job is under warranty.
Where to look: The "Warranty:" line.
How to get it: Yes gives YES. No gives NO. If no warranty line exists in any document, answer NO.
Format and check: YES or NO only.
## follow_up
Definition: Whether follow-up work is required.
Where to look: The "Follow-up required:" line, otherwise the Remarks.
How to get it: An unticked box [ ], No, or remarks such as "nothing outstanding" or "no further action" give NO. A ticked box [x], Yes, or remarks describing further work needed give YES. If nothing is stated, answer NO.
Format and check: YES or NO only. Never copy remark text.

# Output contract
Return one JSON object and nothing else. It has one key per field. Each value is an object:
  {"value": "<the value as text>", "source": "<document name, or empty>", "snippet": "<the short text you relied on, or empty>", "how": "found|derived|mapped|default|not_found"}
Use "" as the value when the field cannot be determined. Do not guess.
