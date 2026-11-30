# Handbook: shipments

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

8 live items, 0 retired.

## What we know about the data

### K-0001 · candidate

**Applies when:** an identifier field is never printed in the documents but some always-printed party field exists

carrier_code is never printed. It follows carrier_name in 56 of 59 cases (95%, 7 keys), and the 3 exceptions are suspect labels. A carrier_name → carrier_code mapping in "always" mode fixed 56 cells, broke 1, and gained +27.0 on unseen cases (E-0002).

- used in 1 experiments, 1 passed the gate
- shown 5 times, opened 0 times
- check `mapping`: 56 of 59 cases agree with their key's majority over 7 keys (95%, need 90%)
- evidence: E-0002
- transferred from problem `quotes` (K-0001)

### K-0002 · candidate

**Applies when:** deciding whether to add a carrier-keyed default for a field whose remaining errors are empty outputs on unexplained labels

The carrier default is strong for currency (98% on silent cases, 42/43) and weak for incoterm (80%, 28/35). For incoterm it varies by carrier, from 100% (Vantage, Silverline) down to 50% (Coral Bay). All 15 remaining incoterm errors are empty and unexplained. The rival explanation, a delivery line printed in an unrecognised form, has not been ruled out because none of those documents has been opened. A carrier default would fix about 12 of the 15 at best.

- used in 1 experiments, 1 passed the gate
- shown 5 times, opened 1 times
- check `mapping`: 28 of 35 cases agree with their key's majority over 7 keys (80%, need 75%)
- evidence: E-0003, E-0004, E-0002
- transferred from problem `quotes` (K-0002)

### K-0003 · unverified

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) Labels often use one canonical format that differs from how the documents print the value. Most early errors are then format errors, not finding errors. Check the label shapes first, along with the conventions for ranges, units and revisions, before diagnosing anything as a reading problem.

- used in 0 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- transferred from problem `quotes` (K-0003)

### K-0007 · unverified

**Applies when:** a cost, price or amount field has several candidates on an invoice-like document

(Transferred from another problem as a hypothesis; not yet verified here.) The label of a cost or amount field is the subtotal before tax. The amount due, which includes tax, is never the label.

- used in 0 experiments, 0 passed the gate
- shown 5 times, opened 0 times
- transferred from problem `invoices` (K-9002)

## What we know about the extractor

### K-0008 · candidate

**Applies when:** a card tells the extractor to look for a value under a specific label and to return empty if that label is absent

The old incoterm card named only an "Incoterm:" line and said to return empty without it. The extractor returned "" on every affected case, even where "Delivery basis: FOB Santos" was printed. Replacing the clause with the list of headings actually used fixed 10 cells and broke 0 (E-0003, one trial).

*General form:* This extractor obeys an "return empty if label X is missing" clause literally. It does not look for synonyms or nearby headings. When a field shows only empty outputs, first check whether the instruction names a heading the documents never use, before suspecting that the value is missing.

- used in 1 experiments, 1 passed the gate
- shown 1 times, opened 0 times
- check `experiments`: 3 of 3 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0003

## Which fixes work

### K-0004 · proven

**Applies when:** a field's errors are mostly label_not_in_docs, the extractor returns empty, and a printed key field exists

Three experiments paired a learned lookup with a card step: carrier_code (E-0002), currency (E-0004) and incoterm (E-0005). All 3 were accepted, with +56, +18.5 and +15 cells and at most 1 broken. Use an unconditional lookup when the field is never printed (carrier_code). Use an if_silent lookup when the field is sometimes printed (currency, incoterm). The card must also change its when_not_found step, so that empty is returned only when no default exists.

- used in 3 experiments, 3 passed the gate
- shown 5 times, opened 0 times
- check `experiments`: 3 of 3 matching experiments passed the gate (100%; claim >= 90% over at least 3)
- evidence: E-0002, E-0004, E-0005
- transferred from problem `quotes` (K-0004)

### K-0006 · candidate

**Applies when:** a case holds several versions of a document: an amendment, a revision or a correction

(Transferred from another problem as a hypothesis; not yet verified here.) When a case holds several versions of a document, the label of every field follows the latest version. Write this as a rule for every field, and never take a value from an earlier version.

- used in 1 experiments, 1 passed the gate
- shown 1 times, opened 0 times
- transferred from problem `invoices` (K-9001)

## How the trainer should work

### K-0005 · unverified

**Applies when:** stating a predicted number of fixed cells for an experiment

The trainer under-predicted fixes in all 5 experiments, by 20.8 cells on average. In E-0005 it predicted 10 fixed and measured 15, because it counted the 8 inspected cases plus a few more. It also capped the forecast with all-cases consistency rather than consistency on the silent cases. When one verified mechanism covers a whole error class, predict the size of the class, minus keys that the relevant subset shows are thin.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -20.8 cells over 5 experiments (claim <= -5.0)
- evidence: E-0001, E-0002, E-0003, E-0004, E-0005
- transferred from problem `quotes` (K-0005)

