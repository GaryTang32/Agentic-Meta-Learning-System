# Handbook: invoices-medium

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

7 live items, 1 retired.

## What we know about the data

### K-0001 · candidate

**Applies when:** a situation like the one this lesson came from (read the lesson)

Verified here: vendor_code is never printed, yet vendor_name predicts it in 52 of 59 cases (88%, 8 keys). E-0002 used this and was accepted, gaining +49.5 vendor_code cells. The 7 disagreeing cases overlap the 6 cells code marked unsupported or conflicting, so treat them as suspect labels, not as exceptions to encode.

- used in 1 experiments, 1 passed the gate
- shown 5 times, opened 0 times
- check `mapping`: 52 of 59 cases agree with their key's majority over 8 keys (88%, need 85%)
- evidence: E-0002
- transferred from problem `quotes` (K-0001)

### K-0002 · unverified

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) Fields that are often unprinted can be supplier-level defaults, but the strength of the default differs a lot between fields. Measure consistency per field on the unprinted cases only. Do not assume one supplier-default story fits every silent field equally well.

- used in 0 experiments, 0 passed the gate
- shown 5 times, opened 0 times
- transferred from problem `quotes` (K-0002)

### K-0003 · unverified

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) Labels often use one canonical format that differs from how the documents print the value. Most early errors are then format errors, not finding errors. Check the label shapes first, along with the conventions for ranges, units and revisions, before diagnosing anything as a reading problem.

- used in 0 experiments, 0 passed the gate
- shown 5 times, opened 0 times
- transferred from problem `quotes` (K-0003)

### K-0007 · candidate

**Applies when:** The extractor's invoice_number matches the printed number but the label differs only by a prefix

All 60 invoice_number labels are a 5-digit number; 48 keep the printed "INV-" prefix and 12 drop it. The vendor_name crosstab shows every vendor's numbers are unique (consistency 9–33%), so the prefix convention cannot be read off a key-to-value table. Meridian's errors (c0013, c0022, c0042, c0074, c0085) are all digits-only labels. Ironbridge is mixed (2 digits-only, 1 INV-), so treat it as unresolved. The rival cue "Document no." versus "Invoice number" layout was ruled out because both layouts occur among the digits-only labels. One Meridian label keeping INV- would disprove a per-vendor convention.

*General form:* An identifier field can carry two surface conventions (with and without a fixed prefix) on top of the same printed number. Measure the share of each convention, and look for the printed cue that separates them, not at the value itself.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `label_regex`: 48 of 60 labels match (80%, need 75%)
- evidence: E-0003, E-0004

## Which fixes work

### K-0004 · candidate

**Applies when:** a field's errors are mostly label_not_in_docs and the extractor correctly returns empty

Verified here with 1 accepted experiment (E-0002: +64 target gain, 0 broken). Fix unprinted-but-predictable labels with a learned mapping keyed on the printed entity, set to "always" when the field is never printed. Pair it with a card ordering of "stored entry first, printed token second, else empty". Keys with fewer than two agreeing cases are skipped automatically. One trial only, so the accept rate is not yet a rate.

- used in 1 experiments, 1 passed the gate
- shown 5 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0002
- transferred from problem `quotes` (K-0004)

### K-0008 · candidate

**Applies when:** You want a per-key memory entry to fix a format difference on a field whose values never repeat across cases

E-0004 tried to fix Meridian's digits-only invoice numbers with a vendor_name memory entry. It failed lint with "0 agreeing of 9 training cases": every invoice number is unique, so no stored value can agree across cases. Memory and mappings store a value per key. They cannot store a transformation such as "drop the prefix". That kind of convention needs a card rule that is conditional on the printed key. This rests on a single experiment.

*General form:* Key-to-value stores only fix fields whose value repeats under the key. When the value is unique per case and only its format depends on the key, express the dependency as a conditional rule in the instructions, not as a stored entry.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `label_regex`: 60 of 60 labels match (100%, need 90%)
- evidence: E-0004

## How the trainer should work

### K-0005 · unverified

**Applies when:** stating a predicted number of fixed cells for an experiment

Verified here on 2 experiments: the trainer's prediction minus measured fixes averages -38 cells. E-0001 predicted 150 and measured 188; E-0002 predicted 25 and measured 63. In E-0002 the forecast counted the 12 vendor_code notes inspected, but the mechanism covered the whole class, and vendor_code alone gained +49.5. When one mechanism explains a whole error class, predict the class size minus the suspect labels, not the examples inspected.

- used in 0 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -38.0 cells over 2 experiments (claim <= -10.0)
- evidence: E-0001, E-0002
- transferred from problem `quotes` (K-0005)

## Retired (kept so a failed idea is not re-learned)

- K-0006 (fixing): Use learn_mapping keyed on the printed entity, and rewrite the card as "memory entry first, printed token second, else empty" …[truncated] — *Duplicate of K-0004, which now carries the same evidence (E-0002) and the card-ordering detail. Keeping both splits the usage count.*

