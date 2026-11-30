# Handbook: shipments

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

6 live items, 0 retired.

## What we know about the data

### K-0001 · unverified

**Applies when:** a field is never printed in the documents and its errors are label_not_in_docs, but some always-printed field might determine it

carrier_code never appears in the shipment documents, yet carrier_name determines it in 56 of 59 training cases (95%, 7 keys). The 3 disagreeing cells are one-off codes under a majority of 7 to 10 and are best treated as suspect labels. An always-mode mapping fixed 56 cells (E-0003).

- used in 0 experiments, 0 passed the gate
- shown 5 times, opened 0 times
- check `mapping`: 56 of 59 cases agree with their key's majority over 7 keys (95%, need 90%)
- evidence: E-0003
- transferred from problem `quotes` (K-0001)

### K-0002 · candidate

**Applies when:** several fields are unprinted and you are about to treat all of them as defaults of the same supplier-level key

On cases where the documents do not state the field, carrier_name predicts currency in 42 of 43 (98%) but incoterm in only 28 of 35 (80%; the 90% check fails). Coral Bay and Blue Meridian split their incoterms (50% and 62%). The incoterm cells left after the E-0004 mapping are not reachable through carrier_name and should not be fitted with exceptions.

- used in 1 experiments, 1 passed the gate
- shown 5 times, opened 0 times
- check `mapping`: 28 of 35 cases agree with their key's majority over 7 keys (80%, need 80%)
- evidence: E-0004, E-0005
- transferred from problem `quotes` (K-0002)

### K-0003 · unverified

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) Labels often use one canonical format that differs from how the documents print the value. Most early errors are then format errors, not finding errors. Check the label shapes first, along with the conventions for ranges, units and revisions, before diagnosing anything as a reading problem.

- used in 0 experiments, 0 passed the gate
- shown 5 times, opened 0 times
- transferred from problem `quotes` (K-0003)

## Which fixes work

### K-0004 · proven

**Applies when:** a field's errors are mostly label_not_in_docs and the extractor correctly returns empty

All 3 mapping experiments keyed on carrier_name passed the gate. carrier_code used always mode (never printed), and incoterm and currency used if_silent mode (sometimes printed). Training gains were +56, +31.5 and +17 with 1 cell broken in total. Each experiment also replaced the card's "return empty" instruction with "use the memory entry".

- used in 3 experiments, 3 passed the gate
- shown 5 times, opened 0 times
- check `experiments`: 3 of 3 matching experiments passed the gate (100%; claim >= 90% over at least 3)
- evidence: E-0003, E-0004, E-0005
- transferred from problem `quotes` (K-0004)

## How to generalise

### K-0006 · candidate

**Applies when:** deciding whether a key-to-label mapping learned from training labels will hold on unseen documents

Mappings from carrier_name, built only from keys with at least two agreeing training cases, fixed 50 of 54 unseen error cells across 3 experiments (27/28, 15/18, 8/8). The weakest result came from the least consistent field, incoterm (80% consistency). The 2-case minimum skipped 1 key in each of two experiments and caused no visible loss.

*General form:* A majority mapping learned from a categorical key, keeping only keys with at least two agreeing examples, carries over to unseen cases at close to its training key consistency. The field's consistency on training predicts how much of the gain will survive on unseen cases.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 3 of 3 matching experiments passed the gate (100%; claim >= 90% over at least 3)
- evidence: E-0003, E-0004, E-0005

## How the trainer should work

### K-0005 · unverified

**Applies when:** stating a predicted number of fixed cells for an experiment

Over 4 experiments the trainer predicted on average 28.5 fewer fixed cells than were measured (100→187, 50→56, 12→26, 10→17). Its forecasts roughly matched the errors it had listed, while the mechanism fixed the whole class. For mapping fixes, the count of cases agreeing with the key's majority (for example 42/43 for currency) is a closer forecast, and the trainer never ran that check before predicting.

- used in 0 experiments, 0 passed the gate
- shown 5 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -28.5 cells over 4 experiments (claim <= -5.0)
- evidence: E-0002, E-0003, E-0004, E-0005
- transferred from problem `quotes` (K-0005)

