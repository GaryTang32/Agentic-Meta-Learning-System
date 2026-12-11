# An audit of the evidence

Written by `python scripts/audit_evidence.py` from the stored records of every run. No model is called, and no number here is typed by hand. The reading of these numbers is in section 17 of [`../../results.md`](../../results.md).

## 1. What was run

29 complete runs, 36,476 model calls, $127.24.

| Problem family | Instances | Runs | Flows | Runs on the same instance and the same code |
| --- | --- | --- | --- | --- |
| quotes | 1 | 1 | fixed order | 0 |
| shipments | 1 | 6 | classic, dynamic, fixed order | 0 |
| claims | 1 | 1 | dynamic | 0 |
| invoices | 3 | 9 | full | 0 |
| workorders | 6 | 12 | full | 0 |

Only the work-orders family has a setting run on more than one instance: two arms on five instances each, on one frozen commit. Everywhere else a setting was run once.

**Verification.** 26 of 29 runs pass all 16 checks.
- `T-101-warm` fails: The locked test split was used only through `amls test`, and each use is counted
- `T-102-cold` fails: No trainer or senior prompt contains validation or test content
- `T-pilot-warm` fails: No trainer or senior prompt contains validation or test content

| Run | Instance | Flow | Trainer | Carried from | Calls | Extractor's share of calls | Cost |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `A-quotes` | quotes | fixed order | sonnet |  | 1,119 | 99.2% | $1.82 |
| `B-false-1` | shipments | fixed order | sonnet | runs/A-quotes | 1,181 | 99.1% | $1.83 |
| `B-off-1` | shipments | fixed order | sonnet |  | 1,299 | 99.4% | $1.57 |
| `B-on-1` | shipments | fixed order | sonnet | runs/A-quotes | 968 | 99.2% | $1.58 |
| `C-claims` | claims | dynamic | sonnet | runs/A-quotes | 852 | 98.6% | $1.46 |
| `D-classic-2` | shipments | classic | sonnet | runs/A-quotes | 1,091 | 99.0% | $1.73 |
| `D-dyn-2` | shipments | dynamic | sonnet | runs/A-quotes | 1,095 | 98.6% | $1.70 |
| `D-haiku-2` | shipments | dynamic | haiku | runs/A-quotes | 1,343 | 96.1% | $2.31 |
| `G-medium` | invoices-medium | full | sonnet | runs/A-quotes | 1,043 | 92.0% | $5.45 |
| `G2-medium` | invoices-medium | full | sonnet | runs/A-quotes | 1,388 | 95.1% | $5.59 |
| `G3-medium` | invoices-medium | full | sonnet | runs/A-quotes | 1,154 | 94.3% | $5.10 |
| `N-high` | invoices-high | full | sonnet | runs/A-quotes | 1,366 | 94.4% | $4.76 |
| `N-low` | invoices-low | full | sonnet | runs/A-quotes | 869 | 96.7% | $2.21 |
| `N-medium` | invoices-medium | full | sonnet | runs/A-quotes | 874 | 96.1% | $2.46 |
| `N2-high` | invoices-high | full | sonnet | runs/A-quotes | 1,024 | 93.8% | $4.34 |
| `N2-low` | invoices-low | full | sonnet | runs/A-quotes | 868 | 97.7% | $1.73 |
| `N2-medium` | invoices-medium | full | sonnet | runs/A-quotes | 1,019 | 94.2% | $3.98 |
| `T-101-cold` | workorders-101 | full | sonnet |  | 1,929 | 95.3% | $7.33 |
| `T-101-warm` | workorders-101 | full | sonnet | runs/G3-medium | 1,847 | 94.6% | $8.17 |
| `T-102-cold` | workorders-102 | full | sonnet |  | 1,839 | 94.6% | $8.03 |
| `T-102-warm` | workorders-102 | full | sonnet | runs/G3-medium | 1,446 | 95.4% | $9.17 |
| `T-103-cold` | workorders-103 | full | sonnet |  | 1,109 | 95.4% | $4.19 |
| `T-103-warm` | workorders-103 | full | sonnet | runs/G3-medium | 1,597 | 94.4% | $7.13 |
| `T-104-cold` | workorders-104 | full | sonnet |  | 983 | 94.6% | $4.20 |
| `T-104-warm` | workorders-104 | full | sonnet | runs/G3-medium | 1,454 | 95.5% | $5.56 |
| `T-105-cold` | workorders-105 | full | sonnet |  | 1,131 | 94.3% | $5.23 |
| `T-105-warm` | workorders-105 | full | sonnet | runs/G3-medium | 1,254 | 93.3% | $6.19 |
| `T-pilot-cold` | workorders-dev | full | sonnet |  | 1,748 | 96.6% | $5.33 |
| `T-pilot-warm` | workorders-dev | full | sonnet | runs/G3-medium | 1,586 | 95.1% | $7.09 |

## 2. What the gate decided

- Every proposal by its end: accepted 116, lint_failed 5, no_change 61, rejected 11.
- **Accepted: 116.** The smallest gain was 1.5 times its threshold, the median 16.5 times. 1 gained less than twice its threshold, 0 less than one and a half times.
- The five closest: `T-103-warm` E-0007 +3.0 against 2.0, `N-high` E-0007 +4.0 against 2.0, `B-off-1` E-0005 +7.0 against 3.16, `T-101-warm` E-0006 +4.5 against 2.0, `T-103-cold` E-0004 +4.5 against 2.0.
- Of the accepted, 87 were fixes after the first bundle: smallest 1.5 times the threshold, median 10.25 times.
- **Rejected after a full run: 11.** damage to a field only: 7; target below its threshold: 4.
- Rejected with a gain above zero and below the threshold: 3 (`G3-medium` E-0004: +3.0 against 6.0, `T-101-cold` E-0006: +1.5 against 2.0, `T-101-warm` E-0007: +2.0 against 2.44).

## 3. The gate with nothing changed

Runs of one problem instance start from the same empty bundle. The two training repeats of one run were put through the gate as the *old* bundle and the two repeats of another run as the *new* one, once for each field as the target. Nothing differs between the two, so every acceptance is a false one. Near the threshold the loop asks for two more repeats on each side; here those were taken from two further runs where the instance has them.

| Problem family | Instances | Runs | Comparisons | Target reached its threshold | Accepted by the gate |
| --- | --- | --- | --- | --- | --- |
| invoices | 3 | 9 | 288 | 2 | 1 |
| shipments | 1 | 6 | 330 | 1 | 1 |
| workorders | 6 | 12 | 216 | 1 | 1 |
| **All** | | | **834** | **4** (0.5%) | **3** (0.4%) |

- Where the target reached its threshold by chance, the other conditions stopped it: a field lost cells 1.
- 32 comparisons were near the threshold and were decided on four repeats a side.
- **Is the noise estimate honest?** Over the 416 comparisons with a standard error above zero, the gain divided by its standard error has a root mean square of 1.099 (1.0 if the estimate were exact), and is 2 or more in 2.4% of them (2.3% expected). In 418 comparisons the standard error was zero.
- **With every field as the target at once, as for a first bundle: 5 of 66 accepted.** There the gain divided by the gate's standard error has a root mean square of 1.355, and 6 comparisons are at 2 or more. With the standard error counted by case and not by cell it is 0.964, with 1 at 2 or more. The fields of one case come from one model call and move together, so adding the cells up as if they were independent understates the noise of a sum over many fields.
- The comparisons are not independent: each pair of runs is used in both directions and for every field. And the empty bundle is noisier than a trained one. Read the rate as an order of magnitude.

## 4. The label behind a cause, by how many cases show it

From the notes of 21 runs, read against the sealed truth, which no agent sees.

| Cases that show the cause | Causes | Cells | Label wrong in the truth | Among causes the trainer wanted to fix: cells | Label wrong |
| --- | --- | --- | --- | --- | --- |
| 1 | 88 | 88 | 69 (78.4%) | 17 | 3 (17.6%) |
| 2 | 50 | 100 | 44 (44.0%) | 42 | 3 (7.1%) |
| 3 or more | 191 | 1442 | 233 (16.2%) | 1178 | 23 (2.0%) |

## 5. What the trainer used of its own accord

Over 171 steps of 24 runs in which the trainer chooses its moves.

| Tool | Calls by the trainer |
| --- | --- |
| `try` | 0 |
| `ask_senior` | 55 |
| `use_skill` | 0 |
| `kb_search` | 0 |
| `kb_open` | 4 |
| `playbook` | 0 |
| `trace` | 3 |
| `graph` | 0 |
| `patterns` | 0 |

- Consultations, by who opened them: code 5, the trainer 61, the trainer, in a planning turn 2.
- Of the trainer's own: asked before giving its answer: 35. After code sent the answer back: 16. In a step code opened with the senior: 0.
- Small tests run by code: 64.
- Lessons shown as one-line pointers: 809. Opened: 4. Cited: 158.

## 6. The trainer's predictions

Over 96 fix proposals that reached a full run: the predicted number of cells fixed and the measured gain correlate at 0.85. The measured gain was within half of the prediction in 52, below half of it in 1, and more than one and a half times it in 43.

## 7. The six fixes, replayed on the records

Section 17.6 of the results lists six design weaknesses. Each has a fix in the code. Nothing was run again with a model for this section: it says what the stored records show about each fix, and no more.

**The noise of a target of several fields, counted by case.**

- With nothing changed and every field as the target: the gate as it was accepted 5 of 66; counted by case it accepts 1. The median threshold moves from 7.08 to 6.92 cells.
- Every accepted proposal with more than one target field whose stored runs reproduce the recorded gain: 58. Judged again by case, 58 still reach the threshold. The threshold is 1.0 times the old one at the median and 1.91 times at most.
- The closest now: `B-off-1` E-0005 +7.0 against 3.16 (was 3.16), `T-104-warm` E-0005 +5.0 against 2.0 (was 2.0), `T-105-cold` E-0004 +20.5 against 5.0 (was 5.0), `N-high` E-0008 +10.0 against 2.0 (was 2.0), `T-102-warm` E-0005 +18.5 against 3.32 (was 3.16).
- For one field nothing changes: the two counts are the same number.

**A loss near the allowance, measured again.**

- With nothing changed, some field lost more than it was allowed in 6 of 66 comparisons (9.1%). In 5 of them the loss was within one cell of the allowance. 5 of those could be measured again on four repeats a side from further runs: 0 still showed the loss.
- In the runs, 7 proposals were rejected for damage alone. The loss was within one cell of the allowance at the first try in 5, and at the final verdict in 4. Those would now be measured on two more repeats first. Whether they would then pass is not known: their bundles were not kept.
- A later proposal for the same fields was accepted in 5 of the 7: `D-dyn-2` E-0002 (+53.0) then E-0003 (+56.0), `G2-medium` E-0001 (+235.5) then E-0003 (+251.5), `G2-medium` E-0002 (+236.0) then E-0003 (+251.5), `T-pilot-cold` E-0002 (+163.0) then E-0003 (+53.0), `T-pilot-warm` E-0002 (+153.0) then E-0003 (+163.0).

**Steps that end when no fix could rest on the notes.**

| Fix step | Open notes name two or more cells a fix could turn right | Fewer than two |
| --- | --- | --- |
| Made an edit | 73 | 0 |
| Made no edit | 35 ($4.99 of trainer calls) | 24 ($0.00) |

Code now ends a step in the right-hand column after the notes, if every open error of its fields has a note: 23 of the 24 ($2.28 of trainer calls), and 0 of the steps that made an edit.

**Each edit counted on its own cells.**

- 59 accepted proposals had edits that named notes: 114 edits naming 899 cells, of which the accepted bundle got 856 right in every repeat (95.2%).
- 0 edits turned none of their own cells right and were credited with their proposal's gain all the same.
- 35 proposals had several such edits. In 0 of them the edits were apart by half or more in the share of their own cells turned right. 106 notes were named by more than one edit of their proposal; for those cells the credit cannot be split.

**Lessons shown in full.**

- Of 339 lessons in the knowledge bases of these runs, the one-line pointer cut the rule short in 335 (98.8%) and the condition in 178. Of 143 carried from another problem, 142 were cut. The step now prints each matching lesson whole.

**Tools no longer offered.** Section 5 is the evidence. Nothing can be replayed: a prompt without them has not been run.
