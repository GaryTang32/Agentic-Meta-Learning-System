# Handbook: workorders

What the system has learned, written by the senior agent and counted by code. Rebuilt from the knowledge base files and the logs.

8 live items, 0 retired.

## What we know about the data

### K-0002 · candidate

**Applies when:** You are revisiting site_code residual errors, or looking at Dunmore Paper Mill cases

site_name predicts site_code in 58 of 60 cases (97%). The mapping was applied in E-0003 and fixed 58 cells with 0 broken.

The only mixed key is Dunmore Paper Mill (50%, n=4). Its residual cells need a second key before any rule. Otherwise they are label noise.

*General form:* An unprinted code can be an almost exact function of a printed name. When a printed key is above 95% consistent, a lookup is expected to clear nearly the whole field. The few mixed keys mark suspect labels, not a second rule.

- used in 1 experiments, 1 passed the gate
- shown 3 times, opened 0 times
- check `mapping`: 58 of 60 cases agree with their key's majority over 8 keys (97%, need 90%)
- evidence: E-0003

### K-0003 · disputed

**Applies when:** You are writing or revising asset_tag rules, or K-0003 is flagged as contradicted by E-0003. That flag came from an earlier wording ("cannot be keyed") which E-0003 itself overturned.

The asset_tag zero-stripping convention is keyed by site. All 20 stripped labels sit in Aldgate Bottling Plant (13 of 14) and Garrow Hill Quarry (7 of 7). The other six sites are 100% five-digit. A site-keyed rule fixed 20 cells and broke 0 (E-0003), and asset_tag now has 0/59 stable errors. 57 of 60 labels match AT- followed by 4 or 5 digits. The remaining 3, including the padded Aldgate label in c0001, are one-offs and need no rule.

*General form:* When labels differ from the printed value only by padding, a convention that looks mixed overall can hold completely within a few values of another visible field. Compare label shapes per key, not raw values. A raw-value crosstab on an identifier field shows near-zero consistency and hides the split.

- used in 0 experiments, 0 passed the gate, found false 1 time(s) (E-0003)
- shown 2 times, opened 0 times
- check `label_regex`: 57 of 60 labels match (95%, need 95%)
- evidence: E-0001, E-0003

### K-0007 · candidate

**Applies when:** fault_code errors remain after the fault_class mapping and you are deciding whether to keep working the field

fault_class predicts fault_code in 49 of 60 cases (82%). The roughly 11 deviating labels are always another class's code. No fault code string appears in any document (doc_search for F-32, F-25 and F-88 found 0 of 40 cases).

Two keys do not separate the deviants: manufacturer (20–33%) and site_name (25–75%). technician_name was not crossed. Until it has been, treat the ceiling of about 88% as likely but unproven.

*General form:* A mapped code field with consistency in the low 80s, where the deviating labels are other keys' codes and no secondary key separates them, is probably at a label-noise ceiling. Close it only after every approved key has been crossed, and record which keys were not.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `mapping`: 49 of 60 cases agree with their key's majority over 6 keys (82%, need 80%)
- evidence: E-0002, E-0004

## Which fixes work

### K-0001 · candidate

**Applies when:** A coded field is never printed in the documents and the extractor returns empty, but a printed attribute (a class or a name) correlates with the code.

For a coded field that is never printed but is predicted by a printed attribute, learn_mapping on that attribute was accepted in 2 of 2 experiments.
- **E-0002:** fault_code, priority and technician_id, +143.5.
- **E-0003:** site_code from site_name, +58 cells with 0 broken.

Keys with thin evidence were skipped automatically, and that cost nothing.

*General form:* When a field's label is absent from the documents but a visible key predicts it with a clear majority, supply the mapping through memory instead of prose. Write categorical-word or threshold mappings as numbered steps. Expect the remaining error rate to be about one minus the key's consistency; the leftover cases are likely label noise.

- used in 2 experiments, 1 passed the gate
- shown 3 times, opened 0 times
- check `experiments`: 2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 2)
- evidence: E-0002, E-0003

### K-0006 · candidate

**Applies when:** A label convention (such as stripped zeros) looks like noise because the first key tried leaves the shapes mixed.

Run the shapes crosstab on every approved key before concluding noise. A key that concentrates the odd shape in a few values gives a keyed rule that leaves the other values alone. (Written with E-0003: accepted, +78.0 cells.)

*General form:* A format convention that is mixed overall may hold fully within a few values of another visible field. Test each candidate key with a shape crosstab before calling the labels noise.

- used in 0 experiments, 0 passed the gate
- shown 2 times, opened 0 times
- evidence: E-0003

## How the trainer should work

### K-0004 · candidate

**Applies when:** You are writing prediction_fixed for an experiment that applies one cause across a whole field or key

All three accepted experiments under-predicted fixes:

| Experiment | Predicted | Measured |
|---|---|---|
| E-0001 | 90 | 241 |
| E-0002 | 30 | 143 |
| E-0003 | 54 | 78 |

The mean bias is -96 cells over 3 experiments. E-0003 shows the gap narrowing once the trainer counted the field's stable errors rather than the cases it had opened. It stayed low because it subtracted cases "for slack", and because a key rule also fixes held-back cases: 27 unseen fixes in E-0003.

*General form:* When a fix applies one cause across every case that shares a key, predict from the key's full coverage of the field, including cases not yet inspected. Do not discount for uncertainty. A measured bias that stays negative shows the discounting, not caution.

- used in 0 experiments, 0 passed the gate
- shown 1 times, opened 0 times
- check `prediction_bias`: mean predicted minus measured fixes is -96.0 cells over 3 experiments (claim <= -50.0)
- evidence: E-0001, E-0002, E-0003

### K-0005 · candidate

**Applies when:** You are starting a round and a previous experiment's note lists planned next steps

E-0001's note planned memory for three coded fields. E-0002 mapped two of them and silently dropped site_code, which stays at 60/60 errors despite a 97%-consistent key. The highest-value fix left in the bundle was one already planned.

*General form:* Planned next steps get lost when a later experiment is scoped from its own sample. Reconcile the previous plan item by item before choosing new work; an unexecuted planned fix with a strong key is usually the largest available gain.

- used in 0 experiments, 0 passed the gate
- shown 3 times, opened 0 times
- check `mapping`: 58 of 60 cases agree with their key's majority over 8 keys (97%, need 90%)
- evidence: E-0001, E-0002

### K-0008 · candidate

**Applies when:** You are about to close a field with no edit because its errors look like wrong labels

E-0005 closed labour_hours on its 3 visible errors and called them three unrelated mechanisms. The field has 6 stable errors. Two pairs share a label value: 2.00 in c0016 and c0023, and 4.00 in c0102 and c0107. Four of the six labels are normalised, so they are present in the documents. The trainer named its disproof (other cases following the estimate) and did not run it. E-0004 likewise skipped a key. Both no-edit closures of this run left their own disproof test unrun.

*General form:* A no-edit "label noise" closure is only valid after the full stable-error list has been read and the test the closure names as its disproof has been run. Errors that look unrelated in a visible subset can share a label value or a documented source across the full set. A closure with an untested disproof should be logged as open, not as noise.

- used in 0 experiments, 0 passed the gate
- shown 0 times, opened 0 times
- check `support_rate`: 43% of labels are normalised (claim: >= 40%)
- evidence: E-0004, E-0005

