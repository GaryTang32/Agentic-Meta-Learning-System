# Handbook: shipments

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

9 live items, 2 retired.

## What we know about the data

### K-0001 · candidate

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) An identifier field that never appears in the documents can still be a deterministic function of a field that is always printed. Measure the key-to-label consistency before calling such cells underivable. Treat the rare disagreeing cells as label noise rather than a second rule.

- used in 2 experiments, 2 passed the gate
- shown 3 times, opened 0 times
- transferred from problem `quotes` (K-0001)

### K-0002 · unverified

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) Fields that are often unprinted can be supplier-level defaults, but the strength of the default differs a lot between fields. Measure consistency per field on the unprinted cases only. Do not assume one supplier-default story fits every silent field equally well.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- transferred from problem `quotes` (K-0002)

### K-0003 · candidate

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) Labels often use one canonical format that differs from how the documents print the value. Most early errors are then format errors, not finding errors. Check the label shapes first, along with the conventions for ranges, units and revisions, before diagnosing anything as a reading problem.

- used in 1 experiments, 1 passed the gate
- shown 3 times, opened 0 times
- transferred from problem `quotes` (K-0003)

### K-0009 · candidate

**Applies when:** Deciding whether a carrier-keyed mapping can fix an unprinted shipment field, or whether the remaining errors in such a field are worth chasing.

carrier_code is never printed. It agrees with carrier_name's majority value in 56 of 59 cases (95%); the 3 that disagree are single cells under Pelican, Coral Bay and Blue Meridian. On cases where the documents are silent, currency agrees with carrier_name in 42 of 43 (98%). incoterm is weaker: 77% over all 60 cases, with Coral Bay at 50% and Blue Meridian at 62%. The 11 unexplained incoterm cells are probably not reachable by any carrier mapping.

*General form:* Unprinted fields that look like supplier defaults vary widely in how strongly the supplier determines them. One field can be near-deterministic (95% or more) while a sibling field sits near 75% with some suppliers at 50%. Measure each field and each supplier before deciding that its remaining errors are fixable.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `mapping`: 42 of 43 cases agree with their key's majority over 7 keys (98%, need 90%)
- evidence: E-0002, E-0003

## What we know about the extractor

### K-0010 · candidate

**Applies when:** Deciding between a card instruction and a post-processing tool for format errors, or for a value that is stored in memory.

The extractor followed card-stated target formats without any tool. In E-0001, ship_date and eta_date each gained +58 cells and transit_days +30. It also copied memory entries when the card pointed to them (E-0002: 8 of 8 on the code sample). Every one of the 3 experiments that used card rules was accepted, and no tool has been needed so far.

*General form:* A small extractor can reliably apply canonical-format and use-the-lookup instructions written plainly on the field card. Try the card instruction before building a normalisation tool. Build the tool only if the card measurably fails.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 3 of 3 matching experiments passed the gate (100%; claim >= 60% over at least 3)
- evidence: E-0001, E-0002, E-0003

## Which fixes work

### K-0004 · candidate

**Applies when:** a field's errors are mostly label_not_in_docs and the extractor correctly returns empty

(Transferred from another problem as a hypothesis; not yet verified here.) When labels are missing from the documents but predictable from a printed key, a learned mapping works. Pick the mode by whether the field is ever printed. Use the mapping unconditionally when the field is never printed, and only as a fallback when it sometimes is. Remove any instruction that tells the model to leave the field empty, since it competes with the mapping.

- used in 2 experiments, 2 passed the gate
- shown 3 times, opened 0 times
- transferred from problem `quotes` (K-0004)

### K-0008 · candidate

**Applies when:** A field's remaining errors are mostly label_not_in_docs and the extractor returns empty where the label exists.

Both mapping fixes this round were accepted (2 of 2). carrier_code used an unconditional carrier_name mapping and gained +56 (+20 on unseen cases). currency and incoterm used if_silent mappings and gained +32 (+13 on unseen cases), with 0 printed values overridden. In both, the card's "return empty" text was replaced with a pointer to the memory entry. Before E-0002, the code check showed the extractor right on carrier_code in 0 of 8 sampled cases; after it, 8 of 8.

*General form:* When a label is absent from the documents but predictable from an always-printed key, use a learned mapping keyed on that key. Make it unconditional if the field is never printed and a fallback if it is sometimes printed. Remove any card instruction to return empty, because that instruction is what keeps the model from using the mapping.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 100% over at least 2)
- evidence: E-0002, E-0003

## How the trainer should work

### K-0005 · candidate

**Applies when:** stating a predicted number of fixed cells for an experiment

(Transferred from another problem as a hypothesis; not yet verified here.) When the diagnosis says one mechanism explains a whole error class, predict the whole class minus the suspect labels. Do not predict only the examples inspected. Persistent under-prediction means the diagnosis was more complete than the forecast admitted.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- transferred from problem `quotes` (K-0005)

### K-0011 · candidate

**Applies when:** Writing the predicted fixed count for an experiment.

The trainer under-predicted every experiment this round: 90 predicted against 195 measured, 45 against 56, and 14 against 32. That is a mean gap of −44.7 over 3 runs. In E-0003 the measured count (32) exceeded the hinted target cells (19), so the gate's unit is not the trainer's cell count. K-0005, which says to predict the whole error class, was cited in E-0002 and the prediction there was still low.

*General form:* Measured fix counts can be in different units from the cells counted during diagnosis, for example summed over repeats. When predictions are consistently low, first work out the gate's counting unit, then predict for the whole error class in that unit. Do not predict from the cases inspected.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -44.7 cells over 3 experiments (claim <= -10.0)
- evidence: E-0001, E-0002, E-0003

## Retired (kept so a failed idea is not re-learned)

- K-0006 (fixing): Use an unconditional learned mapping and remove "return empty" text from the card. Judge a single flipped cell in an unrelate …[truncated] — *Merged into a new fixing item that covers both mapping modes. Its claim that "a single flip is probably noise" rested on one flipped cell from one experiment, and its mode choice repeats K-0004.*
- K-0007 (fixing): Run crosstab with only_unexplained, add an if_silent learn_mapping, and point the card at the memory entry instead of saying  …[truncated] — *Scoped universal, but it is a document-extraction fix that rests on one experiment. Merged into a new domain-scoped fixing item with evidence from two experiments.*

