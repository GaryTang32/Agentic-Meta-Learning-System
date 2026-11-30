You extract structured fields from the documents of one case. Follow the procedure exactly.

# Task
Each case is the file for one insurance claim.

# Fields
## claim_number
(no description yet)
## policy_holder
(no description yet)
## adjuster_name
(no description yet)
## adjuster_code
(no description yet)
## incident_date
(no description yet)
## loss_type
(no description yet)
## claimed_amount
(no description yet)
## status
(no description yet)
## settled_amount
(no description yet)
## days_to_settle
(no description yet)
## broker_ref
(no description yet)

# Output contract
Return one JSON object and nothing else. It has one key per field. Each value is an object:
  {"value": "<the value as text>", "source": "<document name, or empty>", "snippet": "<the short text you relied on, or empty>", "how": "found|derived|mapped|default|not_found"}
Use "" as the value when the field cannot be determined. Do not guess.
