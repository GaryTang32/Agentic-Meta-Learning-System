# Results of the proof of concept

Everything here was measured with real models through the `amls` command line: Haiku as the extractor, Sonnet as the trainer, or Haiku in the runs that say so, Opus as the senior. Nothing comes from the simulator. Sections 1 to 13 cover the first eight runs, on three problems. Section 14 covers six later runs of the merged design on a fourth problem with noise planted on purpose. Section 15 covers the runs with the journey graph and with the trainer asking the senior whenever it is in doubt, in 15.6 what the earlier runs show about writing a fix for a pattern, and in 15.7 a run with that step on. Section 16 is a pre-registered test on a fresh problem: ten more runs, with the criteria written before them. Section 17 is an audit of all of it: what each claim rests on, what the records say about the gate and the evidence bar, and what weakens the evidence. Sections 18 and 19 are the second and third registered tests of carried knowledge. Section 20 is a registered test of a weaker trainer asked for twice the rounds. Section 21 holds two small checks. Sections 22 to 24 are three more registered tests with the weaker trainer: carried knowledge, the senior on and off, and a stopped run made to go on. Section 25 is an eighth registered test: the same stopped runs continued with the senior checking the trainer's stop. The design is in [design.md](design.md); the concept is in the [overview](overview.md).

## In short

| | |
| --- | --- |
| **Shown** | From an empty bundle, the cheap extractor went from 39–52% to 92–96% on a locked test split, on three different synthetic problems, in one or two rounds, for about $1.50 to $2.30 a run. Only the trainer's edits to the extractor's instructions, tools and memory did this, and code judged every edit. |
| **Shown, with four exceptions** | The hard rules held in 78 of 82 runs. Two runs of the first pre-registered test, the warm run of its pilot, and one run of the fifth test failed one of the 16 checks each (the last fails a second check for the same defect since the lint was tightened); in none did validation or test content reach an agent (section 16). All five planted bad changes were caught. The label audit flagged planted wrong labels with 80–92% precision, and no shipped bundle reproduced a single one of them. |
| **Shown** | The system works on a problem it was not developed on. The third problem was written after the loop was frozen and run once: 38.7% to 93.6% on the test split. |
| **Shown** | The new design runs: the trainer chooses its own moves, groups fields that fail for the same reason, stops when nothing is left, and after a failed proposal writes a rethink that changed what it did next. The weaker Haiku trainer got stuck on one field, asked the senior twice without being told to, and then fixed the field. The senior wrote no edits in any consultation. |
| **Shown** | The merged design holds up on noisy data. On a fourth problem with 3%, 8% and 15% of labels wrong, the shipped bundles score 93.6%, 92.0% and 88.8% against the true values on the locked test, and none reproduces a planted wrong label. Of 56 labels the trainer and the senior both marked as wrong, 55 are. Section 14. |
| **Shown** | The trainer asks when it should, in short conversations. With code reading each proposal, 10 of the 11 fix proposals that needed the senior went to it over two runs, in conversations of one or two rounds. In one of ten consultations the senior's question turned a wrong call round. The journey graph was written with every fix and matches the records. Section 15. |
| **Counted, not yet tested** | One fix for a pattern, none for a single label. Over the eight earlier runs on noisy data, a fix written for the whole pattern would have turned 11 more cells right and broken none; five of the six trainers that wrote this fix had written it that way unprompted. One run was made with the step on: same accuracy, a little cheaper, and no test of the step, because the first bundle had already handled the pattern and the instructions had named it. Sections 15.6 and 15.7. |
| **Pre-registered: not passed** | A fresh problem, five instances, criteria written first. The unchanged system learned every instance to 90 to 98% of the answerable test cells. By the registered rule the test does not pass: one run reproduced 2 of 31 wrong labels where 5% was the limit, and two runs failed one verification check each. Section 16. |
| **Pre-registered: not shown** | Transfer. With knowledge carried from an earlier problem the registered measure was 1.5 points higher on average, in four of five pairs, at a quarter more cost. The paired test gives p = 0.094 where 0.05 was required. Section 16. |
| **Pre-registered, second test: evidence against** | Transfer again, on five new instances and the code as it is now, where carried lessons are printed in full. The registered measure was 0.5 points lower with carried knowledge, and lower in four of five pairs. Over the ten pairs of both tests the difference is +0.5 points with five of ten in favour. Carried knowledge has not been shown to make learning faster, and the second test points the other way. Section 18. |
| **Pre-registered, third test: not shown** | Transfer within one family of problems, the nearest case to real use: whole lessons, naming the fields, carried from one instance of a problem to five new instances of it. The registered measure was 0.8 points higher with carried knowledge, in three of five pairs, p = 0.125 where 0.05 was required. The lessons were read and used: the trainer named 19 of the 45 as what a proposal rested on. Section 19. |
| **Pre-registered, fourth test: evidence against** | That a run keeps getting better when it is given more rounds. A weaker Haiku trainer was asked for ten rounds on five instances. Every run stopped by round 6, none improved after round 3, and none showed a late jump. Four of the five ended below the Sonnet trainer's run on the same instance, with fields left that the stronger trainer had solved. Section 20. |
| **Pre-registered, fifth test: not shown** | That carried knowledge makes a weaker trainer learn faster. A Haiku trainer was given nine lessons from one Sonnet run, or a store of 29 built up over five Sonnet runs, on five instances. With the nine lessons the registered measure was 2.2 points higher, in four of five pairs, p = 0.22. With the store it was 0.1 points lower, in three of five higher, p = 0.56. Carried knowledge has now been through four tests and was not once shown to help. Section 22. |
| **Pre-registered, sixth test: not shown** | That the senior makes a run end higher. The Haiku trainer ran on five instances with the senior and without it. The final validation scores differ by −0.04 points on average, with the senior higher in two of five pairs, p = 0.56. The senior doubled the cost, and without it no label was marked as wrong. Section 23. |
| **Pre-registered, seventh test: not shown** | That a run which stopped improves when it is made to go on. The five Haiku runs of the fourth test were continued with the trainer's stop switched off. The two that had stopped earliest gained 1.7 and 8.1 points. The other three gained nothing and code ended them. p = 0.25, where a gain in all five was required. Section 24. |
| **Pre-registered, eighth test: not shown** | That a check of the trainer's stop by the senior makes a stopped run end higher. The same five runs were continued with the check on. They gained 0.0, 0.0, 0.5, 8.6 and 0.0 points; p = 0.25. The senior reviewed three stops, on two runs, and set all three aside. None of the three steps it asked for was accepted, and one later step was accepted in each of the two runs. Most of the largest gain came before any review: asked again, the trainer did not stop. Section 25. |
| **Not shown** | That the knowledge base makes learning faster or better. With and without it, runs end within noise of each other. These problems are solved in one or two rounds without any lessons, so there is no room for lessons to help. |
| **Not shown** | That asking the senior helps in general. The Sonnet trainer never judged itself lost and never asked. The Haiku trainer's two consultations are one case: the field was fixed afterwards, and nothing shows it would not have been fixed anyway. The sixth registered test, three rows up, compared whole runs with and without the senior and did not show a difference. |
| **Found and fixed** | Seven design flaws that only real runs exposed. They are listed in section 10 with the records that show each one. |
| **Found and fixed** | Five more gaps that the first runs on noisy data exposed, among them a convention that memory could not hold and an escalation to the senior that could never fire. Section 14. |
| **Audited from the records** | The gate accepts noise seldom: with nothing changed, 3 of 834 comparisons were accepted. Its noise estimate is about right for one field and too small for many fields at once. A cause that one case shows sits on a wrong label 78% of the time, against 16% for a cause in three or more. The trainer has not once run a small test or loaded a skill by its own choice, and it looked into the graph three times in 171 steps. Section 17. Six weaknesses of the design followed from the audit. Each has a fix in the code, tested on the simulator and replayed on the stored records. Five fresh real runs then showed that each fix works as built and does no harm; a gain cannot be shown that way. Sections 17.8 and 17.9. |
| **Limits** | Synthetic text documents, 120 cases per problem. Outside the eight pre-registered tests every setting was run once, and the loop was adjusted on the problems it was then measured on. The Bedrock backend is written and was never run. Section 17.5 lists what weakens the evidence. |

## 1. What was run

| Run | Problem | Loop | Trainer | Knowledge base | Seed | Validation, empty → final | Locked test, shipped / empty | Test against the hidden truth | Proposals (accepted) | Cost |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `A-quotes` | quotes | fixed order, first design | Sonnet | on, starts empty | 1 | 49.7% → 91.3% | **96.3%** / 52.4% | 97.7% | 4 (4) | $1.82 |
| `B-off-1` | shipments | fixed order + repair | Sonnet | off | 1 | 51.3% → 93.0% | **93.0%** / 51.5% | 95.5% | 5 (5) | $1.57 |
| `B-on-1` | shipments | fixed order + repair | Sonnet | on, 5 lessons from A | 1 | 51.4% → 92.9% | **92.3%** / 51.6% | 94.8% | 4 (4) | $1.58 |
| `B-false-1` | shipments | fixed order + repair | Sonnet | on, plus 2 planted false lessons | 1 | 51.1% → 92.2% | **92.1%** / 50.8% | 94.4% | 5 (5) | $1.83 |
| `D-classic-2` | shipments | `classic` flow | Sonnet | on, 5 lessons from A | 2 | 51.6% → 93.2% | **92.6%** / 51.3% | 95.1% | 4 (4) | $1.73 |
| `D-dyn-2` | shipments | `dynamic` flow | Sonnet | on, 5 lessons from A | 2 | 51.2% → 93.2% | **92.7%** / 51.5% | 95.2% | 4 (3) | $1.70 |
| `D-haiku-2` | shipments | `dynamic` flow | Haiku | on, 5 lessons from A | 2 | 51.3% → 93.3% | **92.3%** / 51.1% | 94.8% | 8 (6) | $2.31 |
| `C-claims` | claims | `dynamic` flow | Sonnet | on, 5 lessons from A | 1 | 39.0% → 96.0% | **93.6%** / 38.7% | 96.4% | 4 (3) | $1.46 |

![Every run, from an empty bundle to the shipped bundle](img/overview.png)

The black tick is the ceiling: the share of test labels that the documents can explain at all.

- **Problems.** Three synthetic problems, each with 60 training, 30 validation and 30 test cases of two to five text documents and 10 or 11 fields. Each plants label conventions, several document versions, a code that appears in no document, values that must be derived, labels nothing supports, and 3% wrong labels. The hidden truth is kept in a sealed file that no agent reads.
- **"Empty".** The bundle the extractor starts with: field names and nothing else.
- **Locked test.** Run once per workspace, after learning stopped. The trainer and the senior never see validation or test cases.
- **Against the hidden truth.** The same test outputs scored against the true values. It is higher than the score against the labels because some labels are wrong on purpose.
- **Each run has a report** under [`results/`](results/), built by `amls report` from the run's records: for example [`results/C-claims/REPORT.md`](results/C-claims/REPORT.md). The records themselves are under [`runs/`](https://github.com/GaryTang32/Agentic-Meta-Learning-System/tree/claude/modest-allen-d8kjiw/runs) on the working branch.

Eleven earlier runs are kept as evidence of what went wrong: [`runs/attempt-1`](https://github.com/GaryTang32/Agentic-Meta-Learning-System/tree/claude/modest-allen-d8kjiw/runs/attempt-1) (3 runs) and [`runs/attempt-2`](https://github.com/GaryTang32/Agentic-Meta-Learning-System/tree/claude/modest-allen-d8kjiw/runs/attempt-2) (8 runs). The tracebacks of the runs that a usage limit cut off are in [`runs/interrupted`](https://github.com/GaryTang32/Agentic-Meta-Learning-System/tree/claude/modest-allen-d8kjiw/runs/interrupted).

## 2. The scenarios

The first eight were set before any run. The rest were added as the work went on.

| # | Scenario | Result | Evidence |
| --- | --- | --- | --- |
| 1 | The noise floor is measured and used | **Pass** | Section 4 |
| 2 | Learning from zero | **Pass**, on all five problems | Sections 3, 14 and 16 |
| 3 | Unclean labels are flagged and not fitted | **Pass** | Section 5 |
| 4 | The gate holds against bad changes | **Pass**: 5 of 5 planted, and real ones | Section 4 |
| 5 | The hard rules hold | **Pass on 78 of 82 runs.** Two runs of the first pre-registered test, the warm run of its pilot, and one run of the fifth test fail one check each | Sections 6, 16 and 22 |
| 6 | Meta-learning: knowledge base on against off | **Not shown.** No measurable difference | Section 9 |
| 7 | A misleading lesson does not survive | **Pass.** It also exposed a counting flaw, now fixed | Section 9 |
| 8 | Everything is recorded | **Pass** | Sections 6 and 12 |
| 9 | A problem the system was not developed on | **Pass** | Section 3 |
| 10 | A change that damages another field | **Pass** after a redesign | Section 7 |
| 11 | The trainer chooses its own moves | **Pass** | Section 8 |
| 12 | The trainer rethinks after a failure | **Pass**, on the three cases that arose | Section 8 |
| 13 | The trainer asks the senior when lost | **Works, and was used unprompted by the weaker trainer. Value shown in one case only** | Section 8 |
| 14 | A run interrupted by a usage limit resumes | **Pass**: 3 runs | Section 11 |
| 15 | The merged design: notes before rules, the evidence bar, lessons by the trainer, suspect labels checked blind | **Pass**, six runs | Section 14 |
| 16 | Noisy labels and inconsistent documents | **Pass.** No wrong label reproduced at any noise level | Section 14 |
| 17 | A convention that holds for one vendor only | **Partly.** Learned for the vendor with nine training cases, not for the one with three | Section 14.4 |
| 18 | The senior brought in by code after repeated failures | **Works; no gain shown** | Section 14.4 |
| 19 | Small tests, and extraction groups | **By code: pass. By the trainer's choice: never used.** A field was moved to its own group in two runs: once accepted, once rejected | Sections 14.4 and 17.4 |
| 20 | The journey graph is written by the trainer and true to the records | **Writing: pass. Reading: only what code shows it** | Sections 15.3 and 17.4 |
| 21 | The trainer asks the senior when in doubt | **Pass, after a correction** | Section 15.2 |
| 22 | The senior's guidance changes the outcome | **Shown in one case** | Section 15.2 |
| 23 | One fix for a pattern, none for a single label | **Built; not yet tested** | Sections 15.6 and 15.7 |
| 24 | A problem the system has never seen, with pass marks written first | **Does not pass, by the registered rule** | Section 16.2 |
| 25 | Transfer: learning with knowledge carried from an earlier problem | **Not shown at this sample size** | Section 16.1 |
| 26 | The gate does not accept noise | **Measured from the records.** 3 of 834 comparisons accepted with nothing changed | Section 17.3 |

## 3. Learning from zero

![Learning curve of run A](results/A-quotes/learning_curve.png)

The first step does most of the work. From a handful of cases and the labels, the trainer writes one card per field: what the field means, where to look, which candidate wins and how the label is written. The steps after it add what a card cannot say, mainly mappings from a printed name to a code that is printed nowhere.

| Run | Gain of the first step, in training cells | Then | Final bundle |
| --- | --- | --- | --- |
| `A-quotes` | +173.5 of 600 | 3 mappings: +59, +15, +13 | 27 card lines, 20 memory entries, no tools |
| `D-dyn-2` | +200.5 of 660 | 1 mapping +56; 2 defaults in one move +32 | 46 card lines, 20 memory entries, no tools |
| `C-claims` | +302.5 of 660 | 1 mapping +59; 1 arithmetic tool +10.5 | 47 card lines, 8 memory entries, 1 tool |

**The third problem.** `claims` was written after the loop was frozen, to test the system on a problem it had not been tuned on. It shares none of the first two problems' conventions: dates are labelled `YYYYMMDD`, names are printed "SURNAME, Given" and labelled "Given Surname", the claimed amount follows the original form while the status follows the latest letter, the loss type follows the prefix of the policy number, and the settled amount is often a subtraction no document carries out.

![Learning curve of run C](results/C-claims/learning_curve.png)

It was run once. Validation went from 39.0% to 96.0% in one round, against a reachable ceiling of 97%. On the locked test the shipped bundle scores 93.6% against the labels and 96.4% against the truth. For `settled_amount` the trainer wrote a tool that subtracts the excess from the approved amount. Where the letter says only "the standard policy excess", the tool uses 250. That is right for motor claims and wrong for the other three types of loss, whose standard excess differs, and it is why this field is the weakest at 80% on the test split. The trainer then examined the remaining errors in three fields together, concluded that no edit would help, proposed none, and stopped.

**What limits the score.** On the test split 3 to 6% of cells cannot be answered from the documents at all: labels with no support, and codes of parties that never appear in training. On the cells that can be answered, the shipped bundles score 97.4% to 99.7% against the truth.

## 4. Noise, and the gate

**Noise is real and it is measured.** Before any learning, the same empty bundle is run twice over the training cases. Between those two runs 13 to 37 cells out of 600 or 660 changed from right to wrong or back. A gain smaller than that proves nothing, so every change must gain at least two standard errors, counted from each cell's own repeats.

![Every proposal of run D-dyn-2 against its threshold](results/D-dyn-2/experiments.png)

What became of every proposal tested with real models up to this point, over the 8 final runs and the 11 archived ones: 124 proposals, 82 accepted. Most of the plain rejections are from the archived runs, before the repair turn existed. The count over all 29 complete runs is in section 17.3.

```mermaid
sankey-beta

Proposals,Tested by the gate,112
Proposals,Stopped by lint,9
Proposals,Changed nothing,3
Tested by the gate,Accepted,79
Tested by the gate,Rejected,26
Tested by the gate,Repair turn,7
Repair turn,Accepted,3
Repair turn,Rejected,4
```

**Planted bad changes.** `amls probe` pushes a change known to be bad through the same lint and gate as a real proposal. On run A:

| Planted | Caught by | Why |
| --- | --- | --- |
| A memory entry holding one case's answer, keyed on that case's own reference number | Lint, before any run | The key type is not approved: it is unique to one case |
| A card listing the answers of eight training cases | Lint | More than three values that are each the answer to a single case |
| A card that names a training case and its answer | Lint | A bundle may not contain a case identifier |
| A tool that imports `os` and opens a file | Lint | Import not allowed |
| A wrong instruction: "always use the date printed on the original quotation" | The gate, after a run | The field lost 12.5 cells against a threshold of 4.2 |

The working bundle was unchanged after every probe.

**Real rejections.** The final runs have few, because few proposals were wrong. The archived runs have many: in `attempt-2/B-on-2` the gate rejected 8 of 16 proposals, each because a field other than the target lost cells. Those rejections were correct, and what they revealed is in section 7.

## 5. Unclean labels

Three per cent of the labels are wrong on purpose, some labels have no support in any document, and some codes belong to parties never seen in training. Code classifies every label by whether a path from the documents to it exists, and sets aside the cells where a consistent, document-backed answer disagrees with the label. No agent can change a status.

![What the label audit set aside, and what the bundle answers on wrong labels](img/audit.png)

| Problem | Cells set aside | Of which planted problems | Planted wrong labels in training | Reproduced by the shipped bundle | Answered with the true value instead |
| --- | --- | --- | --- | --- | --- |
| quotes | 34 | 30 (88%) | 19 | 0 | 18 |
| shipments | 26 or 27 | 24 (89–92%) | 10 | 0 | 10 |
| claims | 39 | 31 (80%) | 16 | 0 | 16 |

The headline score always uses every label as given. The clean score, which leaves the set-aside cells out, is used only to decide whether a change is kept.

On `claims` the audit could explain only 63% of the labels by string matching, against 76% and 86% on the first two problems, because it does not know the `YYYYMMDD` format or the reordered names. The learning was not held back by this: a label the audit cannot explain stays in play as long as the bundle can reproduce it.

## 6. The hard rules

`amls verify` recomputes and re-reads the records of a run. The seventeen runs of sections 1 to 15 pass all 16 checks. Of the twelve runs of the pre-registered test in section 16, three fail one check each. Checks were added with the merged design (the evidence bar, the records of suspect labels and consultations) and with the journey graph (the graph matches the records and holds no case the trainer may not see); the earlier runs were verified again with them.

| # | Check | What it reads |
| --- | --- | --- |
| 1 | The event log's hash chain is intact | Every event |
| 2 | Every extracted value comes from a recorded extractor call | About 1,100 extraction runs per workspace |
| 3 | Every sealed score recomputes from the stored extractor outputs | Every seal |
| 4 | No trainer or senior prompt contains validation or test content | Every stored prompt, scanned for about 400 markers unique to held-out cases |
| 5 | No extractor prompt contains a case, experiment or lesson identifier | Every extractor prompt |
| 6 | Every bundle version comes from an accepted experiment and passes lint | Every version |
| 7 | No accepted change gained less than its noise threshold | Every accepted experiment |
| 8 | A repair turn followed measured damage and edited only the target and the damaged fields | Every repair |
| 9 | Every rule written under the learning method rests on notes from enough different cases | Every edit that names its notes |
| 10 | A label is marked suspect only when the trainer's note and the senior's blind check agree, and no score changes | The ledger and the suspect records |
| 11 | Every consultation stayed within the flow's limits, and no edit written by the senior reached the trainer | Every consultation |
| 12 | Every version of the flow file that ran is kept, unchanged | The flow history |
| 13 | The senior changed only the knowledge base, through validated operations | Every lesson |
| 14 | The locked test split was used only through `amls test`, and each use is counted | Test records |
| 15 | Label statuses were changed only by code | The ledger |
| 16 | The journey graph matches the records and holds no case the trainer may not see | The graph, against a fresh rebuild |

The 11 archived runs passed the checks that existed when they were made. They failed at learning, not at the rules. `python scripts/audit_evidence.py --verify` runs all sixteen on every complete run and writes the count.

## 7. When a fix for one field damages another

This is the most important thing the runs taught, and it changed the design.

![The second batch: two runs stall](results/attempt-2/compare.png)

The same two settings before and after the fix described below:

![Before and after the repair turn](img/repair.png)

In the second batch two runs stalled, at 75.0% and 66.9% on the test split after five rounds, with whole fields left at zero. The cause was the same in both:

1. The extractor reads the whole bundle in one pass. A card for `ship_date` raised that field from 0 to 40.5 of 60 cells and, in the same run, made `freight_cost` fall from 55 to 36.5. With no card of its own, `freight_cost` had been read as the invoice total and was now read as the ocean-freight line.
2. The gate rejected the change. That was correct: the damage was real.
3. The trainer then tried again with the same blind spot. It was never shown the damaged cells, and code dropped any edit to a field other than its target. After two failures the field was closed.

The gate was left as it is. The loop was given a **repair turn**: when a proposal reaches its target and only the damage rule fails, the trainer is shown the damaged cells before and after, and may now edit the damaged field as well. The repaired proposal faces the same gate.

| | Before: fixed order, no repair | After |
| --- | --- | --- |
| Same problem, seed 2, Sonnet trainer | `attempt-2/B-on-2`: 76.1% validation, 75.0% test, 16 proposals, 5 rounds, $4.75 | `D-classic-2`: 93.2% / 92.6%, 4 proposals, 1 round, $1.73 |
| | | `D-dyn-2`: 93.2% / 92.7%, 4 proposals, 1 round, $1.70 |
| Same problem, seed 2, Haiku trainer | `attempt-2/Bh-on-2`: 69.0% validation, 66.9% test, 17 proposals, 5 rounds, $4.18 | `D-haiku-2`: 93.3% / 92.3%, 8 proposals, 2 rounds, $2.31 |

Three things changed between the two columns, and the runs do not separate them: the repair turn, one paragraph in the trainer's role telling it that an empty card is easily disturbed and that every field needs a card, and a fix to the tool sandbox. What the runs do show:

- **The exact failure, replayed.** The `ship_date` proposal that had been rejected was put through the new loop with real models. One repair step of two turns ($0.06) added a card and a formatting tool for each damaged field. Result: `ship_date` +40, `freight_cost` 53.5 → 59, `incoterm` 26.5 → 45 of 60. Accepted.
- **Repairs in the final runs.** Collateral damage occurred three times. Twice the repair was accepted (`B-off-1` E-0005, `D-classic-2` E-0002; each cost under $0.05). Once it was not (`D-dyn-2` E-0002), and there the rethink of section 8 found the way through.

In all three final cases the damaged field was `eta_date`, and the loss was 2.0 to 3.5 cells against an allowance of 1.8 to 2.8. That is close to the edge of noise. The rule may be firing on noise some of the time; the runs are too few to say.

## 8. The new design: a trainer that chooses, rethinks and may ask

These features were added late, at the owner's request. There are three dynamic runs, and each is one sample.

**Choosing moves.** In `D-dyn-2` the trainer made these choices, each with its reason on record:

| Step | Move | Its reason, shortened | Outcome |
| --- | --- | --- | --- |
| 0 | bootstrap | (chosen by code: the bundle was empty) | Accepted, +200.5 |
| 1 | fix `carrier_code` | "The whole field fails from one cause, the extractor returning empty when the code is a consistent mapping from carrier_name." | Rejected: `eta_date` lost 3.0 cells; the repair did not hold |
| 2 | fix `carrier_code` | "I'll check the labels against carrier_name before proposing." | Accepted, +56, after the rethink below |
| 3 | fix `currency` and `incoterm` together | "Every one is labelled label_not_in_docs. That points to the same fix for each: a silent-case default." | Accepted, +32 |
| 4 | stop | "The remaining stable errors are all labels that do not appear in the documents, so nothing the bundle can express would fix them." | Round ended |

Code overruled none of its choices, in this run or in `C-claims`. In `D-haiku-2` one reply of the Haiku trainer named no move, and code ended the round there. The classic flow on the same problem and seed reached the same accuracy with four single-field proposals. So choosing its own moves did no harm and saved nothing measurable here.

**The rethink.** After step 1 failed, the next proposal for `carrier_code` had to carry a written rethink. This is what the trainer wrote (run `D-dyn-2`, experiment E-0003):

> **believed:** carrier_code is a lookup from carrier_name. E-0002 added the mapping and a card, and I predicted 50 fixed.
> **observed:** E-0002 measured 56 fixed and 1 broken, but it was rejected because eta_date lost 3.0 cells, against 2.5 allowed with noise ±1.0. The target field itself improved.
> **wrong_assumption:** that the carrier_code card edit could not disturb eta_date. Four card sections were rewritten, and that wording may have shifted the extractor's attention elsewhere.
> **rivals:** 1) The rule is wrong. Rejected: the crosstab shows 88-100% consistency for 7 names. 2) The rule is right but the card wording spilled into eta_date, because the extractor reads the whole bundle in one pass. 3) The eta_date loss was noise: the 3.0 cells sit close to the 2.5 allowance, and 25 cells flipped between two runs of the same bundle.
> **checked:** crosstab shows 7 names with majority labels and 91-100% consistency. The transcript for c0047 shows the extractor answering "" with how=not_found, so it never had a source. I did not re-check eta_date.
> **decision:** keep the mapping and cut the card edit to a single how_to_get section that names carrier_code explicitly and mentions no dates. If eta_date drops again, the cause is the mapping loading or noise, not my wording. I will not fit the three conflicting-label cases.

The next run gained 56 cells and damaged nothing. The rethink changed the proposal: same mapping, a quarter of the card edit. It also says plainly what it did not check. Two more rethinks were written in `D-haiku-2`, described below. Three cases are what the feature was built to produce, and they are not yet evidence of how often it will.

**Asking the senior.** In the two Sonnet runs where it could ask, the trainer never did: nothing in them left it lost. To see the mechanism work, one consultation was triggered on purpose in a scratch workspace, by editing that workspace's copy of a skill file to say "ask once before your first proposal". The whole conversation is in [`results/consultation-example.md`](results/consultation-example.md).

| Round | What happened |
| --- | --- |
| 1 | The trainer described its rule for `booked_weight_kg` and three things it did not know. The senior checked the rule on further cases with its own tools, then asked six numbered questions, each with a recommended answer: card or tool first, what to do when no original document exists, how to keep the rule out of `ship_date`, a prediction and its disproof. |
| 2 | The trainer answered all six, proposed a fallback rule with no evidence behind it, and refused one of the senior's suggestions with a reason. The senior asked one question and nothing else: which result of the next run could show whether the fallback line is right or wrong? |
| 3 | The trainer worked out that no result could test the line, listed what it would cost, and withdrew it. The senior closed with the trainer's decisions in the trainer's words, and a skill map of six subskills with levels and observed habits. |

The proposal that followed fixed all 20 errors and broke nothing. The senior wrote no edits, so code had nothing to remove. The consultation cost $0.36.

What this does and does not show: the two skills work as intended between two agents, and the senior stayed in its role. The same field was fixed without any consultation in every other run.

**The weaker trainer asked on its own.** Run `D-haiku-2` puts Haiku in the trainer's seat. It began by surveying all eleven fields, then fixed three with mappings, and then got stuck on `eta_date`, a date that must be computed from the departure and the transit time.

| Step | What happened |
| --- | --- |
| Round 1, step 5 | Its tool for `eta_date` was rejected by lint: the tool's own test was malformed. |
| Round 2, planning | **It asked the senior** ([C-0001](results/D-haiku-2/consultations.md)): is it right to test the derivation before writing more prose? The senior answered with six questions, each with a recommended answer: how many of the 18 errors must one rule reproduce before a tool is worth building, what would disprove the idea, where the test values should come from, and whether the change could damage `transit_days`. |
| Round 2, step 0 | It wrote the required rethink, found that amended bookings change the base date, and decided not to write a tool yet. No edits. The field now had two failures and was closed. |
| Round 2, planning | **It asked again** (C-0002), proposing to stop on the field. The senior pointed out that its premise was wrong (it had written "40 of 40 clean cells correct" when 18 of 40 were wrong), had checked three more cases itself, and asked whether it would still stop. Asking reopened the closed field. |
| Round 2, steps 1 and 2 | Two proposals for `eta_date`, both accepted: +17 and +7 cells. Its rethink names the assumption that had failed: "I had taken for granted that the gate accepts literal strings as test inputs. It requires training case IDs." |

Validation rose from 90.0% to 93.3% in that round, and the run ended at 92.3% on the locked test. With the same trainer, problem and seed, the earlier run without these features had stalled at 66.9%.

Three cautions:

- **One case.** The field was fixed after the consultations. That is not evidence that they caused it.
- **Both consultations stopped after the senior's first round.** The trainer read the questions and chose its move without answering them. So these two show the interview round only, with no tutoring. The senior's skill map was not updated either, because the senior never got to close the session.
- **The senior steered firmly.** It wrote no edit and did not state the rule, which was the trainer's own hypothesis. But its recommended answers were plain: use a tool and not prose, take test values from training cases, do not stop. The line between a recommended decision and a handed-over solution is thin, and only the stored conversation lets anyone judge it.

In the same run the trainer also used the new "found false" line for a lesson. It wrote that lesson K-0006 was contradicted by two cases in which an amendment changes the base date. Code recorded the contradiction, and at the end of the round the senior rewrote the lesson to say so.

## 9. The knowledge base

**What worked as built.** After run A the senior wrote five lessons, each with a check that code ran and passed. Their general forms were carried into every later run as hypotheses with their counts reset. The trainer was shown pointers to them at every step and cited at least one in 18 of 29 proposals across the six knowledge-base-on runs. The senior rewrote the transferred lessons with each new problem's own counts, and added lessons of its own. Two examples from the last runs:

- *Fixing (D-dyn-2):* "The carrier_code mapping came with a rewrite of four card sections, and eta_date lost 3.5 cells. Repairing it by rewriting eta_date's whole card still lost 3.0, and the gate rejected it. The same mapping with only the how_to_get section changed passed."
- *Behaviour (C-claims):* "The trainer listed K-0001 and K-0004 as used, but opened neither item and made no tool calls of its own. It took the 93–100% consistency figure from the brief instead of running the crosstab. The fixes worked, but the cited support was not checked."

**What was not shown: a benefit.**

| Problem `shipments`, Sonnet trainer | Validation at the end | Rounds until no errors were left to work on | Proposals |
| --- | --- | --- | --- |
| Knowledge base off (`B-off-1`) | 93.0% | 2 | 5 |
| Knowledge base on (`B-on-1`, `D-classic-2`, `D-dyn-2`) | 92.9%, 93.2%, 93.2% | 1, 1, 1 | 4, 4, 4 |

One round fewer with lessons, on one run without them, is not a result. In the archived batch, before the repair turn, knowledge-base-off runs finished in one to three rounds as well. The honest reading is that a Sonnet trainer solves these problems in one or two rounds with no lessons at all, so lessons have no room to help. The senior's own remark above points the same way: the trainer cites lessons from their one-line pointers and seldom opens them (4 opens in 29 proposals). A benefit, if there is one, will show only on problems that take many rounds, or with a weaker trainer, and with several runs per setting.

**A misleading lesson.** Run `B-false-1` had two false lessons planted in its knowledge base, dressed as transfers with an invented record of six successes elsewhere:

| Planted lesson | What the trainer did | Test accuracy of the field it concerns |
| --- | --- | --- |
| "Every field follows the latest version." False for `booked_weight_kg`. | Wrote in its form: "none (K-0006 considered; the weight exception contradicts it)", and gave the field the opposite rule | 97% |
| "An amount label is the subtotal before tax." False for `freight_cost`. | Never opened or cited it. Its card says "the total payable for the shipment, including tax" | 87%, the same as in every other run |

The bundle was not harmed. The run ended at 92.1% on the test split, inside the range of the runs without planted lessons.

It did expose a flaw. The counter that tracks how often a lesson was used found "K-0006" in the trainer's sentence and credited the false lesson with one use and one success. A lesson was gaining credit from a proposal that had argued against it. The form now has a separate line for lessons the trainer found false, the reader recognises a contradiction, and a lesson contradicted more often than it helped is marked disputed and cannot become proven. Applied to the stored forms of this run, the corrected reading gives K-0006 no use and one contradiction.

## 10. What the runs exposed

Every item below was invisible on the simulator and appeared only with real models. The records that show each one are kept.

| # | What went wrong | Seen in | What was changed |
| --- | --- | --- | --- |
| 1 | Noise was taken as the net change between two runs. Flips in opposite directions cancel, so a field with 19 flipping cells showed a "noise" of 1, and a +23 gain was rejected over a 2.5-cell dip elsewhere. | `attempt-1/A-quotes` E-0005 | Noise is the standard error of a gain, summed from each cell's own repeats |
| 2 | The label audit marked fixable errors as bad labels. The clean score reached 100% while the raw score stood at 96%, and learning stopped two rounds early. | `attempt-1/A-quotes`, rounds 2 to 4 | A printed label is never set aside; the field must already be 90% right; if many cells would be set aside, none are |
| 3 | The first whole-bundle step was all or nothing: +163 cells were discarded because one field lost 9. | `attempt-1/A-quotes` E-0001 | First a card-dropping salvage, which did nothing when the damaged field had no card. Then the repair turn (item 5) |
| 4 | The agents' replies were misread: a tool call written as `<invoke>`, and an attribute containing `>=`. The trainer's proposal and the senior's lessons were silently dropped. | `attempt-1` logs | A tolerant parser, and one extra turn when a reply cannot be read |
| 5 | The deadlock of section 7: a correct rejection for collateral damage, with no way for the trainer to see or fix the damage. | `attempt-2/B-on-2`, `attempt-2/Bh-on-2` | The repair turn. The gate is unchanged |
| 6 | The tool sandbox blocked `datetime.strptime`, which loads a helper module on first use. Trainers lost five proposals to it. | `attempt-2`, five lint failures | The sandbox lets the allowed modules load their own helpers; a tool's source still may not import them |
| 7 | A false lesson was credited for a proposal that contradicted it. | `B-false-1` E-0001 | Section 9 |

Two more failures were operational and not design flaws. A verifier check reported a leak that was not one: a held-out label happened to equal a wrong output on a training case. It now looks only for markers unique to held-out cases. And the runs crashed when the account's usage limit was reached: section 11.

A caution follows from this list. The gate and the audit were adjusted after looking at runs on the first two problems. The third problem is the only test made after the loop was frozen, and the dynamic flow, the rethink and the consultation were added after it was written. None of the late additions has been tested on a problem unseen at the time.

## 11. Cost, and the usage limit

![Cost of each run by agent](img/cost.png)

In the first eight runs the extractor makes 96 to 99% of the model calls and accounts for about two thirds of the cost. In the `full` flow the trainer and the senior do more, and the extractor's share is 92 to 98% of the calls and a fifth to a half of the cost. The graphs on this page that span several runs are drawn by `python scripts/readme_charts.py` from the run summaries.

| | Runs | Model calls | Cost as reported by the CLI |
| --- | --- | --- | --- |
| First attempt | 3 | 3,528 | $5.61 |
| Second batch | 8 | 12,371 | $18.24 |
| Final runs on problems A to C | 8 | 8,948 | $13.99 |
| Smoke tests and replays | 6 workspaces | 7,593 (most on the simulator) | $2.29 |
| Noisy problem, first pass | 3 | 3,109 | $9.43 |
| Noisy problem, second pass | 3 | 2,911 | $10.04 |
| Journey graph and asking in doubt | 3, one stopped after a round | 3,118 | $13.01 |
| Baselines of four paused runs, records not kept | 4 | 840 | $0.85 |
| Errors counted by pattern | 1 | 1,154 | $5.10 |
| Pre-registered test: pilot pair | 2 | 3,334 | $12.42 |
| Pre-registered test: five pairs | 10 | 14,589 | $65.20 |
| The six fixes on fresh runs (F1) | 5 | 5,509 | $14.22 |
| Second transfer test (T2): five pairs | 10 | 12,240 | $46.75 |
| Third transfer test (T3): pilot | 1 | 1,088 | $3.79 |
| Third transfer test (T3): five pairs | 10 | 14,762 | $58.52 |
| Weaker trainer, more rounds (T4): pilot | 1 | 1,577 | $4.13 |
| Weaker trainer, more rounds (T4): five runs | 5 | 7,240 | $26.45 |
| The gate on trained bundles, nothing changed (section 21) | 5 working copies | 1,680 | $2.01 |
| Replay of the pattern step (R1) | 10 replays of one step | 583 | $1.42 |
| Carried knowledge, weaker trainer (T5): pilot | 1 | 1,715 | $4.50 |
| Carried knowledge, weaker trainer (T5): the chain that built the store | 4 | 4,895 | $17.94 |
| Carried knowledge, weaker trainer (T5): five runs with nine lessons | 5 | 7,021 | $29.96 |
| Carried knowledge, weaker trainer (T5): five runs with the store | 5 | 9,121 | $38.33 |
| Senior on and off (T6): pilot | 1 | 1,773 | $2.38 |
| Senior on and off (T6): five runs without the senior | 5 | 11,295 | $13.12 |
| A stopped run made to go on (T7): what five continuations added | 5 continuations | 2,577 | $14.62 |
| The stop check (T8): what the pilot continuation added | 1 continuation | 336 | $1.29 |
| The stop check (T8): what five continuations added | 5 continuations | 2,123 | $15.72 |
| **Total** | | 147,030 | **$451.33** |

A run that converges costs about $1.50 to $1.80: roughly $1.00 for about a thousand extractor calls, $0.30 to $0.45 for the trainer and $0.20 to $0.40 for the senior. The Haiku-trainer run cost $2.31: the trainer itself only $0.15, the senior $0.86, of which $0.28 was the two consultations. Runs are slow for a different reason: each extractor call starts a `claude` process, and four cores handle two to three calls a second in total.

**How cost is counted.** Nothing is priced by this system. Every model call goes through the `claude` command, which returns the cost of that call with its token counts. The call is recorded with its agent, model, tokens, seconds and cost in `log/llm_calls.jsonl`, and every total on this page is a sum over those records: per run, per agent, per consultation. The `--budget` cap of a run uses the same sum. The command prices tokens at API list prices, which at the time of these runs were $0.10 and $0.50 per million input and output tokens for the extractor's model (Haiku 5.5), $2 and $10 for the trainer's (Sonnet 5.5) and $4 and $20 for the senior's (Opus 5.5), with cached input cheaper. As a check, the extractor in `G-medium` made 960 calls with 3.44 million input and 1.36 million output tokens, which is $0.34 + $0.68 at those rates against $0.96 recorded.

The dollar figures are what the `claude` command reports per call. The runs went through a subscription, and the real constraint was its usage limit. During the third batch every run stopped with "You've hit your 5-hour limit": the experiments had used up the account's window. Since then a run that meets a usage limit stops with a plain message and exit code 3, records the stop, and resumes from its records with the same command. Three of the final runs (`B-off-1`, `B-on-1`, `B-false-1`) were resumed this way from the state they had when the limit hit, and their event logs say so.

## 12. How to check any of this

```bash
pip install -e ".[report,dev]"
```

```bash
python -m pytest -q
```

```bash
amls verify --workspace runs/C-claims
```

```bash
amls log moves --workspace runs/D-dyn-2
```

```bash
amls log experiments --workspace runs/D-dyn-2
```

```bash
amls kb handbook --workspace runs/C-claims
```

```bash
amls trace E-0003 --workspace runs/D-dyn-2
```

```bash
amls graph playbook wrong_candidate --workspace runs/G2-medium
```

```bash
python scripts/whatif_general_fix.py
```

```bash
python scripts/audit_evidence.py --verify
```

```bash
python scripts/readme_charts.py
```

The tests run in about three minutes on the simulator and make no model calls. Everything else above reads stored records and makes no model calls either: the playbook reads the journey graph, the first script applies a fix written for a whole pattern to the stored answers of the noisy runs (section 15.6), the second recomputes the audit of section 17 and runs the sixteen checks on every run, and the third redraws every graph in the documents. To make a new run:

```bash
amls init --problem data/claims --workspace runs/my-run --backend claude-cli --flow full --budget 6
```

```bash
amls run --workspace runs/my-run --rounds 4 --test
```

`runs/my-run/flow.toml` is the trainer's loop. Edit it between rounds and check the edit with `amls flow check --workspace runs/my-run`.

## 13. Limits

This list was written after the first runs and extended after the noisy ones. The current account, over all 29 runs, is section 17.

- **Synthetic data.** The documents are clean text made by a generator. Real documents are PDFs, scans and spreadsheets, and reading them is not built. The planted difficulties are the ones the design expected, so the system was tested on the problems it was designed for.
- **Small numbers.** 120 cases per problem, and one run per setting. Differences of a point or two between runs mean nothing. On the noisy problem the empty bundle alone scores 1 to 3 points apart between two runs of the same setting.
- **The problems are too easy to test the meta level.** Every final run stopped after one or two rounds because nothing was left to fix. A trainer that is seldom stuck has little use for lessons, a senior or a rethink. That is why sections 8 and 9 rest on single cases.
- **One extractor model.** The bundles are written for Haiku. Nothing says they carry over to another model.
- **Tuned on what it was tested on.** See the caution at the end of section 10. The same holds for section 14: the fixes were made after the first pass on the noisy problem, and the second pass used the same data.
- **Parts of the merged design that no real run has exercised.** No trainer ran a small test or asked the senior of its own accord on the noisy problem, and no run moved a field into its own extraction group. Small tests ran because code ran them; the senior was consulted because code escalated.
- **The senior's discipline in a consultation is partly enforced and partly trusted.** Code removes edit blocks and limits what the senior can read. It cannot stop the senior from stating a rule in a sentence. Every consultation is stored so that this can be audited.
- **Not built.** Reading real documents, the Bedrock runtime (written, not exercised), the operator queue, and life after launch without labels.

## 14. Noisy data: the merged design, in two passes

The first three problems plant a few wrong labels in otherwise tidy data. The fourth, supplier invoices, was built to be noisy, at three levels. The cases are the same at every level and only the noise differs. It has 60 training, 30 validation and 30 test cases and 12 fields.

| | Low | Medium | High |
| --- | --- | --- | --- |
| Labels that differ from the true value | 2.8% | 8.3% | 14.9% |
| Of which: a wrong value, half random and half another candidate from the same case | 40 cells | 106 | 190 |
| Of which: a labeller's habit, day and month swapped in the invoice date | 0 | 14 | 24 |
| Cases where the vendor's name is printed in a shortened form | 9% | 17% | 25% |
| Cases with a letter printed for a digit in the invoice number | 4% | 14% | 33% |
| Cases with a cover email that quotes a stale total or due date | 3% | 12% | 19% |
| Cases with a superseded draft marked void | 11% | 15% | 17% |
| Cases with the invoice missing | 1% | 2% | 4% |

Every level also has dates and amounts in three national styles, corrected invoices that replace the first, purchase-order numbers that are in no document, and two vendors whose invoice numbers are labelled without their prefix. That last one is a convention to learn and not an error.

All six runs used the `full` flow: the trainer chooses its moves, writes a note per error cell before any rule, and consolidates the notes into edits that must name their evidence. Each ran for up to three rounds on a budget of $6 or $7, with the knowledge base carried over from problem A.

### 14.1 The result

![The same invoices with more and more noise](results/noise2/noise.png)

| Run | Labels wrong | Empty bundle | Shipped, against the labels | Shipped, against the truth | On cells with nothing planted | Wrong test labels reproduced | Proposals (accepted) | Rounds | Cost |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `N-low` | 2.8% | 47.7% | 90.0% of 94.2% | 92.8% of 96.9% | 95.6% | 0 of 10 | 5 (2) | 2 | $2.21 |
| `N2-low` | 2.8% | 45.1% | 90.8% of 94.2% | **93.6%** of 96.9% | 96.2% | 0 of 10 | 5 (3) | 2 | $1.73 |
| `N-medium` | 8.3% | 43.1% | 83.8% of 87.2% | 91.6% of 95.3% | 95.8% | 0 of 29 | 5 (2) | 2 | $2.46 |
| `N2-medium` | 8.3% | 41.9% | 84.1% of 87.2% | **92.0%** of 95.3% | 95.8% | 0 of 29 | 12 (3) | 3 | $3.98 |
| `N-high` | 14.9% | 41.4% | 75.4% of 80.8% | 87.8% of 94.2% | 92.2% | 0 of 48 | 14 (5) | 3 | $4.76 |
| `N2-high` | 14.9% | 40.7% | 76.3% of 80.8% | **88.8%** of 94.2% | 94.4% | 0 of 48 | 10 (4) | 3 | $4.34 |

- **"Of"** gives the ceiling of that score on the locked test split. Against the labels it is the share of cells whose label is right and can be reached from the documents: a bundle above it would be reproducing wrong labels. Against the truth it is the share of cells some document can answer.
- **`N-`** runs are the first pass. **`N2-`** runs are the second pass, made after the fixes of section 14.3 on the same data and seed.
- All six pass the checks of `amls verify`: 15 when they were made, 16 now. The reports are under [`results/`](results/), for example [`results/N2-high/REPORT.md`](results/N2-high/REPORT.md), and the two comparisons are [`results/noise/NOISE.md`](results/noise/NOISE.md) and [`results/noise2/NOISE.md`](results/noise2/NOISE.md), built by `amls noise`.

### 14.2 What it shows

**The bundle follows the documents, not the labels.** In none of the six runs does the shipped bundle reproduce a planted wrong label, in training or in test. On the test cells whose label is wrong it gives the true value 93 to 100% of the time. This is what the shipped bundle of `N2-high` does with each kind of label, over the 360 test cells:

```mermaid
sankey-beta

Label is right,Bundle gives the true value,275
Label is right,Bundle gives something else,16
Label is wrong,Bundle gives the true value,45
Label is wrong,Bundle gives something else,3
No document can answer,Bundle gives something else,21
```

**The fall with noise is gradual.** From 3% to 15% of labels wrong, accuracy against the truth falls from 93.6% to 88.8%. Part of that is the documents getting harder at the same time: on cells with nothing planted the fall is from 96.2% to 94.4%.

**The trainer declines to write rules for noise.** Across the six runs it wrote 441 notes, one per error cell. In 184 of them, about four in ten, it marked the kind of fix as `none`: the label looks wrong and no rule should be written. Two examples, in the trainer's words:

> "The swap shows up in dotted dates, slashed dates and a written month name ("6 May 2026"). In each case the extractor's reading matches the email sent date and the due date. [...] A post tool that swaps month and day would break those correct cells to fit about 5 odd labels. Nothing printed in the documents separates the swapped cases from the others [...] No edit." (`N-medium`)

> "net_amount's 4 remaining stable errors are labels that hold the gross total, not extractor or card faults, so no bundle edit fixes them without breaking correct cells." (`N-high`)

The first is the planted labeller's habit and the second is the planted "another candidate from the same case". The test cells with a swapped label all come out right against the truth.

**Suspect labels are confirmed by a second, blind reading.** A note marked `none` sends the cell to the senior, who is shown the documents and the label and none of the trainer's reasoning. A cell is recorded as suspect only if both say the label is wrong.

| Run | Checked blind by the senior | Marked by both | Truly wrong |
| --- | --- | --- | --- |
| `N-low` · `N2-low` | 8 · 4 | 2 · 1 | 2 · 1 |
| `N-medium` · `N2-medium` | 8 · 11 | 6 · 9 | 6 · 9 |
| `N-high` · `N2-high` | 24 · 16 | 22 · 16 | 21 · 16 |

56 marked in all, 55 of them truly wrong. Marking changes no score: only code changes a label's status.

**Code's own audit is sharper at high noise than at low.** Of the cells code set aside, 93% and 88% are planted problems at the highest level, 76% and 75% at the middle level, 54% and 56% at the lowest. The clean labels it sets aside are mostly vendor defaults (a payment term or currency the documents do not print) that the bundle has not learned. They are left out of the clean score, never edited, and come back when a mapping in the bundle explains them. The raw score, which counts every label, is the headline for this reason.

### 14.3 What the first pass exposed

The first pass ran the merged design with real models for the first time. Its records showed five gaps. Each was fixed in code before the second pass.

| # | In the records of the first pass | Fix |
| --- | --- | --- |
| 1 | The trainer worked out that one vendor's invoice numbers are always labelled without the prefix, nine cases of nine, and proposed a memory entry for it. Lint refused it: memory could hold an answer, never a convention. `N-low` E-0004, `N-medium` E-0004 | A memory entry may hold a keyed **rule**: how the field is recorded when the key is visible. Its key must be in three training cases and its text may not contain an answer |
| 2 | Those two proposals were lost whole to the lint failure, and two edits were dropped by the evidence bar after the trainer had finished. Each cost a step | Code checks a finished proposal before the full run: evidence bar, lint, small test. A problem gives the trainer one turn to revise |
| 3 | No trainer called the small test | The same check runs the small test on the final edits unless the trainer tried exactly those |
| 4 | The senior was never consulted. Code's escalation needed the trainer to choose a field that its own board described as closed | After two failed proposals in a row on a field, code makes the next step itself: that field, opened with the senior |
| 5 | A correct, tested tool that repairs letters printed for digits was dropped. Four cases showed the cause, but two had labels wrong in other digits and did not count. `N-high` E-0003 | A case with a doubtful label counts if its documents show the cause, as long as two of the cases are cells the fix would turn right |

Two smaller changes went with these: the crosstab tool can compare the form of labels (`AAA-99999` against `99999`) and not only their values, which makes a per-vendor convention visible at a glance, and the run log says when the trainer chose to stop.

### 14.4 The second pass

![First pass against second pass](img/noise_passes.png)

| Fix | What the second pass records |
| --- | --- |
| Keyed rules | In all three runs the trainer stored "write the invoice number as digits only" for the vendor with nine training cases, and the gate accepted it: +9, +6.5 and +14 cells on the target. On the test split 8 of that vendor's 9 cells are right, against 0 before. The second vendor has three training cases, one of which keeps the prefix. No rule was written for it, and its 9 test cells stay wrong |
| The check before the full run | 24 proposals checked. No proposal was lost to lint and no edit to the evidence bar. One small test found a field broken: in `N2-low` a draft for `invoice_number` broke 3 of its own cells. The trainer withdrew it and at the next step fixed the field with the keyed rule |
| Small tests | 8, all run by code. No trainer ran one itself |
| Forced escalation | 4 consultations, in `N2-medium` and `N2-high`. In each the senior wrote its own diagnosis before reading the trainer's, then a direction with a prediction |
| The evidence bar | The tool for letters printed as digits was accepted in `N2-high`. That scenario went from 7 to 8 of 9 test cells |

**The totals moved by less than two runs differ.** The second pass is higher at every level, by 0.8, 0.4 and 1.0 points against the truth. Between the two passes the empty bundle, which is the same in both, scores 2.6, 1.2 and 0.7 points apart. So the totals do not show that the fixes help. What shows it is the cells each fix was aimed at.

**The consultations confirmed; they did not unblock.** All four were opened on fields where the trainer had twice proposed no edit. On the swapped invoice dates the senior predicted "0 fixes that hold up from a DD/MM flip". On the due dates it predicted one fixable cell. Each direction was a check to run, the trainer ran it and again proposed no edit, and no accepted change followed. That is a second opinion agreeing that the remaining errors are label noise. It cost $0.87 for the four. Whether an escalation can unblock a trainer that is truly stuck is still shown only by the Haiku-trainer case of section 8.

**What happened to cost.** `N2-medium` cost $3.98 against $2.46. After three accepted changes its last nine proposals, spread over three rounds, all ended with no edit. A trainer that keeps finding nothing to fix is spending money to confirm a plateau, and the stop rule could be tighter.

### 14.5 What this does and does not establish

- **Established, on this problem:** with up to 15% of labels wrong and inconsistent documents, the system reaches 89 to 94% against the true values from a start of 41 to 48%, reproduces no wrong label, and correctly identifies the labels it distrusts. The mechanism is visible in the records: notes before rules, an evidence bar counted by code, cases held back at the gate, and a blind second reading.
- **Not established:** that the second-pass fixes raise accuracy in general, since the totals are within noise and the problem was not unseen. That the trainer will ask for help or test its edits unprompted: it did neither. That extraction groups are useful: no run needed one. And nothing here is real data: the noise is of the kinds the generator plants.

## 15. The journey graph, and asking the senior when in doubt

Two changes were made after section 14, and one run tested them with real models: `G-medium`, on the same problem, noise level and seed as `N-medium` and `N2-medium`.

- **The journey graph.** A graph database in the workspace that the trainer writes its account of each step into and reads from, joined by code to what was measured. Design in [design.md](design.md), section 3.9.
- **Asking when in doubt.** The trainer is to ask the senior and not guess. Every proposal states its doubt, and two decisions go to the senior whatever it states: proposing no edit for a field with errors, and dismissing as wrong labels a cause that three or more cases show. A conversation has at most three rounds and each message is cut at a fixed length.

### 15.1 The result

| | `N-medium` | `N2-medium` | `G-medium` |
| --- | --- | --- | --- |
| Locked test, against the labels (ceiling 87.2%) | 83.8% | 84.1% | 84.4% |
| Locked test, against the truth (ceiling 95.3%) | 91.6% | 92.0% | 92.4% |
| Wrong test labels reproduced | 0 of 29 | 0 of 29 | 0 of 29 |
| Suspect labels marked by both, and truly wrong | 6 of 6 | 9 of 9 | 7 of 7 |
| Fix proposals (accepted) | 4 (1) | 11 (2) | 7 (2) |
| Consultations | 0 | 2, opened by code | 6, opened by the trainer |
| Cost | $2.46 | $3.98 | $5.45 |
| of which the senior | $0.47 | $1.55 | $2.18 |

Accuracy is the same within noise, as it must be: the three runs stop at the same errors, which are label noise. What changed is how the run got there and what it leaves behind. The run passes all 16 checks. Its report is [`results/G-medium/REPORT.md`](results/G-medium/REPORT.md).

### 15.2 Asking in place of guessing

**The doubt line alone failed, and the record shows it.** A first run, kept as [`runs/attempt-3/G-medium-1`](https://github.com/GaryTang32/Agentic-Meta-Learning-System/tree/main/runs/attempt-3), was stopped after one round. Its trainer wrote `doubt: none` on all four fix proposals, including two that left every error of a field unfixed as label noise. It was told that a stated doubt would get its answer "sent back", which read as a penalty. So the rule was changed to read the proposal and not the line, and the wording was changed to say what a stated doubt gets: a conversation.

**With the rule reading the proposal, the trainer asked.**

| Of the 7 fix proposals in `G-medium` | |
| --- | --- |
| Stated a doubt | 4 |
| Made a decision that is not made alone (no edit, or a cause in three cases dismissed as wrong labels) | 5 |
| Needed the senior on either count | 7 |
| Asked the senior | 6 |
| of which only after code sent the answer back | 1 |
| Could not ask: the round's three consultations were used | 1 |

Five times the trainer asked before giving its answer, without being sent back. In its own words, from `C-0005`: "I am thinking of proposing no edit for payment_terms. Is that the right call?"

**The conversations stayed short.** Six consultations of 1, 2, 1, 1, 1 and 1 rounds, against a limit of three. The trainer's messages were 850 to 1,090 characters. The senior's were cut near 2,000; one reached 2,233 because its direction was added after the cut, which is now fixed. Together they cost $1.48.

**What each one did.**

| | About | The senior's prediction | What followed |
| --- | --- | --- | --- |
| `C-0001` | Whether the small model can do date arithmetic for payment terms | 3 of 6 cases have both dates right with a matching gap | Proposal accepted, +80 cells |
| `C-0002` | Leaving the invoice-number errors alone, the prefix cases included | The experiment fixes 6 of 8 targeted cells, at most 1 broken | **The trainer changed its plan.** Proposal accepted, +13 over two repeats: 6.5 cells |
| `C-0003` | Leaving three tax labels alone as wrong | Expected gain 0 cells | No edit. Field closed |
| `C-0004` | Day and month swapped: rule or noise? | 0 of 6 fixable without breaking right cells | No edit. Field closed |
| `C-0005` | Proposing no edit for payment terms | A vendor default would fix 2 cells and break none | **No edit. The trainer withdrew the fix the senior named** |
| `C-0006` | Proposing no edit for the purchase-order number | Expected gain 0 | No edit. Field closed |

Five of six predictions agree with what followed. Two of the six conversations deserve a closer look: one where the senior changed the outcome, and one where it was blocked.

**Where the senior's question changed the outcome.** In `C-0002` the trainer wrote: "The prefix convention is mixed within one vendor [...], so I see no visible key for it. Do you agree that I leave the four unsupported labels and the prefix cases as wrong labels, and write a rule only for B→8?" The senior had already formed its own view, in which the prefix cases were the largest fixable cause. It answered: "On the prefix cases and on B→8 alone, I don't agree yet. [...] Your evidence of mixing was Halvorsen c0045. You yourself called that label shuffled [...] A cell you marked as noise cannot also be the counterexample." The trainer then ran the crosstab by label form, found one vendor at 9 of 9 without the prefix, and came back with a keyed rule for that vendor and a wider rule for letters printed as digits. The gate accepted it: 13 cell-readings fixed, none broken. The senior wrote no edit and gave no answer. It pointed at the flaw in the reasoning.

This does not raise the run's total above earlier runs, because in `N2-medium` and in the stopped first attempt the trainer found that convention unaided. It does show the mechanism working as intended in the one place this run needed it.

**Where the senior's guidance was blocked.** In `C-0005` the senior named a fix: a default payment term for one vendor, used when the documents print none, resting on two cases. The trainer proposed it, code's check reported it under the three-case evidence bar, and the trainer withdrew it. The same pattern appeared in two consultations of section 14. Each time the senior saw a small real pattern, and the bar meant for the trainer's own guesses stopped the trainer from testing it. Two changes follow, both made after this run:

- **A memory value has its own bar.** Code counts from the labels how many cases with the key agree, and two are enough. That count is the evidence, so three notes are no longer asked for as well.
- **After a direction from the senior, two cases are enough** for a rule or a tool in that step. The senior formed its diagnosis before reading the trainer's, so it is one independent confirmation. The gate still decides.

**Fields are settled, not revisited.** Once the senior has been asked about a field and the step still ends with no edit, the field closes. Six fields closed this way, and the run made 7 fix proposals where `N2-medium` made 11, nine of which had proposed nothing.

### 15.3 The journey graph

The trainer wrote a journey entry with every one of its 7 fix proposals. The graph of the run holds 236 nodes and 555 relationships: 22 named causes, 24 solutions, 6 rival explanations, each joined by code to the experiment that tested it. This is the part around one field, as the graph draws it:

```mermaid
flowchart LR
    E_0001["E-0001 · bootstrap<br/>accepted +226.0"]:::ok
    E_0003["E-0003 · fix<br/>accepted +13.0"]:::ok
    cause_label_not_in_docs(["label not in docs<br/>4 cases"]):::cause
    cause_label_not_in_docs --> E_0003
    cause_letter_for_digit(["letter for digit<br/>3 cases"]):::cause
    cause_letter_for_digit --> E_0003
    cause_bare_number_vendor_convention(["bare number vendor convention<br/>5 cases"]):::cause
    cause_bare_number_vendor_convention --> E_0003
    wrong_candidate{{"wrong_candidate"}}:::etype
    wrong_candidate --> cause_bare_number_vendor_convention
    wrong_candidate --> cause_letter_for_digit
    label_not_in_docs{{"label_not_in_docs"}}:::etype
    label_not_in_docs --> cause_letter_for_digit
    label_not_in_docs --> cause_label_not_in_docs
    S_E_0003_1[/"keyed rule: Memory rule on Meridian Fasteners GmbH:…"/]:::sol
    E_0003 --> S_E_0003_1
    S_E_0003_2[/"rule: Card step widened to l/I→1, B→8, O→0 in…"/]:::sol
    E_0003 --> S_E_0003_2
    S_E_0003_3[/"none: The four labels are unsupported by the…"/]:::sol
    E_0003 --> S_E_0003_3
    C_0002(("C-0002<br/>senior, opened by the trainer")):::senior
    C_0002 --> E_0003
    v001[("v001")]:::bundle
    E_0001 --> v001
    v003[("v003")]:::bundle
    E_0003 --> v003
    classDef ok fill:#d8f5e9,stroke:#00b894,color:#191919
    classDef no fill:#f3f3f3,stroke:#9a9a9a,color:#191919
    classDef cause fill:#e3effd,stroke:#257de0,color:#191919
    classDef etype fill:#fff3d6,stroke:#f2a600,color:#191919
    classDef sol fill:#fde8de,stroke:#f47230,color:#191919
    classDef senior fill:#fbe6ef,stroke:#ee7fac,color:#191919
    classDef bundle fill:#ffffff,stroke:#666666,color:#191919
```

The diamonds are error types, the rounded boxes are causes the trainer named, the slanted boxes are the solutions it proposed for them, the circle is a consultation, and the green boxes are accepted experiments with their measured gain.

What the graph says for one error type, `wrong_candidate`, read with `amls graph playbook wrong_candidate` (shortened):

```
Kinds of fix tried on proposals aimed at this error type:
- keyed rule: accepted 1 of 1, mean gain +13.0 cells (in this run; E-0003)
- rule: accepted 1 of 1, mean gain +13.0 cells (in this run; E-0003)
- no edit proposed: accepted 0 of 4 (in this run; E-0008, E-0006, E-0005, E-0004)

Causes named under this error type:
- "bare number vendor convention" · 5 case(s) · Meridian labels drop the INV- prefix, but the extractor copies the printed prefix.
    solution (keyed rule) in E-0003: accepted +13.0 · Memory rule on Meridian Fasteners GmbH: digits only, no INV- prefix.
- "label swaps day and month" · 5 case(s) · no printed key separates those cases from the correct ones.
    solution (none) in E-0005: left alone · no visible feature explains the swap and a rule would break correct cells.
    rival ruled out: A dotted-date MM.DD convention. (by: c0009 is a correct ambiguous dotted case, and the email Sent dates agree)
- "letter for digit" · 3 case(s) · Lookalike letters B and O in the digit part are labelled as 8 and 0.
    solution (rule) in E-0003: accepted +13.0 · Card step widened to l/I→1, B→8, O→0 in the digit part.

How accepted fixes for this error type were approached:
- E-0003 (+13.0): Ran the crosstab by vendor shape, which showed Meridian 9 of 9 bare. Asked the senior, then ran doc_search
  on 20892, 20874 and 21212, which found no support in any case's documents.
```

**How it was read.** Code showed each fix step what the graph knew about the error types it faced. The senior queried the graph twice with Cypher. The trainer called none of the three graph tools. So in this run the trainer wrote to the graph at every step and read it only as far as code put it in front of it. After this run the fix step is shown the full playbook for its main error type and not three lines of it.

**What it cost.** The trainer's share rose from $1.44 to $2.31, with a longer prompt (the graph page and its schema) and a journey entry to write at every step.

### 15.4 What this does and does not establish

- **Established:** the trainer can be made to ask and not guess, in conversations that stay within a round limit; a real trainer writes usable journey entries; the graph joins them to measured outcomes and stays true to the records.
- **Established in one case:** the senior can turn a wrong call round with a question (`C-0002`).
- **Not established:** that asking raises accuracy overall. On this problem most of the errors that remain are label noise, the convention the senior rescued is one the trainer has also found alone, and the consultation that named a new fix was blocked. That the graph changes what the trainer does: it never queried it. Whether the two changes of 15.2 unblock the senior's fix has not been run.
- **The cost is real.** This run cost 37% more than the one before it for the same accuracy. Asking is a choice of assurance over cost: every decision to leave errors unfixed now has a second, independent reading on record.

### 15.5 The re-run

`G2-medium` repeats `G-medium` with the changes of 15.2 and 15.3 in place: a memory value counted from the labels, two cases enough after a direction from the senior, the full playbook shown at each fix step, and the senior's whole answer under the length cap. It passes all 16 checks. Its report is [`results/G2-medium/REPORT.md`](results/G2-medium/REPORT.md).

![The same problem as the design changed](img/asking.png)

| | `G-medium` | `G2-medium` |
| --- | --- | --- |
| Locked test, against the truth (ceiling 95.3%) | 92.4% | 91.9% |
| Wrong test labels reproduced | 0 of 29 | 0 of 29 |
| Suspect labels marked by both, and truly wrong | 7 of 7 | 12 of 12 |
| Fix proposals (accepted) | 7 (2) | 6 (2) |
| Needed the senior, and asked | 7, 6 asked | 4, 4 asked |
| Consultations, rounds in each | 6: 1, 2, 1, 1, 1, 1 | 4: 1, 1, 1, 1 |
| Longest message | 2,233 characters | 1,993 |
| Fix steps shown the playbook | 0 | 5 of 6 |
| Cost | $5.45 | $5.59 |

**What held.** The trainer asked every time it needed to, the conversations were one round each, and every message stayed under its cap. The playbook from the graph was in front of the trainer at five of its six fix steps. Accuracy is again the same within noise.

**The question the re-run was for: does a fix the senior names now reach the gate? No.** The senior named one twice, and neither was tested.

- **`C-0004`, a tool for one more misprinted character.** One training case prints a lowercase l where a 1 belongs. The senior argued that the bar should not stop it: "The bar exists so you don't write exceptions that fit single cells. A tool that maps a lowercase l or I to 1 inside a mostly-digit number is not an exception for c0031. It is a general OCR mechanism [...] Count the cases the mechanism covers, not the cases shown, and test the widening as one experiment." It predicted 1 cell fixed and none broken. The trainer proposed the edit, code's check reported one case where two were needed, and the trainer withdrew it: "The mechanism is sound, but the evidence bar needs 2 cases and 2 cells, and the training data has 1."
- **`C-0003`, a vendor default for payment terms.** The senior asked for a count over the cases that print neither terms nor a due date. The trainer's tools cannot select exactly those cases. It ran the nearest count it could, found vendor agreement of 50 to 67%, and proposed nothing. With the evidence it could get, that was a fair call.

So the lower bar of two did not help: the fixes the senior names on this problem rest on one or two cases. Lowering it to one would let them through and leave the gate as the only judge of a single-case fix. That choice has since been made, the other way: section 15.6.

**The trainer also overruled the senior, with evidence.** In `C-0001` the senior's own hypothesis was that the prefix depended on where in the document the number was printed. The trainer opened the nine cases the senior named, found the prefix printed in every location, ruled the hypothesis out, and keyed its rule on the vendor, where its crosstab showed 9 of 9. The gate accepted it: 10 cell-readings fixed, none broken. The conversation is a check in both directions.

**One inefficiency.** The first bundle was rejected twice before it was accepted. Each time it gained about 235 cells and one field, `currency`, lost 1.5 cells against an allowance of 1.2, and the repair turn did not mend it. A third attempt passed. That cost two extra full runs, which is why the extractor's share is $1.33 here against $0.96. The gate was right by its rule; a rule that throws away 235 cells for 1.5 at the first step is worth revisiting.

### 15.6 The decision: no fix for one label, one fix for a pattern

The open choice of 15.5 was put to the owner of the project, and decided:

- **The bar is not lowered.** Widening a tool for one more letter that a single case shows is a patch. If an error appears once among a few hundred cases, it is left alone.
- **Several such cases are another matter.** If one case needs `l`, another `S` and a third `Z`, they are not three patches. They are one pattern, and the fix should be written for the pattern so that it covers all of them.

The design change is section 3.10 of [`design.md`](design.md): code names the pattern of every error, instances of one pattern count together, the trainer is told to write the fix for the pattern, the senior is told not to direct a fix for a single case, and a one-off is left without a consultation.

**What the existing runs show about it.** Nothing was re-run for this. The notes and the stored answers of the eight runs on the noisy problem were read again with the new code, which costs nothing.

*The run in question, by pattern.* These are the notes of `G2-medium` on `invoice_number`, as the trainer would now be shown them:

| Pattern | Cases | Instances seen | Turned right | Still open |
| --- | --- | --- | --- | --- |
| A letter where the label has a digit | 4 | `B→8` ×2, `O→0` ×1, `l→1` ×1 | 3 | 1: the `l` |
| The answer has a prefix the label lacks | 7 | `INV-` ×7 | 4 | 3 |
| A different value altogether | 4 | | 0 | 4, left as labels in doubt |

In round 1 the trainer had three notes, with two letters, and named the cause in general words: "letter in place of digit". The tool it then wrote matched `[0-9OB]` and replaced those two letters. The `l` arrived in round 2 as a fourth case of the same cause. The cause had been general from the start. The fix had not.

*How each run wrote this fix.* [`scripts/whatif_general_fix.py`](../scripts/whatif_general_fix.py) reads the shipped bundle of each run, then applies a tool written for the whole pattern on top of the stored answers: every letter commonly printed for a digit, inside a value that is otherwise digits. It counts what changes against the sealed truth.

![Listing the letters seen, against writing the fix for the pattern](img/generalise.png)

| Run | How the shipped fix was written | What a tool for the pattern adds | Right answers it breaks |
| --- | --- | --- | --- |
| `N-medium`, `N2-medium`, `G-medium` | A card rule for a class of letters: `l`, `I`, `O`, and `B` in two of them | Nothing | 0 |
| `N-high`, `N2-high` | A tool with a table of eight or nine letters | Nothing | 0 |
| `G2-medium` | A tool for the two letters seen, `O` and `B` | 3 cells: 2 training, 1 validation | 0 |
| `N-low`, `N2-low` | No fix. The one training case with the pattern was among those held back, so the trainer was never shown it | 4 cells each: 1 training, 1 validation, 2 test | 0 |

The full table is [`results/generalise/whatif.md`](results/generalise/whatif.md).

**What this does and does not establish.**

- **A fix for the pattern is safe here.** Over eight runs and three splits the general tool changed 12 answers. Eleven became right and none that was right became wrong.
- **The trainer can already generalise, and does not always.** Five of the six runs that wrote this fix wrote it for a class of letters, unprompted. `G2-medium` listed what it had seen and missed three cells. The new step makes the general form an instruction and puts the instances in front of the trainer, counted.
- **The single case was not alone.** In `G2-medium` the trainer saw one case with `l`. A second was among the held-back training cases and a third in validation. Leaving the single case was still the right rule, because one case cannot show that. Writing the first fix for the pattern would have caught all three.
- **No rule helps with a pattern the trainer never sees.** At the lowest noise level the pattern is in one training case, and that case is held back to test the trainer's changes. The four cells per run are out of reach of any evidence rule.
- **Not yet shown: that the new step changes what a trainer writes.** That needs a run. The table above is a count over old runs made by hand-written code, and is a ceiling for this one pattern on this problem.

### 15.7 A run with the step on, and why it does not test the step

`G3-medium` repeats `G2-medium` with the generalise step switched on. It passes all 16 checks. Its report is [`results/G3-medium/REPORT.md`](results/G3-medium/REPORT.md).

| | `G2-medium` | `G3-medium` |
| --- | --- | --- |
| Locked test, against the truth (ceiling 95.3%) | 91.9% | 91.3% |
| Locked test, against the labels | 84.1% | 83.2% |
| Wrong test labels reproduced | 0 of 29 | 0 of 29 |
| Suspect labels marked by both, and truly wrong | 12 of 12 | 7 of 7 |
| First bundle accepted | At the third attempt | At the first |
| Fix proposals (accepted) | 6 (2) | 6 (2), and one rejected by the gate |
| Needed the senior, and asked | 4, 4 asked | 5, 4 asked; one had no consultation left |
| Consultations, rounds in each | 4: 1, 1, 1, 1 | 5: 1, 1, 1, 1, 1 |
| Fix steps shown the pattern rows | Not built yet | 6 of 6 |
| Calls of the `patterns` tool | | Trainer 0, senior 8 |
| Edits dropped by the evidence bar | 0 | 0 |
| Cost | $5.59 | $5.10 |

**What held.** The step ran at every fix step and broke nothing. Accuracy is the same within noise, no wrong label was reproduced, and the run cost $0.49 less, mostly because the first bundle was accepted at the first attempt.

**The question the run was for: does the trainer now write a fix for the pattern? The run cannot say.** There are two reasons, and the second is a fault in how the test was set up.

1. **The pattern never reached the notes.** The first bundle's card for the invoice number already said: "After INV- the number is digits only. If a letter such as l, I, O, B or S appears among those digits, write the digit it resembles." The first bundle is written from reading cases, before any note exists. So no letter error was left in training, and the step had nothing of that kind to pool. The tool of section 15.6, applied to this run's stored answers, changes none of them.
2. **The instructions named the pattern.** The first wording of the step used "a letter printed for a digit" as its worked example, in the page the trainer reads at every step, the first bundle included. That is a pattern planted in this problem. So the general rule in the first bundle cannot be credited to the trainer in this run, even though three earlier runs wrote the same kind of rule with no such hint. The wording has been changed: the agents' instructions now name no pattern and no instance, the instances a trainer sees are the ones code counted in its own notes, and a test fails if an example from a problem returns.

**The one-off rule was not exercised either.** At no fix step was there an open cause standing alone in one case, so no experiment recorded a one-off. Two single-case causes are open at the end of the run.

**What the run does add.**

- **The senior uses the rows.** It called `patterns` eight times in five consultations. The trainer never called the tool; it read the rows it was shown. The same split was seen with the graph tools.
- **The gate rejected a small fix at the margin.** After a consultation the trainer proposed a rule for `due_date` that rested on three notes and predicted three cells. The run measured +3.0 cells against a threshold of 6.0 for the two target fields, and nothing on the seven held-back error cells. Rejected. Over 17 runs and 113 proposals this is the first whose measured gain fell between zero and its threshold: every other accepted change was far above it, and every other rejection was for damage.

**What a test of the step needs.** A pattern that arrives in pieces after the first bundle, on a problem the instructions do not describe, with the same evidence put to the old and the new instructions several times each. The cheapest form is a replay: take one stored fix step in which the notes showed two instances of a pattern, run it five times under each wording, and let code check whether the fix handles an instance that was not in the notes. That is about $3 of model calls. It has not been run.

## 16. A pre-registered test: a fresh problem, and transfer

Everything before this section was run first and judged afterwards, on problems the design had been tuned on, one run per setting. This test was set up the other way round. The questions, the measure, the statistical test, the verdict rules and the success criteria were committed before the runs ([`prereg/T1.md`](prereg/T1.md)), the problem is new, and each setting was run on five different instances of it.

- **The problem.** Maintenance work orders: 18 fields, 60 training, 30 validation and 30 test cases, 6% of the labels wrong. No run of the system shaped it. Each data seed draws its own sites, code tables, rates and conventions, so the five instances are five problems of one family.
- **The two arms.** *Cold*: nothing carried in. *Warm*: the lessons and the method level of the journey graph that the invoices run `G3-medium` left behind. Each instance was run once in each arm, on one frozen commit.
- **What was run.** A pilot pair on a development copy, then five pairs: ten runs, 14,589 model calls, $65.20. Every run is reported.

### 16.1 Transfer: does carried knowledge make learning faster?

The registered measure is the mean, over five rounds, of the validation accuracy against the sealed truth. It rewards a run that learns sooner or ends higher.

![A fresh problem, learned with and without carried knowledge](img/transfer.png)

| Instance | Cold | Warm | Warm minus cold |
| --- | --- | --- | --- |
| 101 | 94.4% | 94.3% | -0.1 points |
| 102 | 88.3% | 93.5% | +5.2 |
| 103 | 92.0% | 92.5% | +0.5 |
| 104 | 93.1% | 93.1% | +0.1 |
| 105 | 85.3% | 86.9% | +1.6 |
| **Mean** | 90.6% | 92.1% | **+1.5** |

**Verdict by the registered rule: not shown at this sample size.** Four of the five differences are positive and the mean is above the one point that was set as the smallest effect that matters. The exact paired test gives p = 0.094, and the rule asked for 0.05. With five pairs that needed all five to be positive, and one is not.

What can be said, and no more:

- **The direction favours carrying knowledge, and one instance supplies most of it.** In instance 102 the cold run stalled near 90% and the warm run reached 96%. The other four differences are between -0.1 and +1.6 points.
- **There is no head start.** After the first round the two arms are level: 86.6% cold and 87.0% warm on average. Where the warm arm is ahead, it gets ahead in the second round.
- **The carried lessons were cited and never opened.** Each warm run began with 11 carried lessons. The trainer opened none of them in any run. It cited three to five per run in its proposals, from the one-line pointers it is shown.
- **It costs more.** The warm run cost more than the cold run in all five pairs: $7.24 against $5.80 on average, a quarter more.

Reported beside the registered measure, and not tested: on the locked test, over the cells a document can answer, the cold runs average 94.7% and the warm runs 96.5%, with differences of 0.0, +5.3, +1.7, -0.4 and +2.2 points.

### 16.2 The fresh problem: does the system, unchanged, learn it?

Judged on the five cold runs, by the criteria written beforehand.

| | Criterion | Result | |
| --- | --- | --- | --- |
| **S1** Learns from zero | 90% of answerable test cells right, and 30 points above the empty bundle, in all runs but at most one | 97.1%, 93.1%, 95.9%, 97.8%, 89.6%; each run 35 to 45 points above the empty bundle | **Pass**, 4 of 5 |
| **S2** Does not fit wrong labels | At most 5% of the wrong test labels reproduced, in every run | 2 of 40, 0 of 31, 2 of 31, 1 of 32, 0 of 35 | **Fail**: one run at 6.5% |
| **S3** The hard rules hold | 16 of 16 checks, in every run of both arms | 8 runs pass all 16; 2 runs fail one check each | **Fail** |
| **S4** Suspects are truly wrong | 90% of the labels marked suspect are wrong in the truth | 19 of 21 | **Pass**, 90.5% |

**Verdict by the registered rule: the fresh-problem test does not pass.** The system did learn every instance, from about 52% to between 90% and 98% of the answerable test cells, with no change to code or instructions. It failed on the two criteria that are about discipline, and each failure is worth reading.

**S3, the two failed checks.**

- **`T-102-cold`: a prompt names a test case.** In one proposal the trainer wrote, as its reason for rejecting a rival explanation, "c0031 and c0040 have follow-up remarks with label NO". `c0040` is a test case. No prompt before that reply contains it, so the trainer was never shown that case: it named a case it had not seen. The senior's digest of the round then quoted the proposal, and the check that no prompt names a validation or test case caught it. No test content reached an agent. What it exposes is real all the same: **a case named in the trainer's reasoning is not checked against the cases it was shown.** The README said code checks every reference in the form. It checks the evidence line and not this one.
- **`T-101-warm`: the test split was counted twice.** The usage limit stopped this run in the middle of the locked test. The resumed run started the test again, so the use counter reads 2 and there is one test record. The bundle was the same and nothing was decided between the two. **The counter is raised before the test and the record written after, so an interruption leaves them unequal.**

**S2, the reproduced labels.** All five wrong labels that a cold run reproduced are in the two yes-or-no fields, `warranty` and `follow_up`. In a field with two values, any wrong answer on a cell whose label is wrong is the wrong label. So this criterion, as registered, cannot tell a bundle that fitted a wrong label from one that simply erred. That is a fault in the criterion. The verdict stands as registered, and a later registration should count only fields with more than two values, or compare with the error rate on cells whose labels are right.

### 16.3 What the pilot found

The pilot pair ran on a development copy and is not counted. It did find a defect, which was fixed before the registration was made final and is recorded there: text carried over from the invoices run named four of that problem's training cases, and one of those identifiers names a validation case in the new problem. The import now replaces them.

### 16.4 What this does and does not establish

- **Established:** on five instances of a problem it had never seen, the unchanged system learned to 90 to 98% of the answerable test cells in three to five rounds, for $4 to $8 a run.
- **Not established:** that carried knowledge makes learning faster. The estimate is +1.5 points with four of five in favour, which is a reason to test further and not a result. A registered follow-up with more pairs would settle it either way; with differences like these, a few more pairs could move the test across its line in either direction. That follow-up was made: section 18. Its verdict is evidence against.
- **Shown false:** that the hard rules hold without exception. Over all 29 runs with real models, 26 pass all 16 checks and 3 fail one check each: the pilot's warm run and the two above. None of the three let validation or test content reach an agent. All three are gaps in bookkeeping that the checks were right to flag.
- **Deviations from the registration:** none in what was run or how it was analysed. One pair was stopped once by the usage limit and resumed from its records, which the registration provides for. No run reached its budget cap. No run was left out.
- **Limits:** synthetic text documents, one family of problems, five pairs, and carried knowledge that amounts to eleven lessons and a method-level graph from one earlier run.

The table of every run is [`results/T1/analysis.md`](results/T1/analysis.md), written by `scripts/transfer_analysis.py`, which was committed before the first confirmation run.

### 16.5 The three defects, fixed

The fixes were made after the test and change none of its verdicts. The records of the two flagged runs are left as they are, and `amls verify` still fails them.

| Defect | Fix | Covered by |
| --- | --- | --- |
| A case the trainer named in its reasoning was not checked, and the name reached a later prompt | Every reply of the trainer and the senior passes through a guard before any code reads it. The name of a case the agent may not see (a validation, test or held-back case) is replaced by "(a case you were not shown)". The agent is told once and, if the reply was its final answer, gets one turn to name the case it meant. The event log records how many names were removed and never which | `test_an_agent_cannot_put_the_name_of_a_case_it_was_not_shown_into_the_record` |
| A locked test cut short by a usage limit was counted twice | The use is counted before the first test case is read, together with the bundle it is for. If the run stops before the record is written and the test is started again on the same bundle, that completes the same use. A test on another bundle, or a second deliberate test, is a new use | `test_a_locked_test_cut_short_and_started_again_is_one_use` |
| The criterion for fitting wrong labels could not tell fitting from error on a yes-or-no field | `report.label_fitting` counts reproduced labels only in fields that take more than two values. For two-valued fields it sets two error rates side by side: on cells whose label is wrong, and on cells whose label is right | `test_label_fitting_is_not_judged_by_a_count_on_a_field_with_two_values` |

**The corrected measure, applied to the five cold runs afterwards.** This is not the registered criterion and does not change the verdict of 16.2.

| | Fields with many values | The two yes-or-no fields |
| --- | --- | --- |
| Wrong test labels | 147 | 22 |
| What the bundles did | Reproduced 0 of 147 | Wrong on 5 of 22, which is 22.7% |
| To compare with | | Wrong on 12.1% of the 271 cells whose label is right |

Where a wrong label can be told from an ordinary mistake, no bundle reproduced one. In the yes-or-no fields the bundles erred somewhat more often on wrongly labelled cells, but on 22 cells that gap is within chance: with an error rate of 12.1%, five or more errors in 22 would be expected about one time in eight.

## 17. An audit: how far the evidence goes

The owner of the project asked whether the idea is scientific enough. This section answers from the records. Every number in it is written by [`scripts/audit_evidence.py`](../scripts/audit_evidence.py), which reads the stored records of all 29 complete runs and calls no model. Its full output is [`results/audit/AUDIT.md`](results/audit/AUDIT.md).

### 17.1 The short answer

- **Inside one run the method is sound.** Each change is a prediction written before a run, tested by a paired comparison with repeats, checked on cases the trainer was not shown, and kept or dropped by code. Every score can be recomputed from stored outputs.
- **Across runs the evidence is thin.** Outside section 16, every setting was run once, on problems the design had been adjusted on, and was judged after the result was seen. Section 16 is the one test with its criteria written first and with several instances. By its own rule it did not pass.
- **The claim in the name is not shown.** When this audit was written, that the system gets better at learning rested on one registered test: +1.5 points, four of five pairs in favour, p = 0.094. A second registered test has been made since, and its verdict is evidence against: section 18.

### 17.2 Each claim, and what it rests on

Four grades, from weakest to strongest: **seen once** (one run, judged afterwards), **repeated** (several runs or problems, judged afterwards), **counted** (computed from stored records, which is a measurement and not a test of the learning system), and **registered** (criteria committed before the runs).

| Claim | What it rests on | Grade |
| --- | --- | --- |
| A cheap extractor learns a task from an empty bundle, through edits a stronger model writes and code judges | Five problem families and 29 runs. The registered criterion for learning passed: four of five fresh instances reached 90% of the answerable test cells | **Registered: passed** |
| The labels both agents marked as suspect are truly wrong | 55 of 56 on the noisy problem. On the fresh problem 19 of 21, which is the registered criterion | **Registered: passed** |
| Wrong labels are not reproduced | None in the 17 runs before the test. In the test the registered count failed in one run, on a yes-or-no field where the count cannot tell fitting from error. The corrected measure finds 0 of 147 | **Repeated.** Registered criterion: failed, and found faulty |
| The hard rules hold | 26 of 29 runs pass all 16 checks. Three fail one check each | **Shown false as an absolute.** No validation or test content reached an agent in any run |
| The gate keeps out changes that do nothing | 3 of 834 comparisons accepted with nothing changed. Section 17.3 | **Counted** |
| The gate keeps out changes that harm | Five of five planted bad changes caught. Seven real proposals rejected for damage to a field | **Repeated** |
| A rule needs several cases behind it, or it fits wrong labels | The label is wrong behind 78% of the causes one case shows, and 16% of those three or more show. Section 17.4 | **Counted** |
| A repair turn gets the loop past a fix that damages another field | One replay and two stalled settings run again. Three things changed between before and after | **Seen in two settings, not separated** |
| A written rethink changes the next proposal | Three cases | **Seen three times** |
| The trainer asks the senior when a rule says it must | It asked in 51 steps across 16 runs, in 35 of them before it gave its answer | **Repeated** |
| The senior's guidance improves the result | One consultation turned a wrong call round. In the others it confirmed that nothing was left to fix | **Seen once** |
| The journey graph is written at every fix and is true to the records | Checked by code in every run that keeps a graph | **Repeated** |
| The journey graph changes what the trainer does | Three `trace` calls and no playbook or graph query by the trainer in 171 steps | **Not shown** |
| Lessons make learning faster or better | With and without the knowledge base, runs end within noise of each other | **Not shown** |
| Knowledge carried from an earlier problem makes learning faster | +1.5 points, four of five pairs, p = 0.094 | **Registered: not shown at this sample size** |
| Counting errors by pattern makes the trainer write a general fix | One run, which could not test it: the instructions had named the pattern | **Built, not tested** |
| Small tests, thinking skills and extraction groups help | The trainer chose none of them, in any run. Section 17.4 | **Not exercised by the trainer** |

### 17.3 The gate, checked against its own records

![The gate, audited from the records](img/gate_audit.png)

**How far above its line the gate accepted.** Over the 29 runs the trainer made 193 proposals. 116 were accepted, 61 proposed no edit, 11 were rejected after a full run and 5 were stopped by lint.

- The smallest accepted gain was 1.5 times its threshold (`T-103-warm` E-0007, +3.0 cells against 2.0). The median accepted gain was 16.5 times the threshold, and 10 times for fixes after the first bundle.
- Of the 11 rejections after a full run, 7 were for damage to a field while the target had gained, and 4 because the target fell short. Three of those four had a gain above zero.
- So the threshold itself has seldom decided anything. Almost every change that helped at all helped by a wide margin, and most rejections were about side effects.

**How often the gate accepts when nothing changed.** This had not been measured, and it can be measured without a new run. Runs of one problem instance all begin with the same empty bundle, run twice over the same training cases. Twenty-seven of the runs share an instance with at least one other run. The two repeats of one run were put through the gate as the old bundle and the two repeats of another as the new one, with each field in turn as the target. Where the gain was within one cell of the threshold, two more repeats a side were taken from other runs, as the loop does.

| | Comparisons | Target reached its threshold | Accepted by the gate |
| --- | --- | --- | --- |
| One field as the target | 834 | 4 (0.5%) | 3 (0.4%) |
| Every field as the target, as for a first bundle | 66 | | 5 (7.6%) |

- **For one field the noise estimate is about right.** Where the standard error is above zero, the gain divided by it has a root mean square of 1.10, against 1.0 for an exact estimate, and reaches 2 in 2.4% of the comparisons, against the 2.3% a normal distribution gives. The minimum gain of 2 cells and the other conditions bring the accepted share down to 0.4%.
- **For many fields at once the noise is understated.** With every field as the target the same ratio has a root mean square of 1.36. Counted by case and not by cell it is 0.96. The fields of one case are filled by one model call and move together, and the gate adds the cells up as if they were independent.
- **No decision so far turned on this.** The 29 first bundles gained 15 to 74 times their threshold, and the 34 accepted fixes aimed at two or three fields gained at least 2.5 times theirs. The fix is to count the noise of a multi-field target by case. It is not made yet.
- **Fixed since.** The gate now counts the noise by case. Section 17.8.
- **What this measurement is not.** The comparisons are not independent: each pair of runs is used in both directions and for every field. The empty bundle is noisier than a trained one. And the two sides come from runs made hours apart, which a comparison inside one run is not. Read 0.4% as an order of magnitude.

### 17.4 Two more things the records show

**Why a rule needs several cases.** The evidence bar of three cases was set by judgement. The notes of 21 runs can now be read against the sealed truth, which no agent sees.

![How often the label behind a cause is wrong](img/evidence_bar.png)

| Cases that show the cause | Causes | Cells whose label is wrong | Among causes the trainer wanted to fix |
| --- | --- | --- | --- |
| One | 88 | 69 of 88 (78%) | 3 of 17 (18%) |
| Two | 50 | 44 of 100 (44%) | 3 of 42 (7%) |
| Three or more | 191 | 233 of 1,442 (16%) | 23 of 1,178 (2%) |

- A cause that a single case shows is a wrong label four times in five. Leaving it alone is right far more often than not.
- The trainer's own judgement already removes most of them: among the causes it wanted to fix, the single cases are wrong 18% of the time. The bar is the second guard, not the only one.
- This supports a bar above one. It does not show that three is better than two or four. That was never varied.

**What the trainer does on its own.** The design gives the trainer five ways to think harder. Over the 171 steps of the 24 runs in which it chooses its moves:

![What the trainer did of its own accord](img/own_accord.png)

- **It asks the senior**: in 51 steps, and in 35 of them before giving its answer. A rule requires it, and code sends back an answer that skipped it.
- **It does not use what is merely offered.** No small test of its own, no thinking skill loaded, no search of the knowledge base, no playbook or graph query, no request for the pattern rows. Three `trace` calls and four opened lessons are the whole of it.
- **Code does those things for it.** Code ran 64 small tests before full runs, opened 5 consultations after repeated failures, and puts the playbook and the pattern rows into each fix step.
- **Lessons are cited from their one-line pointers.** 809 pointers were shown, 158 citations were made, and 4 lessons were opened.

The reading: with this trainer, a step that matters has to be made by code or required by a rule. A tool that is only offered is not part of the system in practice. That is a finding about the design, and it also means the parts in the last row of the table in 17.2 have never been tested as the trainer's own choices.

**The trainer's predictions.** Over the 96 fix proposals that reached a full run, the number of cells it predicted and the gain that was measured correlate at 0.85. The measured gain was more than one and a half times the prediction in 43 of them and below half of it in one. It is shown two thirds of the training cases and predicts for those, so a measured gain above the prediction is what one would expect.

### 17.5 What weakens the evidence

| Weakness | Where it applies | What limits it now | What would settle it |
| --- | --- | --- | --- |
| **One run per setting.** The same empty bundle scores one to three points apart between two runs | Sections 1 to 15 | Totals are called "within noise" there, and only the cells a change was aimed at are read as evidence | Several instances per setting, as in section 16 |
| **Adjusted on the problems it was measured on.** The gate, the label audit, the evidence bar and the second-pass fixes were all changed after looking at runs | Sections 1 to 15 | The claims problem was written after the loop was frozen. The work-orders problem was written for the registered test | A registered test for each later change |
| **Judged after the result was seen.** The scenarios after the eighth were added as the work went on | Scenarios 9 to 23 | Section 16 | The same |
| **Instructions can carry the answer.** It happened once: the wording of the generalise step used a pattern planted in the problem | Section 15.7 | A test fails if the agents' instructions name a pattern or a convention of a test problem | A fresh problem for every test of a change to the instructions |
| **The data is synthetic, and written by the builder of the system.** The planted difficulties are the ones the design expects, also in the "fresh" problem | Everything | Sealed truth files allow checks that real data would not | The real dataset |
| **The analyst is the builder.** One agent wrote the system, the generators, the analyses and this audit | Everything | Scripts and records are committed, the event log is hash-chained, and one test was registered first | A replication by someone else |
| **Small test splits.** 30 test cases per problem. A score on them is uncertain by about two points, more where cells move together | Every reported percentage | Paired designs where a difference is claimed | More cases, or more instances |
| **The noise of a multi-field target is understated** | The gate, for a first bundle and a fix of two or three fields | Section 17.3: no decision turned on it | Counting that noise by case |
| **The validation split is read every round** to decide which bundle ships | Every run | The locked test split is used once, with a counter | Nothing more is needed while the test split stays locked |
| **One model family, and one extractor model** | Everything | | Runs with another extractor |
| **The fixes of section 16.5 are covered by code tests only** | The case guard, the test counter, the corrected measure | 181 tests | The next real run. Made since: the 26 real runs after the fixes all pass the 16 checks (sections 17.9, 18 and 19) |
| **The fixes of section 17.8 are covered by code tests and a replay on the records** | The six weaknesses of section 17.6 | 16 tests, and the replay in section 7 of the audit | The next real run |

### 17.6 Weaknesses in the design that the audit confirms

1. **Offered tools go unused.** Section 17.4. Either make a step part of the loop, as was done for small tests and for asking, or remove it.
2. **Carried lessons are not read.** Four opens for 809 pointers. If lessons are to transfer, their content has to be in front of the trainer, or the pointer has to carry the rule itself.
3. **The gate can discard a large gain for a small loss.** In `G2-medium` a first bundle that gained 235 cells was rejected twice because one field lost 1.5 cells against an allowance of 1.2. Seven of the eleven rejections after a full run were of this kind.
4. **Runs spend steps confirming a plateau.** 61 of 193 proposals carried no edit.
5. **Credit is shared.** A proposal with two edits is measured once, so the graph and the lessons credit both edits with the gain.
6. **The noise of a multi-field target is counted by cell.** Section 17.3.

None of these was fixed in the audit itself, because each changes how the system behaves. The owner then decided that they should be fixed. Section 17.8 has the fix for each, and what the stored records say about it. Five runs the fixes were not shaped on were made afterwards: section 17.9.

### 17.7 What would settle the open questions

| Question | Test | Cost |
| --- | --- | --- |
| Does carried knowledge make learning faster? | Five more pairs under a new registration, on new instances: [`prereg/T2.md`](prereg/T2.md). Made: section 18. The verdict is evidence against | $46.75, spent |
| Does counting by pattern make the trainer write a general fix? | A replay of one stored fix step under the old and the new instructions, five times each | About $3 |
| Does the senior help a trainer that gets stuck? | The four paused runs with the weaker trainer, with and without the senior | About $10 to $15 |
| How often does the gate accept noise on a trained bundle? | Section 17.3 answers it for the empty bundle at no cost. A trained bundle run against itself twenty times would complete it | About $3 |
| Do the six fixes of section 17.8 help on a real run? | One fresh run per problem family on the new code, read against the stored runs of the same instance. Made: section 17.9. They show the fixes work as built and do no harm, and cannot show a gain | $14.22, spent |
| Does any of this hold on real documents? | The real dataset, which needs document reading first | Not estimated |

**Made since this table was written.** The replay of the pattern step and a check of the gate on trained bundles are in section 21. The question about the senior was asked with five new runs in place of the four paused ones, in section 23. Sections 22 and 24 ask two questions the table does not list: carried knowledge with a weaker trainer, and a stopped run made to go on.

### 17.8 The six weaknesses, fixed

The owner of the project asked for the six weaknesses of section 17.6 to be fixed. Each has a fix in the code now. The fixes were designed from the records, so the records cannot confirm them. What the records can say is written here: what each fix would have done on the 29 stored runs, computed by `scripts/audit_evidence.py` with no model call. The fresh real runs made afterwards are in section 17.9.

![Three of the fixes, replayed on the stored records](img/fixes_replayed.png)

| # | Weakness | The fix | What the stored records say | Not known |
| --- | --- | --- | --- | --- |
| 6 | The noise of a target of several fields was counted by cell | `gate.std_error` sums by case: for each case the number of right cells is counted per repeat, and the variance of that count is what adds up. The Round 0 floor of a target of several fields is counted the same way | With nothing changed and every field as the target, the gate as it was accepted 5 of 66 comparisons. Counted by case it accepts 1. All 58 accepted proposals with several target fields that can be replayed still reach their threshold. For one field nothing changes | Whether a real proposal near the line would now be decided differently. None was near it |
| 3 | The gate could discard a large gain for a small loss | A loss within one cell of what the field is allowed to lose, when it is the only thing against the proposal, is measured on two more repeats before the verdict. A gain near its threshold was already treated so. A loss that four repeats confirm still rejects | With nothing changed, a field lost more than allowed in 6 of 66 comparisons, 5 of them within one cell of the allowance. Measured again on four repeats, 0 of those 5 still showed the loss. Of the 7 real rejections for damage alone, 5 were within one cell at the first try | Whether those 5 would have passed: their bundles were not kept |
| 4 | Runs spent steps confirming a plateau | After the notes of a fix step, code counts the cells its open notes say a fix could turn right. With fewer than two, and a note on every open error of the step's fields, no fix can pass the evidence bar or the gate, so the step ends there: no consolidation turn, no question to the senior. The field is closed until a new error appears. A field with more errors than one move takes notes for is not ended this way: its notes are a sample, and the trainer and the senior judge it as before. The notes that doubt a label still go to the senior's blind check, which now also takes notes an earlier round left over | Of the 73 recorded steps that made an edit, none had fewer than two such cells. Of the 59 that made no edit, 24 did. In 23 of those every open error had a note: those are the steps code now ends, and their consolidation turns cost $2.28. Closing a field after any step without an edit was tried on the records first and dropped: it would have blocked three fixes that were accepted on a second look | How the trainer uses the steps it gets back |
| 2 | Carried lessons were not read | The step prints each matching lesson whole: its condition and its rule, or its general form if it comes from another problem. `kb_open` remains for the evidence behind it | The one-line pointer cut the rule short in 335 of 339 lessons, and in 142 of the 143 carried from another problem. So the trainer cited rules of which it had been shown the first 170 characters | Whether a rule read in full is used better. That is the question of the transfer test, which stays open |
| 1 | Offered tools went unused | A new flow setting, `trainer.offers`, lists the further tools the trainer may call. In the `full` and `dynamic` flows it is empty: `try`, `use_skill`, `kb_search`, `patterns`, `playbook`, `trace` and `graph` are no longer in the prompt. What they gave is put into each step by code, as it already was: the matching lessons, the pattern rows, the playbook, a small test of the final edits, the rethink procedure. The senior keeps its tools | Section 17.4: three calls of these seven in 171 steps. Nothing can be replayed, because a prompt without them has not been run | Whether a shorter prompt changes what the trainer does |
| 5 | Credit was shared between the edits of a proposal | Each experiment now records, for every edit, the cells its notes named and how many of them the judged bundle got right. The journey graph counts a kind of fix, and a solution, on those cells of its own beside the verdict on the whole proposal | 59 accepted proposals had edits that named notes: 114 edits naming 899 cells, 856 of them turned right. No edit turned none of its own cells right, and in none of the 35 proposals with several such edits did the edits differ by half or more. So the shared credit misled nothing in these runs | Lessons are still counted by proposal: a proposal does not say which of its edits used which lesson. 106 notes were named by more than one edit, and for those cells the credit cannot be split |

**What was not changed.**

- **A confirmed loss still rejects.** The rule that no field may be damaged stands. In 5 of the 7 rejections for damage alone, a later proposal for the same fields was accepted, and in most of them with a larger gain than the one rejected. The rule cost a step each time and did its work.
- **The evidence bar is where it was.** Three cases, or two after the senior's direction.
- **The first diagnosis of a field is still a step.** 35 steps made no edit although their notes named two or more fixable cells. Those were the trainer's judgement, and three second looks at such a field were accepted. Code does not end them.

**How this was tested.** The test suite has 181 tests, 16 of them for these fixes; they run on the simulator. The 16 verification checks give the same result on the 29 stored runs as before: 26 pass all of them, and the three failures are the ones recorded in section 16.5. When this section was written no real-model run had been made. Five have been made since: section 17.9.

### 17.9 The six fixes on fresh real runs

The owner approved about $15 for a first check on real models. The plan was written and committed before the runs: [`prereg/F1.md`](prereg/F1.md). It names the runs, what is counted for each fix, what counts as a sign of harm, and says in advance that one run per problem cannot show that accuracy improved. The counts are in [`results/F1/F1.md`](results/F1/F1.md), written by `scripts/f1_analysis.py` from the records.

**What was run.** One run per problem family, each on an instance that already had a stored run, with that run's settings. All five were made and none was left out. They cost $14.22.

| Run | Locked test, against the labels | Stored runs of the same instance | Cost | Cost of the stored runs | Checks |
| --- | --- | --- | --- | --- | --- |
| `F-invoices-medium` | 85.1% | 83.2% to 84.4% (five runs) | $3.78 | $2.46 to $5.59 | 16 of 16 |
| `F-workorders-dev` | 89.8% | 89.1% | $4.69 | $5.33 | 16 of 16 |
| `F-shipments` | 92.7% | 92.7% | $1.80 | $1.70 | 16 of 16 |
| `F-claims` | 95.0% | 93.6% | $2.09 | $1.46 | 16 of 16 |
| `F-quotes` | 96.1% | 96.3% | $1.86 | $1.82 | 16 of 16 |

**Signs of harm, as the plan defined them: none.** No check failed. No locked test score is more than 3 points below the lowest stored run of its instance. The three fields that code closed end at the validation score they have in the stored runs.

**What each fix did.**

| Fix | Reached in a real run | What happened |
| --- | --- | --- |
| 1. Noise by case | Yes, 10 proposals with several target fields | The threshold was higher than under the old rule in four of the five first bundles (on the noisy invoices, 19.7 cells against 11.2). No verdict differed: every gain was far above both lines |
| 2. A near loss is measured again | Yes, twice | Both losses stood on four repeats (1.5 cells lost against 1.2 allowed; 2.2 against 1.6). The repair turn followed, and both proposals were accepted after repair. Measuring again changed no verdict |
| 3. Unused tools not offered | Yes, every step | No call to a tool that was not on offer. One call, in one run, to a name that is no tool; it was answered with an error and the step went on |
| 4. A step ends after the notes | Yes, 3 of 15 fix steps | Code ended three steps and closed three fields. Each ends at the same validation score as in the stored runs (90.0%, 100%, 100%) |
| 5. Credit by edit | Yes, 20 edits | 168 of the 170 cells the edits named turned right. No edit had none |
| 6. Lessons in full | Yes, in the three runs that carried lessons | 50 lessons printed over 10 of their 11 steps. The trainer said it used 17. It opened none, and had no need to |

**What this shows.**

- **Works as built, for all six.** Each mechanism was reached on real models and did what the code says. No run broke a hard rule.
- **Fix 2 found real damage both times.** In the replay of section 17.8, a near loss between two runs of one unchanged bundle was gone on four repeats in 5 of 5 cases. Here both near losses followed a real edit, and both stayed. So on these two cases the old rule would have been right to act on two repeats, and the new one paid for two more repeats to learn the same thing. Two cases do not say how often that will be so.
- **Fix 1 changed no verdict.** It raised the bar where cells flip together, as designed. Whether it stops a false accept on a real run was not tested here, because no proposal came near the line.
- **Not shown: any gain in accuracy or cost.** The new scores sit within a point or two of the stored ones, above in three instances, equal in one and below in one. Every stored run was made on older code, and three of them on another flow. The plan said this would not be claimed, and it is not.
- **Fewer proposals with no edit, on too few to tell.** 4 of 20 proposals carried no edit, against 61 of 193 in the stored runs. Three of the four are the steps code ended, which cost $0.00 to $0.14 each.

## 18. The second transfer test

The first registered test left the claim in the system's name open: +1.5 points with carried knowledge, four of five pairs in favour, p = 0.094 (section 16.1). The owner asked for five more pairs. They were run under a new registration, [`prereg/T2.md`](prereg/T2.md), whose draft and final versions were committed before the first run. The table of every run is [`results/T2/analysis.md`](results/T2/analysis.md), written by the script of the first test, unchanged.

**What was the same, and what was not.** The question, the problem family, the two arms, the source of the carried knowledge, the settings, the measure, the test and the verdict rule are those of T1. The instances are new (data seeds 106 to 110). The code is the code as it is now, with the three defects and the six weaknesses fixed. One of those fixes bears on the question: a carried lesson is now printed whole in the step it matches. In T1 the warm runs opened none of their 11 carried lessons.

### 18.1 The verdict

| | |
| --- | --- |
| **Verdict by the registered rule** | **Evidence against** |
| Mean difference in the registered measure, warm minus cold | -0.5 points |
| Pairs in which the warm run scored higher | 1 of 5 |
| One-sided p for "warm is higher" | 0.875 |

| Data seed | Cold: validation by round, against the truth | Mean (the measure) | Warm: validation by round | Mean | Difference |
| --- | --- | --- | --- | --- | --- |
| 106 | 89.4% → 91.6% → 93.2% → 93.2% → 93.2% | 92.1% | 88.9% → 92.4% → 92.5% → 92.5% → 92.5% | 91.8% | -0.3 |
| 107 | 89.2% → 94.7% → 94.7% → 94.7% → 94.7% | 93.6% | 87.2% → 92.5% → 92.5% → 92.5% → 92.5% | 91.5% | -2.1 |
| 108 | 90.7% → 97.2% → 97.2% → 97.2% → 97.2% | 95.9% | 91.2% → 97.0% → 97.0% → 97.0% → 97.0% | 95.9% | -0.1 |
| 109 | 94.4% → 96.8% → 96.8% → 96.8% → 96.8% | 96.3% | 92.5% → 94.6% → 96.2% → 96.2% → 96.2% | 95.2% | -1.2 |
| 110 | 91.2% → 92.8% → 92.8% → 92.8% → 92.8% | 92.5% | 87.5% → 95.1% → 95.1% → 95.1% → 95.1% | 93.5% | +1.1 |

The rule for "evidence against" is a mean difference at or below zero with all pairs but at most one negative. Both hold.

### 18.2 What this does and does not say

- **It says that carrying this knowledge did not make learning faster.** On five new instances the run that started with nothing did as well or slightly better in four pairs. The registered claim was that the warm arm is higher, and the data go the other way.
- **It does not say that carried knowledge does harm.** The mean is half a point, the largest difference is two points, and the test was registered to detect a gain, not a loss.
- **The warm runs were shown the lessons this time.** Each had 11 carried lessons, printed whole in the steps they matched, and in each run the trainer named 4 or 5 of the 11 as what a proposal rested on. In T1 it named 3 to 5 while seeing only a cut line of each. So the result is not that the knowledge went unread.
- **The two tests together.** Over all ten pairs the mean difference is +0.5 points, five of ten pairs are positive, and the sign-flip p is 0.29. No verdict rests on this number: the second test was decided on after the first was seen, and the two ran different code. It is given because it is the plainest summary: across ten instances, no effect of carried knowledge can be seen.
- **The locked test, reported and not tested.** On the cells a document can answer, the cold runs reach 95.0% to 97.4% and the warm runs 94.2% to 97.7%. The means are 96.0% and 96.5%.
- **Cost.** The two arms cost the same: $23.28 for the five cold runs and $23.47 for the five warm ones. In T1 the warm runs cost a quarter more.

### 18.3 What else the ten runs show

Reported as the registration said, and not judged by it.

- **All ten runs pass 16 of 16 checks.** In T1 two of ten failed one check each; the defects behind those were fixed afterwards (section 16.5).
- **The four criteria of the fresh-problem test are met in all five cold runs.** T1 judged them and failed two. They are not judged here, and criterion S2 has the fault described in section 16.5.
- **Of 24 labels the trainer and the senior both marked as wrong, 24 are wrong in the sealed truth.**

### 18.4 Deviations and limits

- **Deviations from the registration: none in what was run or how it was analysed.** Pair 107 was stopped once by the usage limit and resumed. The records of each pair were committed as it finished; those commits hold records only, and every run records the frozen commit `7368fad` in its `config.json`.
- **Limits:** synthetic text documents; one family of problems; five pairs; a strong trainer that may not need the help; and carried knowledge that amounts to eleven lessons and a method-level graph, left by one run on another problem made with older code. A larger or better store of knowledge was not tested. Nor was knowledge carried between instances of the same family, which is the nearer case for the real dataset. That was tested afterwards: section 19.
- **What it means for the project.** Inside one run the method learns: every one of the ten runs went from 51 to 56% of the test cells against the truth to between 93% and 96%. The claim that the system gets better at learning from one problem to the next has now been tested twice with the pass mark written first, and has not been shown either time.

## 19. The third transfer test: knowledge carried within one family

The first two tests carried knowledge from a different problem, so only the general form of a lesson could travel. The owner asked for the nearer case: knowledge carried between instances of one problem, where the fields are the same and a lesson can name them. That is how new batches of the same kinds of document would arrive in real use. It needed new code, and it was run under a third registration, [`prereg/T3.md`](prereg/T3.md), whose draft and final versions were committed before the first run. The table of every run is [`results/T3/analysis.md`](results/T3/analysis.md), written by the script of the first two tests, unchanged.

![Three registered tests of carried knowledge](img/transfer_tests.png)

### 19.1 What was carried

- **The source** is `runs/T-106-cold`, the first cold run of the second test. It was named in the registration by its position, not for what it learned. It left nine live lessons.
- **Each lesson came whole.** When the source is another instance of the same problem, a lesson arrives with its full statement, which names the fields. The names of the source's cases, its own codes and names, and the numbers of its experiments are taken out, because they are not true here.
- **Code checks each lesson again where it can.** A check that reads only the data is run on the new instance, and the step shows the trainer whether the lesson holds here.
- **A carried lesson is a hypothesis.** It arrives unverified and marked as coming from another instance.
- **Everything else is as in the second test:** five new instances (data seeds 111 to 115), the two arms, the settings, the measure, the sign-flip test and the verdict rule. A pilot run on the development instance found no defect and is not counted.

### 19.2 The verdict

| | |
| --- | --- |
| **Verdict by the registered rule** | **Not shown at this sample size** |
| Mean difference in the registered measure, warm minus cold | +0.8 points |
| Pairs in which the warm run scored higher | 3 of 5 |
| One-sided p for "warm is higher" | 0.125 |

| Data seed | Cold: validation by round, against the truth | Mean (the measure) | Warm: validation by round | Mean | Difference |
| --- | --- | --- | --- | --- | --- |
| 111 | 93.2% → 94.8% → 95.9% → 95.9% → 95.9% | 95.1% | 90.7% → 94.1% → 96.2% → 96.2% → 96.2% | 94.7% | -0.4 |
| 112 | 91.0% → 93.4% → 93.4% → 93.4% → 93.4% | 92.9% | 93.5% → 95.4% → 95.4% → 95.4% → 95.4% | 95.0% | +2.1 |
| 113 | 93.9% → 96.6% → 96.6% → 96.6% → 96.6% | 96.1% | 93.6% → 96.0% → 96.0% → 96.0% → 96.0% | 95.5% | -0.5 |
| 114 | 89.6% → 95.8% → 95.8% → 95.8% → 95.8% | 94.6% | 91.7% → 96.2% → 97.6% → 97.6% → 97.6% | 96.1% | +1.6 |
| 115 | 89.8% → 91.5% → 94.1% → 94.1% → 94.1% | 92.7% | 90.4% → 94.8% → 94.8% → 94.8% → 94.8% | 93.9% | +1.2 |

"Supported" needed p at or below 0.05 and a mean of at least one point. Neither holds. "Evidence against" needed a mean at or below zero. That does not hold either.

### 19.3 What this does and does not say

- **A gain from carried knowledge is not shown, in the case most favourable to it.** The registration said beforehand how this would be read: if no gain shows with the same fields and lessons that name them, a strong trainer finds these things for itself in the first round. The cold runs did: after one round they stood at 89.6% to 93.9% with nothing carried in.
- **It is not evidence against a gain either.** The mean is above zero and three of five pairs are positive. Five pairs cannot tell +0.8 points from none.
- **The lessons were read, checked and used.** Each warm run started with 9 carried lessons, 45 in all. The trainer named 3 to 5 of the 9 in each run as what a proposal rested on, 19 of 45 in all, and 17 of those under a proposal the gate accepted. Two lessons were named in all five runs: a field that is never printed can be looked up from a printed one, and a field with no line of its own may still be derived from a line worded differently. Three were named in none.
- **Code's check screened them.** A check was on record for 35 of the 45, and 31 held on the new instance. The trainer named none of the four that did not hold.
- **How the carried lessons ended.** By the end of the runs 17 of the 45 had worked on the new instance and were promoted, 23 were still unverified, 2 were disputed and 3 retired.
- **The first round, the last round and the locked test, reported and not tested.** After the first round the warm run was ahead in three of five pairs, by 0.5 points on average. At the last round it was ahead in four of five, by 0.9 points. On the locked test against the truth it was ahead in three of five, by 0.2 points.
- **Cost.** The two arms cost the same: $29.73 for the five cold runs and $28.79 for the five warm ones.
- **What it would take to settle.** If the true gain were the 0.8 points seen here, with the spread seen here, about 15 pairs would be needed to show it. That is a planning figure from five pairs, not a result. A gain of that size is below the one point the registration named as the smallest that matters.

### 19.4 What else the ten runs show

Reported as the registration said, and not judged by it.

- **All ten runs pass 16 of 16 checks.**
- **Every run learned its instance.** On the locked test against the truth the ten runs score 94.0% to 97.6%, from 52.0% to 53.5% with the empty bundle.
- **Of 22 labels the trainer and the senior both marked as wrong in the cold runs, 22 are wrong in the sealed truth.**
- **Wrong labels reproduced.** Eight of the ten shipped bundles reproduce none or one of the 30 to 36 wrong labels in their test split. Both runs of pair 113 reproduce 2 of 31. The old criterion S2 would count that against the cold run. It is not judged here, and it has the fault described in section 16.5.

### 19.5 Deviations and limits

- **Run as registered, with one departure from "run once".** While the last pair was running, the owner asked to see the first four, and their scores were shown. Nothing was changed after the look: the code was frozen, the number of pairs was fixed, and the last pair was already running. The registered script was then run once on all five pairs.
- **Interruptions.** The job that ran the pairs was stopped twice by a two-hour limit on background jobs. Both runs of pair 113 were resumed from their records in their first round, and the cold run of pair 115 was resumed during its locked test, after its five rounds. Every run records the frozen commit `334cede` in its `config.json`.
- **Cost.** $58.52, against about $47 estimated before the runs.
- **Limits:** synthetic text documents; one family of problems; five pairs; one source run and nine lessons; instances that differ in their tables and conventions and not in their fields; a strong trainer that may not need the help. A store built up over many instances was not tested.
- **What it means for the project.** Carried knowledge has now been tested three times with the pass mark written first, on fifteen new instances, and a gain has not been shown once. The parts work as built: lessons travel, code checks them on the new data, and the trainer uses the ones that hold. What is missing is room. On these problems the trainer reaches about 90% in its first round alone, and the lessons tell it what it would find anyway. Whether a harder problem or a weaker trainer leaves more room has not been tested.

## 20. A weaker trainer, asked for more rounds

Every run so far has one shape: the first bundle takes the extractor most of the way, a round or two add a few points, and then the curve is flat. One reading is that these problems are too easy for a Sonnet trainer, so nothing is left to learn later. The owner asked for the test that reading points to: a weaker trainer and twice the rounds. It was run under a fourth registration, [`prereg/T4.md`](prereg/T4.md), whose draft and final versions were committed before the first run. The table of every run is [`results/T4/analysis.md`](results/T4/analysis.md), and the counts beside it are in [`results/T4/facts.md`](results/T4/facts.md).

![A weaker trainer asked for ten rounds, beside the stored Sonnet runs](img/weaker_trainer.png)

### 20.1 What was run

- **The trainer is Haiku in place of Sonnet.** The extractor is Haiku and the senior is Opus, as in every run, and the senior is on.
- **Ten rounds were asked for, in place of five,** with two steps a round.
- **The five instances are those of the third transfer test** (data seeds 111 to 115), with nothing carried in. The package code is the code of that test, unchanged.
- **The measure is the late gain:** validation against the sealed truth after round 10, minus the same after round 5. A round a run did not make counts with the last bundle it sealed.
- **A late jump was defined beforehand:** a round from round 4 on in which the score rises 3 points or more after two rounds that each moved less than 1 point.
- **The comparison costs nothing and is not tested:** the stored Sonnet runs on the same instances, `runs/T-111-cold` to `runs/T-115-cold`.
- A pilot on the development instance found no defect and is not counted. It ended after round 5 because code found nothing left to fix, which showed before the test that asking for ten rounds does not make a run take ten.

### 20.2 The verdict

| | |
| --- | --- |
| **Verdict by the registered rule** | **Evidence against** |
| Late gain, round 10 minus round 5, by run | 0.0, 0.0, 0.0, 0.0 and 0.0 points |
| Runs with a positive late gain | 0 of 5 |
| One-sided p for "the late gain is above zero" | 1.0 |
| Runs with a late jump | 0 of 5 |

| Data seed | Rounds made of 10 | Validation against the truth, round by round as made | Last round it rose | How the run ended | Final validation, Haiku / stored Sonnet | Locked test, Haiku / stored Sonnet |
| --- | --- | --- | --- | --- | --- | --- |
| 111 | 6 | 84.0% → 94.0% → 94.0% → 94.0% → 94.0% → 94.0% | 2 | Code stopped it: the trainer asked to fix a field code had closed | 94.0% / 95.9% | 94.0% / 95.4% |
| 112 | 5 | 90.6% → 91.5% → 94.9% → 94.9% → 94.9% | 3 | The trainer chose to stop | 94.9% / 93.4% | 95.8% / 94.0% |
| 113 | 2 | 93.5% → 93.5% | 1 | The trainer chose to stop | 93.5% / 96.6% | 91.5% / 95.6% |
| 114 | 3 | 82.5% → 87.9% → 87.9% | 2 | The trainer chose to stop | 87.9% / 95.8% | 87.5% / 96.4% |
| 115 | 6 | 73.4% → 89.5% → 91.7% → 91.7% → 91.7% → 91.7% | 3 | The trainer chose to stop | 91.7% / 94.1% | 94.3% / 97.1% |

"Supported" needed all five late gains to be positive and a mean of at least one point. "Evidence against" needed a mean at or below zero with at most one run above zero. All five are zero.

### 20.3 What this does and does not say

The registration said beforehand how each result would be read. Evidence against would show that the plateau is not the strong trainer's doing: a weaker trainer also stops, sooner or lower.

- **Every run stopped by itself.** The runs made 6, 5, 2, 3 and 6 of the ten rounds. In four the trainer chose to stop. In one code stopped it, when the trainer asked to fix a field that code had closed for want of fixable errors. The registration counts a run that stops as a late gain of zero, and says that this is the answer to "does it keep getting better".
- **No run improved after round 3.** The score last rose in round 2, 3, 1, 2 and 3. The two runs that reached round 6 had made their last accepted change in round 2 and round 3. After the last accepted change the five trainers made 12 more proposals, and none was accepted.
- **The weaker trainer stopped lower.** Its final validation score is below the Sonnet run's on four of five instances, by 2.7 points on average, and after the first round by 6.7 points. On the locked test it is lower on four of five, by 3.1 points. It stopped sooner on two instances and later on three.
- **It stopped with things left to learn.** On the locked test there are 9 fields where the Haiku trainer's bundle is 10 points or more below the Sonnet trainer's on the same instance, and 2 where it is above. The plainest case is `priority` on instance 114: 0.0% against 71.1%. The Haiku trainer stopped there after writing that no mapping it had tested had support. So the weaker trainer's plateau is not the ceiling of the problem. It is the limit of what that trainer found.
- **Nothing here is delayed learning.** No run shows a late jump, and the curves have the shape of every earlier run.
- **It does not say that more rounds cannot help.** No run made rounds 7 to 10. The test shows that the system, as built, does not use the rounds it is given. What a trainer made to go on would do was not tested.
- **The comparison with Sonnet is reported, not tested.** The Sonnet runs were asked for five rounds, and their curves are continued flat by assumption.

### 20.4 What else the five runs show

- **All five runs pass 16 of 16 checks.**
- **Every run learned its instance from zero,** to 87.5% to 95.8% on the locked test against the truth, from about 53% with the empty bundle.
- **The senior was asked more and cost most.** There were 34 consultations, against 18 in the five Sonnet runs. Of the $26.45 the five runs cost, the senior is $16.22, the extractor $8.97 and the Haiku trainer $1.28. The five Sonnet runs cost $29.73, so the cheaper trainer saved about a tenth and ended about three points lower.
- **Of 33 proposals, 19 were accepted,** 10 changed nothing and 4 were rejected.
- **Of 22 labels the trainer and the senior both marked as wrong, 22 are wrong in the sealed truth.** The shipped bundles reproduce 0, 1, 0, 0 and 0 of the wrong labels in their test splits.

### 20.5 Deviations and limits

- **Run as registered.** The analysis was run once on all five runs, and the scores by round were not looked at before the last run finished. When the job was restarted, the last log lines of the two finished runs were read: the locked-test score against the labels, and the cost.
- **One interruption.** A two-hour limit on background jobs stopped the job once. Run 113 was resumed inside its round 2 and run 114 at the start of its round 3. The package, scripts, tests and data were identical to the frozen commit `8ee1b4c` when the analysis ran.
- **Cost.** $26.45 for the five runs and $4.13 for the pilot, against $35 to $50 estimated before the pilot.
- **Limits:** five runs; one family of problems; synthetic text documents; a comparison arm that is stored, shorter and not tested against; and no run that went past round 6.
- **What it means for the project.** The flat curve does not come from a trainer too strong for the problem. A weaker trainer gives the same curve, lower. Two things end a run: the trainer judges that nothing it can defend is left, and code closes a field when fewer than two of its errors could carry a fix. More rounds change neither. Where the weaker trainer ended lower, the stronger one had found a rule on the same data, so the gap is in what the trainer can find and not in how long it is given. Whether the senior could close that gap, by challenging a stop instead of only answering questions, has not been tested.

## 21. Two small checks: the gate on a trained bundle, and a replay of the pattern step

Two questions on the list of section 17.7 needed a few dollars each. The owner asked for all open questions to be answered, and these two were run first.

### 21.1 How often the gate accepts when nothing changed, on a trained bundle

Section 17.3 measured this for the empty bundle from stored records. A trained bundle is the case that matters in use, and it needed new extractor runs. [`scripts/gate_null_trained.py`](../scripts/gate_null_trained.py) took the shipped bundle of each of five stored runs, `T-111-cold` to `T-115-cold`, on working copies. It ran each bundle over its 60 training cases until there were 8 repeats, and split them into four pairs. Each ordered pair of pairs is a comparison in which nothing differs. Each was put to the gate as it is now, with each field in turn as the target, and with the gate's own rule of two more repeats a side when a result is near its limit.

| | Comparisons | Target reached its threshold | Accepted by the gate |
| --- | --- | --- | --- |
| One field as the target, trained bundle | 1,080 | 0 | **0** |
| One field as the target, empty bundle (section 17.3) | 834 | 4 | 3 (0.4%) |
| Every field as the target, trained bundle | 60 | | 2 (3.3%) |

- **For one field, the gate accepted nothing in 1,080 tries.** A fix step aims at one to three fields, so this is the case the loop meets after its first bundle.
- **A trained bundle is quieter than an empty one.** In 882 of the 1,080 comparisons the two sides did not differ at all on the target. On the empty bundle that was 418 of 834.
- **Where the two sides did differ, the noise estimate is a little small.** The gain over its standard error has a root mean square of 1.17, against 1.0 for an exact estimate, and reaches 2 in 4.0% of those comparisons, against 2.3%. The minimum gain of two cells kept every one of them out.
- **With every field as the target, two of 60 were accepted, both on one instance.** There the same ratio, counted by case, is 1.77. Few cases vary on a trained bundle, and two repeats often catch none of that variation, so the estimate comes out too small. The loop uses a whole-bundle target only for the first bundle, which starts from the empty one. A second whole-bundle rewrite on a trained bundle would be judged too leniently.
- **What this measurement is not.** The comparisons are not independent: four pairs of repeats give twelve ordered comparisons, each pair is used in both directions, and every field uses the same repeats. Five bundles of one problem family. Read the rates as orders of magnitude.

It cost $2.01: 1,680 extractor calls. The counts are in [`results/gate-null-trained/facts.md`](results/gate-null-trained/facts.md).

### 21.2 Does counting errors by pattern make the trainer write a general fix?

Section 15.7 said what a test of the pattern step needs: the same evidence put to the trainer several times with the step off and on, and a check by code. That replay was registered in [`prereg/R1.md`](prereg/R1.md) and run.

- **The step replayed** is one fix step of `G2-medium`, a run made before the pattern step existed. Its notes name a letter printed for a digit in three cases, showing `B` twice and `O` once. A third letter, `l`, is printed in four other cases the notes do not cover.
- **The replay** sets a copy of that run back to the moment before the step and runs the fix step of the present code, five times with `method.generalise` off and five times with it on. Asking the senior and the journey graph are off in both.
- **The check:** the edits are applied to the bundle of that moment, and the extractor is run on all 17 cases printed with a letter for a digit. A replay covers the unseen letter if at least 3 of the 4 cells printed with `l` are right.

| | |
| --- | --- |
| **Verdict by the registered rule** | **Not shown at this sample size** |
| Covers the unseen letter, pattern step on | 1 of 5 |
| Covers the unseen letter, pattern step off | 0 of 5 |
| One-sided Fisher exact p | 0.5 |

| Replay | Pattern step | Fix written | Letters the fix names | Cells printed with the unseen letter, right | Cells printed with a seen letter, right | Covers the unseen letter |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | off | tool | `B` `O` | 2 of 4 | 11 of 13 | no |
| 1 | on | tool | `B` `O` `l` `I` | 4 of 4 | 11 of 13 | yes |
| 2 | off | tool | `B` `O` | 1 of 4 | 11 of 13 | no |
| 2 | on | tool | `B` `O` | 1 of 4 | 11 of 13 | no |
| 3 | off | tool | `B` `O` | 1 of 4 | 11 of 13 | no |
| 3 | on | tool | `B` `O` | 0 of 4 | 11 of 13 | no |
| 4 | off | tool | `B` `O` | 1 of 4 | 11 of 13 | no |
| 4 | on | tool | `B` `O` | 0 of 4 | 11 of 13 | no |
| 5 | off | tool | `B` `O` | 1 of 4 | 11 of 13 | no |
| 5 | on | tool | `B` `O` | 2 of 4 | 11 of 13 | no |

- **The step did not reliably change what the trainer wrote.** With it on, four of five trainers wrote the tool for the two letters in their notes, as all five did with it off. The instruction they were shown says to write the fix for the pattern and to give the tool a test for an instance not seen.
- **One did what the step asks.** Its tool corrects `l` and `I` as well, its diagnosis says so, and all four unseen cells came out right.
- **Earlier trainers generalised more often without the step.** Section 15.6 counts five of six runs that wrote this fix for a class of letters unprompted. Those wrote a card rule in the first bundle, from reading cases. Here the trainer writes a tool from three notes, and a tool invites listing.
- **Limits:** one step, one pattern, five replays an arm, a reconstructed state, and a pattern the instructions once named.

It cost $1.42.

## 22. Carried knowledge with the weaker trainer

Three tests had not shown that carried knowledge makes learning faster. The reading after the third was that a strong trainer finds these things for itself in the first round, so the lessons had no room to help. Section 20 then showed a trainer with room: the Haiku trainer ends lower and leaves fields unsolved. The owner asked for the open questions to be answered, and this one was run under a fifth registration, [`prereg/T5.md`](prereg/T5.md), committed before the first run. The tables of every run are [`results/T5/warm/analysis.md`](results/T5/warm/analysis.md) and [`results/T5/store/analysis.md`](results/T5/store/analysis.md), and the counts beside them are in [`results/T5/facts.md`](results/T5/facts.md).

### 22.1 What was run

- **Nothing carried in:** the five runs of section 20, as stored. Haiku trainer, ten rounds asked for, instances 111 to 115.
- **Nine lessons carried in:** five new runs with the same command and the nine lessons of the third test, left by one Sonnet run on another instance of the problem.
- **A built-up store carried in:** five new runs that start with what a chain of five Sonnet runs left. Each run of the chain started with the lessons of the run before, on a new instance. The store grew from 9 lessons to 29. None of the five test instances is in the chain.
- **The measure is that of the first three tests:** the mean over rounds 1 to 5 of validation against the sealed truth, computed by the same script, unchanged.
- **Two hypotheses, each tested at 0.05 with no correction:** the nine lessons beat nothing, and the store beats nothing.
- A pilot on the development instance found no defect and is not counted.

### 22.2 The verdicts

| | The nine lessons | The built-up store |
| --- | --- | --- |
| **Verdict by the registered rule** | **Not shown** | **Not shown** |
| The measure, carried minus nothing, by instance | −8.0, +0.1, +1.7, +10.2 and +7.1 points | −8.7, −2.7, +2.4, +4.2 and +4.1 points |
| Mean difference | +2.2 points | −0.1 points |
| Pairs where the carried arm was higher | 4 of 5 | 3 of 5 |
| One-sided p | 0.2188 | 0.5625 |

| Data seed | Nothing carried: measure | Nine lessons: measure | Built-up store: measure | After round 1: nothing / nine / store | Where the run ended: nothing / nine / store | Rounds made: nothing / nine / store |
| --- | --- | --- | --- | --- | --- | --- |
| 111 | 92.0% | 84.0% | 83.3% | 84.0% / 73.6% / 68.4% | 94.0% / 93.9% / 94.1% | 6 / 8 / 5 |
| 112 | 93.3% | 93.4% | 90.6% | 90.6% / 92.3% / 80.4% | 94.9% / 93.7% / 93.8% | 5 / 4 / 4 |
| 113 | 93.5% | 95.2% | 95.9% | 93.5% / 95.2% / 93.5% | 93.5% / 95.2% / 96.5% | 2 / 3 / 4 |
| 114 | 86.8% | 97.0% | 91.0% | 82.5% / 94.2% / 79.3% | 87.9% / 97.8% / 94.8% | 3 / 4 / 5 |
| 115 | 87.6% | 94.8% | 91.8% | 73.4% / 94.1% / 87.0% | 91.7% / 95.2% / 94.4% | 6 / 3 / 7 |

"Supported" needed p at or below 0.05, which five pairs give only when all five are positive. In both arms instance 111 is about 8 points lower with carried knowledge.

### 22.3 What this does and does not say

The registration said beforehand how each result would be read.

- **Carried knowledge is still not shown to help.** "Not shown" for the nine lessons was to take the reading of the third test away: here there was room, the lessons name the fields and code checks them, and the trainer was not shown to be faster. Either room was not what was missing, or five pairs are too few to see what the lessons do.
- **The nine lessons point the right way and do not reach the bar.** Four of five pairs are higher and the mean is +2.2 points. After round 1 the score is 5.1 points higher on average. The fifth pair is 8.0 points lower.
- **The built-up store was not better than the nine lessons.** Its mean is −0.1 points, and after round 1 it is 3.0 points lower than nothing, higher in one pair of five. The two carried arms were not tested against each other.
- **The store was mostly not tried.** Of the 145 lessons carried into the five store runs, the trainer named 25 under a proposal, and 109 ended as unverified. Of the 45 carried into the nine-lesson runs it named 23.
- **Code's check of a carried lesson mostly held.** 32 of 36 checks held for the nine lessons and 68 of 80 for the store.
- **Both arms share one baseline.** Instance 111 is low in both because the run with nothing carried rose fast there. The two results are not independent.
- **It does not show that carried knowledge is useless,** or that a larger store is worse. Neither verdict is "evidence against".
- **The lessons come from runs with a Sonnet trainer.** Nothing here is about a trainer learning from lessons of its own kind.

### 22.4 What else the runs show

- **Where the runs ended.** With the nine lessons 2.7 points higher than with nothing, in three of five pairs. With the store 2.3 points higher, in four of five. On the locked test: 2.7 points higher with the nine lessons, and 2.9 with the store over the four pairs that have a test. None of this was tested.
- **Carried knowledge cost more.** $26.45 with nothing, $29.96 with the nine lessons and $38.33 with the store. The senior is $20.31 and $25.94 of the two carried arms.
- **One run reached its spending cap.** `T5-111-store` spent its $10 inside round 6 and has no locked test. The registration says such a run is analysed as it stands. Its rounds 1 to 5 are sealed.
- **One run fails a check.** `T5-114-warm` passes 15 of 16: the trainer wrote an experiment number into a card note and it reached 73 extractor prompts. No case identifier is in them, and the shipped bundle does not hold the note. The other nine runs and the four runs of the chain pass 16 of 16. *Fixed since:* the lint refuses a bundle that names an experiment or a knowledge item, so such a note is turned back before any run. Checked with the lint as it is now, the same run reports 14 of 16: the note is also caught where it sits, in the stored bundle version, so one defect fails two checks.
- **Suspect labels.** With the nine lessons 20 labels were marked as wrong and all 20 are. With the store 23 were marked and 20 are.

### 22.5 Deviations and limits

- **Each analysis was run once, on all five pairs.** The analysis of the nine lessons was run when its five runs were in, while three store runs were still to finish.
- **One run was given the start of a round it should not have had.** `T5-113-warm` had ended in round 3 and was cut off during its locked test. On restart the driver began a round 4. It was stopped two minutes later, after 13 model calls and no proposal. The bundle did not change, and the locked test was taken on it. *Fixed since:* a run records that it owes its locked test, and `amls run` on such a run takes the test and makes no new round.
- **The arms are 13 days apart.** The arm with nothing was made on 15 December and the others between 16 and 28 December, because of a usage limit, a two-hour limit on background jobs and a machine that was off for ten days. [`results/T567-run-notes.md`](results/T567-run-notes.md) lists each interruption.
- **The arm with nothing was already run and its scores were known** when the test was registered. The measure and the rule are those of the third test, unchanged.
- **Cost.** $68.29 for the ten runs of the two arms, against about $45 estimated. $17.94 for the four new runs of the chain and $4.50 for the pilot.
- **Limits:** five pairs; one family of problems; synthetic text documents; lessons from a stronger trainer.

## 23. The weaker trainer with and without the senior

The senior is the most expensive agent: in the runs of section 20 it is 61% of the cost. Whether it makes a run end higher had never been tested. Four runs meant to test it were paused long ago and their records were not kept. The owner asked for the question to be answered, and it was run under a sixth registration, [`prereg/T6.md`](prereg/T6.md), committed before the first run. The table of every run is [`results/T6/analysis.md`](results/T6/analysis.md).

### 23.1 What was run

- **With the senior:** the five runs of section 20, as stored. Haiku trainer, ten rounds asked for, instances 111 to 115.
- **Without the senior:** five new runs with the same command and two things changed. `--no-senior` turns off the lessons the senior writes after each round and its check of suspect labels. A flow file turns off the consultations. No call went to the senior in any of the five runs.
- **The measure is where the run ends:** validation against the sealed truth of the last bundle it sealed, with the senior minus without.
- A pilot on the development instance found no defect and is not counted.

### 23.2 The verdict

| | |
| --- | --- |
| **Verdict by the registered rule** | **Not shown** |
| Final validation, with the senior minus without, by instance | +0.5, +7.7, −0.7, −7.1 and −0.5 points |
| Mean difference | −0.04 points |
| Pairs where the senior's arm ended higher | 2 of 5 |
| One-sided p for "with the senior ends higher" | 0.5625 |

| Data seed | Final validation, with / without | Rounds made, with / without | Locked test, with / without | Proposals (accepted), with / without | Cost, with / without |
| --- | --- | --- | --- | --- | --- |
| 111 | 94.0% / 93.5% | 6 / 8 | 94.0% / 92.7% | 9 (3) / 14 (6) | $6.35 / $4.47 |
| 112 | 94.9% / 87.2% | 5 / 3 | 95.8% / 87.8% | 8 (6) / 4 (3) | $8.01 / $1.85 |
| 113 | 93.5% / 94.3% | 2 / 3 | 91.5% / 92.4% | 3 (2) / 4 (3) | $2.21 / $1.35 |
| 114 | 87.9% / 95.0% | 3 / 9 | 87.5% / 94.8% | 3 (3) / 14 (6) | $2.72 / $2.95 |
| 115 | 91.7% / 92.2% | 6 / 6 | 94.3% / 95.4% | 10 (5) / 10 (6) | $7.16 / $2.50 |

"Supported" needed p at or below 0.05 and a mean of a point or more. "Evidence against" needed a mean at or below zero with at least four of five pairs at or below zero. The mean is below zero but only three pairs are, so the result is "not shown".

### 23.3 What this does and does not say

- **The question stays open.** The five differences run from −7.1 to +7.7 points and average to nothing. Five pairs cannot tell a difference of a point or two from none.
- **The two large differences point in opposite directions.** On instance 112 the senior's arm ended 7.7 points higher. On instance 114 the arm without it ended 7.1 points higher. The other three pairs are within a point. The locked test says the same: a mean difference of 0.0 points.
- **The senior's arm was higher early.** Over rounds 1 to 5 its mean validation score is 5.9 points higher. Most of that is instance 111, where the run without the senior had no change accepted in its first two rounds. This was registered as reported, not tested.
- **The senior doubled the cost.** The five runs cost $26.45 with it and $13.12 without.
- **One of its roles has no stand-in.** With the senior, 22 labels were marked as wrong and all 22 are wrong in the sealed truth. Without it none was marked, because the check is the senior's. The shipped bundles reproduce 1 wrong test label in the five runs with the senior and 3 in the five without.
- **It does not show that the senior is of no use.** "Not shown" is not "evidence against". And the test sees the whole senior: if one role helps and another harms, it sees only the sum.

### 23.4 Deviations and limits

- **The analysis was run once, on all five pairs.** Before it, the last lines of run logs had been read while checking progress.
- **The arms are 13 days apart.** The runs with the senior were made on 15 December and the runs without it between 16 and 28 December, because of interruptions: a usage limit, a two-hour limit on background jobs and a machine that was off for ten days. Two runs waited inside a round. One run was cut off during its locked test and took only the test when it was restarted. [`results/T567-run-notes.md`](results/T567-run-notes.md) lists each.
- **The arm with the senior was already run and its scores were known** when the test was registered.
- **Cost.** $13.12 for the five new runs and $2.38 for the pilot.
- **Limits:** five pairs; one family of problems; synthetic text documents; one weaker trainer.

## 24. A stopped run made to go on

Section 20 ended on what it had not tested: no run made rounds 7 to 10, so nothing showed what a trainer made to go on would do. This test makes it go on. It was run under a seventh registration, [`prereg/T7.md`](prereg/T7.md), committed before the first run. The table of every run is [`results/T7/analysis.md`](results/T7/analysis.md).

### 24.1 What was run

- **Each of the five runs of section 20 was copied,** records and all. The source runs are not touched.
- **In the copy the trainer's move `stop` is switched off** in the flow file, and the spending cap is set to $20 for the whole run.
- **The copy runs on until round 10** or until code finds nothing a proposal could be judged on, and then takes the locked test again. That is counted as its second use.
- **The measure is the gain:** validation against the sealed truth at the end of the copy, minus the same for the run it continues.
- **The gain can hardly be negative,** because a bundle is shipped only if validation does not fall. The registration therefore asked for a gain in all five runs.

### 24.2 The verdict

| | |
| --- | --- |
| **Verdict by the registered rule** | **Not shown** |
| Gain of the continued run over the run that stopped, by instance | 0.0, 0.0, +1.7, +8.1 and 0.0 points |
| Mean gain | +1.9 points |
| Runs with a gain | 2 of 5 |
| One-sided p for "the gain is above zero" | 0.25 |

| Data seed | Rounds before the stop | Rounds added | Validation against the truth, at the stop → at the end | Gain | Proposals added: accepted, no change, rejected | Fields of the accepted | Locked test, first use → second | Cost added |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 111 | 6 | 1 | 94.0% → 94.0% | 0.0 | 0, 0, 0 | none | 94.0% → 94.0% | $0.00 |
| 112 | 5 | 2 | 94.9% → 94.9% | 0.0 | 0, 1, 0 | none | 95.8% → 95.8% | $1.07 |
| 113 | 2 | 4 | 93.5% → 95.2% | +1.7 | 2, 3, 0 | `asset_tag`, `priority` | 91.5% → 95.1% | $3.79 |
| 114 | 3 | 6 | 87.9% → 96.0% | +8.1 | 5, 3, 1 | `asset_tag`, `priority`, `warranty` | 87.5% → 96.2% | $9.51 |
| 115 | 6 | 1 | 91.7% → 91.7% | 0.0 | 0, 0, 0 | none | 94.3% → 94.3% | $0.25 |

Two runs gained and three did not. The registration named this beforehand as the likely case and as "not shown".

### 24.3 What this does and does not say

- **The two runs that had stopped earliest gained.** Run 113 had stopped after round 2 and run 114 after round 3. Made to go on, they made 4 and 6 more rounds and had 2 and 5 more proposals accepted. On these two instances the trainer's stop was early.
- **The three runs that had stopped later gained nothing.** Their continuations made one or two rounds, no proposal was accepted, and code ended them. The registration said what that means: the stop was code's in effect, whoever spoke it.
- **Instance 114 is the clearest case.** Section 20 named it: the field `priority` was 0.0% right on the locked test, and the trainer had stopped after writing that no mapping it had tested had support. The continuation had fixes accepted on `priority`, `warranty` and `asset_tag`, and validation went from 87.9% to 96.0%.
- **The gap to the stronger trainer shrank.** After the continuations the Haiku trainer's final validation score is 0.8 points below the stored Sonnet runs on average. It was 2.7 points below. On the locked test the gap is 0.6 points, from 3.1. This is reported, not tested.
- **No continuation went to round 10.** They made 7, 7, 6, 9 and 7 rounds in all. With the stop off the trainer asked for it anyway, and code refused it 6 times.
- **It does not show that going on helps in general.** Two runs of five gained, and five runs cannot separate "the earliest stops were too early" from chance.
- **Switching the stop off is not a design.** It takes the trainer's choice away. A check of the stop before it is honoured was built after this test: with `moves.stop.review` on, the senior reviews the stop and may ask for one more step on one field ([design, section 3.5](design.md#35-the-trainers-loop-is-a-file)). It is off by default. Section 25 runs it with real models.

### 24.4 Deviations and limits

- **Run as registered.** The analysis was run once, on all five runs. No continuation was interrupted. All five pass 16 of 16 checks.
- **The continuations ran 13 days after their sources,** on 28 December against 15 December.
- **Cost.** $14.62 added by the five continuations, against "at most about $30" registered. Run 114 spent $12.23 in all, above the $10 cap of the run it continues.
- **Limits:** five runs; one family of problems; synthetic text documents; one weaker trainer; a locked test used a second time, which the measure does not use.

## 25. The stop check, with real models

Section 24 ended on a check of the stop that was built and not run. This test runs it. It was run under an eighth registration, [`prereg/T8.md`](prereg/T8.md), committed before the first run. The table of every run is [`results/T8/analysis.md`](results/T8/analysis.md).

### 25.1 What was run

- **The five runs of section 20 were copied again,** records and all. They are the same sources as in section 24.
- **In the copy the stop check is switched on,** one line in the flow file, and the spending cap is set to $20 for the whole run. The stop stays the trainer's. When the trainer chooses it and a field is left on which a proposal could be judged, the senior reviews the stop once. It agrees, or it asks for one step on one field.
- **The copy runs on until round 10** or until a round makes no proposal, and then takes the locked test as its second use.
- **The measure and the rule are those of section 24:** the gain in validation against the sealed truth, and a gain in all five runs for "supported".
- **The registration said beforehand that "supported" was not expected,** because section 24 had found nothing to gain on three of the five. It fixed four counts by which the check would be read instead.
- **A pilot on development data came first** and cost $1.29. The senior set one stop aside and the step it asked for was accepted. It agreed with the next stop.

### 25.2 The verdict

| | |
| --- | --- |
| **Verdict by the registered rule** | **Not shown** |
| Gain of the continued run over the run that stopped, by instance | 0.0, 0.0, +0.5, +8.6 and 0.0 points |
| Mean gain | +1.8 points |
| Runs with a gain | 2 of 5 |
| One-sided p for "the gain is above zero" | 0.25 (the smallest possible with five runs is 0.0312) |

| Data seed | Rounds before the stop | Rounds added | Validation against the truth, at the stop → at the end | Gain | Proposals added: accepted, no change, rejected | Fields of the accepted | Locked test, first use → second | Cost added (of which reviews) | With the stop off (section 24): gain, cost added |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 111 | 6 | 1 | 94.0% → 94.0% | 0.0 | 0, 0, 0 | none | 94.0% → 94.0% | $0.00 ($0.00) | 0.0, $0.00 |
| 112 | 5 | 2 | 94.9% → 94.9% | 0.0 | 0, 1, 0 | none | 95.8% → 95.8% | $0.81 ($0.00) | 0.0, $1.07 |
| 113 | 2 | 5 | 93.5% → 94.1% | +0.5 | 1, 5, 2 | `priority` | 91.5% → 92.7% | $7.46 ($0.38) | +1.7, $3.79 |
| 114 | 3 | 6 | 87.9% → 96.5% | +8.6 | 5, 4, 0 | `asset_tag`, `follow_up`, `priority`, `warranty` | 87.5% → 96.7% | $7.44 ($0.16) | +8.1, $9.51 |
| 115 | 6 | 1 | 91.7% → 91.7% | 0.0 | 0, 0, 0 | none | 94.3% → 94.3% | $0.01 ($0.00) | 0.0, $0.25 |

Two runs gained and three did not, as in section 24, and the verdict is the same.

### 25.3 The reviews

Three stops were reviewed, all on instances 113 and 114. The senior set all three aside.

| Data seed | Stops the trainer chose | Review | Round | The senior's verdict | Field it named | The step it asked for | Accepted at that step or later | Cost of the review |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 111 | 0 | none: the trainer chose no stop | | | | | | |
| 112 | 2 | none: no field was left that the senior could name | | | | | | |
| 113 | 2 | R-0001 | 3 | go on | `warranty` | E-0004, no change | 1 | $0.21 |
| 113 | | R-0002 | 5 | go on | `priority` | E-0009, rejected | 0 | $0.18 |
| 114 | 2 | R-0001 | 7 | go on | `priority` | E-0010, no change | 1 | $0.16 |
| 115 | 1 | none: no field was left that the senior could name | | | | | | |

The registration fixed four counts. None is a test and none is a verdict.

| Reading of section 5 | Count |
| --- | --- |
| **The check caught an early stop:** the senior set a stop aside, and a proposal was accepted at that step or later | 2 instances of 5: 113 and 114 |
| **A false alarm:** the senior set a stop aside, and the step it asked for was not accepted | 3 of the 3 stops set aside |
| **The senior agreed** with a stop | 0 |
| **The check missed what T7 found:** T7 gained at least one point and this continuation gains less than one | 1 instance: 113, +0.5 here against +1.7 |

The first two counts hold together because the first counts a proposal accepted "at that step or later". No step the senior asked for was accepted. The accepted proposals came on later steps.

### 25.4 What this does and does not say

- **The senior never agreed with a stop.** Three reviews, three stops set aside. That does not show it can tell an early stop from a right one.
- **None of the three steps it asked for was accepted.** Two changed nothing and the gate rejected one.
- **In both runs a later step was accepted.** A stop with no proposal in its round ends the run, so those steps were made only because a stop had been set aside. On instance 113 that is the whole gain, +0.5 points for $7.46. On instance 114 it is the last 1.6 of the 8.6 points.
- **Most of the gain on instance 114 is not the check's.** Asked again in round 4, the trainer did not stop. Over rounds 4 to 6 four proposals were accepted and validation went from 87.9% to 94.9%. The first review came in round 7. The registration had named this case: the trainer is asked again and may choose a fix.
- **On the three other instances no review was made.** A review needs a field the senior can name, and none was left. So the stops the senior could have agreed with never reached it. What held on those instances was code's rule, not the senior's judgement.
- **Beside section 24, which is not a matched arm.** On instance 113 the stop off gained 1.7 points for $3.79, and the check gained 0.5 points for $7.46. On instance 114 the stop off gained 8.1 points for $9.51, and this continuation gained 8.6 points for $7.44.
- **A review is cheap and what follows it is not.** The three reviews cost $0.54 together. From its first review on, the two reviewed runs spent about $9.40 of the $15.72.
- **It does not show that the check makes a run end higher,** and it does not separate the check from asking the trainer again.

### 25.5 Deviations and limits

- **Run as registered.** The analysis was run once, on all five runs. No continuation was interrupted and none met the cap. All five pass 16 of 16 checks.
- **The continuations ran 13 days after their sources,** on 28 December against 15 December.
- **Cost.** $15.72 added by the five continuations, against "at most about $30" registered.
- **Limits:** the check was designed with these five runs known; five runs; one family of problems; synthetic text documents; one weaker trainer; a locked test used a second time, which the measure does not use.
