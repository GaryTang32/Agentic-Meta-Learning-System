# Handbook: shipments

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

8 live items, 0 retired.

## What we know about the data

### K-0001 · candidate

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) An identifier field that never appears in the documents can still be a deterministic function of a field that is always printed. Measure the key-to-label consistency before calling such cells underivable. Treat the rare disagreeing cells as label noise rather than a second rule.

- used in 1 experiments, 1 passed the gate
- shown 10 times, opened 0 times
- transferred from problem `quotes` (K-0001)

### K-0002 · unverified

**Applies when:** You are choosing whether a supplier-level default can recover an often-unprinted field, and estimating how many cells it will fix.

How well carrier_name predicts the label varies by field and by carrier:
- carrier_code: deterministic (+56 of 57 cells).
- incoterm: about 77% overall. By carrier it ranges from 100% (Vantage Air & Sea Cargo, Silverline Global Freight) down to 50% (Coral Bay Container Lines) and 62% (Blue Meridian Shipping Co).
- eta_date: only 14–25% per carrier (E-0005 form).

The incoterm default fixed 15 cells, against the 20 predicted (E-0004). Low-consistency carriers caused the shortfall, so a default's yield should be predicted per key, not as the overall rate.

- used in 0 experiments, 0 passed the gate
- shown 10 times, opened 0 times
- check `mapping`: 45 of 59 cases agree with their key's majority over 7 keys (76%, need 70%)
- evidence: E-0002, E-0004, E-0005
- transferred from problem `quotes` (K-0002)

### K-0003 · candidate

**Applies when:** Most fields fail on a fresh bundle, and the extractor's outputs match the label's day and month or code but not its printed form.

The date labels are always dd/mm/yyyy (eta_date 60/60 cells match this shape), while the documents print dates in at least four forms. Incoterm labels are the bare three-letter code. One bootstrap card that stated the canonical form and the candidate order fixed 161 cells with 0 broken (E-0001). ship_date gained +57.5 and eta_date +30.5, both fields with no competing candidates, so the format instruction alone accounts for those gains. If a later card that drops the format line keeps the date gains, this attribution is wrong.

- used in 1 experiments, 1 passed the gate
- shown 10 times, opened 0 times
- check `label_regex`: 60 of 60 labels match (100%, need 95%)
- evidence: E-0001
- transferred from problem `quotes` (K-0003)

### K-0006 · candidate

**Applies when:** You are working on eta_date cells where no ETA is printed, or on any field derived from a printed departure and transit range.

The rule is now confirmed by runs. When no ETA is printed, the label equals the departure plus the upper bound of the transit range, and "approx. N weeks" means 7N days. E-0007 measured +17 and E-0008 measured +7. The departure is taken from the document with the latest "Document issued" date, not the last one in list order (c0083). The departure can be labelled "Sailing date", "Vessel departure" or "Departure date". Four cells (c0021, c0025, c0036, c0044) have labels 2 to 10 days later than the rule gives, and code has marked them unsupported. They are suspect labels, not grounds for exceptions; this would be disproved if a printed field reproduced at least 3 of them.

*General form:* A label absent from the documents can be arithmetic over printed values, here a start date plus the upper end of a duration range. When documents are amended, take the start from the most recently issued document, not the one that appears first or last in the list. Once one rule covers more than 90% of cells, treat the residue as label noise rather than a second rule.

- used in 1 experiments, 1 passed the gate, found false 1 time(s) (E-0006)
- shown 3 times, opened 1 times
- check `support_rate`: 48% of labels are unexplained (claim: >= 40%)
- evidence: E-0007, E-0008, E-0006

## What we know about the extractor

### K-0007 · candidate

**Applies when:** A pre tool writes a computed value into a note, and some outputs of the field are still wrong.

The extractor copies a pre-tool note verbatim, even when the note is wrong. In c0036 both repeats returned the note's 15/02/2026 and cited the note as their source. In c0083 the output equalled the old tool's list-order computation and changed only when the tool changed (E-0008). So when a field is driven by a tool, its remaining errors are tool errors, and the trainer should debug the tool's patterns and base selection rather than the card. This rests on 2 runs and 2 traced cases.

*General form:* A small extractor told to copy a computed note does so without checking it. Errors downstream of a computing tool should be traced to the tool's inputs and selection logic first. Rewording the instruction will not change the output.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0007, E-0008

## Which fixes work

### K-0004 · proven

**Applies when:** A field's errors are mostly label_not_in_docs, the extractor correctly returns empty, and a printed field recurs across cases.

All 3 mapping experiments keyed on carrier_name passed the gate:
- carrier_code (mode "always", never printed): +56, 0 broken (E-0002)
- currency (mode "if_silent"): +16.5, 1 broken (E-0003)
- incoterm (mode "if_silent"): +15, 0 broken (E-0004)

Using "if_silent" for fields that are sometimes printed kept breakage at 1 cell or less. Any mapping that broke more than about 5% of the field's printed cells would show this mode choice is not enough.

- used in 3 experiments, 3 passed the gate
- shown 10 times, opened 0 times
- check `experiments`: 3 of 3 matching experiments passed the gate (100%; claim >= 90% over at least 3)
- evidence: E-0002, E-0003, E-0004
- transferred from problem `quotes` (K-0004)

### K-0008 · candidate

**Applies when:** A field's errors are label_not_in_docs, the extractor correctly returns empty, and the label can be computed from two printed values.

For eta_date, a pre tool plus a card line telling the extractor to copy the tool's note fixed the error class. Two of two tool experiments passed the gate: E-0007 (+17, 0 broken) and E-0008 (+7). Changing the tool's base selection is not a free edit. E-0008 broke 4 cells and moved freight_cost and ship_date by −1 each. The trainer predicted 1 broken, so forecast more breakage when a tool change alters which document is read. Tool tests must name training case IDs. Literal document text in tests fails lint, which is how E-0005 failed.

*General form:* When a label is arithmetic over printed values, computing it in a pre-processing tool and having the extractor copy the result is a reliable fix. Changing which source the tool reads causes churn in both directions, so predict breakage as well as fixes for such changes.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0007, E-0008, E-0005

## How the trainer should work

### K-0005 · unverified

**Applies when:** You are stating predicted fixed or broken cells, or reading your own prediction record before doing so.

Over 6 experiments, predicted minus measured fixes averages −18.7: the trainer predicts too few fixes, not too many. In the E-0007 note the trainer read this sign backwards ("overpredicts by about 27") and resolved to predict more conservatively, which is the wrong correction. When the forecast counted the whole error class, it was close (E-0007: predicted 16, measured 15). When it counted only hand-checked cases, it fell short (E-0001: 60 against 161; E-0008: 4 against 8). E-0008 also under-predicted breakage, 1 against 4.

- used in 0 experiments, 0 passed the gate
- shown 7 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -18.7 cells over 6 experiments (claim <= -5.0)
- evidence: E-0001, E-0002, E-0003, E-0004, E-0007, E-0008
- transferred from problem `quotes` (K-0005)

