# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

6 live items, 0 retired.

## Which fixes work

### K-0001 · candidate

**Applies when:** A field's value and source are right in the notes, and the only difference from the label is how the value is written, such as a long-form date against a normalised form.

Write a post tool that converts only the exact pattern, validates it, and returns every other value unchanged. Put the normalised format in the card. Use one shared cause name across all fields that show the same mechanism, and name all their notes in the edits. (Written with E-0002: accepted, +111.0 cells.)

*General form:* When the value is right and only its written form differs from the label, convert the form in a tool that matches a whole-field pattern and leaves everything else alone, and state the target form in the card.

- used in 2 experiments, 2 passed the gate
- shown 5 times, opened 0 times
- evidence: E-0002

### K-0002 · candidate

**Applies when:** The extractor's value is numerically right, and the label uses a fixed written form (a fixed number of decimal places, ISO date, a unit) that the value lacks.

Write a post tool that converts only the exact pattern it recognises and returns every other value unchanged. Name every note in the edit, and state the form in the card as well. (Written with E-0003: accepted, +46.0 cells.)

*General form:* When the value is right and only its written form differs from a consistent label form, use a guarded post tool for that form and keep the card as the statement of the form.

- used in 0 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- evidence: E-0003

### K-0003 · candidate

**Applies when:** A field is silent in the documents for many cases, the extractor returns empty, and the labels split with a clear majority.

Count the labels of the silent cases first. If one value is the majority and empty is wrong for every label, add a post tool that maps empty to the majority, and state the same default in the card with its guards. (Written with E-0004: accepted, +15.0 cells.)

*General form:* When an answer is absent from the documents and the absent case leans one way, a post default that replaces only the empty answer gains the majority and cannot lose against empty.

- used in 1 experiments, 1 passed the gate
- shown 3 times, opened 0 times
- evidence: E-0004

### K-0004 · candidate

**Applies when:** A coded field is empty in the documents, and the code is a fixed function of a printed name or class that recurs across training cases.

Run learn_mapping keyed on that printed name or class, and state in the card that the code is looked up from memory when not printed. Check that each key has two agreeing cases. (Written with E-0005: accepted, +163.0 cells.)

*General form:* When an identifier field is absent from the documents but a sibling descriptive field is printed, and training shows the same descriptor always maps to the same identifier, map the identifier from the descriptor.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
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
- shown 0 times, opened 0 times
- evidence: E-0007

