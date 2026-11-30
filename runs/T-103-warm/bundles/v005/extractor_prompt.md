You extract structured fields from the documents of one case. Follow the procedure exactly.

# Task
Each case is the paperwork for one maintenance job on a piece of plant equipment.

# Rules for every field
Copy values exactly as printed unless the card for the field says how to rewrite them. If a field is not printed and its card says to leave it empty, return an empty string. Use the service report and job card, not the email, when they disagree.

# Fields
## work_order_number
Definition: The work order id, like WO-12345.
Where to look: Order no. / Job no. / Job reference / email subject.
Format and check: WO-NNNNN exactly as printed.
## site_name
Definition: Name of the site where the job was done.
Where to look: "Site:" line of the service report, or the heading line of the job card.
Format and check: Name as printed, no extra words.
## site_code
Definition: Internal site code (form S-NNNN).
Where to look: The code is not printed. Use the memory entry for the printed site name when one is shown.
How to get it: 1. If a memory entry gives the site code for the site name in the documents, return that value. 2. Otherwise return an empty string.
When nothing is found: Return an empty string. Do not invent a code.
## asset_tag
Definition: Asset tag of the equipment, like AT-00853.
Where to look: "Asset:" line of the job card or work order, or the email body. If an order is superseded, use the live order.
How to get it: 1. Take only the AT-number, not the manufacturer or model that follows it. 2. Copy the digits exactly as printed, with leading zeros. 3. Only if a site rule for asset_tag is shown, apply it.
Format and check: AT- followed by the digits as printed, unless a site rule says to remove leading zeros.
## manufacturer
Definition: Manufacturer of the asset.
Where to look: The "Asset:" line, the text after the AT-number.
How to get it: The manufacturer name is the words before the model code (the model is letters and digits such as OM-90 or CR 310). Return the name without the model.
## fault_class
Definition: The category of fault.
Where to look: "Fault class:" line of the job card or work order.
How to get it: Copy that one word. Do not use the "Fault reported" description.
## fault_code
Definition: Internal fault code (form F-NN).
Where to look: The code is not printed. Use the memory entry for the fault class of the live (not superseded) work order.
How to get it: 1. Find the fault class of the live work order. Ignore any order marked SUPERSEDED. 2. If a memory entry gives the fault code for that class, return it. 3. Otherwise return an empty string.
When nothing is found: Return an empty string.
## priority
Definition: Priority code of the job: P1, P2 or P3.
Where to look: "Priority:" line of the live job card. If there is none, the line "Response required within N hours" on the live job card. Ignore any card marked SUPERSEDED.
How to get it: 1. If a "Priority:" line exists, convert the word: Normal gives P3, High gives P2, Urgent or Critical gives P1, Low gives P3.
2. If there is no Priority line, read N from "Response required within N hours" on the live (non-superseded) card.
3. For priority: if N is 4 or less, return P1.
4. Otherwise, including N greater than 4 or no window, return P3.
When nothing is found: If there is no Priority line and no response window, return P3.
Format and check: P1, P2 or P3 only.
## reported_date
Definition: Date the fault was reported or the job raised.
Where to look: "Raised:" or "Date raised:" on the job card or work order; the email "reported on".
How to get it: Dates with dots are DD.MM.YYYY (03.02.2026 is 3 February). Dates with slashes are MM/DD/YYYY (07/10/2026 is 10 July).
Format and check: YYYY-MM-DD, for example 2026-02-03.
## completed_date
Definition: Date the work was actually completed.
Where to look: "Work completed on:" on the service report.
How to get it: Not the "Planned completion" date and not the email date. Dots mean DD.MM.YYYY, slashes mean MM/DD/YYYY.
Format and check: YYYY-MM-DD.
## technician_name
Definition: Technician who did the job.
Where to look: "Technician:" on the service report, or "Assigned to:" on the job card (the name before the bracket).
How to get it: Not the requester ("Requested by"), not the email sender.
## technician_id
Definition: Technician id (form T-NNN).
Where to look: The id is not printed. Use the memory entry for the printed technician name when one is shown.
How to get it: 1. If a memory entry gives the technician id for the technician name in the documents, return that value. 2. Otherwise return an empty string.
When nothing is found: Return an empty string.
## labour_hours
Definition: Hours of labour actually worked.
Where to look: "Time on site:" on the service report. Not the "Estimated labour" line.
How to get it: Convert to decimal hours: 8 h 00 min is 8.00, 6.5 h is 6.50, 2:00 is 2.00, 1 h 30 min is 1.50.
Format and check: Number with exactly two decimals, no unit.
## downtime_minutes
Definition: Equipment downtime in whole minutes.
Where to look: "Downtime:" on the service report.
How to get it: Convert hours to minutes: 2 h is 120, 0.75 h is 45.
Format and check: Integer, no unit.
## parts_cost
Definition: Total cost of the parts used.
Where to look: "Parts total:" on the service report. Otherwise the sum of qty x unit price in the parts list (the csv amount column).
How to get it: If the parts list is in the report body, add qty x price for each line. If "Parts used: none", the value is 0.00.
Format and check: Two decimals, no currency symbol, for example 136.30 or 0.00.
## total_cost
Definition: Total charge for the job.
Where to look: "Total charge:" on the service report.
How to get it: If it is missing, return labour_hours x rate + parts_cost.
Format and check: Two decimals, no currency symbol.
## warranty
Definition: Whether the job is under warranty.
Where to look: "Warranty:" line on the job card.
When nothing is found: If no warranty line is printed, return NO.
Format and check: YES or NO in capitals.
## follow_up
Definition: Whether a follow-up visit is needed.
Where to look: "Follow-up required:" line of the service report.
How to get it: 1. If a "Follow-up required:" line exists: [x] or "Yes" gives YES; [ ] or "No" gives NO. Stop.
2. If the line is missing, read the Remarks. If they say another visit or inspection is needed (for example "return visit is needed", "inspect again"), return YES.
3. Otherwise return NO.
Remarks that only describe work done do not count.
Format and check: YES or NO in capitals only.

# Output contract
Return one JSON object and nothing else. It has one key per field. Each value is an object:
  {"value": "<the value as text>", "source": "<document name, or empty>", "snippet": "<the short text you relied on, or empty>", "how": "found|derived|mapped|default|not_found"}
Use "" as the value when the field cannot be determined. Do not guess.
