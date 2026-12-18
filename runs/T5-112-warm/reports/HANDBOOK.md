# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

12 live items, 2 retired.

## What we know about the data

### K-0002 · unverified

**Applies when:** You are working on asset_tag errors where the printed tag and the label differ only by leading zeros.

On this instance 45 of 60 asset_tag labels are padded to 5 digits and 15 are shorter (13 of 4 digits, 1 of 3, 1 of 2). The extractor copies the printed padded form. Nine stable errors are the stripped convention and 3 are labels unrelated to any printed tag (E-0004). No document marker that selects the stripped form was found on c0012, c0030, c0035 or c0045. A blanket stripping rule would break about 45 right cells to fix 9.

- used in 1 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `label_regex`: 45 of 60 labels match (75%, need 70%)
- evidence: E-0001, E-0004
- transferred from problem `workorders` (K-0002)

### K-0009 · disputed

**Applies when:** You are reading the site_code errors left after the site-name mapping and need per-site consistency counts.

site_name predicts site_code for 51 of 59 labels (86%). By site: Aldgate and Corran Bay 100%, Hollins 94%, Garrow Hill 89%, Northgate 83%, Birchfield 75% (n=4). Inverloch is 5 of 9 (S-7815). E-0002 skipped it and E-0005's lint refused it, so the mapping cannot be widened to it. Lowther has n=1. Of the 13 site_code errors, 8 sit on Inverloch cases.

- used in 0 experiments, 0 passed the gate, found false 1 time(s) (E-0002)
- shown 2 times, opened 0 times
- check `mapping`: 51 of 59 cases agree with their key's majority over 7 keys (86%, need 80%)
- evidence: E-0002, E-0005
- transferred from problem `workorders` (K-0010)

### K-0014 · candidate

**Applies when:** You are about to close asset_tag's stripped-zero errors or site_code's Inverloch errors as unexplained label noise.

Fifteen of 60 asset_tag labels are zero-stripped, so 45 are padded. Every one of the 8 Inverloch site_code error cases also has an asset_tag error: c0002, c0012, c0031, c0045, c0083, c0086, c0104 and c0113. Seven of those 8 are stripped. All 3 Corran Bay tags shown in the site_name crosstab are stripped, while the tags shown for the other sites are padded. Inverloch (9) plus Corran Bay (6) is 15 cases, which equals the stripped count. This is a hypothesis: no shape-by-site crosstab has been run. E-0004 closed asset_tag after 4 case reads, and K-0008's keyed-shape check was never applied here. Disproof: a shape crosstab by site_name in which either site is below 100% one shape.

*General form:* When two fields both carry unexplained errors, compare their error case lists before writing either off as label noise. A large overlap points to one hidden grouping key that may predict a label convention. Test that key with a crosstab before accepting "no selector exists".

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `label_regex`: 45 of 60 labels match (75%, need 75%)
- evidence: E-0004, E-0005

## Which fixes work

### K-0001 · candidate

**Applies when:** A field is empty on every case because its value is never printed, and you are deciding whether a printed key field can supply it.

The three code fields (site code, fault code, technician id) had key consistency of 85–87% on crosstab, from site name, fault class and technician name. Loading the mappings into memory with learn_mapping when="always" fixed 163 cells, broke 0, and gained +54 on unseen cases (an experiment there, 1 experiment). Minority labels under a key, such as a case of that problem (a value of that instance) under (a value of that instance), stayed wrong; treat them as suspect labels, not as exceptions to encode. The claim that card rewrites disturb unrelated fields was not measured: the rewrites were withdrawn before the run.

- used in 2 experiments, 1 passed the gate
- shown 5 times, opened 0 times
- check `mapping`: 51 of 59 cases agree with their key's majority over 7 keys (86%, need 80%)
- transferred from problem `workorders` (K-0001)

### K-0006 · candidate

**Applies when:** A YES/NO field is empty where its source line is missing, and the labels of those cases split between both values with nothing printed separating them.

Default to the majority label of the absent-line cases, guarded on the topic word appearing in no document, and leave the minority as not derivable. In an experiment there the split was only 9 NO against 8 YES. The rule still fixed 13 cells with 0 broken and +5.0 unseen gain. This rests on one experiment.

- used in 1 experiments, 1 passed the gate
- shown 3 times, opened 1 times
- check `support_rate`: 68% of labels are direct (claim: >= 75%)
- transferred from problem `workorders` (K-0006)

### K-0007 · candidate

**Applies when:** A derived field returns empty answers, and at least one current document prints its source under a different wording that the lookup does not cover.

Read the documents of the empty cases for a differently worded printed line. Turn it into a short lookup, and re-check any guard that forbids the new outputs. On this problem the method worked on fault_code, site_code and technician_id (E-0002). It did not apply to warranty (E-0003): there the silent cases print no source line in any document, and only a majority default helped. Do not open this item when the source line is printed in no document.

- used in 1 experiments, 1 passed the gate, found false 1 time(s) (E-0003)
- shown 5 times, opened 1 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 60% over at least 1)
- evidence: E-0002, E-0003
- transferred from problem `workorders` (K-0007)

### K-0008 · candidate

**Applies when:** One field has two label conventions (zero-padded vs stripped) and the extractor copies the printed form, so a global rule would break the majority.

Run shape crosstabs on every approved key. Write a keyed rule only for keys that are 100% one shape, and describe the transformation without quoting example values. (Written with an experiment there: accepted, +9.0 cells.)

- used in 1 experiments, 1 passed the gate
- shown 1 times, opened 0 times
- transferred from problem `workorders` (K-0008)

### K-0010 · candidate

**Applies when:** A code field is empty on every case because the code is not printed, but a printed name in the documents predicts it for most cases, and the card forbids any derivation.

Read the crosstab of the key against the code. Learn a mapping from the key, loaded only when the key is printed. Write a card that copies a loaded entry and otherwise returns empty. In E-0002 this fixed 153 cells with 0 broken (+52 on unseen cases) across site, fault and technician codes. Keys below the tool's evidence bar are skipped, not stored: Inverloch (56%) was dropped despite the plan. Count those skips before predicting.

*General form:* When a field is empty on every case and a printed key predicts it, storing the majority per key and returning empty for unseen keys gained heavily, with no breaks. This rests on one experiment. The "a guess cannot hurt" argument holds only while no case of that field is currently right.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 90% over at least 1)
- evidence: E-0002

### K-0012 · candidate

**Applies when:** A YES/NO field is empty on cases whose source line is printed in no current document, and the labels of those cases split between YES and NO.

The trainer counted the silent cases directly from the error list and 12 case reads: 13 NO and 9 YES. No approved key separated them: the best manufacturer mapping scored 9/12 against 8/12 for a plain NO. A NO default guarded on "the line is absent" was predicted to fix 13 and fixed 21 (13 seen, 8 unseen), with 0 broken (E-0003). The 9 YES cells have no printed source and remain wrong.

*General form:* On a binary field whose source line is often absent, count the labels on the absent-line cases directly. If no key separates them, default to the majority, with the absence of the line as the guard. The guard keeps the default off cells that are currently right, so even a slim majority gains. Leave the minority as not derivable.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 32% of labels are unexplained (claim: >= 25%)
- evidence: E-0001, E-0003

## How to generalise

### K-0013 · candidate

**Applies when:** You are deciding whether a majority below a consistency bar can still be applied, because every cell it would touch is currently empty or wrong.

Two sub-80% majorities applied to all-wrong cells gained with 0 broken. Mechanical at 73% was mapped in E-0002, and fault_code gained 52. A 13:9 (59%) NO default written as a rule fixed 21 warranty cells in E-0003, 8 of them unseen. Inverloch at 56% (5 of 9) was never mapped, contrary to this item's earlier wording. The mapping tool skipped it in E-0002, and the lint refused a hand-written value entry in E-0005, whatever the baseline. So the code gate puts an agreement floor on lookup value entries somewhere between 56% and 73%. The 59% default passed as a rule. These are three trials in one run.

*General form:* A consistency bar protects cells that are currently right. When every target cell is wrong, any majority above one half has positive expected gain. An automatic gate can still enforce its own agreement floor on lookup entries, independent of the baseline. Infer that floor from the gate's past refusals and skips before spending effort on an entry below it.

- used in 1 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0002, E-0003, E-0005

## How the trainer should work

### K-0005 · unverified

**Applies when:** You are writing the numeric prediction for a rule or mapping whose condition reaches past the cases you noted.

Predictions sized on the noted cases ran far low again on this instance: E-0001 predicted 110 and measured 243, and E-0002 predicted 135 and measured 153. The mean bias is -75.5 over 2 experiments. The trainer had not opened this item. The earlier instance showed the same pattern (25–45% low) until predictions counted every case meeting the fix's condition.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -75.5 cells over 2 experiments (claim <= -20.0)
- evidence: E-0001, E-0002
- transferred from problem `workorders` (K-0005)

### K-0011 · candidate

**Applies when:** You have just applied a learned mapping and are reading its "applied" line before writing the claim or the next diagnosis.

In E-0002 the diagnosis said the Inverloch site (56% majority S-7815, n=9) would be mapped. The mapping tool reported "2 keys skipped for thin evidence", which were Inverloch and Lowther (n=1). The trainer did not notice. Those keys' cases stayed empty: 5 of the 13 remaining site_code errors are S-7815 labels (c0002, c0012, c0045, c0086, c0113), and c0046 is Lowther's. Rival: the site name is unprinted on those cases. Ruled out because c0002 loads no site_code entry at all. Disproof: if an Inverloch entry turns out to be loaded on c0002, this item is wrong.

*General form:* A mapping tool can silently drop low-consistency or rare keys that the diagnosis assumed were included. Compare the tool's reported entry and skip counts against the keys the diagnosis named. Unexplained leftover empties concentrated on one key point to a skipped entry, not to missing evidence.

- used in 1 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- check `experiments`: 1 of 1 matching experiments passed the gate (100%; claim >= 90% over at least 1)
- evidence: E-0002

## Retired (kept so a failed idea is not re-learned)

- K-0003 (data): All 60 priority labels are unexplained by direct support. With no Priority line, a response window of 8 h or 24 h gave P2 and …[truncated] — *priority has 0 stable errors since E-0001. The item was contradicted there at the band boundary and has never been opened or used. It no longer guides any open decision.*
- K-0004 (data): Counted directly, the 17 warranty cases with no warranty line split 9 NO and 8 YES, and no key separates them (an experiment  …[truncated] — *Its mechanism, an only_unexplained subset reading 100% YES, did not occur here: the site_name crosstab on that subset gave Hollins 5 NO against 4 YES (E-0003). Its check fails on this instance (68% direct, needs 75%). Its one sound piece of advice, counting the absent-line cases direc …[truncated]*

