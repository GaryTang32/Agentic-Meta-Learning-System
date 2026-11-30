# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

18 live items, 2 retired.

## What we know about the data

### K-0001 · candidate

**Applies when:** A code field is never printed and the extractor returns empty, but a name or class field is printed in every record.

The three never-printed codes here are near-functions of printed keys. site_code follows site_name (88% consistent, 8 keys), technician_id follows technician_name (90%), and fault_code follows fault_class (90%). The leftover 10–12% is label noise, not a second key.

- used in 1 experiments, 1 passed the gate
- shown 6 times, opened 0 times
- check `mapping`: 54 of 60 cases agree with their key's majority over 8 keys (90%, need 85%)
- evidence: E-0002
- transferred from problem `invoices-medium` (K-0001)

### K-0002 · unverified

**Applies when:** You are deciding whether a field the documents rarely print can be filled from a supplier-level default, the way a code field was.

(Transferred from another problem as a hypothesis; not yet verified here.) Fields that are often unprinted can be supplier-level defaults, but how strong the default is varies a lot between fields that share a key. Measure the key-to-label consistency for each field. A field near 60% consistency gives no usable default, even when a sibling field on the same key is near 90%.

- used in 0 experiments, 0 passed the gate
- shown 9 times, opened 0 times
- transferred from problem `invoices-medium` (K-0002)

### K-0003 · candidate

**Applies when:** a situation like the one this lesson came from (read the lesson)

(Transferred from another problem as a hypothesis; not yet verified here.) Labels often use one canonical format that differs from how the documents print the value. Most early errors are then format errors, not finding errors. Check the label shapes first, along with the conventions for ranges, units and revisions, before diagnosing anything as a reading problem.

- used in 2 experiments, 2 passed the gate
- shown 4 times, opened 0 times
- transferred from problem `invoices-medium` (K-0003)

### K-0008 · unverified

**Applies when:** A field mapped from a printed key still has 10–15% of cases that disagree with their key's majority.

In all three mappings of E-0002, every minority label is another key's majority value. Examples: Dunmore→S-1034 is Aldgate's code, Oksana→T-853 is Meszaros's ID, and Lubrication→F-25 is Electrical's code. These are shuffled labels, and no rule should be written to fit them.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `mapping`: 52 of 59 cases agree with their key's majority over 8 keys (88%, need 85%)
- evidence: E-0002
- transferred from problem `invoices-medium` (K-0009)

### K-0011 · unverified

**Applies when:** A date field's remaining errors are labels found in no document, and each key you test (document layout, another date) matches only a minority of them.

Verified here on completed_date, where 80% of labels are unexplained. In E-0007 and E-0009, 9 stable errors had no keyed rule. Among the 3 no-report cases, the label equals the planned date in c0062 and the raised date in c0118, and matches nothing in c0025. Each key therefore fits 1 of 3. Labels c0115 and c0117 conflict, and c0051's label falls before its raise date. Treat this residue as label noise, and do not write per-case exceptions for it.

- used in 1 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `support_rate`: 80% of labels are unexplained (claim: >= 75%)
- evidence: E-0007, E-0009
- transferred from problem `invoices-medium` (K-0012)

### K-0013 · candidate

**Applies when:** You see priority labels classed 100% unexplained and are about to conclude the field cannot be reached.

No priority label (P1/P2/P3) appears literally in the documents, but the documents do print priority as words (Urgent, High, Normal) or response times (24 hours, 72 hours). A card rule mapping each printed form to its code fixed 32 cells in E-0003, with +12 on unseen cases. The earlier conclusion that priority was unreachable came from testing only fault_class as a key and was wrong. A small residue remains (Normal labelled P3 in c0007 and c0027), with no printed separator found.

*General form:* A field whose labels never appear literally can still be printed in a different vocabulary, such as words or response times standing for codes. Before calling such a field unreachable or searching for a key in another field, search the documents for the field's own label words and synonyms. A "no literal support" measure cannot tell a renamed value from an absent one.

- used in 0 experiments, 0 passed the gate
- shown 7 times, opened 0 times
- check `support_rate`: 100% of labels are unexplained (claim: >= 95%)
- evidence: E-0001, E-0003

### K-0019 · candidate

**Applies when:** You open priority's remaining errors and are about to diagnose them case by case, or to decide that the Normal residue has no rule.

All 12 stable priority errors are the extractor answering one level more urgent than the label: 11 are P2 against P3, and 1 (c0044) is P1 against P2. In E-0008, 5 of the 11 P3 errors (c0007, c0027, c0077, c0088, c0116) print "Priority: Normal", which the card maps to P2. The Normal cases the trainer inspected split 5 P3 to 2 P2 (c0035, c0072), but its search output was truncated, so the full split is unknown. The other 6 P3 errors have not been checked for what they print. Count every Normal case and every response-time case before keeping or flipping the Normal line. The labels match ^P[123]$, with 23 P2, 21 P3 and 16 P1.

*General form:* When every remaining error in a coded ordinal field is the same one-step shift in the same direction, treat it as a single boundary convention in the code mapping, not scattered noise. Settle which printed value sits on the boundary by a complete count of that value's labels. A partial count from a truncated search cannot justify keeping the mapping or changing it.

- used in 1 experiments, 0 passed the gate
- shown 2 times, opened 1 times
- check `label_regex`: 60 of 60 labels match (100%, need 95%)
- evidence: E-0003, E-0008

## Which fixes work

### K-0004 · candidate

**Applies when:** A field's errors are mostly label_not_in_docs, the extractor correctly returns empty, and a printed key exists.

A learned mapping with "always" mode fixed 166 cells and broke 1 across three code fields in one experiment. It gained +55 on unseen cases, with nearly zero interference. Keys with thin evidence were skipped automatically (1 site), which cost almost nothing.

- used in 2 experiments, 2 passed the gate
- shown 5 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0002
- transferred from problem `invoices-medium` (K-0004)

### K-0006 · unverified

**Applies when:** A code field is never printed, the same printed name always has the same label, and a second field is derivable from two printed dates when its text is absent.

(Transferred from another problem as a hypothesis; not yet verified here.) Map unprinted constants from a printed key, derive computed values by a numbered procedure with stated conventions, and verify that misfits have no second source before leaving them as noise.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- transferred from problem `invoices-medium` (K-0006)

### K-0007 · unverified

**Applies when:** A printed identifier carries a prefix, but some labels drop it, and all the error cells are "answer is the label with a prefix in front".

(Transferred from another problem as a hypothesis; not yet verified here.) When labels differ from the printed form only by a prefix, check that the prefix is printed, then check whether a visible key separates the shapes. If it does, write a keyed rule for that key that names its field, and do not change the global card rule.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- transferred from problem `invoices-medium` (K-0007)

### K-0010 · unverified

**Applies when:** An edit fixed what it predicted with nothing broken, yet the gate rejected it, and you are deciding whether to rerun it, bundle it or close the field.

The completed_date month-first slash rule (E-0007) fixed both reachable cells (c0071, c0072) and broke none. It scored +2.0, below the 2.44-cell gate, so the mechanism is right but too small. In E-0009 the trainer counted the rest of the field's errors. Every candidate key (planned date, raised date) matched only 1 of the 3 no-report cases. No change exists to bundle the rule with, so the trainer correctly closed the field as a deferral and did not rerun the rule. The bundle has held at 97% clean training and 92% validation for 3 rounds since then.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `support_rate`: 80% of labels are unexplained (claim: >= 75%)
- evidence: E-0007, E-0009
- transferred from problem `invoices-medium` (K-0011)

### K-0014 · candidate

**Applies when:** A format-normalising post tool looks right on the cases in my notes, but the labels for the same field are mixed across cases.

Before writing a global tool, count how many cases with the same printed form keep the printed value. Write the tool only if almost none do, or if a visible key separates the two groups. (Written with E-0003: accepted, +32.5 cells.)

*General form:* A rule drawn from the error cells alone ignores the right cells that share the same form. Check the rule against all cases with that form before writing it, and look for a visible key when the labels are mixed.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- evidence: E-0003

### K-0015 · candidate

**Applies when:** A card tells the extractor to avoid a candidate, and the labels turn out to follow that candidate.

Before writing the replacement rule, split the cases where the candidates differ by which one the label equals. Replace the avoid-line only if one side clearly dominates, and note the exceptions. (Written with E-0004: accepted, +24.0 cells.)

*General form:* When a card forbids one candidate value, count the cases where the candidates differ and see which one the labels match. Reverse the instruction only when one side wins by a wide margin, and leave the few exceptions as suspect labels.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- evidence: E-0004

### K-0016 · candidate

**Applies when:** A field's errors are tagged label_not_in_docs and you are choosing between a key mapping, a tool, or giving up.

In this round both label_not_in_docs groups were printed values in another form. In priority, the label was a code for a printed word or response time (E-0003). In labour_hours, it was a printed duration converted to decimal hours (E-0004). A card rule that lists every printed form and its conversion passed the gate in 3 of 3 rule experiments on this hint, with 32 and 26 cells fixed this round and unseen gains of +12 of 26 and +10 of 13.

*General form:* An error hint saying the label is not in the documents often means only that it is not there literally. When such errors appear, first look for a printed value that converts to the label: a word standing for a code, or a different unit or format. A card rule listing every printed variant and its conversion fixes such fields more broadly than a key mapping and carries over to unseen cases.

- used in 1 experiments, 1 passed the gate
- shown 5 times, opened 0 times
- check `experiments`: 3 of 3 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0003, E-0004

### K-0017 · candidate

**Applies when:** A field's labels look mixed between a transformed and a copied form of the printed value, and you are deciding whether to apply a transform.

The asset_tag labels pooled as mixed. When the label shapes were split by site, two sites were 83–100% stripped and seven sites were 100% copied; manufacturer split them only 56–73%. Rules keyed on the two sites fixed 20 cells with 0 broken, and fixed all 7 of 7 unseen error cells. The lint rejects keyed rules that contain training values as examples. This rests on one experiment.

*General form:* Labels that look mixed between two formats can be one convention per key value. Tabulate label shape against each candidate key, and prefer the key whose groups are nearly pure. Write the rule for those key values only, in general words. One accepted trial, which also carried fully to unseen records.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 5 of 5 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0005

### K-0018 · candidate

**Applies when:** A label looks unsupported by the documents, and the same document text appears in cases with different labels.

Eleven follow_up cases with completed-work remarks split 7 NO to 4 YES (c0013, c0057, c0068, c0096). Leaving them without a rule cost nothing: E-0006 broke 0 cells. The 75% bar in the earlier version was never measured. The planned-date crosstab the trainer itself named as a candidate key was not run, so "noise" is still unproven.

*General form:* When records with identical visible text carry different labels, a rule on that text would break the majority, so leave it. Do not call the minority noise until every candidate key you have named has been tabulated. A split near two to one is unresolved, not noise.

- used in 1 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- check `support_rate`: 42% of labels are unexplained (claim: >= 35%)
- evidence: E-0006

## How to generalise

### K-0009 · unverified

**Applies when:** You are turning a few case notes into a rule and must judge whether it will carry to cases you have not seen.

In round 3, a keyed rule built from a crosstab over all training cases recovered 7.0 of 7 unseen error cells (E-0005). A wording rule written from 2 inspected cases recovered 2.0 of 4 (E-0006). The counts are small, but they point the same way as earlier rounds.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 5 of 5 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0005, E-0006
- transferred from problem `invoices-medium` (K-0010)

## How the trainer should work

### K-0005 · unverified

**Applies when:** You are about to write prediction_fixed for an edit that applies one rule or mapping to every case of a field or key.

Predictions ran far below the results on edits covering a whole field or several fields: E-0001 predicted 100 and fixed 186, E-0002 predicted 30 and fixed 166, E-0003 predicted 10 and fixed 32, E-0004 predicted 12 and fixed 26. Predictions for narrow edits built from case notes were close: E-0005 predicted 18 and fixed 20, E-0006 predicted 3 and fixed 4, E-0007 predicted 2 and fixed 2. The mean bias of -37.3 cells over 7 experiments comes almost entirely from the broad edits. Those broad predictions were scaled from the cases the trainer had inspected, not counted over the full error list. A rival cause is run-to-run noise, but noise was 2 to 11 cells and the gaps were 14 to 136 cells, so noise cannot explain them.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -37.3 cells over 7 experiments (claim <= -5.0)
- evidence: E-0001, E-0002, E-0003, E-0004, E-0005, E-0006, E-0007
- transferred from problem `invoices-medium` (K-0005)

## Retired (kept so a failed idea is not re-learned)

- K-0012 (fixing): Use learn_mapping keyed on the visible name or class. Check with crosstab that the key gives one label. Keep the card to a sh …[truncated] — *This duplicates K-0004, which now carries the same lesson with measured evidence (E-0002) and a check. Its general form also overstated "constant per key", while the measured consistency is 88–90%.*
- K-0020 (fixing): The month-first rule for NN/NN/YYYY completed dates was not wrong. In E-0007 it fixed both target cells (c0071, c0072) and br …[truncated] — *Duplicates the revised K-0010, which now carries E-0007 and E-0009. Its status of "failed" is wrong: by its own account, the mechanism worked and was only below the size threshold.*

