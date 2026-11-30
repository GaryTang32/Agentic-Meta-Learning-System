# Handbook: shipments

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

6 live items, 0 retired.

## What we know about the data

### K-0001 · unverified

**Applies when:** an identifier field is never found in the documents but another always-printed field might determine it

carrier_code is never printed. It follows carrier_name in 56 of 59 cases (95%) across 7 keys. The 3 off-majority labels are each another carrier's code (SJEA, KUXD, TLCA), so they are suspect labels, not a second key. An always-mode mapping on carrier_name fixed 56 cells in E-0002.

- used in 0 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- check `mapping`: 56 of 59 cases agree with their key's majority over 7 keys (95%, need 90%)
- evidence: E-0002
- transferred from problem `quotes` (K-0001)

### K-0002 · unverified

**Applies when:** deciding whether an often-unprinted field can be filled from a per-supplier default, and how many cells that will recover

Measured on the cells where the documents are silent, the per-carrier default is 98% consistent for currency (42 of 43) but only 80% for incoterm (28 of 35). incoterm's overall consistency is 76%, and Coral Bay (50%) and Blue Meridian (62%) are weak keys. The gains tracked these rates: currency recovered its whole error class, while incoterm recovered 16 cells and left the weak-key cells. Measure consistency only on the silent cells, because that is where a fallback acts.

- used in 0 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- check `mapping`: 28 of 35 cases agree with their key's majority over 7 keys (80%, need 75%)
- evidence: E-0003, E-0004
- transferred from problem `quotes` (K-0002)

### K-0003 · unverified

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) Labels often use one canonical format that differs from how the documents print the value. Most early errors are then format errors, not finding errors. Check the label shapes first, along with the conventions for ranges, units and revisions, before diagnosing anything as a reading problem.

- used in 0 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- transferred from problem `quotes` (K-0003)

## What we know about the extractor

### K-0006 · note

**Applies when:** adding memory entries or memory-related card text for one field while other fields are derived arithmetically from printed values

Card and memory edits aimed at carrier_code and currency moved untargeted fields. eta_date lost 2 cells in E-0002's first attempt, which exceeded the gate's allowance, and lost 1 cell in E-0003. incoterm moved by +1.5 in E-0002 and −1.5 in E-0003. The repair was accepted after two changes. The eta_date card stated the upper end of the transit range explicitly, and the memory text named its own field. This rests on 2 runs with noise of about ±0.7, so it is a note, not a finding.

*General form:* Memory-related instructions added for one field can leak into other fields' outputs. Fields computed from other printed values with range-based arithmetic are the most fragile. Scoping each memory instruction to its own field, and making derived-field arithmetic fully explicit, restored stability in one repair.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- evidence: E-0002, E-0003

## Which fixes work

### K-0004 · proven

**Applies when:** a field's errors are mostly label_not_in_docs and the extractor correctly returns empty

Verified here in 3 of 3 accepted experiments. carrier_code is never printed and used mode always: 56 fixed, 0 broken. currency is printed in 17 of 60 and used if_silent: 16 fixed, 2 broken. incoterm is printed in 25 of 60 and used if_silent: 16 fixed, 0 broken. Each run also rewrote the card's "return empty" instruction. In each case the fallback mode did not override printed values in a way the gate could see. Would disprove: an if_silent mapping that breaks more printed cells than it fixes.

- used in 3 experiments, 3 passed the gate
- shown 4 times, opened 2 times
- check `experiments`: 3 of 3 matching experiments passed the gate (100%; claim >= 90% over at least 3)
- evidence: E-0002, E-0003, E-0004
- transferred from problem `quotes` (K-0004)

## How the trainer should work

### K-0005 · unverified

**Applies when:** stating a predicted number of fixed cells for an experiment

The trainer under-predicted in 4 of 4 experiments, with a mean of −23.2 cells. Most of that comes from E-0001 (110 predicted, 190 measured). Without it, the bias is about −4 cells per run. In E-0004 the trainer's own diagnosis estimated about 26 recoverable cells, yet it predicted 10; 16 were measured. Predict from the size of the class the diagnosis covers, discounted by the key's measured consistency, not from the examples inspected.

- used in 0 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -23.2 cells over 4 experiments (claim <= -5.0)
- evidence: E-0001, E-0002, E-0003, E-0004
- transferred from problem `quotes` (K-0005)

