# Handbook: shipments

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

8 live items, 0 retired.

## What we know about the data

### K-0001 · candidate

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) An identifier field that never appears in the documents can still be a deterministic function of a field that is always printed. Measure the key-to-label consistency before calling such cells underivable. Treat the rare disagreeing cells as label noise rather than a second rule.

- used in 1 experiments, 1 passed the gate
- shown 4 times, opened 0 times
- transferred from problem `quotes` (K-0001)

### K-0002 · unverified

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) Fields that are often unprinted can be supplier-level defaults, but the strength of the default differs a lot between fields. Measure consistency per field on the unprinted cases only. Do not assume one supplier-default story fits every silent field equally well.

- used in 0 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- transferred from problem `quotes` (K-0002)

### K-0003 · candidate

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) Labels often use one canonical format that differs from how the documents print the value. Most early errors are then format errors, not finding errors. Check the label shapes first, along with the conventions for ranges, units and revisions, before diagnosing anything as a reading problem.

- used in 1 experiments, 1 passed the gate
- shown 4 times, opened 0 times
- transferred from problem `quotes` (K-0003)

### K-0006 · candidate

**Applies when:** working on carrier_code, currency or incoterm, or seeing empty outputs on a carrier-level field

carrier_code is never printed and is a near-deterministic lookup on carrier_name. currency (42 of 59 labels mapped) and incoterm (35 of 60 unexplained) are per-carrier defaults when unprinted, and consistency is weaker for incoterm. Carriers seen in only one case were skipped for thin evidence and remain uncovered.

*General form:* Several unprinted fields can hang off one printed party key, each with a different consistency. Keys seen only once cannot be learned and stay as residual errors.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `mapping`: 56 of 59 cases agree with their key's majority over 7 keys (95%, need 90%)
- evidence: E-0002, E-0003, E-0004

### K-0007 · candidate

**Applies when:** eta_date or transit_days errors appear, or a date label is not found printed in the documents

About half of eta_date labels (29 of 60) are not printed in the documents. They follow ship_date + transit_days, and with that rule eta_date reached 0 errors out of 59. transit_days is itself unexplained in 18 of 60 cases, so it is probably also derived when unprinted. That second point is unconfirmed.

*General form:* A date label that is often absent from the documents may be derived arithmetically from other fields, such as a start date plus a duration. Test the derivation before treating the label as unsupported.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 48% of labels are unexplained (claim: >= 30%)
- evidence: E-0001

## Which fixes work

### K-0004 · proven

**Applies when:** a field's errors are mostly label_not_in_docs, the extractor correctly returns empty, and some always-printed field might predict the label

In shipments, mappings keyed on carrier_name fixed carrier_code, incoterm and currency. All 3 experiments were accepted with 0 broken cells: 56, 18 and 17 fixed, and +27, +11.5 and +8 on unseen cases. The never-printed field used mode 'always'. The sometimes-printed fields used 'if_silent', which overrode no printed values.

- used in 3 experiments, 3 passed the gate
- shown 4 times, opened 2 times
- check `experiments`: 3 of 3 matching experiments passed the gate (100%; claim >= 90% over at least 3)
- evidence: E-0002, E-0003, E-0004
- transferred from problem `quotes` (K-0004)

## How the trainer should work

### K-0005 · unverified

**Applies when:** stating a predicted number of fixed cells for an experiment

(Transferred from another problem as a hypothesis; not yet verified here.) When the diagnosis says one mechanism explains a whole error class, predict the whole class minus the suspect labels. Do not predict only the examples inspected. Persistent under-prediction means the diagnosis was more complete than the forecast admitted.

- used in 0 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- transferred from problem `quotes` (K-0005)

### K-0008 · candidate

**Applies when:** stating a predicted number of fixed cells before an experiment

In round 1 the trainer under-predicted all 4 of 4 experiments, by −101, −6, −8 and −3 cells (mean −29.5). Each time it predicted roughly the examples it had inspected, not the whole error class its mechanism covered. K-0005 addresses this and was never opened.

*General form:* When a diagnosed mechanism covers an entire error class, predictions anchored on the inspected examples are systematically low. Predict the full class size minus labels already flagged suspect, then compare.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -29.5 cells over 4 experiments (claim <= -2.0)
- evidence: E-0001, E-0002, E-0003, E-0004

