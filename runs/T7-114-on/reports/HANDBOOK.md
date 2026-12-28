# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

15 live items, 3 retired.

## What we know about the data

### K-0002 · candidate

**Applies when:** You are deciding whether a site_code or technician_id label that disagrees with its name's usual code is a real exception.

The minority site_code labels are mostly another site's majority code: S-8390, Garrow Hill's code, appears under Hollins, Fenwick, Eskdale and Corran Bay. Likewise T-278 appears under three other technicians and T-810 under two. This fits codes copied from neighbouring records, not per-visit codes. Of 59 site cases, 51 agree with their name's majority, and of 60 technician cases, 53 do.

*General form:* When a minority label for a key equals another key's majority label, treat it as a cross-record label slip, not an exception to encode.

- used in 0 experiments, 0 passed the gate
- shown 6 times, opened 1 times
- check `mapping`: 51 of 59 cases agree with their key's majority over 8 keys (86%, need 80%)
- evidence: E-0002

### K-0003 · disputed

**Applies when:** The printed-word rule and the response-time tool are both in the bundle, priority still has stable errors, and you are about to close the field or call the rest label noise. Not for judging whether priority can be learned.

Eight stable priority errors survive the word rule (E-0004) and the response-time tool (E-0008), and they form two groups. In c0029 and c0077 the extractor answers P2 against labels P1 and P3. These are suspect labels because they disagree with the 8-hour band. The other six (c0012, c0015, c0080, c0087, c0097, c0102) are empty and had no open note when E-0012 closed the step. In the two transcripts opened (c0012, c0080) no tool note was shown, so the tool was silent there, and the reason has not been established.

*General form:* When known routes to a coded label are in place, split the remaining errors into those where a route fired and disagreed with the label, and those where no route fired. The first group are suspect labels. The second group is undiagnosed, not noise, until someone has established why each route stayed silent.

- used in 0 experiments, 0 passed the gate, found false 2 time(s) (E-0004, E-0008)
- shown 8 times, opened 2 times
- check `support_rate`: 68% of labels are unexplained (claim: <= 75%)
- evidence: E-0004, E-0008, E-0012

### K-0009 · candidate

**Applies when:** The silent default of NO (E-0011) is in the bundle and you are deciding whether the remaining warranty errors are worth another fix.

After E-0011 no stable warranty error is empty. Six remain: five are NO answered for a YES label (c0012, c0043, c0046, c0094, c0097) and one is YES answered for NO (c0080). Code marks four of the five as conflicting labels, all except c0094. Before E-0011 the empty answers were 11 NO and 2 YES, so that earlier split no longer describes the field.

*General form:* Recount the remaining errors by label value and error form after every accepted fix, because conclusions drawn from the old mix expire. Once a default is added, the errors left lean towards the value the default does not give. Check how many of them carry doubtful labels before planning another fix.

- used in 3 experiments, 2 passed the gate
- shown 3 times, opened 0 times
- check `mapping`: 53 of 60 cases agree with their key's majority over 6 keys (88%, need 80%)
- evidence: E-0005, E-0006, E-0011

### K-0017 · candidate

**Applies when:** A computed total_cost is higher than its label, the label equals the parts total alone, and you are deciding whether that is a hidden condition or a wrong label.

Three stable total_cost errors have parts-only labels: c0015, c0048 and c0078. The trainer reports that 8 other cases with no printed total all include labour, but it compared them with only two of the three and left out c0015. The three share a short time on site (0.75 h, 0.75 h and 1.00 h). Whether any case that includes labour is equally short has not been recorded, so a hidden condition and wrong labels both remain possible.

*General form:* When several computed amounts miss their labels by the same omitted component, put every such case in one group before comparing it with cases where the full sum is right. Compare the sizes of the inputs as well as the wording and layout. A shared feature counts only if the controls lack it, and with three cases it stays a hypothesis.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 57% of labels are unexplained (claim: >= 50%)
- evidence: E-0010, E-0012

## What we know about the extractor

### K-0014 · note

**Applies when:** A keyed memory rule was accepted but fixed far fewer cells than it matches, or its answers flip between repeats.

The E-0009 zero-dropping rule was loaded in all 5 cases opened (c0005, c0021, c0035, c0052, c0071), but the extractor applied it in only 4 of 10 answers. c0005 and c0021 flipped between repeats, and c0052 and c0071 ignored it both times. The asset_tag card still says to copy every digit "including any leading zeros" and "Do not reformat the digits", which contradicts the rule. That conflict is the likely cause but is untested; the rival is that the model is simply unreliable at editing digits.

*General form:* A small model may follow a keyed instruction only part of the time when the main instructions still order the opposite. Loading an instruction does not mean it is applied. Read the answers from every repeat, and separate "not loaded" from "loaded but ignored" before changing the rule's content.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- evidence: E-0009

## Which fixes work

### K-0001 · proven

**Applies when:** A field is never printed, the extractor returns empty for it, and its label looks constant for some visible name or category in the same document.

A learn_mapping keyed on a printed value fixed three unprinted code fields in 2 of 2 accepted experiments. Keyed on site_name or technician_name, it fixed site_code and technician_id (+109 cells). Keyed on fault_class, it fixed fault_code (54 of 55 clean cells, +54). Crosstab consistency was 86–88%, and no exception rules were written. In both cases the card's "do not derive or infer" line had to be removed for the memory entry to be used.

*General form:* When an unprinted value follows a visible name or category at about 85% or more consistency over all cases, a single mapping on that key fixes nearly all clean cells, and the disagreeing 10–15% need no exceptions. Any instruction that forbids deriving the value must be removed, or the mapping is ignored.

- used in 3 experiments, 3 passed the gate
- shown 9 times, opened 1 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 90% over at least 2)
- evidence: E-0002, E-0003

### K-0010 · candidate

**Applies when:** You are about to add keyed memory values that should apply only when the document is silent, or an earlier attempt at this changed no cells.

Manufacturer-keyed fallback values for silent warranty cases failed once and worked once. E-0005 fixed 0 and broke 0. E-0006 kept only Sumida and Hartwell (YES), rewrote six card parts to put the printed line first and the keyed fallback second, and fixed 9 and broke 0, including +5 on unseen cases. E-0005 also removed three memory entries and changed fewer card parts, so the runs do not show which difference mattered.

*General form:* A keyed fallback for silent documents can work with this extractor even after a first version changed nothing. The version that worked came with a fuller instruction rewrite, stating the printed source first and the keyed fallback second. Treat a result of zero fixed and zero broken as a delivery failure to investigate, not as evidence against the key. When a retry changes several things at once, record that the cause of the success is unknown.

- used in 2 experiments, 1 passed the gate
- shown 2 times, opened 0 times
- check `experiments`: 1 of 2 matching experiments passed the gate (50%; claim >= 50% over at least 2)
- evidence: E-0005, E-0006

### K-0012 · candidate

**Applies when:** A coded field is empty where no code is printed, but the documents print a number on a line that a fixed scale might map to the code.

In E-0008 a pre tool turned the printed hours into a P-code note, and the card's prohibition was removed in the same edit. It fixed 19 cells, and priority itself gained 19.0. Priority was put in its own extraction group to protect the cost fields, yet parts_cost and total_cost still lost 1.0 each. Isolation is therefore not shown to work, and with losses this small the cause could also be noise.

*General form:* Tabulate the printed quantity against the label on current documents only. If one fixed table fits most cases, let code do the lookup, stay silent on missing or conflicting values, and lift any instruction that forbids using the result. Do not assume that extracting the output separately protects the others; measure them after the run.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0008

### K-0013 · candidate

**Applies when:** Labels differ from the printed form in one fixed way, and you are choosing between a general rule and one keyed on a visible name.

Four-digit asset tags make up 20 of 60 labels, and 19 of them sit at two sites (Hollins 10 of 11, Kirkstead 9 of 10). The other 40 labels have five digits, so stripping zeros everywhere would risk breaking them. Keying the rule on site was accepted in E-0009 with a gain of 12.0 and 1 cell broken. The key was right but delivery was weak: only 3 of the 10 cells the edit named turned right.

*General form:* When an odd stored form clusters on one visible attribute, key the correction on that attribute and leave other values as printed. Compare label shapes by key, since a crosstab of exact values looks random when nearly every value is unique. Judge the choice of key separately from how reliably the correction is carried out.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `label_regex`: 40 of 60 labels match (67%, need 60%)
- evidence: E-0009

### K-0015 · candidate

**Applies when:** A count of silent cases comes from a lint or an only_unexplained crosstab, the labels are very short or common words, and the count disagrees with your notes.

Before E-0011, 10 of the 11 empty warranty cells labelled NO were classed "direct", so the only_unexplained filter dropped them. Trusting that count led to no proposal in E-0007. In E-0011 the trainer counted from case records instead, found 9 silent NO cells, predicted 9 fixes and measured 11 with 0 broken. The filter had been usable for YES, where E-0006 fixed 9 cells.

*General form:* A filter that tests whether the label string appears in the text is unreliable for very short or common-word labels, because they match unrelated text. It can lose nearly all silent cases of one value while staying usable for another. Verify it on a known case, and if it misfiles that case, count from the case records or the empty answers.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 75% of labels are direct (claim: >= 70%)
- evidence: E-0006, E-0007, E-0011

### K-0016 · candidate

**Applies when:** A field is left empty when nothing is printed, the silent cases mostly share one label value across several keys, and you must choose between keyed values and one default.

For silent warranty cases labelled NO, a maker-keyed NO value in E-0005 turned 0 of its 3 named cells right. A single card default of NO in E-0011, applied after the printed line and the two YES makers, turned 9 of 9 named cells right. In total it fixed 11 and broke 0, with +2 on unseen cases. The default has a cost: c0046 and c0097 (label YES) used to be empty and are now answered NO. This rests on one experiment of each kind, and E-0005 also had other faults.

*General form:* When silent cases share one value across many keys, state that value once as the last-step default and keep keyed entries only for the exceptions. The small extractor followed such a default fully in the one run that tried it. Afterwards, silent exceptions show up as confident wrong answers instead of empty ones, so look for them among the wrong values.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 2 of 3 matching experiments passed the gate (67%; claim >= 60% over at least 2)
- evidence: E-0005, E-0006, E-0011

## How to generalise

### K-0006 · candidate

**Applies when:** A key-to-label crosstab is mostly consistent and you are deciding whether its minority cells deserve exception rules.

In fault_code, all 7 minority labels (out of 60 cases) equal another fault_class's majority code. The same held for the site_code minorities in K-0002. Mappings written with no exceptions on these keys fixed 54 of 55 and 109 of 109 target cells and broke 2. The code had already moved minority cells out of the clean set.

*General form:* When the minority labels under a key are almost all other keys' majority values, they behave like label swaps, not real exceptions. A mapping that ignores them reaches nearly every clean cell. Exceptions written for them would encode noise.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- check `mapping`: 53 of 60 cases agree with their key's majority over 6 keys (88%, need 85%)
- evidence: E-0002, E-0003

### K-0008 · candidate

**Applies when:** Every label of a field is reported as unexplained by the documents and you are about to call the field unlearnable.

"Unexplained" only means the label's own string was not found. All 60 priority labels were unexplained and fault_class and site_name crosstabs were weak, so K-0003 said to leave the field alone. Searching the documents for the field's caption then found a printed word that maps to the code, and E-0004 gained 33 cells, 10 of them on unseen cases. Rule-bearing proposals aimed at labels absent from the documents passed the gate in 3 of 4 experiments, though two of those also used a mapping.

*General form:* A support measure based on string matching cannot see synonyms or coded scales. Before declaring a field unlearnable, search the documents for its caption and read what is printed beside it. Weak crosstabs against other fields do not rule out a printed value that no field captures.

- used in 1 experiments, 1 passed the gate
- shown 5 times, opened 0 times
- check `experiments`: 3 of 3 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0002, E-0003, E-0004, E-0005

## How the trainer should work

### K-0004 · proven

**Applies when:** You are writing the predicted-fixed number for an experiment, and must choose between a count of matching cases and a lower or higher figure.

Over 8 experiments predictions averaged 22.1 fixes too low, but the bias comes from the early rounds. In E-0008 the trainer counted the cases matching a tool's trigger, added a share for unseen ones, and predicted 20 against 19 measured. In E-0009 it counted labels matching a keyed text rule and predicted 17, but only 6 were fixed, because the extractor often ignored the rule. These are one experiment of each kind.

*General form:* Predict from the number of currently wrong cells that the fix's trigger matches, not from the cases you inspected. That count is a fair forecast when code computes the answer. When the model itself must carry out a written instruction, treat the count as a ceiling and state what share you expect it to follow.

- used in 5 experiments, 4 passed the gate
- shown 6 times, opened 1 times
- check `prediction_bias`: mean predicted minus measured fixes is -22.1 cells over 8 experiments (claim <= -5.0)
- evidence: E-0001, E-0002, E-0003, E-0004, E-0005, E-0006, E-0008, E-0009

### K-0018 · note

**Applies when:** You are about to choose a field for a fix step, and it has more stable errors than open notes, or its open notes mostly say that no fix is possible.

Two of two steps that code ended after the notes stage had incomplete notes. In E-0012 priority had 8 stable errors but 2 open notes, and none of its 6 empty cells was covered. In E-0010 total_cost had 7 stable errors but 6 open notes, and the missing one (c0015) belonged to a group already seen in two notes. Both steps ended without a test, so neither result shows that the field is exhausted.

*General form:* A step that ends because too few notes name a fixable case measures how complete the notes are, not whether the errors can be fixed. Compare the list of current stable errors with the list of open notes first. Diagnose the uncovered errors before choosing the target or declaring it finished.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- evidence: E-0010, E-0012

## Retired (kept so a failed idea is not re-learned)

- K-0005 (fixing): Run crosstab of the category against the field across all training cases, not just the noted ones. If every category with fiv …[truncated] — *Duplicate of K-0001, now revised to cover category keys with E-0003 as evidence. Its one distinct point, choosing the live document before reading the key, applies only to this problem's superseded documents and rests on 3 cases.*
- K-0007 (fixing): Of the 11 warranty cells labelled NO that the extractor still leaves empty, 10 are classed "direct" and only c0077 is "unexpl …[truncated] — *Duplicate of K-0015, which now carries its measured counts, its general form and the later evidence from E-0011. The cells it describes as still empty have been fixed.*
- K-0011 (fixing): Check the lint's silent count for each key value before writing it. Keep the values that agree with the silent cases, and dro …[truncated] — *It over-reaches by making the lint's silent count the test for every value. That count worked for YES in E-0006 but loses most silent NO cases, and relying on it led to no proposal in E-0007. The part that held, printed source first and keyed fallback second, is now in K-0010, and the …[truncated]*

