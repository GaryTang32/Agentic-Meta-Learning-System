# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

6 live items, 0 retired.

## Which fixes work

### K-0001 · failed

**Applies when:** Every stable error is an empty answer, and the labels are codes that the documents never print but recur with the same visible name or class.

Check whether one visible key gives the same label in two or more cases. If it does, use a memory mapping with when="if_silent". Do not write a card that restates the empty-answer rule, since it turns no cell right. If no key recurs, the field has no fix. (Written with E-0002: rejected, +1.5 cells; target gain +1.5 cells is below the threshold 3.0 (noise ±1.5 cells).)

*General form:* When a label is absent from the text but repeats with the same visible key, map the key to the label in memory and count only cases the text does not state. Card wording that only repeats the default cannot change the output.

- used in 3 experiments, 3 passed the gate
- shown 8 times, opened 0 times
- evidence: E-0002

### K-0002 · candidate

**Applies when:** A value is loaded from memory for a visible key and the labels match it, but the extractor still returns empty because the card's fallback line says to leave the field empty when nothing is printed.

Read the card's empty-fallback lines against the loaded memory. Rewrite the fallback as an ordered procedure: a printed value first, then the loaded memory for the visible key, then empty. Keep the rule free of any answer. (Written with E-0004: accepted, +111.5 cells.)

*General form:* When a memory value is loaded but the card's fallback says to leave the field empty, rewrite the fallback to check the loaded memory in order after the printed value.

- used in 3 experiments, 2 passed the gate
- shown 6 times, opened 0 times
- evidence: E-0004

### K-0003 · candidate

**Applies when:** A field is never printed in the documents, and a visible key such as a class or category gives the same value in most cases.

Check the crosstab for a majority per key value. Then confirm in a transcript that the key's memory entry is loaded. Write the fallback as an ordered procedure: a printed value first, then the loaded memory, then empty. (Written with E-0005: accepted, +53.0 cells.)

*General form:* When a field is absent from the text but tracks a visible key, map from the key and order the card so a loaded entry is used before the empty default.

- used in 2 experiments, 1 passed the gate
- shown 5 times, opened 0 times
- evidence: E-0005

### K-0004 · candidate

**Applies when:** A field is printed as a word, such as a priority level, and the extractor finds the word but returns empty because the card's mapping has no code for that word.

List every printed word the field can take. Add a code for each one that has none in the mapping step. Keep the copy-the-code step first and the leave-empty step last, so the fix changes only the case where the word is printed. (Written with E-0006: accepted, +14.0 cells.)

*General form:* A printed category term has no code in the mapping, so the extractor finds it and still returns empty. List all category terms, give each one a code, keep the direct copy first and the empty fallback last.

- used in 0 experiments, 0 passed the gate
- shown 4 times, opened 0 times
- evidence: E-0006

### K-0005 · failed

**Applies when:** A yes/no field has no printed answer in many cases, its card defaults to one value, and a visible name or class key shows that the silent cases lean the other way.

Check the label profile of the silent cases first. If one key separates them, write an if-silent mapping on that key. Then reorder the card fallback to printed value, then loaded entry, then default, so the default does not override the entry. Leave the one printed-contradiction case alone as a suspect label. (Written with E-0007: rejected, +0.0 cells; target gain +0.0 cells is below the threshold 2.0 (noise ±0.0 cells).)

*General form:* A default that is right overall may be wrong for the subset where the documents are silent. Test the default on that subset before you keep it, and order the fallback so the subset's keyed entry is used first.

- used in 1 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- evidence: E-0007

### K-0006 · candidate

**Applies when:** A label is a printed identifier that differs from the document only in leading zeros, and the difference clusters at a few values of a visible key.

Tabulate the label's shape by the visible key before writing any rule. If the short form has no exceptions at some key values, write a conditional rule on that key, backed by notes from three or more cases. Keep the copy-as-printed rule for every other key value. (Written with E-0010: accepted, +18.0 cells.)

*General form:* When a label drops padding from a printed code, check whether the drop clusters on a visible attribute. Write the conditional rule on that attribute, not a global strip.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- evidence: E-0010

