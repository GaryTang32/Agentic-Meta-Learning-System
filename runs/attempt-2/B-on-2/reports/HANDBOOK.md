# Handbook: shipments

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

9 live items, 1 retired.

## What we know about the data

### K-0001 · unverified

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) An identifier field that never appears in the documents can still be a deterministic function of a field that is always printed. Measure the key-to-label consistency before calling such cells underivable. Treat the rare disagreeing cells as label noise rather than a second rule.

- used in 3 experiments, 0 passed the gate
- shown 16 times, opened 0 times
- transferred from problem `quotes` (K-0001)

### K-0002 · candidate

**Applies when:** a field is often unprinted and you are deciding which printed supplier keys may fill it when the documents are silent

Measure key consistency on the silent (unexplained) cases only; the all-case view understated incoterm. Over all cases Northstar was 77%, Pelican 73% and Blue Meridian 62%. On unexplained cases Northstar is 5/5, Blue Meridian 2/2 and Pelican 8/11, and the field as a whole is 28/35 (80%) over 7 keys. If_silent memory for these keys (E-0016) fixed 9 and broke 2, gained +4 on unseen cases, and left incoterm with 0 stable errors. Currency follows carrier_name at 98% on all cases (E-0015). A key under about 70% on silent cases that still passed would weaken the threshold, and one that failed would support it.

- used in 2 experiments, 2 passed the gate
- shown 6 times, opened 0 times
- check `mapping`: 28 of 35 cases agree with their key's majority over 7 keys (80%, need 80%)
- evidence: E-0014, E-0015, E-0016
- transferred from problem `quotes` (K-0002)

### K-0003 · candidate

**Applies when:** a date field's errors are mostly hint=format with the right date returned in the document's own print style

In this dataset, all 60 ship_date labels are DD/MM/YYYY, and documents print dates as ISO, dotted, "23-Feb-2026" or "7 September 2026". A post tool that converts to DD/MM/YYYY fixed 40 ship_date cells on training and gained 18 on unseen cases (E-0002). The format diagnosis held. The rejection came from losses in other fields, not from the conversion.

- used in 4 experiments, 1 passed the gate
- shown 12 times, opened 0 times
- check `label_regex`: 60 of 60 labels match (100%, need 90%)
- evidence: E-0002
- transferred from problem `quotes` (K-0003)

### K-0007 · candidate

**Applies when:** working on eta_date cells where the extractor returns empty or the label is not in the documents

48% of eta_date labels are unexplained, meaning no printed ETA supports them. The other errors are format errors, with labels always DD/MM/YYYY. In the only 2 cases inspected, the unexplained label equals the latest (amended) departure date plus the stated transit time: c0018 (16 May plus about 2 weeks) and c0022 (24 April plus 20 days). The derivation was never measured, because the E-0003 pre tool returned '' on exactly those two test cases and failed lint. Treat the rule as a hypothesis from 2 cases.

*General form:* When about half of a date field's labels are absent from the documents, they may be computed from other printed values, such as a start date plus a duration. Check the formula across many cases before relying on it. Run any deriving tool on the cases it was written from before submitting it.

- used in 3 experiments, 1 passed the gate
- shown 12 times, opened 0 times
- check `support_rate`: 48% of labels are unexplained (claim: >= 40%)
- evidence: E-0003

### K-0009 · candidate

**Applies when:** working on transit_days errors or judging why a transit_days edit broke cells

29 of 30 stable transit_days errors are the extractor copying a printed range "A-B" where the label equals B, for example c0003 and c0102. 18 of 60 labels are unexplained, and the extractor is currently right on 17 of them. E-0008 fixed all 30 range cells but broke about 21 transit_days cells, so its gain on the target field was +8.5. My suspicion, not verified, is that the broken cells are the unexplained-but-correct ones. Transcripts of the broken cells would confirm or refute this.

*General form:* A label rule read only from the visible errors, such as "take the upper bound", can be right on every error and still break the cells that are currently correct. That happens when those correct cells follow a different source the rule does not describe. Before changing a field's instructions, find out how the extractor gets its currently-correct cells right, especially the ones whose labels are not printed.

- used in 1 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- check `support_rate`: 30% of labels are unexplained (claim: >= 25%)
- evidence: E-0008

## What we know about the extractor

### K-0008 · candidate

**Applies when:** you are adding a format instruction or format tool to one date field while another date field has no instructions of its own

E-0006 added a DD/MM/YYYY format line and a post tool to eta_date only, and ship_date gained 55.5 cells (noise ±2.6). ship_date fell to 1/58 stable errors with no ship_date edit at all. The gain was not stable. ship_date then lost 18.5 cells under E-0007 (a carrier_code mapping) and 6.5 under E-0008 (transit_days), neither of which touched it. This rests on 1 acceptance and 2 later losses.

*General form:* The small extractor applies a format instruction written for one field to sibling fields of the same type. This can fix the sibling for free. The fix depends on unrelated prompt text, so later edits elsewhere can silently undo it. A field whose correctness comes only from spillover counts as un-anchored and fragile.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `label_regex`: 60 of 60 labels match (100%, need 90%)
- evidence: E-0006, E-0007, E-0008

## Which fixes work

### K-0004 · candidate

**Applies when:** a field's errors are mostly label_not_in_docs, the extractor correctly returns empty, and a printed key field exists

Key-to-value fills for unprinted labels have now reached the gate in five experiments.
- Fills applied only when the documents are silent and restricted to chosen keys went 3 of 3 accepted: E-0014 (memory), E-0015 (mapping, 17 fixed, 0 broken) and E-0016 (memory, 9 fixed, 2 broken, +4 on unseen).
- Always-mode carrier_code mappings went 0 of 2 (E-0004, E-0007). Both were rejected for losses in other fields.
- The mode is still confounded with field and round. A disproof would be an always-mode fill that passes cleanly.

- used in 4 experiments, 1 passed the gate
- shown 12 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0004, E-0007, E-0014, E-0015, E-0016
- transferred from problem `quotes` (K-0004)

### K-0010 · candidate

**Applies when:** a field's errors are a deterministic transformation of what the extractor already returns (print format, range-to-bound)

Deterministic post tools fixed essentially the whole reachable error class in all three trials:
  - E-0005 fixed 57 of 60 ship_date errors.
  - E-0006 fixed 31 eta_date cells, equal to the 31 labels supported after normalising.
  - E-0008 fixed all 30 transit_days range cases.
  Two of the three were rejected, but only for collateral losses in other fields. A failure to accept such a tool is therefore not evidence against its logic.

*General form:* For errors that are a deterministic transform of the model's output, a post-processing function reaches the label-support ceiling almost exactly. Judge such a fix by its effect on the other fields, not by its target accuracy, and diagnose a rejection there.

- used in 1 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- check `experiments`: 1 of 3 matching experiments passed the gate (33%; claim <= 50% over at least 2)
- evidence: E-0005, E-0006, E-0008

## How the trainer should work

### K-0005 · unverified

**Applies when:** stating predicted fixed and broken cells for an experiment

Fixes are still under-predicted: predicted minus measured averages −14.2 cells over 13 experiments. The gap is shrinking. E-0014 and E-0015 were each −7, and E-0016 was −2 (predicted 7, measured 9). Breakage was predicted as 0 and measured as 2 on a narrow silent-only memory edit (E-0016), and E-0014 measured 3. Predict about 2–3 broken cells for narrow edits rather than 0.

- used in 0 experiments, 0 passed the gate
- shown 7 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -14.2 cells over 13 experiments (claim <= -5.0)
- evidence: E-0014, E-0015, E-0016
- transferred from problem `quotes` (K-0005)

## Retired (kept so a failed idea is not re-learned)

- K-0006 (extractor): Seven of nine single-field edits that reached the gate were rejected only for losses in untouched fields: E-0002, E-0004, E-0 …[truncated] — *Its own stated disproof was met. E-0014 added a post tool and ship_date did not move. E-0015 added a mapping and moved ship_date by +1.0. Cross-field moves this round were all small and positive, and run noise fell to 9 cells. The round-3 ship_date losses fit E-0010's card rewrite or  …[truncated]*

