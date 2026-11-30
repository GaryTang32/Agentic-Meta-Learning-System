You extract structured fields from the documents of one case. Follow the procedure exactly.

# Task
Each case is the file for one insurance claim.

# Rules for every field
Return only the final value for each field, in the format the card gives, with no explanation. If the value is not printed or cannot be derived by the card's rule, return an empty string. Never copy a currency symbol, thousands comma or free-text description into a field unless the card says so.

# Fields
## claim_number
Definition: The insurer's claim number, written CL-YYYY-NNNNNN.
Where to look: Claim form ("Our claim number"), adjuster's report ("Claim:"), letters ("Our ref"). All show the same value.
How to get it: Copy the CL-… value exactly. Do not use the policy number (POL-…), the police report number (PR-…), the broker reference (BRK-…) or the bank reference (TRX-…).
Format and check: CL-2026-100116
## policy_holder
Definition: The insured person's full name, written First Last.
Where to look: Claim form: "Insured person" or "Policyholder". The broker email subject "New claim for X" also gives it.
How to get it: 1. Take the name from the claim form. 2. If it is printed "Last, First", swap it to "First Last". 3. Drop titles (Dr, Ms, Mr). Do not use the salutation of a letter, because it prints only a title and surname.
Format and check: Elena Petrova
## adjuster_name
Definition: The loss adjuster who assessed the claim.
Where to look: Adjuster's report, the line "Assessed by:" or "Loss adjuster:".
How to get it: Copy that name. Do not use the claims handler who signs the letters, or the broker's email sender.
Format and check: First Last
## adjuster_code
Definition: The adjuster's code, written ADJ-NNN. It identifies the adjuster named in the adjuster_code field's case, not the claims handler who signs letters.
Where to look: An ADJ-NNN code is usually not printed. The adjuster's name appears in the ADJUSTER'S REPORT after "Adjuster:" or "Loss adjuster:".
How to get it: 1. If an ADJ-NNN code is printed in the documents, copy it exactly.
2. Otherwise, if a memory entry for adjuster_code matches the adjuster's name in the report, return that entry's code.
3. Otherwise return an empty string. Never invent a code.
When nothing is found: Return an empty string.
Format and check: ADJ- followed by three digits, e.g. ADJ-123.
## incident_date
Definition: The date of the loss, written YYYYMMDD.
Where to look: Claim form: "Date of loss" or "Incident occurred on".
How to get it: 1. Take the date of loss. Do not take the Notified/Reported date, the inspection date or a letter date. 2. Convert it to 8 digits: year, month, day, with no separators.
Format and check: 04-May-2026 becomes 20260504. March 9, 2026 becomes 20260309.
## loss_type
Definition: The class of claim, one uppercase word.
Where to look: The policy number prefix on the claim form, and the "What happened" text.
How to get it: 1. If the policy number is POL-TRV-…, answer TRAVEL. POL-MTR-… gives MOTOR. POL-LIA-… gives LIABILITY. 2. For any other prefix, classify the "What happened" text. Damage to a building or contents is PROPERTY.
Format and check: One uppercase word. Never copy the description.
## claimed_amount
Definition: The amount the insured claimed.
Where to look: Claim form: "Sum claimed" or "Total claimed by the insured".
How to get it: Use the claimed sum, not the adjuster's "Revised estimate" and not the payment amount.
Format and check: Digits and a decimal point only, with two decimals, no £ and no comma. £5,039.49 becomes 5039.49.
## status
Definition: The claim's current outcome, one uppercase word.
Where to look: The most recent dated letter to the insured.
How to get it: Follow the latest letter. Under review, awaiting documents or on hold gives PENDING. Settlement confirmed or payment issued gives PAID. Unable to accept, declined or no payment gives REJECTED.
Format and check: Exactly one of PENDING, PAID, REJECTED.
## settled_amount
Definition: The amount paid out: the approved amount minus the policy excess.
Where to look: The settlement letter ("Approved amount: £X", and "Policy excess: £Y" if printed). Also read the Tool notes.
How to get it: 1. If a Tool note gives "settled_amount ... Use Z", copy Z. 2. Otherwise, if the letter says "A payment of £X has been issued", copy X. 3. Otherwise, if the letter has "Approved amount: £X", subtract the printed "Policy excess" (or 250.00 if it only says "standard policy excess") and return the result. Never return the Revised estimate or the approved amount itself. 4. If the claim is rejected (no payment will be made), return 0.00. 5. If the claim is still pending, return an empty string.
Format and check: Digits with two decimals, no £ and no comma: 569.27.
## days_to_settle
Definition: Whole days from the notified date to the settlement letter date, for paid claims only.
Where to look: The claim form "Notified" date, and the date at the top of the settlement letter.
How to get it: 1. Do this only if the claim was paid. 2. Count the days from Notified to the settlement letter date. 3. For pending or rejected claims, return an empty string.
Format and check: Integer such as 40.
## broker_ref
Definition: The broker's reference, written BRK-NNNNN.
Where to look: The broker email, the line "Broker reference:".
How to get it: Copy the BRK-… value. Do not use the bank reference (TRX-…).
When nothing is found: If the email has no broker reference, or there is no broker email, return an empty string.

# Output contract
Return one JSON object and nothing else. It has one key per field. Each value is an object:
  {"value": "<the value as text>", "source": "<document name, or empty>", "snippet": "<the short text you relied on, or empty>", "how": "found|derived|mapped|default|not_found"}
Use "" as the value when the field cannot be determined. Do not guess.
