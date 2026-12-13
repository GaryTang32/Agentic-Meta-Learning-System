# Handbook: claims

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

8 live items, 0 retired.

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

### K-0008 · candidate

**Applies when:** broker_ref still shows errors, or you are tempted to attempt a mapping or rule for it.

The non-empty broker_ref labels on the error cases (BRK numbers such as 49606 and 87591) appear in no training document. No printed key predicts them: crosstab from adjuster_name gives a best consistency of 62%, and that majority is the empty value. These cells are unsupported labels, and empty is the correct output (E-0003, C-0001). This affects only 5 of 60 cells.

*General form:* An optional reference field whose values are absent from the documents and not predicted by any printed key is unlearnable. Close it with empty as the correct output instead of spending experiments on it.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 8% of labels are unexplained (claim: <= 15%)
- evidence: E-0003

## Which fixes work

### K-0004 · candidate

**Applies when:** a field's errors are mostly label_not_in_docs and the extractor correctly returns empty

(Transferred from another problem as a hypothesis; not yet verified here.) When labels are missing from the documents but predictable from a printed key, a learned mapping works. Pick the mode by whether the field is ever printed. Use the mapping unconditionally when the field is never printed, and only as a fallback when it sometimes is. Remove any instruction that tells the model to leave the field empty, since it competes with the mapping.

- used in 2 experiments, 2 passed the gate
- shown 3 times, opened 0 times
- transferred from problem `quotes` (K-0004)

### K-0006 · candidate

**Applies when:** An identifier field's labels never appear in the documents, the extractor correctly returns empty, and another field is always printed.

adjuster_code is never printed but follows adjuster_name almost perfectly: 58 of 59 cases over 8 keys (98%). An always-on learned mapping keyed on the name in the adjuster's report took the field from 0 to 59 fixed with 1 broken (E-0002). The key must be the adjuster in the report, not the claims handler on the letter. The one disagreeing cell is a suspect label, not an exception to add.

*General form:* When a label is absent from the documents but a printed field predicts it at roughly 95% or more, use a keyed mapping. State in the instructions which of several similar printed names is the key. Treat the few disagreements as label noise.

- used in 1 experiments, 1 passed the gate
- shown 1 times, opened 0 times
- check `mapping`: 58 of 59 cases agree with their key's majority over 8 keys (98%, need 90%)
- evidence: E-0002

### K-0007 · candidate

**Applies when:** A numeric field comes back empty because the document names a deduction without printing the net, and the gaps between the printed gross and the label look constant.

When the settlement letter says "less the standard excess" and prints no net, settled_amount equals the approved amount minus an excess set by the policy prefix: PRP 500, MTR 250, TRV 100. This fits 7 of 7 inspected cases. A pre tool that writes the net as a note, plus a card step telling the extractor to copy it, fixed 10 cells with 0 broken (E-0003). The tool must stay silent when a net is printed. This rests on a single experiment.

*General form:* When labels equal a printed value minus a constant that depends on a printed code, compute the gross-minus-label gaps grouped by that code. If each group's gap is a single value, do the arithmetic in a pre-processing tool that fires only on the triggering wording. Leave arithmetic out of the extractor's instructions.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0003

## How the trainer should work

### K-0005 · unverified

**Applies when:** stating a predicted number of fixed cells for an experiment

(Transferred from another problem as a hypothesis; not yet verified here.) When the diagnosis says one mechanism explains a whole error class, predict the whole class minus the suspect labels. Do not predict only the examples inspected. Persistent under-prediction means the diagnosis was more complete than the forecast admitted.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- transferred from problem `quotes` (K-0005)

