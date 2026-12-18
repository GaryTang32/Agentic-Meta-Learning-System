# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

8 live items, 0 retired.

## Which fixes work

### K-0001 · failed

**Applies when:** A post tool passes a check on the forms I wrote down, but the check then shows the same field returning a second form I did not list.

Before finalising, list every output form the check shows for the field, not only the forms in my notes. Widen the tool to cover each form that maps to the same label shape, with one test for each and one test for a value it must leave unchanged. (Written with E-0004: rejected, +129.5 cells; another field manufacturer lost 4.5 cells (allowed 3.8, noise ±1.5).)

*General form:* When a form-conversion tool is checked, read every output form the check shows for the field and cover each one that maps to the same label shape, with a guard for the rest.

- used in 3 experiments, 3 passed the gate
- shown 7 times, opened 0 times
- evidence: E-0004

### K-0002 · disputed

**Applies when:** A field's labels are always a fixed number of decimal places, and the extractor's answers match the label's value but drop the trailing zeros.

Write one post tool that pads plain numbers to the label's decimal count, and returns any other string unchanged. Test it on an integer, a one-decimal value, a value already in the right form, and a non-numeric string. (Written with E-0006: accepted, +40.0 cells.)

*General form:* When the extractor's value is right and only the trailing digits are missing from the label's fixed form, a single padding tool closes every instance and leaves other values alone.

- used in 0 experiments, 0 passed the gate, found false 1 time(s) (E-0012)
- shown 6 times, opened 0 times
- evidence: E-0006

### K-0003 · candidate

**Applies when:** An output is an ID that the documents never print, but a name that identifies the same entity is printed. The extractor returns empty for it, and the labels are consistent for each name.

Run crosstab from the name to the ID. If the majority matches most cells and each key has two or more cases, use learn_mapping keyed on the visible name, with a card that says the ID is looked up from the name. Leave keys with one case or no majority alone. (Written with E-0007: accepted, +108.0 cells.)

*General form:* An output is an identifier that the documents do not print, but a printed label identifies the same entity. The extractor returns blank for it, and the labels are consistent for each label. Run a consistency count from the label to the identifier. If most cases agree and each label has two or more cases, write a mapping keyed on the printed label, plus a card that says the identifier is looked up from it. Skip labels with one case or no majority.

- used in 1 experiments, 1 passed the gate
- shown 6 times, opened 0 times
- evidence: E-0007

### K-0004 · candidate

**Applies when:** A yes/no field has no card. The extractor returns empty for some cases and copies a remark sentence for others, and the labels are only YES or NO.

Give the field a card that forces YES or NO and says never to copy a sentence. Where the documents are silent and the labels are mostly one value, write that default. Add a post tool that maps the stated phrases to YES or NO and returns every other value unchanged. (Written with E-0008: accepted, +34.0 cells.)

*General form:* A binary field with no answer form: force the two-value output, default the silent case only if the labels agree, and map copied phrases with a guarded post tool.

- used in 0 experiments, 0 passed the gate
- shown 5 times, opened 0 times
- evidence: E-0008

### K-0005 · candidate

**Applies when:** A coded output is never printed, but a class printed in the documents determines it for most cases, and the crosstab shows one majority per class.

Use a mapping keyed on the class, with a card that prefers a printed code and otherwise looks up the class. Check the consistency of each class before writing the card. (Written with E-0009: accepted, +47.0 cells.)

*General form:* When an output code is absent from the documents but a visible category predicts it, map the category to the code and state the lookup order in the card.

- used in 2 experiments, 1 passed the gate
- shown 4 times, opened 0 times
- evidence: E-0009

### K-0006 · candidate

**Applies when:** A coded output with a printed word or a time signal in the documents, where the label is the code and the extractor copies the word or phrase.

Pool the instances that share the form of the mismatch. Write one post tool that maps the printed signal to the code and returns other values unchanged, and a pre tool that reads the live signal, ignoring superseded documents. (Written with E-0011: accepted, +57.0 cells.)

*General form:* A code field whose label is a short code for a printed word or time window: map the signal to the code with one post tool, and exclude superseded sources.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- evidence: E-0011

### K-0007 · failed

**Applies when:** An identifier is printed with leading zeros, and the labels sometimes keep the zeros and sometimes drop them.

Before writing a stripping tool, check whether the form of the label is consistent with some visible key. If it is not, write only the card that copies the printed form. A tool that strips in every case will break the cases where the label keeps the zeros. (Written with E-0012: rejected, +0.0 cells; target gain +0.0 cells is below the threshold 2.0 (noise ±0.0 cells).)

*General form:* When a fixed transformation of a printed token matches the label in some cases and breaks others, find the key that separates the cases before writing a tool.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- evidence: E-0012

### K-0008 · failed

**Applies when:** A coded output is never printed, follows from a printed class, and a card edit that widens the reading of memory breaks neighbouring fields in a single-pass extractor.

Send the mapping alone first. Add a card line only after the mapping has been measured, and check neighbouring fields on each run. (Written with E-0014: rejected, +0.5 cells; target gain +0.5 cells is below the threshold 2.0 (noise ±0.3 cells).)

*General form:* In a single-pass extractor, a card sentence written for one field can change another field. Test the mechanism alone before adding wording.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- evidence: E-0014

