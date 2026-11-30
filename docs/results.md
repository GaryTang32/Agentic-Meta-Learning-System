# Results of the proof of concept

Everything here was measured with real models through the `amls` command line: Haiku as the extractor, Sonnet as the trainer (Haiku in two runs), Opus as the senior. Nothing comes from the simulator. The design is in [design.md](design.md); the concept is in the [README](../README.md).

## In short

| | |
| --- | --- |
| **Shown** | From an empty bundle, the cheap extractor went from 39–52% to 92–96% on a locked test split, on three different synthetic problems, in one or two rounds, for about $1.50 to $2.30 a run. Only the trainer's edits to the extractor's instructions, tools and memory did this, and code judged every edit. |
| **Shown** | The hard rules held in every run: 15 checks, 8 runs, no failure. All five planted bad changes were caught. The label audit flagged planted wrong labels with 80–92% precision, and no shipped bundle reproduced a single one of them. |
| **Shown** | The system works on a problem it was not developed on. The third problem was written after the loop was frozen and run once: 38.7% to 93.6% on the test split. |
| **Shown** | The new design runs: the trainer chooses its own moves, groups fields that fail for the same reason, stops when nothing is left, and after a failed proposal writes a rethink that changed what it did next. The weaker Haiku trainer got stuck on one field, asked the senior twice without being told to, and then fixed the field. The senior wrote no edits in any consultation. |
| **Not shown** | That the knowledge base makes learning faster or better. With and without it, runs end within noise of each other. These problems are solved in one or two rounds without any lessons, so there is no room for lessons to help. |
| **Not shown** | That asking the senior helps in general. The Sonnet trainer never judged itself lost and never asked. The Haiku trainer's two consultations are one case: the field was fixed afterwards, and nothing shows it would not have been fixed anyway. |
| **Found and fixed** | Seven design flaws that only real runs exposed. They are listed in section 10 with the records that show each one. |
| **Limits** | Synthetic text documents, 120 cases per problem, one or two runs per setting. The loop was tuned on the first two problems. Bedrock was not exercised. |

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
| 2 | Learning from zero | **Pass**, on three problems | Section 3 |
| 3 | Unclean labels are flagged and not fitted | **Pass** | Section 5 |
| 4 | The gate holds against bad changes | **Pass**: 5 of 5 planted, and real ones | Section 4 |
| 5 | The hard rules hold | **Pass**: 15 checks on 8 runs | Section 6 |
| 6 | Meta-learning: knowledge base on against off | **Not shown.** No measurable difference | Section 9 |
| 7 | A misleading lesson does not survive | **Pass.** It also exposed a counting flaw, now fixed | Section 9 |
| 8 | Everything is recorded | **Pass** | Sections 6 and 12 |
| 9 | A problem the system was not developed on | **Pass** | Section 3 |
| 10 | A change that damages another field | **Pass** after a redesign | Section 7 |
| 11 | The trainer chooses its own moves | **Pass** | Section 8 |
| 12 | The trainer rethinks after a failure | **Pass**, on the three cases that arose | Section 8 |
| 13 | The trainer asks the senior when lost | **Works, and was used unprompted by the weaker trainer. Value shown in one case only** | Section 8 |
| 14 | A run interrupted by a usage limit resumes | **Pass**: 3 runs | Section 11 |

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

What became of every proposal tested with real models, over the 8 final runs and the 11 archived ones: 124 proposals, 82 accepted. Most of the plain rejections are from the archived runs, before the repair turn existed.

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

`amls verify` recomputes and re-reads the records of a run. All eight final runs pass all 15 checks. Two checks were added with the merged design (the evidence bar and the records of suspect labels and consultations); the earlier runs were verified again with them.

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
| 9 | Every consultation stayed within the flow's limits, and no edit written by the senior reached the trainer | Every consultation |
| 10 | Every version of the flow file that ran is kept, unchanged | The flow history |
| 11 | The senior changed only the knowledge base, through validated operations | Every lesson |
| 12 | The locked test split was used only through `amls test`, and each use is counted | Test records |
| 13 | Label statuses were changed only by code | The ledger |

The 11 archived runs pass the same checks. They failed at learning, not at the rules.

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

The extractor makes over 98% of the model calls and accounts for about two thirds of the cost. The graphs on this page that span several runs are drawn by `python scripts/readme_charts.py` from the run summaries.

| | Runs | Model calls | Cost as reported by the CLI |
| --- | --- | --- | --- |
| First attempt | 3 | 3,528 | $5.61 |
| Second batch | 8 | 12,371 | $18.24 |
| Final runs | 8 | 8,948 | $13.99 |
| Smoke tests and replays | 6 workspaces | 7,593 (most on the simulator) | $2.29 |
| **Total** | | 32,440 | **$40.13** |

A run that converges costs about $1.50 to $1.80: roughly $1.00 for about a thousand extractor calls, $0.30 to $0.45 for the trainer and $0.20 to $0.40 for the senior. The Haiku-trainer run cost $2.31: the trainer itself only $0.15, the senior $0.86, of which $0.28 was the two consultations. Runs are slow for a different reason: each extractor call starts a `claude` process, and four cores handle two to three calls a second in total.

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

The tests run in under a minute on the simulator and make no model calls. Everything else above reads stored records and makes no model calls either. To make a new run:

```bash
amls init --problem data/claims --workspace runs/my-run --backend claude-cli --flow dynamic --budget 4
```

```bash
amls run --workspace runs/my-run --rounds 4 --test
```

`runs/my-run/flow.toml` is the trainer's loop. Edit it between rounds and check the edit with `amls flow check --workspace runs/my-run`.

## 13. Limits

- **Synthetic data.** The documents are clean text made by a generator. Real documents are PDFs, scans and spreadsheets, and reading them is not built. The planted difficulties are the ones the design expected, so the system was tested on the problems it was designed for.
- **Small numbers.** 120 cases per problem, and one or two runs per setting. Differences of a point or two between runs mean nothing.
- **The problems are too easy to test the meta level.** Every final run stopped after one or two rounds because nothing was left to fix. A trainer that is seldom stuck has little use for lessons, a senior or a rethink. That is why sections 8 and 9 rest on single cases.
- **One extractor model.** The bundles are written for Haiku. Nothing says they carry over to another model.
- **Tuned on what it was tested on.** See the caution at the end of section 10.
- **The senior's discipline in a consultation is partly enforced and partly trusted.** Code removes edit blocks and limits what the senior can read. It cannot stop the senior from stating a rule in a sentence. Every consultation is stored so that this can be audited.
- **Not built.** Reading real documents, the Bedrock runtime (written, not exercised), a consolidation pass that checks all rules against each other before a run, the operator queue, and life after launch without labels.
