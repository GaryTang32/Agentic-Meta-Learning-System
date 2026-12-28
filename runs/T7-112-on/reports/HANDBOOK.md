# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

8 live items, 3 retired.

## What we know about the data

### K-0003 · candidate

**Applies when:** A live document prints no Priority line but does print a response window, and you are deciding whether that window sets the label or the cell should stay empty.

No priority label is printed as a P-code; all 60 are unexplained. Live words map Urgent→P1, High→P2 and Normal→P3 (E-0001, E-0003). With no live Priority line, the live window decides: 2h→P1, 8h/24h→P2, 48h/72h→P3; this fitted all 12 visible silent cases and gained +18, including +6 on held-back cases (E-0005). The 4h window has no rule: its four visible cases are P2, P1, P1 and P3 (c0007, c0013, c0037, c0045), and crosstabs on site_name, manufacturer, technician_name and fault_class did not separate them (E-0009), so leave it empty.

*General form:* When a coded field is never printed, look for a visible field that sets it by rule, such as a deadline, before using a correlated attribute. Write only the rungs whose visible cases agree. Leave a rung empty when its cases disagree and no other visible key separates them, and reopen it only when new cases agree.

- used in 2 experiments, 2 passed the gate, found false 2 time(s) (E-0003, E-0009)
- shown 7 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 95%)
- evidence: E-0001, E-0003, E-0005, E-0009

### K-0010 · candidate

**Applies when:** You are deciding which remaining site_code errors can be fixed at all.

In the unexplained site_code cells, 51 of 59 follow their site_name majority (86%, 7 keys). The rest are minority codes on Hollins, Garrow Hill, Northgate, Birchfield and Inverloch. Manufacturer, fault_class and technician_name separate none of them (22–50% consistency, E-0008). Of the 13 stable errors, only the 5 Inverloch S-7815 empties (c0002, c0012, c0045, c0086, c0113) are derivable. Treat the other 8 as labels the documents cannot produce.

*General form:* When a sibling key explains most absent codes, the residual minority codes that no visible field separates should be counted as underivable. Cap the fixable count at the majority cells that are still empty.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `mapping`: 51 of 59 cases agree with their key's majority over 7 keys (86%, need 80%)
- evidence: E-0002, E-0007, E-0008

## Which fixes work

### K-0001 · candidate

**Applies when:** An identifier field is empty in the documents, a visible sibling field predicts it, and you are about to write or rewrite a keyed if_silent mapping.

One learn_mapping with when="if_silent" from site_name, fault_class and technician_name fixed 153 cells and broke 0 (+52 on unseen cases) in E-0002. The mapping tool dropped 2 of 8 site_name keys for thin evidence: Lowther (n=1) and Inverloch (5/9). Inverloch was never mapped, and its empties are still most of the remaining site_code errors. E-0007 re-sent the same mapping, got the identical "6 entries, 2 skipped" line, and fixed 0 cells. Read the applied line to see which keys actually entered the bundle.

*General form:* A keyed majority mapping applied only when the documents are silent is a safe, high-yield fix for absent coded identifiers. Builders of such mappings may silently drop weak keys. Confirm from the reported entry and skip counts which keys entered before crediting any of them with fixes.

- used in 2 experiments, 1 passed the gate
- shown 7 times, opened 0 times
- check `mapping`: 51 of 59 cases agree with their key's majority over 7 keys (86%, need 80%)
- evidence: E-0002, E-0007

### K-0006 · candidate

**Applies when:** A categorical field is printed nowhere, and a visible time or window field seems to predict it, but no case shows both the printed value and the window.

Write the ladder in the card, first checking that the live document is used. Keep exact rungs only. State the disproof in advance. Let the gate's held-back cases test it, and do not invent an agreement check that the visible data cannot support. (Written with E-0005: accepted, +18.0 cells.)

*General form:* When a missing categorical value follows a visible numeric window with no overlap to test on, state the ladder with exact rungs and an explicit disproof, and leave unseen windows empty so the gate can check it.

- used in 0 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- evidence: E-0005

### K-0007 · candidate

**Applies when:** You are about to call a short or reformatted identifier label "wrong", or to write a global padding or stripping rule for it.

Asset tag labels drop the zeros after "AT-" only at Inverloch Distillery and Corran Bay Terminal. Every other site with several cases keeps the padded five-digit form that the documents print. A card rule conditioned on site_name fixed 14 cells and broke 0, with +4 on held-back cases (E-0006). Three further cases (c0001, c0003, c0031) carry tags that share no digits with any printed tag, and no key explains them. Those remain suspect labels.

*General form:* When a minority of identifier labels use a shorter format than the documents print, run a format-shape crosstab against every visible categorical key before calling them noise. If the short form is confined to a few key values, a rule conditioned on those values fixes them without touching the majority. A global normalisation in either direction trades one group for the other.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- check `experiments`: 5 of 5 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0006

### K-0011 · candidate

**Applies when:** You are about to resend a learn_mapping on a key/field pair that already has a mapping in the bundle.

E-0007 re-learned site_name→site_code and got the same 6 entries with 2 skipped that v006 already carried. It fixed 0 cells, broke 7 and scored −13.5, far outside the ±1.8 noise. Code removed no card change, so the loss is not attributed. Rebuilding an existing mapping is not a neutral no-op. To add one weak key, the open option is an explicit single entry, but it is untested.

*General form:* Re-running a mapping builder over data it has already encoded can lose cells even when the reported entries are unchanged. Add the one missing entry instead of rebuilding the whole mapping.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 1 of 2 matching experiments passed the gate (50%; claim <= 50% over at least 2)
- evidence: E-0007, E-0002

## How to generalise

### K-0008 · candidate

**Applies when:** Errors carry the hint that the label is absent from the documents, and you must decide whether to keep searching for a hidden convention or to stop.

Searching paid off twice: short asset tags followed site_name (E-0006, +14) and silent priority followed the response window (E-0005, +18), both with held-back gains. Rule fixes on label_not_in_docs cells passed the gate in 5 of 5 experiments. On the residue left after a keyed rule had shipped, the search found nothing usable twice (site_code in E-0008, priority in E-0009). For the 4h priority cells the best single answer was right on only 2 of 4 visible cases, below the 3.6-cell threshold seen in E-0007.

*General form:* Treat "the label is not in the documents" as a prompt to search for a hidden convention, not as a verdict of label noise. Crosstab the failing cells against the visible keys and format shapes once. After a keyed rule has shipped, count how many leftover cells the best single answer could fix; if that is below the acceptance threshold and no key separates them, record them as underivable from the current evidence and stop.

- used in 1 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- check `experiments`: 5 of 5 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0005, E-0006, E-0007, E-0008, E-0009

## How the trainer should work

### K-0004 · candidate

**Applies when:** You are writing the predicted fixed and broken numbers for a proposal.

Mean predicted minus measured fixes is −22.6 over 7 experiments, but one round-1 experiment dominates that mean. The others undershot by 15 (E-0002), 2 (E-0003), 8 (E-0005) and 5 (E-0006). The single overshoot (+5, E-0007) came from crediting a mapping entry that the run never added. Add a held-back share to visible counts, and predict 0 from any entry the applied line does not show.

*General form:* If the measured result includes held-back cases, a prediction counted only from visible error cells will undershoot by roughly the held-back share. Scale the visible count by the ratio of held-back to visible cases, or report the two parts separately.

- used in 1 experiments, 1 passed the gate
- shown 3 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -22.6 cells over 7 experiments (claim <= -5.0)
- evidence: E-0002, E-0003, E-0005, E-0006, E-0007

## Retired (kept so a failed idea is not re-learned)

- K-0002 (data): Asset tag labels mix two conventions. 45 of 60 labels are five-digit zero-padded (AT-05119), the form the documents print. 15 …[truncated] — *Refuted by E-0006. The short asset tags are not a random labelling inconsistency. All 9 diagnosed cases cluster on two site_name values (Inverloch Distillery, Corran Bay Terminal), while the other sites with several cases are padded. A rule conditioned on site fixed 14 cells and broke …[truncated]*
- K-0005 (fixing): "Normal" was missing from the priority card, and every live instance checked (c0015, c0035, c0056, c0091) was labelled P3. Su …[truncated] — *Never opened or used. Its content (Normal→P3 on live documents, from E-0003) is now part of the revised K-0003, so a separate item only splits the priority facts.*
- K-0009 (fixing): Send the mapping alone. Leave the card's lookup procedure as it is unless a test shows it is wrong. If the test drops cells t …[truncated] — *Its explanation (a card rewrite stopped the model using keyed entries) comes from a pre-gate test, not from the gated run. E-0007's applied edits contain no card change, only a mapping identical to v006's, and the run still lost 13.5 cells. The lesson's evidence does not support its claim.*

