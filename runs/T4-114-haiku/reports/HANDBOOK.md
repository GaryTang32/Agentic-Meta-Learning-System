# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

5 live items, 1 retired.

## What we know about the data

### K-0002 · candidate

**Applies when:** You are deciding whether a site_code or technician_id label that disagrees with its name's usual code is a real exception.

The minority site_code labels are mostly another site's majority code: S-8390, Garrow Hill's code, appears under Hollins, Fenwick, Eskdale and Corran Bay. Likewise T-278 appears under three other technicians and T-810 under two. This fits codes copied from neighbouring records, not per-visit codes. Of 59 site cases, 51 agree with their name's majority, and of 60 technician cases, 53 do.

*General form:* When a minority label for a key equals another key's majority label, treat it as a cross-record label slip, not an exception to encode.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 1 times
- check `mapping`: 51 of 59 cases agree with their key's majority over 8 keys (86%, need 80%)
- evidence: E-0002

### K-0003 · candidate

**Applies when:** You are about to write a card rule or a mapping for priority.

All 60 priority labels are unexplained by the documents (P2 23, P3 21, P1 16), and the extractor returns empty on all of them. The printed response time contradicts the labels (8 hours gives P2 in c0046 and P1 in c0029). The visible keys are near chance: fault_class reaches 38–57% consistency and site_name 36–62% where n ≥ 4. No rule or mapping tested so far has support, so priority should be left alone, not forced.

*General form:* When every label of a small-vocabulary field is unexplained and every candidate key crosstabs near chance, treat the field as not learnable from the documents. Spend effort elsewhere rather than writing a low-consistency mapping.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 2 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 95%)
- evidence: E-0001, E-0003

## Which fixes work

### K-0001 · candidate

**Applies when:** A field is never printed, the extractor returns empty for it, and its label looks constant for some visible name or category in the same document.

A learn_mapping keyed on a printed value fixed three unprinted code fields in 2 of 2 accepted experiments. Keyed on site_name or technician_name, it fixed site_code and technician_id (+109 cells). Keyed on fault_class, it fixed fault_code (54 of 55 clean cells, +54). Crosstab consistency was 86–88%, and no exception rules were written. In both cases the card's "do not derive or infer" line had to be removed for the memory entry to be used.

*General form:* When an unprinted value follows a visible name or category at about 85% or more consistency over all cases, a single mapping on that key fixes nearly all clean cells, and the disagreeing 10–15% need no exceptions. Any instruction that forbids deriving the value must be removed, or the mapping is ignored.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 1 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 90% over at least 2)
- evidence: E-0002, E-0003

## How to generalise

### K-0006 · candidate

**Applies when:** A key-to-label crosstab is mostly consistent and you are deciding whether its minority cells deserve exception rules.

In fault_code, all 7 minority labels (out of 60 cases) equal another fault_class's majority code. The same held for the site_code minorities in K-0002. Mappings written with no exceptions on these keys fixed 54 of 55 and 109 of 109 target cells and broke 2. The code had already moved minority cells out of the clean set.

*General form:* When the minority labels under a key are almost all other keys' majority values, they behave like label swaps, not real exceptions. A mapping that ignores them reaches nearly every clean cell. Exceptions written for them would encode noise.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `mapping`: 53 of 60 cases agree with their key's majority over 6 keys (88%, need 85%)
- evidence: E-0002, E-0003

## How the trainer should work

### K-0004 · candidate

**Applies when:** You are writing the predicted-fixed number for an experiment, especially one that adds a key-based mapping or rewrites several cards.

Across 3 experiments the trainer predicted 120, 18 and 48 fixes and measured 192, 109 and 54, so it undershoots by 56.3 cells on average. The miss shrank from 72 and 91 cells to 6 once E-0003 counted the key's crosstab n instead of the noted cases. The remaining miss came from scaling the majority share down (53 × 55/60 ≈ 48). In fact the clean cells already exclude most minority labels, and the mapping fixed 54 of 55 clean cells.

*General form:* Predict a fix's reach from the number of cases its trigger matches, not from the cases you inspected. When the scored cells have already been filtered for suspect labels, a mapping keyed on a consistent value fixes nearly all of them. Predict close to the count of scored cells the fix currently gets wrong, and do not discount by the raw majority share.

- used in 1 experiments, 1 passed the gate
- shown 2 times, opened 1 times
- check `prediction_bias`: mean predicted minus measured fixes is -56.3 cells over 3 experiments (claim <= -5.0)
- evidence: E-0001, E-0002, E-0003

## Retired (kept so a failed idea is not re-learned)

- K-0005 (fixing): Run crosstab of the category against the field across all training cases, not just the noted ones. If every category with fiv …[truncated] — *Duplicate of K-0001, now revised to cover category keys with E-0003 as evidence. Its one distinct point, choosing the live document before reading the key, applies only to this problem's superseded documents and rests on 3 cases.*

