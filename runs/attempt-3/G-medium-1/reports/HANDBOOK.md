# Handbook: invoices-medium

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

8 live items, 0 retired.

## What we know about the data

### K-0001 · candidate

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) An identifier field that never appears in the documents can still be a deterministic function of a field that is always printed. Measure the key-to-label consistency before calling such cells underivable. Treat the rare disagreeing cells as label noise rather than a second rule.

- used in 1 experiments, 1 passed the gate
- shown 5 times, opened 0 times
- transferred from problem `quotes` (K-0001)

### K-0002 · unverified

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) Fields that are often unprinted can be supplier-level defaults, but the strength of the default differs a lot between fields. Measure consistency per field on the unprinted cases only. Do not assume one supplier-default story fits every silent field equally well.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- transferred from problem `quotes` (K-0002)

### K-0003 · candidate

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) Labels often use one canonical format that differs from how the documents print the value. Most early errors are then format errors, not finding errors. Check the label shapes first, along with the conventions for ranges, units and revisions, before diagnosing anything as a reading problem.

- used in 1 experiments, 1 passed the gate
- shown 5 times, opened 0 times
- transferred from problem `quotes` (K-0003)

### K-0008 · candidate

**Applies when:** A per-vendor value mapping shows a few minority labels and you must decide whether they are a second convention or noise.

vendor_code is 88% consistent per vendor_name (52 of 59 cases). Every minority label is the majority code of a different vendor: Kestrel→V-69742, Orchard→V-25093, Lumen→V-16167, Quillon→V-47970, Ironbridge→V-26114. The noise is values copied from other records, not typos or sub-codes. vendor_name labels that name vendors absent from the documents (c0060, c0066, c0081) are the same kind of noise.

*General form:* When minority labels for a key are exactly other keys' majority values, they are values misattributed from other records, not a second convention. Treat them as suspect labels and do not write exceptions for them.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `mapping`: 52 of 59 cases agree with their key's majority over 8 keys (88%, need 85%)
- evidence: E-0002

## Which fixes work

### K-0004 · candidate

**Applies when:** a field's errors are mostly label_not_in_docs and the extractor correctly returns empty

(Transferred from another problem as a hypothesis; not yet verified here.) When labels are missing from the documents but predictable from a printed key, a learned mapping works. Pick the mode by whether the field is ever printed. Use the mapping unconditionally when the field is never printed, and only as a fallback when it sometimes is. Remove any instruction that tells the model to leave the field empty, since it competes with the mapping.

- used in 1 experiments, 1 passed the gate
- shown 5 times, opened 0 times
- transferred from problem `quotes` (K-0004)

### K-0006 · candidate

**Applies when:** An identifier field is never printed, the extractor returns empty, and the field is mostly constant per a printed entity name, though not fully.

learn_mapping vendor_name→vendor_code with when="always", plus a card that defers to memory, fixed 50 cells and broke 0 (+17 on unseen cases). It did so even though some vendors were only 75–89% consistent. A majority mapping is right here because the minority labels are noise. This differs from the 100%-consistency bar in K-0007, which applies to format rules.

*General form:* For an unprinted code that is constant per printed entity, map each entity to its majority label. Do not demand full consistency for value mappings when the minorities look like label noise; reserve full-consistency bars for format rules.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- check `mapping`: 52 of 59 cases agree with their key's majority over 8 keys (88%, need 80%)
- evidence: E-0002

### K-0007 · candidate

**Applies when:** An identifier field where the extractor copies the printed value correctly but the label drops a prefix for some vendors, and some printed values have look-alike letters inside the digits.

Crosstab the label shape by vendor, write a keyed rule only for vendors with 100% consistency, and fix look-alike characters with a guarded post tool. (Written with E-0003: accepted, +15.0 cells.)

*General form:* When label format varies by a visible key, use a keyed rule only for fully consistent keys. Fix deterministic character confusions in a post tool that returns its input unchanged unless the pattern is clearly matched.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- evidence: E-0003

## How the trainer should work

### K-0005 · unverified

**Applies when:** You are about to write a predicted fixed-cell count for an experiment whose diagnosis names one mechanism.

The trainer's predictions this round were 29 cells too low on average over 3 accepted experiments. E-0002 predicted 30 and measured 50; E-0003 predicted 6 and measured 15. Each time the prediction counted only the inspected notes, not every cell the mechanism covers. Predict from the field's full stable-error count under that cause, minus the labels already marked suspect.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -29.0 cells over 3 experiments (claim <= -5.0)
- evidence: E-0001, E-0002, E-0003
- transferred from problem `quotes` (K-0005)

