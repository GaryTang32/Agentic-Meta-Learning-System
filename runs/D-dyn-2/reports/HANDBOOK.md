# Handbook: shipments

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

6 live items, 0 retired.

## What we know about the data

### K-0001 · unverified

**Applies when:** A field's labels never appear in the documents but its errors are all empty outputs alongside a correctly read printed field

carrier_code is never printed, yet carrier_name decides it in 56 of 59 training cases (95%). Five carriers are at 100%; three have one exception each (SJEA, KUXD, TLCA), which are suspect labels. A mapping kept for "always" (used every time) fixed all 56 cells in E-0003. Harbourgate has one case, so its key was skipped.

- used in 1 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- check `mapping`: 56 of 59 cases agree with their key's majority over 7 keys (95%, need 90%)
- evidence: E-0002, E-0003
- transferred from problem `quotes` (K-0001)

### K-0002 · unverified

**Applies when:** Choosing whether a silent-case default per supplier is worth adding for an often-unprinted field

When the documents are silent, carrier_name sets currency in 42 of 43 cases (98%). Incoterm is much weaker: Pelican's default holds in 73% of its cases and Coral Bay's in only 50%. Even so, a default used only when the documents are silent ("if_silent") gained 15 incoterm cells and 17 currency cells, and broke none (E-0004, 2 repeats). This mode never overrides a printed value, so a weak default still pays off as long as the extractor returned empty before.

- used in 0 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- check `mapping`: 42 of 43 cases agree with their key's majority over 7 keys (98%, need 80%)
- evidence: E-0004
- transferred from problem `quotes` (K-0002)

### K-0003 · unverified

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) Labels often use one canonical format that differs from how the documents print the value. Most early errors are then format errors, not finding errors. Check the label shapes first, along with the conventions for ranges, units and revisions, before diagnosing anything as a reading problem.

- used in 0 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- transferred from problem `quotes` (K-0003)

## Which fixes work

### K-0004 · candidate

**Applies when:** a field's errors are mostly label_not_in_docs and the extractor correctly returns empty

Two of three mapping experiments on label_not_in_docs errors passed the gate. The carrier_code mapping fixed 56 cells and the currency plus incoterm defaults fixed 32, with 0 broken in the accepted runs. The one rejection (E-0002) came from a change to another field caused by the card rewrite, not from the mapping itself. Use "always" for fields that are never printed and "if_silent" for fields that are sometimes printed.

- used in 3 experiments, 2 passed the gate
- shown 4 times, opened 0 times
- check `experiments`: 2 of 3 matching experiments passed the gate (67%; claim >= 60% over at least 2)
- evidence: E-0002, E-0003, E-0004
- transferred from problem `quotes` (K-0004)

### K-0006 · candidate

**Applies when:** Pairing a mapping or memory fix with card edits, especially while a fragile computed field such as eta_date sits in the bundle

In E-0002, the carrier_code mapping came with a rewrite of four card sections, and eta_date lost 3.5 cells. Repairing it by rewriting eta_date's whole card still lost 3.0, and the gate rejected it. In E-0003, the same mapping with only the how_to_get section changed gave the same +56 with eta_date at -0.5. eta_date drifts in every run (-3.5, -0.5, -1.0); 29 of its labels are computed rather than printed. This rests on a single pair of runs, so noise (±1) is the rival explanation, but a 3-cell gap is beyond it.

*General form:* When a lookup fix supplies the value, change only the one instruction section needed to make the extractor use it. Broad rewrites of one field's instructions can move other fields, especially fields whose labels are computed rather than read. Rewriting the disturbed field's instructions as a repair did not recover the loss; shrinking the original edit did.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 2 of 3 matching experiments passed the gate (67%; claim >= 60% over at least 2)
- evidence: E-0002, E-0003, E-0004

## How the trainer should work

### K-0005 · unverified

**Applies when:** stating a predicted number of fixed cells for an experiment

Predictions fell short of measured fixes by 22.5 cells on average over 4 experiments. Predictions were 120, 50, 50 and 22; measured results were 188, 56, 56 and 32. In E-0003 the trainer predicted 50 even though E-0002 had just measured 56 for the identical mapping. When a near-identical change has already been measured, predict that measured number, not a fresh estimate.

- used in 0 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -22.5 cells over 4 experiments (claim <= -5.0)
- evidence: E-0001, E-0002, E-0003, E-0004
- transferred from problem `quotes` (K-0005)

