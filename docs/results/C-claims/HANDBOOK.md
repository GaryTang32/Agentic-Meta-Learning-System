# Handbook: claims

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

7 live items, 0 retired.

## What we know about the data

### K-0001 · candidate

**Applies when:** an identifier field is never printed in the documents, but another field that is always printed might determine it

Confirmed here: adjuster_code never appears in the letters, yet 58 of 59 labels follow the majority code of the printed adjuster_name (98% over 8 keys). A name-to-code mapping fixed all 59 cells with 0 broken (E-0002). The single exception (Rosalind Achebe → ADJ-879, 1 of 14) is a suspect label and should not be fitted.

- used in 1 experiments, 1 passed the gate
- shown 4 times, opened 0 times
- check `mapping`: 58 of 59 cases agree with their key's majority over 8 keys (98%, need 90%)
- evidence: E-0002
- transferred from problem `quotes` (K-0001)

### K-0002 · unverified

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) Fields that are often unprinted can be supplier-level defaults, but the strength of the default differs a lot between fields. Measure consistency per field on the unprinted cases only. Do not assume one supplier-default story fits every silent field equally well.

- used in 0 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- transferred from problem `quotes` (K-0002)

### K-0003 · unverified

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) Labels often use one canonical format that differs from how the documents print the value. Most early errors are then format errors, not finding errors. Check the label shapes first, along with the conventions for ranges, units and revisions, before diagnosing anything as a reading problem.

- used in 0 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- transferred from problem `quotes` (K-0003)

## Which fixes work

### K-0004 · candidate

**Applies when:** a field's errors are mostly label_not_in_docs, the extractor correctly returns empty, and a printed key predicts the label

Here a learned mapping (adjuster_name → adjuster_code, mode "always") plus a card that names the memory entry as the source passed the gate in 1 of 1 trials: 59 fixed, 0 broken (E-0002). The card's earlier "never invent one" wording was changed so the memory entry counts as a valid source; that change was made in the same edit, so its separate effect is untested. This rests on one trial.

- used in 2 experiments, 2 passed the gate
- shown 4 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0002
- transferred from problem `quotes` (K-0004)

### K-0006 · candidate

**Applies when:** a numeric field is hinted label_not_in_docs, but the documents print amounts that could combine into it

settled_amount is never printed, yet it equals the approved amount minus the excess (printed, or a standard 250), as in c0042, c0031 and c0097. A pre-tool doing the subtraction fixed 8 of 8 targeted cells with 0 broken (E-0003, 1 trial). E-0004 concluded the remaining settled_amount errors are underivable without testing whether the leftover offsets (150, 250) depend on loss_type; that conclusion is open.

*General form:* A "label not in documents" hint only means the value is not printed verbatim. Before declaring such labels underivable, test whether simple arithmetic on printed amounts reproduces them. If it does, do the arithmetic in a tool, because the extractor will not compute it from instructions alone.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0003, E-0004

## How the trainer should work

### K-0005 · unverified

**Applies when:** stating a predicted number of fixed cells for an experiment whose diagnosis explains a whole error class

Confirmed here: predicted 150, 45 and 8 fixed cells against measured 294, 59 and 8, a mean gap of −52.7 over 3 experiments (E-0001 to E-0003). The forecast was exact only in E-0003, where the diagnosis covered exactly the 8 empty outputs predicted. In E-0002 the diagnosis explained all 59 errors but the prediction counted 45.

- used in 0 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -52.7 cells over 3 experiments (claim <= +0.0)
- evidence: E-0001, E-0002, E-0003
- transferred from problem `quotes` (K-0005)

### K-0007 · note

**Applies when:** listing knowledge items or summary statistics as the basis of a proposed fix

In E-0002 and E-0003 the trainer listed K-0001 and K-0004 as used, but opened neither item and made no tool calls of its own. In E-0002 it took the 93–100% consistency figure from the brief instead of running the crosstab. The fixes worked, but the cited support was not checked.

*General form:* Citing a knowledge item or a summary number without opening or re-measuring it gives no evidence. When the source was not checked, say so, or check it first, especially before a fix whose success depends on that number.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- evidence: E-0002, E-0003

