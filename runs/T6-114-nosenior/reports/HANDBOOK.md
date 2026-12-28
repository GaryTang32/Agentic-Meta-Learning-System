# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

5 live items, 0 retired.

## Which fixes work

### K-0001 · candidate

**Applies when:** A card or memory edit for one field breaks an unrelated field's right cell, and the broken case has no entry for the edited field.

Move the edited field into its own extraction group before blaming the value. Check that the break disappears with the split, and only then keep the wording. (Written with E-0002: accepted, +54.0 cells.)

*General form:* When an edit to one field breaks another field on a case without an entry for it, the edit's text is disturbing the shared call. Split the edited field into its own group, and keep its card short.

- used in 0 experiments, 0 passed the gate
- shown 12 times, opened 0 times
- evidence: E-0002

### K-0002 · disputed

**Applies when:** A field is empty in every case, its label is a word printed on the live document (High, Normal), and the card tells the extractor to leave word-only values blank.

Check whether the card's blank rule discards the printed word. Write a card rule that maps each word to its code, and add a guard that skips superseded documents. Leave the cases whose documents print no line at all. (Written with E-0005: accepted, +26.0 cells.)

*General form:* A field is empty everywhere because a card rule discards a printed word that maps to the label. Map the word in the card. Exclude superseded sources. Leave cases with nothing printed alone.

- used in 1 experiments, 0 passed the gate, found false 1 time(s) (E-0009)
- shown 9 times, opened 0 times
- evidence: E-0005

### K-0003 · candidate

**Applies when:** A field is empty in many cases, and the document prints a related value in the slot where the field's own line usually sits.

Test whether the related value tracks the label across all cases that print it, before writing a card rule. If one value is an exception, leave it alone and say so in the card. (Written with E-0010: accepted, +26.0 cells.)

*General form:* When a field's own line is absent but a related value in the same slot is printed, check the related value against the label across cases. Map it only where the pattern holds, and name the exceptions instead of fitting them.

- used in 0 experiments, 0 passed the gate
- shown 5 times, opened 0 times
- evidence: E-0010

### K-0004 · disputed

**Applies when:** A field is empty in every case where the documents print no line for it, and the label is never empty. A tally over the silent cases disagrees with a hand-count of a few of them.

Replace the empty fallback with a default, because an empty answer is never correct. Let code count the key-based mapping from the labels. Hand-count two silent cases to check the tally's set before trusting its direction. (Written with E-0011: accepted, +16.0 cells.)

*General form:* When an answer is always wrong when blank, a default cannot break a right cell. Check the counting set before choosing the default's direction.

- used in 1 experiments, 0 passed the gate, found false 1 time(s) (E-0013)
- shown 4 times, opened 0 times
- evidence: E-0011

### K-0005 · failed

**Applies when:** A field has a card fallback that says to write a default when nothing is found, and the extractor returns an empty value in some cases where no memory entry loads.

Check the transcript to see whether the extractor reached the fallback step. If it did not, change the form of the step so the answer is explicit and final, instead of adding a memory entry for the same cases. (Written with E-0013: rejected, +0.0 cells; target gain +0.0 cells is below the threshold 2.0 (noise ±0.0 cells).)

*General form:* When a fallback step in the card is not followed, rewrite it as an unconditional final answer rather than adding a second instruction or a memory entry for the same cases.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- evidence: E-0013

