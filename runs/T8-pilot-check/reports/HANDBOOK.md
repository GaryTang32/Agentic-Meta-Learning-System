# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

10 live items, 0 retired.

## What we know about the data

### K-0008 · candidate

**Applies when:** You are working on asset_tag, or reviewing asset_tag labels that are shorter than the printed tag.

Asset labels drop the zeros after "AT-" at Kirkstead Sawmill (11 of 11 visible labels short) and Inverloch Distillery (6 of 6), and otherwise keep the padded five-digit form. Of 60 labels, 40 are five-digit and 20 are short. The 3 short labels outside those two sites (AT-229, AT-3556, AT-272) do not match the printed tag and are suspect, so no rule should be written for them.

*General form:* The written form of an identifier can depend on the originating location, with each location internally consistent. The few labels that fit neither form and do not match the printed value are suspect labels, not a further convention.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `label_regex`: 40 of 60 labels match (67%, need 60%)
- evidence: E-0010

## What we know about the extractor

### K-0009 · candidate

**Applies when:** You need the extractor to rewrite a value only under a condition printed elsewhere in the document, and doubt it will follow a conditional card rule.

The extractor followed a card rule that names two sites and drops leading zeros only there. It fixed 18 cells and broke 0, with a gain of 8.0 on unseen cases, and asset_tag now has 0 stable errors in 57 clean cells. No tool or memory entry was needed. This rests on one experiment with a two-value condition, so longer condition lists are untested.

*General form:* A small extractor can apply a simple character-level rewrite conditioned on another printed value when the instruction names the exact triggering values. This was measured once, with two triggering values.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 6 of 6 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0010

## Which fixes work

### K-0001 · candidate

**Applies when:** The value and source are right, only the written form differs from the label, and a profile of all the field's labels shows one single target form.

If every label of the field uses one form, write a post tool that converts only the exact pattern and returns every other value unchanged, and state the form in the card. This worked for dates in E-0002 (+111.0 cells, proposal total). It does not carry over when the labels use two forms: on asset_tag the same approach broke 4 of 8 sampled cases and was withdrawn (E-0009). Run label_profile on the whole field first, not only on the error cases.

*General form:* An unconditional format conversion is safe only when all labels of the field share one target form. Confirm that on the full label set, because the error cases alone show only the labels that would benefit.

- used in 2 experiments, 2 passed the gate, found false 1 time(s) (E-0009)
- shown 7 times, opened 0 times
- check `experiments`: 5 of 5 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0002, E-0009

### K-0002 · candidate

**Applies when:** The extractor's value is numerically right, and the label uses a fixed written form (a fixed number of decimal places, ISO date, a unit) that the value lacks.

Write a post tool that converts only the exact pattern it recognises and returns every other value unchanged. Name every note in the edit, and state the form in the card as well. (Written with E-0003: accepted, +46.0 cells.)

*General form:* When the value is right and only its written form differs from a consistent label form, use a guarded post tool for that form and keep the card as the statement of the form.

- used in 0 experiments, 0 passed the gate
- shown 6 times, opened 0 times
- evidence: E-0003

### K-0003 · candidate

**Applies when:** A field is silent in the documents for many cases, the extractor returns empty, and the labels split with a clear majority.

Count the labels of the silent cases first. If one value is the majority and empty is wrong for every label, add a post tool that maps empty to the majority, and state the same default in the card with its guards. (Written with E-0004: accepted, +15.0 cells.)

*General form:* When an answer is absent from the documents and the absent case leans one way, a post default that replaces only the empty answer gains the majority and cannot lose against empty.

- used in 1 experiments, 1 passed the gate
- shown 5 times, opened 0 times
- evidence: E-0004

### K-0004 · candidate

**Applies when:** A coded field is empty in the documents, and the code is a fixed function of a printed name or class that recurs across training cases.

Run learn_mapping keyed on that printed name or class, and state in the card that the code is looked up from memory when not printed. Check that each key has two agreeing cases. (Written with E-0005: accepted, +163.0 cells.)

*General form:* When an identifier field is absent from the documents but a sibling descriptive field is printed, and training shows the same descriptor always maps to the same identifier, map the identifier from the descriptor.

- used in 0 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- evidence: E-0005

### K-0005 · candidate

**Applies when:** A coded field's label is a code, and the document prints the category as a word that maps one-to-one to the code across the training cases.

Write a post tool that maps the exact printed words to their codes and returns every other value unchanged, and state the same mapping in the card. (Written with E-0006: accepted, +36.0 cells.)

*General form:* When the extracted value is a printed word and the label is a code with a stable one-to-one mapping, convert only the exact words in a post tool and leave the rest unchanged.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- evidence: E-0006

### K-0006 · candidate

**Applies when:** A yes/no field is empty for many cases, the documents contain a closing or completion statement, and the extractor's answer is empty or a no-form such as "none".

Write a pre tool that reports the closing wording only when no request for further work appears in any document. Add a card rule that gives the same default in the same terms. Add a post tool that maps the empty value and the no-forms to the code. Leave alone the requests for further work that the labels show as YES, unless three cases share the pattern. (Written with E-0007: accepted, +35.5 cells.)

*General form:* A silent boolean field: the documents state a closure, the extractor leaves the answer empty or writes a no-form; a pre note plus a card default plus a post mapping, guarded by the absence of any request.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- evidence: E-0007

### K-0007 · candidate

**Applies when:** The extractor copies a printed value correctly, some labels rewrite its form and others keep it, and a global transform fixes some cases while breaking others.

Crosstab the label's shape, not its value, by each printed key before writing or abandoning a transform. For asset_tag, a global zero-stripping tool broke 4 of 8 sampled cases (E-0009). The shape crosstab showed that site_name separates the two forms and manufacturer does not, and a card rule conditioned on site gained 18.0 cells with 0 broken (E-0010). A post tool that sees only the value cannot apply such a condition, so it belongs in the card.

*General form:* When labels are split between two written forms of the same value, group the form by each visible key before choosing a fix. If one key separates the forms, write the transform as a condition on that key, in a place where the key can be seen. If no key separates them, leave the value as printed.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `experiments`: 6 of 6 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0009, E-0010

## How the trainer should work

### K-0010 · candidate

**Applies when:** You are about to write the predicted number of fixed cells for a rule that should also apply to cases you have not seen.

The trainer's predictions count only the cells it has noted, so they run far too low: predicted minus measured fixes averages -47.2 over 8 experiments. In E-0010 it predicted 10 and measured 18, with a gain of 8.0 on unseen cases. In E-0007 it predicted 9 and measured 34. Predict the cited cells plus an estimate for unseen cases that meet the rule's condition.

*General form:* A prediction that counts only the examples a rule was written from understates a rule that generalises. State two numbers, one for the cited cases and one for the unseen cases, so that the run tests generalisation as well as fit.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -47.2 cells over 8 experiments (claim <= -5.0)
- evidence: E-0007, E-0010

