# Handbook: quotes

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

7 live items, 0 retired.

## What we know about the data

### K-0001 · candidate

**Applies when:** You are about to extract supplier_code from document text, or are wondering why it is never found.

supplier_code never appears in the quote documents (support: 55 of 60 mapped, 0 direct). It is a fixed function of supplier_name. A supplier_name-keyed mapping with 8 entries fixed 59 cells and broke 0 (E-0003). The 5 unexplained cells (e.g. c0018, c0038, c0045, c0051) are suspect labels, not a second code per supplier, until a crosstab shows otherwise.

*General form:* An identifier field that the documents never print can be a deterministic lookup from another extracted field. In that case a key-to-value memory mapping beats any reading instruction. Treat the few cells the mapping misses as label noise unless one key consistently maps to two values.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `mapping`: 59 of 60 cases agree with their key's majority over 8 keys (98%, need 90%)
- evidence: E-0003

### K-0002 · candidate

**Applies when:** A field is labelled even in cases where the documents do not state it, and you are deciding whether a supplier-keyed if_silent mapping will fix it.

About half of the currency labels are stated in the documents (29 direct). The other half are not (29 mapped). Where the documents are silent, supplier_name determines currency for 29 of 30 cases (97%, 6 keys). Tested in E-0008: an if_silent supplier_name mapping fixed 13 cells and broke 0 (predicted 8), and gained +6.0 on unseen cases. Together with E-0003 (supplier_code) and E-0006 (payment_terms), supplier-keyed if_silent mappings for such fields passed the gate 3 of 3 times.

*General form:* When a field is missing from part of the documents but still labelled, an entity-keyed default applied only when the document is silent is a reliable fix. Measure the default's consistency on the silent cases only before encoding it. Above about 95% it fixed nearly every such cell without breaking cells the documents state.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `mapping`: 29 of 30 cases agree with their key's majority over 6 keys (97%, need 90%)
- evidence: E-0001, E-0003, E-0006, E-0008

### K-0006 · candidate

**Applies when:** payment_terms errors remain after the supplier default mapping and you are deciding whether to chase them.

51 of 60 payment_terms labels are not in the documents. On those cases supplier_name predicts the label 82% of the time (42 of 51, 8 keys). The strong keys are Kestrel NET60 14/16, Halvorsen COD 9/10 and Brightwater COD 11/13. Meridian (NET45 8/11), Lumen, Tanaka and Ironbridge (50%) are weak. The remaining roughly 9 disagreeing cells are consistent with label noise rather than a hidden rule. One example is c0038, labelled COD although all three revisions print "60 days net". Rival: a second key such as order size or date sets the terms; this is untested, and a crosstab that splits the minority cells cleanly would disprove the noise reading.

*General form:* An entity-keyed default that agrees about 80% of the time on silent cases is worth encoding, but its leftover disagreements are mostly unrecoverable. Before writing exceptions for them, look for a second key that cleanly splits the minority, and treat them as suspect labels if none does.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `mapping`: 42 of 51 cases agree with their key's majority over 8 keys (82%, need 80%)
- evidence: E-0006

## What we know about the extractor

### K-0005 · candidate

**Applies when:** You are about to write a separate fix for a date field's format while a sibling date field already has a card that states a format.

E-0007 put "Format: YYYY-MM-DD" on the valid_until card and added a post tool scoped to valid_until. quote_date gained +19 cells in the same run, although the quote_date card is empty and the tool does not touch it. Run-to-run noise was 0 cells, so the gain is not noise; a rival cause would be the tool touching quote_date, and the tool code rules that out. That gain brought quote_date to 0 stable errors, which makes the rejected quote_date tool (E-0005: 14 fixed, 7 broken, total_amount -2.5) unnecessary. All 60 quote_date and 60 valid_until labels are ISO. E-0004 shows the effect also runs the other way: a card change moved quote_date by -3.5 and valid_until by -2.5.

*General form:* This extractor carries a format instruction from one field's card over to other fields of the same type. A single format statement can therefore fix, or break, several fields at once. After changing one field of a type, re-measure its siblings before writing separate fixes for them. Disproof: a sibling field whose output stays in the document's own style after such a change.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `label_regex`: 60 of 60 labels match (100%, need 90%)
- evidence: E-0007, E-0005, E-0004

## Which fixes work

### K-0003 · candidate

**Applies when:** You are planning one experiment that edits many fields at once.

The multi-field bootstrap E-0001 measured +163 fixed and +84 on unseen cases. The gate still rejected it because a non-targeted field (currency) lost 9 cells against an allowance of 2. Single-field experiments E-0002, E-0003 and E-0004 all passed. Shared rules touch every field's output, so one regression sinks the whole bundle.

*General form:* A broad edit that improves the total can still be rejected if any single field regresses beyond its tolerance. Split large multi-field changes into per-field experiments so that one regression does not discard the gains elsewhere.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `experiments`: 3 of 3 matching experiments passed the gate (100%; claim >= 50% over at least 2)
- evidence: E-0001, E-0002, E-0003, E-0004

## How the trainer should work

### K-0004 · candidate

**Applies when:** You are writing the predicted-fixes number for a proposal.

Over 8 experiments the trainer predicted fewer fixes than measured by 14.1 cells on average. Round 1 missed by 25.2 cells; round 2 missed by 3.0 (8 vs 14, 14 vs 15, 13 vs 13, 8 vs 13). The two largest round-2 misses (E-0005, E-0008) were the ones where the prediction counted only the errors shown, not all stable errors. Run-to-run noise dropped from 34 cells (v003) to 0 (v006), so differences of a few cells are now real signal. Predicted broken cells were off by 7 in E-0005, where a tool changed a shared output form.

*General form:* Predicted fixes built from the sampled errors run low. Scale them to the full count of stable errors with the same cause. Re-derive the noise threshold for each bundle rather than reusing an old one, because it can collapse as the bundle matures.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -14.1 cells over 8 experiments (claim <= -5.0)
- evidence: E-0001, E-0002, E-0003, E-0004, E-0005, E-0006, E-0007, E-0008

### K-0007 · candidate

**Applies when:** You are starting a diagnosis on a field that already has a knowledge base item, or you are about to state that a mapping is unconfirmed.

In E-0008 the trainer wrote "I have not run a crosstab to confirm that supplier determines currency". K-0002 had already recorded that measurement (97%, 29 of 30), but nobody opened it. In E-0006 the trainer cited K-0001 by analogy yet opened no item. Across 8 experiments, no knowledge base item has been opened or used. The skipped check cost little only because the mapping happened to be strong; on a weak key such as payment_terms (82%) the same habit would hide the risk.

*General form:* Before diagnosing a field, open the stored items that name it. Run the one confirming measurement they point to before encoding a mapping you call unconfirmed. Stored measurements are only useful if read at decision time.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `mapping`: 29 of 30 cases agree with their key's majority over 6 keys (97%, need 90%)
- evidence: E-0008, E-0006

