# Handbook: shipments

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

6 live items, 0 retired.

## What we know about the data

### K-0001 · candidate

**Applies when:** a code or identifier field is almost never printed and its errors are empty outputs

Confirmed here: carrier_code is printed almost nowhere but follows carrier_name in 56 of 59 training cases (95%). Five carriers have a single code and two have one off-majority label each (c0008 SJEA, c0083 KUXD), which are flagged conflicting or unexplained. An if_silent mapping built on this (E-0002) fixed 56 cells, including 27 of 28 held-out error cells.

- used in 1 experiments, 1 passed the gate
- shown 4 times, opened 0 times
- check `mapping`: 56 of 59 cases agree with their key's majority over 7 keys (95%, need 90%)
- evidence: E-0002
- transferred from problem `quotes` (K-0001)

### K-0002 · unverified

**Applies when:** deciding whether a supplier-keyed default is strong enough for a second or third silent field

The strength of the carrier_name default differs by field. On silent cases currency agrees with the carrier majority 98% of the time (42/43), but incoterm only 80% (28/35), with Coral Bay at 4/8 and Blue Meridian at 5/8 overall. Despite this, the incoterm mapping still passed (E-0003, unseen gain 14 of 15 error cells). So 80% consistency was enough here to justify the attempt, but it is the weakest default in the bundle.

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

## Which fixes work

### K-0004 · proven

**Applies when:** a field's errors are mostly label_not_in_docs, the extractor returns empty, and a printed key might predict the label

Verified in 3 of 3 experiments here (E-0002 carrier_code, E-0003 incoterm, E-0004 currency): each added a learned carrier_name mapping in if_silent mode and passed the gate. They fixed 56, 30 and 17 cells and broke 1–2 each. Each card also carried a prohibition ("Do not build one from the carrier name", "Do not infer the currency from the carrier") that had to be rewritten so it pointed to the memory default. If_silent mode left the already-correct printed cells intact even for fields printed in 17–25 of 60 cases.

- used in 3 experiments, 3 passed the gate
- shown 4 times, opened 1 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 90% over at least 2)
- evidence: E-0002, E-0003, E-0004
- transferred from problem `quotes` (K-0004)

## How to generalise

### K-0006 · candidate

**Applies when:** building a key-to-label default from training cases and wondering whether it will hold on cases it was not learned from

The three majority-vote mappings were learned only from silent training cells, skipping keys with fewer than two agreeing cases. They held on held-out cells at 49 of 51 (27/28, 14/15, 8/8 across E-0002, E-0003 and E-0004). This held even for the field with 80% silent consistency. Restricting the vote to silent cells and dropping thin keys did not cost held-out accuracy.

*General form:* A majority-vote default learned only from the cases where the documents are silent, with keys backed by a single case dropped, generalised to unseen cases at about 96% in three of three trials. This held even when per-key consistency was only around 80%. Learn defaults from the cases they will be applied to, not from all cases.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 90% over at least 2)
- evidence: E-0002, E-0003, E-0004

## How the trainer should work

### K-0005 · candidate

**Applies when:** stating a predicted number of fixed cells for an experiment

Over 4 experiments the trainer's predictions averaged 24.5 fixed cells below the measured result. In the three single-field fixes it predicted 77–84% of the stable error class (45/57, 26/31, 14/17) while the runs recovered 97–100% (56, 30, 17). E-0003 cited this item and still under-predicted by 4. When the diagnosis covers the whole class, predict the class size minus only the named suspect labels.

- used in 1 experiments, 1 passed the gate
- shown 4 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -24.5 cells over 4 experiments (claim <= -5.0)
- evidence: E-0001, E-0002, E-0003, E-0004
- transferred from problem `quotes` (K-0005)

