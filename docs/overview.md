# Agentic Meta-Learning System

> Given only labelled examples and a method for learning, can a system work out a task for itself, keep getting better at it, and get better at *learning* along the way?

This repository holds the design and a working proof of concept of a **meta-learning trainer**.

**The idea in three sentences.** A cheap model does the work. A stronger model teaches it, only by editing what the cheap model is given, and code decides from measured runs which edits are kept. Everything that happens is recorded with its evidence, so the system also learns which kinds of fix work, and starts the next problem ahead.

| Part | What it does |
| --- | --- |
| **Extractor** · cheap model | Fills in the fields of each case. It is the only place a value is ever produced |
| **Trainer** · mid-tier model | Studies labelled cases and the extractor's mistakes. Writes the rules, tools and memory the extractor runs with, and never extracts itself |
| **Senior** · top-tier model | Distils what happened into a knowledge base. When the trainer is in doubt it asks the senior, who answers with questions and a direction to test, never with edits, in a conversation with a fixed round limit |
| **Code** | Scores every run, checks every proposal and decides whether a change is kept. No agent can edit it |
| **Notes before rules** | The trainer writes a note for each error before it writes any rule, and a rule needs several cases behind it. That keeps it from fitting noise in the labels |
| **Patterns** | Code counts the errors by the form of the mistake. Several cases of one pattern get one general fix. A single case gets none |
| **Journey graph** | A graph database the trainer writes to and reads during a run: the error types, the causes found, the fixes tried for each and how they fared |
| **The loop is a file** | Which moves the trainer may make, which thinking skills it can load and when it may ask for help are settings a person can edit |

The problem it is designed for is document extraction: 400 cases, over 1,600 raw documents and 16 fields per case, which is 6,400 labelled cells. That dataset has not been used yet. Everything measured so far is on five synthetic problems of the same kind, each with 120 cases of plain-text documents and a sealed file of true values.

| | |
| --- | --- |
| **Design** | The blueprint in [`docs/blueprint.md`](blueprint.md), merged with what the runs taught. This page explains the merged design; [section 13](#13-what-changed-since-the-blueprint) lists every difference. |
| **Proof of concept** | Built and run with real models on five synthetic problems, 82 complete runs and 11 runs continued past their stop. Fifty of the runs and ten of the continuations are eight tests whose pass marks were written before the runs, and five are a first check of the latest fixes. See [Proof of concept](#12-proof-of-concept). |
| **How far the evidence goes** | An audit of every claim against the records. Inside one run the method is sound. Across runs the evidence is thin, and the claim in the name, that the system gets better at learning, is not shown. See [How far the evidence goes](#how-far-the-evidence-goes). |
| **Noisy data** | The fourth problem has noise planted on purpose. With 15% of labels wrong the shipped bundle scores 88.8% against the true values and reproduces none of the wrong labels. See [The noisy problem](#the-noisy-problem). |
| **Not built yet** | Reading PDFs, scans and Excel files; the real dataset. The Bedrock backend is written and has never been run. |

**The result so far, in one graph.** Each row is one of the 17 runs made before the pre-registered tests, with real models: where the cheap extractor starts with nothing, and where it ends with the bundle the trainer wrote for it. The 35 runs of the four registered tests have [their own graphs](#a-pre-registered-test-a-fresh-problem-and-transfer). The black tick is the most a bundle could score against the labels. In the rows for the invoices problem many labels are wrong on purpose, so the tick is lower; scored against the true values those runs reach 88 to 94%.

![Every run, from an empty bundle to the shipped bundle](img/overview.png)

**Pictures on this page**

| To see | Go to |
| --- | --- |
| The whole system in one diagram | [Section 1](#1-the-idea-in-one-picture) |
| One learning round, step by step | [Section 4](#4-one-learning-round) |
| One real error followed from the page to the shipped bundle | [Section 5](#5-one-error-from-the-page-to-the-shipped-bundle) |
| The code: its layers, what it records, where a run's calls and cost go | [Section 11](#11-how-it-is-built) |
| How a rule is earned from notes | [Notes first, rules after](#notes-first-rules-after) |
| How several errors become one fix, and one error none | [Generalise before you fix](#generalise-before-you-fix) |
| What a fix for the pattern would have added, run by run | [One fix for a pattern](#one-fix-for-a-pattern-none-for-one-label) |
| What the journey graph holds and who writes it | [The journey graph](#the-journey-graph) |
| When the trainer must ask the senior | [Asking the senior](#asking-the-senior) |
| One fix step from start to finish | [One fix step, end to end](#one-fix-step-end-to-end) |
| A real conversation between trainer and senior | [A real conversation](#a-real-conversation) |
| A real run's journey graph, drawn | [The journey graph](#the-journey-graph) |
| A test with its pass marks written first: a fresh problem, with and without carried knowledge | [A pre-registered test](#a-pre-registered-test-a-fresh-problem-and-transfer) |
| The same problem run five times as the design changed: accuracy, cost, who was asked | [Graph and asking, measured](#graph-and-asking-measured) |
| What the gate checks | [The gate](#the-gate) |
| A real bundle's history, version by version | [Section 7](#7-the-bundle-what-the-extractor-loads) |
| What every tested proposal came to | [Results](#results) |
| Cost, label audit and the repair turn, measured | [Results](#results) |
| How accuracy holds as labels get worse | [The noisy problem](#the-noisy-problem) |
| How strongly each claim is supported, and what the records say about the gate, the evidence bar and the trainer's habits | [How far the evidence goes](#how-far-the-evidence-goes) |

## Contents

1. [The idea in one picture](#1-the-idea-in-one-picture)
2. [Why this exists](#2-why-this-exists)
3. [The hard rules](#3-the-hard-rules)
4. [One learning round](#4-one-learning-round)
5. [One error, from the page to the shipped bundle](#5-one-error-from-the-page-to-the-shipped-bundle)
6. [Round 0: measure before learning](#6-round-0-measure-before-learning)
7. [The bundle: what the extractor loads](#7-the-bundle-what-the-extractor-loads)
8. [Knowledge: what the system remembers](#8-knowledge-what-the-system-remembers)
9. [Does the meta level work?](#9-does-the-meta-level-work)
10. [Plan](#10-plan)
11. [How it is built](#11-how-it-is-built)
12. [Proof of concept](#12-proof-of-concept)
13. [What changed since the blueprint](#13-what-changed-since-the-blueprint)
14. [Risks and guards](#14-risks-and-guards)
15. [Sources](#15-sources)
16. [Glossary](#16-glossary)

---

## 1. The idea in one picture

```mermaid
flowchart LR
    subgraph outer["Outer loop · learns the task"]
        T["Trainer<br/>tier-2 model"]
    end
    subgraph inner["Inner loop · does the real work"]
        B[("Bundle<br/>rules · tools · memory")]
        X["Extractor<br/>tier-3 model"]
    end
    subgraph code["Code skeleton · no agent can edit it"]
        S["Score · Check · Gate · Log"]
    end
    subgraph meta["Meta level · learns how to learn"]
        SR["Senior<br/>top-tier model"]
        KB[("Knowledge base<br/>lessons")]
        JG[("Journey graph<br/>causes · fixes · outcomes")]
    end
    OP(["Operator"])

    T -- "proposes edits" --> S
    S -- "accepted edits only" --> B
    B --> X
    X -- "outputs and transcripts" --> S
    S -- "measured errors, counted by pattern" --> T
    S -- "full history" --> SR
    S -- "the outcome of every proposal" --> JG
    JG -- "what worked on this kind of error" --> T
    SR -- "distils lessons" --> KB
    KB -- "lessons put into each step" --> T
    T -- "asks when in doubt" --> SR
    SR -- "questions, then a direction to test" --> T
    OP -. "approves releases and method changes" .-> S
    OP -. "edits the loop and the skills" .-> T
```

Four things hold the design together:

- **Only the extractor extracts.** The trainer never fills in a field. It can only change what the extractor is given.
- **Only measured runs count.** An agent saying "this helped" is a prediction. The result is whatever the next extraction run scores.
- **What is learned is written down with its evidence.** Every rule, tool, memory entry and lesson links to the runs that justify it and carries a test that can be re-run.
- **Help comes as questions and a direction.** The senior may tutor the trainer, stress-test its plan and name the next experiment. It never writes the bundle, and the trainer's proposal is still judged by the run alone.

### What "meta-learning" means here

| Level | What is learned | Where it lives |
| --- | --- | --- |
| Task | How to extract these fields from these documents | The bundle |
| Fixing | Which kind of fix works on which kind of error | The knowledge base |
| Structure | How the work should be divided: passes, grouping, order | The knowledge base and the bundle's plan |
| Transfer | Starting a new field or a new problem with lessons already in hand | The knowledge base |

"0 to 1" means zero knowledge of the task, not zero method. The method is given up front.

---

## 2. Why this exists

The first attempt had two loops and could not improve. Each fix flipped about as many cells to wrong as to right.

```mermaid
flowchart LR
    F["A fix is proposed"] --> R["Extraction is re-run"]
    R --> G["5 cells gained"]
    R --> L["6 cells lost"]
    G --> N{"Real change<br/>or noise?"}
    L --> N
    N -- "never measured" --> K["Fix kept anyway"]
    K --> F
```

The working view is that the first loop proposed changes but had no selection stronger than noise. Six explanations are on the table, to be checked in this order:

| # | Hypothesis | Check |
| --- | --- | --- |
| 1 | No noise floor: cells flip between identical runs | Run the same bundle twice and count the flips |
| 2 | Fixes do not reach the extractor | Did the target cells flip, and does the transcript show the rule being used? |
| 3 | One prompt covers 16 fields, so any edit disturbs all of them | Are the broken cells in the same field as the fix? |
| 4 | The remaining errors cannot be fixed by a bundle | Search the documents for each label value |
| 5 | Fixes were written from single cases | Count the supporting cases behind each fix |
| 6 | Net-zero fixes were kept, so the bundle bloated | Compare bundle size per iteration with the noise floor |

---

## 3. The hard rules

### Who may do what

| | Extracts values | Changes the bundle | Sees training labels | Sees validation contents | Decides if a change is kept | Writes the knowledge base |
| --- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Extractor** · tier 3 | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| **Trainer** · tier 2 | ❌ | Proposes only | ✅ | ❌ | ❌ | One lesson and one journey entry per proposal · code attaches the outcome |
| **Senior** · top tier | ❌ | ❌ · questions and direction only | ✅ | ❌ | ❌ | ✅ through code checks |
| **Code skeleton** | ❌ | Applies accepted edits | ✅ | Scores only | ✅ | Counts and tests |
| **Operator** | ❌ | Releases | ❌ | ❌ | Method changes | ❌ |

The operator's release step is planned and not built. In the proof of concept, code promotes a bundle at the seal.

The senior has three jobs. After each round it distils the record into the knowledge base and writes up to three coaching notes for the trainer. During a round it answers when the trainer asks, or when code sees the trainer fail twice on one field: with questions, and with a direction to test. Code removes any edit it writes, and it reads nothing the trainer may not read. It also checks, blind, the labels the trainer suspects are wrong.

### Seven principles

| Principle | What it means |
| --- | --- |
| Only the extractor extracts | Every reported score comes from an extraction-loop run. |
| Three model tiers | Senior on the top tier, trainer on tier 2, extractor on a cheap tier 3. |
| Code for checks, agents for judgement | Scoring, splits, the gate, counting and logging are code. Diagnosis, writing and distilling are agents. |
| Scientific mindset | Evidence, prediction, control, rival explanations, update. Each is a field the agent must fill in, not an exhortation. |
| Measured results only | An agent's statement about a result never counts as the result. |
| Memorisation is allowed | Facts that cannot be generalised are stored as memory keyed on something visible in the documents. |
| The method is given | What the trainer learns is stored persistently and written so it can transfer. |

### How the scientific mindset is enforced

```mermaid
flowchart LR
    C["Claim"] --> E["Evidence<br/>case and transcript IDs"]
    E --> P["Prediction<br/>expected flips, before the run"]
    P --> D["What would<br/>disprove it"]
    D --> A["One rival<br/>explanation"]
    A --> R["Measured result<br/>filled in by code"]
    R -. "scores the prediction" .-> P
```

Code reads the form, requires the rethink after a failure, and checks that the notes and cases behind each edit exist. It also removes, from everything an agent writes, the name of any case that agent was not shown. The run does the criticising.

After a failed proposal the form is not enough. The next proposal for that field must carry a written **rethink**: what was believed, what the run measured, which assumption the result contradicts, at least three rival explanations, what was checked just now to tell them apart, and the decision.

### Five ways the trainer thinks harder

```mermaid
flowchart LR
    T["Trainer<br/>in any step"] --> A["Load a skill<br/>and apply it to itself<br/>cheap, any time"]
    T --> G["Read the journey graph<br/>what worked on this error type,<br/>and how it was approached"]
    T --> B["Rethink<br/>required after a failure"]
    T --> D["Try it small<br/>draft edits on 8 cases<br/>twice per step"]
    T --> C["Ask the senior<br/>whenever it is in doubt<br/>a few times per round"]
    A --> P["Proposal"]
    G --> P
    B --> P
    D --> P
    C --> P
    P --> G{"Gate<br/>judges the run,<br/>not the reasoning"}
```

| | What it is | Where it comes from |
| --- | --- | --- |
| **Skills** | Written procedures for thinking that the trainer loads on demand: `critical_thinking`, and two it applies to its own plan, `grilling` and `socratic-tutor` | `critical_thinking` was written for this system. The other two are published skills, copied unchanged |
| **Rethink** | The block described above, required after a failure | The `critical_thinking` skill |
| **The journey graph** | A graph database of the run. Code reads it for the trainer at every step, and the senior can query it: for an error type, which kinds of fix were tried and accepted, which causes were found, what was proposed for each, and how the accepted fixes were approached | Built for this system on LadybugDB, an open-source embedded graph database |
| **Trying it small** | The `try` tool runs the extractor with the trainer's draft edits on eight training cases and shows, per field, how many cells were right before and after and which broke | Built for this system. It is how the trainer manages side effects inside one extraction group |
| **Asking the senior** | A conversation of a few rounds. The senior first writes its own diagnosis without reading the trainer's. It then interviews the trainer about its plan and, where an answer shows a gap, teaches by asking one question at a time. It may end with a direction: the smallest next experiment, with the result it predicts. It keeps a skill map of the trainer from one consultation to the next | [`grill-me`](https://github.com/mattpocock/skills/blob/main/docs/productivity/grill-me.md) by Matt Pocock and [`socratic-tutor`](https://github.com/janestreet/agent_skills/tree/master/socratic-tutor) by Jane Street, both MIT licensed |

**How the five were used.** Over 171 steps of 24 runs the trainer did what a rule requires and left alone what is only offered. It wrote all 28 required rethinks and asked the senior in 51 steps. It loaded no skill, ran no small test of its own, and made three `trace` calls and no other query of the graph; code ran the small tests and put the graph's playbook in front of it. So the tools that went unused are no longer offered by default: the flow file lists them under `trainer.offers`, and code keeps doing what they were for. The counts are [below](#how-far-the-evidence-goes).

Which skills exist, when a rethink is required, how many small tests a step gets, how often the trainer may ask and whether the graph is kept are settings in the flow file. Details are in [`docs/design.md`](design.md), sections 3.6 to 3.9.

---

## 4. One learning round

This is a round in the default `full` flow. Two other flows are kept for comparison and are described under [The loop is a file](#the-loop-is-a-file).

```mermaid
sequenceDiagram
    autonumber
    participant C as Code skeleton
    participant X as Extractor
    participant T as Trainer
    participant S as Senior
    C->>X: Run the current bundle on training cases, twice
    X-->>C: Values with sources, plus transcripts
    C->>C: Score. Wrong twice is a stable error, a change is noise
    C->>T: Situation board, coaching notes, the lessons that match, what the graph knows
    T->>C: The move it chooses, for example fix two fields
    C->>C: Check the move against the flow file
    loop Sittings of six error cells
        T->>C: One note per cell with cause, evidence and kind of fix
    end
    C->>T: The same errors counted by pattern, with the instances seen
    opt The trainer is in doubt, or has failed twice on one field
        T->>S: Its doubt, what it thinks, what it checked
        S-->>T: Questions, then a direction with a prediction
    end
    T->>C: Consolidated edits that name their notes, a prediction, its doubt, a lesson, a journey entry
    C->>C: Check the proposal. Evidence bar, then lint
    C->>X: Small test of the edits on eight cases
    X-->>C: Outputs
    opt The check found a problem
        C-->>T: What would be dropped, refused or broken
        T->>C: Revised proposal, once
    end
    C->>X: Old bundle against new, every case twice
    X-->>C: Outputs
    C->>C: Gate. Gain beyond noise, held-back cases, no field broken
    C->>X: Sealed bundle on validation, three repeats
    X-->>C: Outputs
    C->>S: Full record of the round
    S->>C: Knowledge base operations, coaching notes, verdicts on suspect labels
```

### The trainer chooses its move

At each step code builds a **situation board**: every field with its accuracy, its stable errors, what was tried and how it ended. The trainer reads the board and picks the next move. Code checks the choice and may overrule it, with the reason recorded.

```mermaid
stateDiagram-v2
    state "Situation board" as Board
    state "Bootstrap · write every card" as Bootstrap
    state "Fix · one to three fields" as Fix
    state "Survey · look before deciding" as Survey
    state "Checked by code" as Check
    state "Tested by the gate" as Gate
    [*] --> Board
    Board --> Bootstrap: the bundle is empty
    Board --> Fix: fields with stable errors
    Board --> Survey: cause unclear
    Board --> [*]: stop, nothing fixable is left
    Survey --> Board: findings added
    Bootstrap --> Check
    Fix --> Check
    Check --> Board: overruled, with the reason
    Check --> Gate: allowed by the flow file
    Gate --> Board: result recorded
```

### One fix step, end to end

Everything in this section, in the order it happens for one fix. The parts are explained one by one below.

```mermaid
flowchart TD
    B["Situation board<br/>the trainer picks one to three fields"] --> N["Notes<br/>one per error cell, in sittings of six"]
    N --> PT["Patterns, by code<br/>how each answer differs from its label<br/>instances of one pattern count together"]
    PT --> G["Journey graph<br/>what was tried on this error type, and how it fared"]
    G --> K["Consolidation<br/>one fix for each pattern or cause that enough cases show<br/>a cause in a single case is left alone"]
    K --> A{"In doubt, proposing no edit,<br/>or dismissing a cause that 3 cases show?"}
    A -- "yes" --> S["Ask the senior<br/>at most 3 rounds, short messages"]
    S --> P
    A -- "no" --> P["Proposal<br/>edits · prediction · doubt · lesson · journey entry"]
    P --> E{"Any edit?"}
    E -- "no" --> ST["Recorded as no edit<br/>if the senior was asked, the field is settled and closes"]
    E -- "yes" --> C{"Code's check<br/>evidence bar · lint · small test on 8 cases"}
    C -- "a problem" --> R1["The trainer revises, once"]
    R1 --> F
    C -- "clean" --> F["Full run<br/>old bundle against new, every case twice"]
    F --> GT{"Gate<br/>gain beyond noise · held-back cases · no field broken"}
    GT -- "accepted" --> V["New bundle version"]
    GT -- "only another field damaged" --> RP["Repair turn, once"]
    RP --> F
    GT -- "rejected" --> X["Logged with its prediction"]
    V --> J["Journey graph<br/>the measured outcome is joined to each cause and solution"]
    X --> J
    ST --> J
    J --> B
```

Code also ends a fix step by itself. When the notes cover every open error of the field and name fewer than two cells a fix could turn right, the step stops after the notes, and the field closes until a new error appears.

### Notes first, rules after

A fix is the blueprint's learning round. The trainer does not go from a list of errors to an edit. It writes down what it sees for each error, and writes rules only from all the notes together.

```mermaid
flowchart TD
    E["Stable errors of the field<br/>on cases the trainer may see"] --> S["Sittings of 6 cells<br/>similar errors together"]
    S --> N["One note per cell<br/>cause · what was seen · kind of fix"]
    N --> Q{"Kind of fix is none?<br/>the trainer thinks the label is wrong"}
    Q -- yes --> SUS["No rule for this cell<br/>the senior checks it blind"]
    Q -- no --> G["Consolidation<br/>group the notes by cause, count the cases,<br/>resolve contradictions, choose the form"]
    G --> ED["Itemised edits<br/>each names its notes"]
    ED --> BAR{"Notes from at least 3 cases<br/>that show the cause,<br/>2 of them cells it would turn right?"}
    BAR -- no --> BACK["Trainer is told,<br/>one turn to revise"]
    BACK --> DROP["Still short: edit dropped by code"]
    BAR -- yes --> GATE["Lint, small test, full run, gate"]
```

Each note then has a life of its own, settled by measured runs and never by the trainer's opinion:

```mermaid
stateDiagram-v2
    [*] --> Open: written for one error cell
    Open --> Resolved: a later run gets the cell right
    Open --> Failed: its fix was installed and the cell is still wrong
    Open --> Failed: its fix did not move the field
    Open --> Suspect: kind of fix is none
    Failed --> Open: the cell is diagnosed again, with the failed note shown
    Suspect --> [*]: checked blind by the senior
    Resolved --> [*]
```

| Why this guards against noisy labels | |
| --- | --- |
| A cause seen in one or two cells is more likely a wrong label than a rule. Counted afterwards over 21 runs: the label is wrong behind 78% of the causes one case shows, 44% of those two cases show and 16% of those three or more show | The evidence bar drops the edit |
| A cell with a doubtful label can still show a cause, such as a misprinted character | It counts towards the three cases, but two of them must be cells the fix would turn right |
| A keyed fact, such as a vendor's default, needs agreement and not notes | For a mapping or a memory value, code counts the training cases with the key that agree. Two are enough |
| The senior may see a small real pattern the trainer would dismiss | In a step where the senior gave a direction, two cases are enough for a rule. Its diagnosis was formed blind, so it counts as one confirmation |
| The same cause must be named in the same words to be counted | Code shows the trainer the causes already named for the field |
| A rule that fits a wrong label fails on the cases the trainer was not shown | The gate tests on held-back cases |
| The trainer may say "this label is wrong", and may not act on it | Only the senior's blind check and code can set a label aside |
| Three single cases can be one cause in three forms | Code counts the errors by pattern, so the three count together. See below |

### Generalise before you fix

Two rules sit between the notes and the fix.

- **No fix for one label.** A cause that a single open case shows is a one-off. Among a few hundred cases it is not worth a rule, a gain of one cell cannot pass the gate, and the label may be wrong. It gets no fix, and nobody is asked about it.
- **One fix for a pattern.** A letter `O` printed for `0` in one case, `l` for `1` in a second and `S` for `5` in a third are not three patches. They are three cases of one cause. They count together, and the fix is written for the pattern: every letter that is commonly printed for a digit, under one guard.

```mermaid
flowchart TD
    N["Open notes of the step<br/>one per error cell"] --> P["Code names the pattern of each cell:<br/>how the answer differs from the label"]
    P --> T["Rows by field and pattern<br/>cases · cells a fix could turn right · instances seen"]
    T --> Q{"Pooled over its instances,<br/>does a cause or a pattern<br/>reach the evidence bar?"}
    Q -- "yes" --> F["One fix for the pattern<br/>the class of instances, under a guard<br/>one edit names all the notes"]
    Q -- "no: a single case" --> O["One-off<br/>no fix · no question to the senior"]
    F --> G["Evidence bar, lint, small test, gate"]
    O --> W["The note stays open.<br/>A second case later is pooled with it"]
```

The trainer's cause names are its own words, and the same cause can be worded three ways. So the rows are made by code, from the strings alone. A pattern is the general form of a difference; an instance is what was seen in one cell. The three cells below are from the run `G2-medium`; the wordings are an illustration.

```mermaid
flowchart LR
    subgraph seen["Three real cells, worded as a trainer might"]
        A["c0056 · INV-2072B<br/>'B printed for 8'"]
        B["c0074 · INV-2O968<br/>'O where a zero belongs'"]
        C["c0031 · INV-2041l<br/>'l read as 1'"]
    end
    A --> R
    B --> R
    C --> R
    R{{"One row, by code<br/>letter_for_digit · 3 cases<br/>B→8 · O→0 · l→1"}}
    R --> X["Fix for the instances seen<br/>replace O and B"]
    R --> Y["Fix for the pattern<br/>every letter commonly printed for a digit,<br/>inside a value that is otherwise digits"]
    X --> X2["Misses the next letter"]
    Y --> Y2["Covers S, Z, I and the rest,<br/>and leaves other values unchanged"]
```

| Code names fifteen patterns | Example | Instance recorded |
| --- | --- | --- |
| A letter where the label has a digit, or the reverse | `INV-2O968` for `INV-20968` | `O→0` |
| Something added or missing at the start or the end | `INV-20968` for `20968` | `INV-` |
| Day and month exchanged | `2025-03-04` for `2025-04-03` | |
| The same characters, in another case, spacing or order | `net 30` for `NET30` | |
| Two dates, two numbers or two near-equal strings that differ | `12.00` for `1200.00` | `÷100` |
| An empty answer, an answer where none is expected, another value | | |

| Who | What changes |
| --- | --- |
| **Code** | Writes the patterns on every note. Shows the rows at each fix step, with the same pattern in other fields. Records, with each experiment, the notes left as one-offs |
| **The trainer** | Pools the instances, writes the fix for the pattern, keeps the guard, leaves one-offs. A tool gets one test for an instance not yet seen and one for a value it must not change |
| **The senior** | Directs the pattern and never the patch. It does not direct a fix for a single case |
| **The evidence bar** | Unchanged: three cases, or two after a direction from the senior. What is counted is the pattern |
| **The journey graph** | Holds a node per pattern, joined to notes and causes. The playbook shows which patterns the causes of an error type share |

What the earlier runs show about this is [measured below](#one-fix-for-a-pattern-none-for-one-label). The design is section 3.10 of [`docs/design.md`](design.md).

### The gate

```mermaid
flowchart TD
    P["Proposed change"] --> L{"Passes lint?<br/>no case IDs · no leaked answers<br/>tools pass their own tests"}
    L -- no --> RJ["Rejected and logged"]
    L -- yes --> E{"Evidence bar met?<br/>each edit names notes<br/>from 3 or more cases"}
    E -. "first miss: the trainer may revise once" .-> P
    E -- no --> RJ
    E -- yes --> RUN["Replay old bundle against new<br/>equal repeats · every field checked<br/>two more repeats when a result is near its limit"]
    RUN --> G1{"Target gains more than two standard errors,<br/>counted by case, and at least 2 cells?"}
    G1 -- no --> RJ
    G1 -- yes --> G2{"Holds on cases the trainer<br/>was not shown?"}
    G2 -- no --> RJ
    G2 -- yes --> G3{"Another field broken<br/>beyond noise?"}
    G3 -- no --> G4{"Total over all fields<br/>higher than before?"}
    G4 -- no --> RJ
    G4 -- yes --> AC["Accepted into the working bundle"]
    G3 -- "yes, first time" --> RP["Repair turn, once<br/>trainer sees the damaged cells,<br/>may edit the damaged field<br/>or move a field to its own group"]
    RP --> RUN
    G3 -- "yes, after a repair" --> RJ
    AC --> SEAL["Seal · validate three times"]
    SEAL --> CH{"Beats the shipped bundle on validation<br/>by more than two standard errors?"}
    CH -- yes --> SHIP["Becomes the shipped bundle"]
    CH -- no --> KEEP["Shipped bundle unchanged"]
    CH -- "worse by that much" --> RB["Working bundle goes back<br/>to the shipped one"]
```

A rejected change is not thrown away. It is logged with its prediction and its measured result, so the same idea is not tried again.

How the gate has in fact decided, and how often it accepts a change when nothing changed, is measured from the records [below](#how-far-the-evidence-goes): 3 false acceptances in 834 comparisons.

### A fix that disturbs another field

The extractor reads one prompt, so a card written for one field can change how it reads another. The proof of concept showed what happens when the loop has no answer to that: the gate rejects the change, correctly, and learning stops with a field stuck at zero. There are now three answers, and the gate's rule is the same in all of them.

```mermaid
flowchart TD
    D["A proposal reaches its target<br/>and another field loses cells"] --> R["Repair turn, once<br/>the trainer sees the damaged cells<br/>before and after"]
    R --> W{"Can wording keep<br/>the two fields apart?"}
    W -- "yes" --> ED["Edit the damaged field too"]
    W -- "no, and the proposal is ahead<br/>over all fields" --> SPLIT["Split the group<br/>the target field gets its own extractor call<br/>and sees only its own cards"]
    ED --> GATE["Same gate, every case twice"]
    SPLIT --> GATE
    GATE -- "no field loses beyond noise" --> OK["Accepted"]
    GATE -- "still damaged" --> NO["Rejected and logged"]
```

```mermaid
flowchart LR
    subgraph one["Default plan · one call per case"]
        A1["Task, shared rules,<br/>cards of all 12 fields"] --> X1["Extractor"]
    end
    subgraph two["After a split · two calls per case"]
        B1["Task, shared rules,<br/>cards of 10 fields"] --> X2["Extractor · call 1"]
        B2["Task, shared rules,<br/>cards of 2 fields"] --> X3["Extractor · call 2"]
        X2 --> M["Values merged by code"]
        X3 --> M
    end
```

- **Inside a group** the trainer manages the error, the fix and the disturbance itself. Code tries every fix on eight cases before the full run, and a field that breaks there goes back to the trainer for one revision. The trainer can run such a test itself only if the flow file offers the `try` tool.
- **Between groups** nothing can leak: wording in one call is never read by the other.
- **A group costs a model call per case**, so the flow file caps the number of groups, and a split is offered only when the proposal is ahead over all fields.

The measured effect of the repair turn alone, on the two runs that had stalled:

![Before and after the repair turn](img/repair.png)

### Asking the senior

The trainer does not guess. When it is in doubt it asks, and code makes sure of it: every proposal states its doubt, and a doubt that was not taken to the senior is sent back once.

```mermaid
flowchart TD
    P["The trainer finishes a proposal<br/>and writes its doubt in the form"] --> D{"No doubt stated, and no<br/>errors left unfixed on its own judgement?"}
    D -- "yes" --> C["Code checks the edits<br/>evidence bar · lint · small test"]
    D -- "no, but the senior was asked in this step" --> C
    D -- "no, and nobody was asked" --> A{"A consultation left<br/>this round?"}
    A -- "yes" --> S["The answer is sent back, once<br/>ask the senior, do not guess"]
    S --> T["Conversation<br/>at most 3 rounds · each message cut at a fixed length"]
    T --> P2["Final answer again<br/>the doubt settled, or what is still open"]
    P2 --> C
    A -- "no" --> R["Recorded as a doubt that could not be asked"]
    R --> C
```

What counts as doubt: two explanations that fit, a pattern that may be a rule or label noise, a cause the trainer is about to leave alone, a choice between two fixes, a prediction that is a guess. It is told to settle with its own tools what its own tools can settle, and to take the rest to the senior.

Two decisions go to the senior whatever the trainer writes about its doubt: **proposing no edit** for a field that has errors, and **leaving alone as wrong labels** a cause that three or more cases show. The first real run with the doubt line showed why. The trainer wrote "doubt: none" on every proposal, including two that left all the errors of a field unfixed. It was right both times, but it had decided alone. A field is asked about once: if the senior agrees and the step still ends with no edit, the field closes.

A conversation cannot grow long. It has at most three rounds, each message is cut at a fixed length (1,500 characters for the trainer, 2,000 for the senior), and a round has at most three consultations. This is what one looks like:

```mermaid
sequenceDiagram
    participant T as Trainer
    participant C as Code
    participant S as Senior
    T->>C: ask_senior, with the question and the plan
    C->>S: The evidence only, without the trainer's message
    S-->>C: Its own diagnosis, written blind
    C->>S: Now the trainer's question, plan and skill map
    loop Up to three rounds
        S-->>T: One question at a time
        T-->>S: Answer, with evidence it looks up
    end
    S-->>T: Direction. The smallest next experiment, and the result it predicts
    C->>C: Strip any edit the senior wrote. Save the skill map and the prediction
    T->>C: Proposal
    C->>C: Gate. The result is recorded beside the senior's prediction
```

#### A real conversation

This is consultation `C-0002` of the run `G-medium`, in outline. The trainer was about to dismiss a real convention as label noise. The senior did not give it the answer. It showed that the trainer's counterexample was a label the trainer had itself called noise.

```mermaid
sequenceDiagram
    participant T as Trainer
    participant S as Senior
    Note over S: Writes its own diagnosis first.<br/>Three causes, and one is fixable:<br/>some vendors' labels drop the prefix
    T->>S: Four labels are in no document.<br/>The prefix is mixed within one vendor,<br/>so I see no visible key.<br/>May I leave the prefix cases as wrong labels<br/>and write a rule only for B read as 8?
    S-->>T: On the four, agreed. On the prefix cases, not yet.<br/>A cell you marked as noise<br/>cannot also be the counterexample.<br/>Leave the suspect cells out,<br/>then judge the vendor key again
    Note over T: Runs the crosstab by label form.<br/>One vendor is 9 of 9 without the prefix
    T->>S: I now plan a keyed rule for that vendor<br/>and a wider rule for letters printed as digits.<br/>Do you agree the four get no rule?
    S-->>T: Search every training document for those numbers first.<br/>Check the vendor name is read right in the five cases.<br/>I predict 6 of 8 targeted cells fixed, at most 1 broken
    Note over T,S: The gate accepts the proposal.<br/>13 cell-readings fixed over two repeats, none broken
```

Two rounds, four messages of about 1,000 to 2,000 characters, $0.37. The fix it led to is the green path in the journey graph [further down](#the-journey-graph).

| | What it is | Why |
| --- | --- | --- |
| **Blind opinion** | The senior writes its own diagnosis before it reads the trainer's | A second opinion that has read the first is an echo |
| **Questions** | Interview and tutoring, following two published skills | The trainer has to do the reasoning; the answer is never handed over |
| **Direction** | What to check or change, on which cases, and what result would decide | Questions do not always unblock. Never card text, tool code or an answer |
| **Prediction** | The senior states the result it expects, as a number | Its advice is a hypothesis like any other, and this is its track record |
| **Escalation** | After two failed proposals in a row on a field, code takes the field to the senior at once and gives it one more try | The trainer may not notice that it is stuck, and its board tells it the field is closed |
| **The doubt line** | Every proposal ends its form with `doubt:`, either `none` or the one thing the trainer is unsure of | A doubt that is written down can be acted on. In the first runs on noisy data no trainer asked of its own accord |
| **Never alone** | No edit for a field with errors, or a cause in three or more cases dismissed as wrong labels: code sends these to the senior even when the trainer states no doubt | A model does not report its own doubt reliably |
| **Short by design** | A round limit per conversation and a cap on the length of each message | One consultation must not become the most expensive step of the run |
| **Skill map** | The senior's record of what the trainer has shown it can do | Kept between consultations, so teaching does not start over |

### The loop is a file

Everything above is set in one file per run, `flow.toml`, which a person can edit between rounds. It is checked before it is used, and every version that ran is kept.

```mermaid
mindmap
  root((flow.toml))
    Round
      Who picks the move
      Steps per round
      Cases held back
      When a field closes
    Moves
      bootstrap
      fix up to 3 fields
      survey
      stop
    Method
      A note per error cell
      Evidence bar
      Count by pattern, leave one-offs
      Lessons by the trainer
    Trial
      Cases per small test
      Tests per step
      Check before the full run
    Plan
      Extraction groups allowed
    Consult
      How often
      Ask when in doubt
      Rounds and message length
      Blind opinion
      Direction
      Escalation
    Graph
      Kept during the run
      Journey entries
      Tools for the agents
    Skills
      critical_thinking
      grilling
      socratic-tutor
    Audit
      Suspect labels
    Prompts
      Skill files per agent
    Trainer
      Further tools on offer
    Rethink
      Required after a failure
```

| Preset | The loop | Used for |
| --- | --- | --- |
| `full` · the default | The trainer chooses its moves; notes and consolidation; errors counted by pattern; small tests and code's check before each full run; extraction groups; asking the senior when in doubt, with its blind opinion, direction and escalation; the journey graph; suspect labels | The merged design |
| `dynamic` | The trainer chooses its moves; skills, rethink and asking the senior. No notes | The runs `D-dyn-2`, `D-haiku-2`, `C-claims` |
| `classic` | A fixed order: every card first, then one field at a time | The first runs, and comparisons |

### Four kinds of fix

| Fix | Used when | Stored as |
| --- | --- | --- |
| Generic rule | A cause shared across a cluster | A line in that field's output card |
| Tool | Reading, parsing, format, arithmetic or lookup problems | Python with tests |
| Memory entry | A business fact tied to one visible key, such as a supplier. Either a value ("its code is V-1") or a rule ("its invoice numbers are recorded without the prefix") | Keyed lookup, loaded only on a match |
| Cell status | No path from the documents to the label | The status ledger, with evidence |

A memory entry needs a visible key. "For supplier X, payment terms are 30 days" is usable. "For case 137, the total is 5,000" can never fire again and leaks an answer, so lint rejects it. A keyed rule holds no answer at all: its key must recur in three training cases, and the run decides whether it is right.

---

## 5. One error, from the page to the shipped bundle

The sections above describe the parts. This one follows a single real error through all of them, in the run `G2-medium`: supplier invoices with 8% of the labels wrong on purpose. Every value and number below is from that run's records.

```mermaid
flowchart TD
    A["The page of case c0066 prints INV-20B59<br/>an 8 came out as a B"] --> B["The extractor copies it<br/>bundle v002 · two runs · INV-20B59 both times"]
    B --> C["Code scores it against the label INV-20859<br/>wrong twice: a stable error<br/>pattern: a letter where the label has a digit, B→8"]
    C --> D["The trainer's note N-0035<br/>cause: letter in place of digit · kind of fix: tool"]
    D --> E["Two more notes name the same cause<br/>N-0029 with B→8 · N-0036 with O→0"]
    E --> F["Proposal E-0005<br/>a post tool that names the three notes<br/>prediction: 7 cells fixed, none broken"]
    F --> G["Code's check before the run<br/>three cases behind the tool · lint passes<br/>small test on 8 cases: +3, nothing broken"]
    G --> H["Full run<br/>bundle v002 against the candidate<br/>60 training cases, twice each"]
    H --> I{"Gate<br/>gain 10 cells against a threshold of 2<br/>+4 on cases held back from the trainer<br/>no field loses"}
    I -- "accepted" --> J["Bundle v003<br/>the three notes are marked resolved"]
    J --> K["Sealed and validated: 85.4%<br/>locked test: 84.1% of the labels, 91.9% of the true values"]
```

| # | What happened | Who | Where it is recorded |
| --- | --- | --- | --- |
| 1 | The invoice of case `c0066` prints its number as `INV-20B59` | The data | The case's documents |
| 2 | The extractor, running bundle `v002`, returns `INV-20B59` in both runs. It copied what the page says | Extractor | `log/extractions.jsonl` |
| 3 | The label is `INV-20859`. Wrong in both runs, so it is a stable error and not noise. Code names the pattern: a letter where the label has a digit, instance `B→8` | Code | Worked out from the runs |
| 4 | Note `N-0035`: "The digit 8 was rendered as B in the document, and the label is the clean number." Cause: letter in place of digit. Kind of fix: tool | Trainer | `log/notes.jsonl` |
| 5 | Two more notes name the same cause: `N-0029` with `B→8` and `N-0036` with `O→0`. Three cases, which meets the evidence bar | Trainer | `log/notes.jsonl` |
| 6 | The trainer's first answer also left four other labels alone as wrong. That is not a call it makes alone, so code sent the answer back and it asked the senior: consultation `C-0001`, one round, $0.34 | Code, Senior | `log/consults.jsonl` |
| 7 | Proposal `E-0005`, with two edits: a rule for one vendor's prefix, and a post tool `fix_letter_digits` that names the three notes. Prediction: 7 cells fixed, none broken | Trainer | `log/experiments.jsonl` |
| 8 | The check before the run: enough cases behind each edit, the lint passes, and a small test on 8 cases moves the field by +3 and breaks nothing | Code | `log/trials.jsonl` |
| 9 | The full run: `v002` against the candidate on all 60 training cases, twice each. `invoice_number` goes from 40.5 to 50.5 cells right of 60 | Extractor | `log/extractions.jsonl` |
| 10 | The gate: a gain of 10 cells against a threshold of 2, a gain of 4 on the cases held back from the trainer, and no field loses. Accepted | Code | `log/experiments.jsonl` |
| 11 | Bundle `v003` is written. The three notes are marked resolved. The journey graph joins the cause to the solution and to its measured outcome | Code | `bundles/v003/`, `state/note_status.json`, `graph.lbug` |
| 12 | `v003` is sealed and validated at 85.4%, and ships. On the locked test it scores 84.1% of the labels and 91.9% of the true values | Code | `log/seals.jsonl`, `log/tests.jsonl` |

Three things in this thread are the design at work:

- **The trainer never touched a value.** It wrote a note and a tool. The extractor produced every answer, before and after.
- **Its prediction did not count.** It predicted 7 cells. The run measured 10, and the gate read the run.
- **Every step left a record with an id**, so the fix can be traced back to the three notes and forward to the test score. `amls trace E-0005` prints that chain from the journey graph.

The same thread shows a limit, and it is why the next step exists. The tool was written for the two letters in the notes, `O` and `B`. In round 2 another case printed `l` for `1`, and the tool passed it through. See [Generalise before you fix](#generalise-before-you-fix).

---

## 6. Round 0: measure before learning

Round 0 runs before any learning and answers two questions: how noisy is the measurement, and how far can each label be trusted?

| Measurement | How | What it is for |
| --- | --- | --- |
| Noise floor | Run the same bundle twice and count, case by case, the cells that flip | The gate accepts no gain smaller than two standard errors of this, and none below 2 cells |
| Model gap | Optional (`--model-gap`): run the same bundle once with a stronger extractor | What no rule can fix on the cheap model |
| Student profile | Probe the cheap extractor's limits. Planned, not built | Sets the length budget for the bundle |
| Error hints | Compare label, output and document text by string matching | A first guess at each error's type |
| Label audit | Classify every label by how the documents support it | The ceiling, and which labels to learn from first |

**Document reading comes first.** The audit is a string search over parsed text. A bad parse makes supported labels look unsupported and lowers the measured ceiling, so parse quality has to be checked before the audit's numbers are trusted.

### Error hints

| Pattern found by string matching | Likely error type | Likely fix |
| --- | --- | --- |
| Output equals label after normalising | Scoring or format | Normaliser or scoring rule |
| Label and output both appear in the documents | Wrong candidate chosen | Rule or memory entry |
| Label appears in the documents, output does not | Reading error | Tool |
| Output is empty | Value not located | Tool or rule |
| Output has a value where the label is empty | Should be empty | Rule |
| Label appears nowhere in the documents | See the label audit | See the label audit |

### The label audit

The labels are a final snapshot and are not clean. Each label is treated as evidence with a support class, not as truth.

```mermaid
flowchart TD
    C["One labelled cell"] --> Q1{"Label text found<br/>in the documents?"}
    Q1 -- yes --> D["Direct"]
    Q1 -- no --> Q2{"Found after normalising<br/>dates, numbers, case?"}
    Q2 -- yes --> PT["Pattern"]
    Q2 -- no --> Q3{"A visible key maps<br/>consistently to it, or the bundle's<br/>memory gives it for that key?"}
    Q3 -- yes --> M["Mapped"]
    Q3 -- no --> Q4{"A tested tool in the bundle<br/>reproduces it?"}
    Q4 -- yes --> DV["Derived"]
    Q4 -- no --> Q5{"Documents clearly say<br/>something else?"}
    Q5 -- yes --> CF["Conflicting · never fitted"]
    Q5 -- no --> U["Unsupported for now<br/>sets the ceiling · revisited each round"]
```

```mermaid
stateDiagram-v2
    [*] --> Unknown
    Unknown --> Supported: code finds a path from documents to label
    Unknown --> Unsupported: no path found yet
    Unsupported --> Supported: a later mapping or derivation explains it
    Supported --> Conflicting: stable, document-backed answer disagrees
    Unknown --> Conflicting: stable, document-backed answer disagrees
    Conflicting --> Supported: a visible key explains the exception
```

What the audit finds before any learning, on one of the test problems. The grey slice is the measured ceiling at that moment; it shrinks as the bundle learns mappings and derivations that explain more labels.

```mermaid
pie showData
    title Training labels of the claims problem at round 0 · 660 cells
    "Printed in the documents as is" : 221
    "Printed in another format" : 69
    "Follows a visible key" : 58
    "Empty label" : 68
    "No path found yet" : 244
```

- **Labels are never edited.** Status is added beside the original with a version number.
- **The trainer cannot grade its own exam.** Marking a label unsupported raises the clean score, so only code changes a status.
- **The trainer may name a suspect, and no more.** A note that says "this label looks wrong" sends the cell to the senior, who is shown the documents and the label with none of the trainer's reasoning. A cell is recorded as suspect only if both say the label is wrong, and even then the status is left to code.
- **The rules hold up under noise.** A field is judged on the labels the documents support. A conflict backed by the documents and a label nothing supports are capped separately, so heavy noise cannot switch the audit off, and a careless audit cannot hide a field's real errors.
- **Two scores.** The *raw* score uses every label as given and is the headline. The *clean* score leaves out unsupported and conflicting cells and decides each change. *Coverage* is reported beside it and must not fall.
- **The ceiling is known.** If 8% of cells are unsupported, raw accuracy levels off near 92%.

---

## 7. The bundle: what the extractor loads

The bundle is everything the extractor is given. It has two levels of procedure, plus tools and memory.

```mermaid
flowchart TB
    subgraph SOP["Task SOP · one per problem"]
        direction LR
        g["Goal"] --- sr["Shared rules"] --- oc["Output contract<br/>fixed by code"]
    end
    subgraph CARD["Output card · one per field"]
        direction LR
        d1["1 Definition"] --- d2["2 Where to look"] --- d3["3 How to get it"] --- d4["4 How to choose"]
        d5["5 Known cases"] --- d6["6 When nothing is found"] --- d7["7 Format and check"] --- d8["8 Limits"]
    end
    PLAN["Plan<br/>which fields are filled together"] --> SOP
    SOP --> CARD
    CARD --> TOOLS["Tools<br/>Python with tests"]
    CARD --> MEM["Memory<br/>keyed · loaded only on a match"]
```

| Kind of work | Form in the bundle |
| --- | --- |
| Deterministic: parsing, dates, currency, arithmetic, lookups | A tool. Code runs it before or after the extractor's call. |
| Multi-step reasoning | A numbered procedure: steps, not principles |
| Judgement that remains | Worked examples from training cases |
| Output format | A fixed output contract, and a format line on each card. A validator with a retry is planned |

The trainer does not imagine how the cheap model thinks. It observes and tests it. If a rule was ignored, change its form; if it was followed and gave the wrong answer, the rule is wrong.

### A bundle has a history

Every accepted change makes a new numbered version, and a rejected proposal is kept on record beside it. This is the real history of one run (`D-haiku-2`, a Haiku trainer on the shipments problem). The numbers are cells gained on the target field.

```mermaid
%%{init: {'gitGraph': {'mainBranchName': 'bundle'}}}%%
gitGraph
    commit id: "v000 · empty"
    commit id: "v001 · every card +172"
    commit id: "v002 · carrier_code +56"
    commit id: "v003 · currency +16.5"
    commit id: "v004 · incoterm +15" tag: "sealed · round 1"
    branch E-0005
    commit id: "eta_date · stopped by lint" type: REVERSE
    checkout bundle
    branch E-0006
    commit id: "eta_date · no change" type: REVERSE
    checkout bundle
    commit id: "v005 · eta_date +17 · asked the senior"
    commit id: "v006 · eta_date +7" tag: "shipped"
```

The trainer was stuck on `eta_date` twice, asked the senior twice without being told to, and then fixed it. The conversation is [here, word for word](results/D-haiku-2/consultations.md).

---

## 8. Knowledge: what the system remembers

### Five kinds of knowledge

```mermaid
mindmap
  root((Knowledge base))
    Data
      What the documents look like
      Labelling conventions
    Extractor
      What the cheap model follows
      What it misreads
    Fixing
      Which fix works on which error
      What failed
    Generalising
      Which ways of merging notes hold on unseen cases
    Behaviour
      How well the trainer predicts
      Recurring weaknesses
```

| Kind | Example |
| --- | --- |
| **Data** | "When a case has several quote revisions, the label follows the latest." |
| **Extractor** | "Follows a numbered checklist; ignores a prose rule past a certain length." |
| **Fixing** | "Label present, output absent: check the reading tool before writing a rule." |
| **Generalising** | "A rule stated as an ordered list of where to look holds on unseen cases more often than a list of cases." |
| **Behaviour** | "Predicted gains on scanned documents run about double the measured ones." |

### How raw history becomes knowledge

```mermaid
flowchart BT
    E["Events<br/>runs · transcripts · outputs<br/>written by code, never edited"]
    O["Observations<br/>one note per error or data finding"]
    L["Lessons<br/>3 or more observations and a re-runnable test"]
    P["Principles<br/>the lesson with the problem's own words removed"]
    E --> O --> L --> P
```

**The agent writes the words and code writes the numbers.** A statement with no evidence link and no test stays a note.

Two agents write lessons, and neither marks its own work:

| Written by | When | What code does with it |
| --- | --- | --- |
| **Trainer** | With every proposal: the scenario, the action, and a general form with this problem's words removed | Attaches the gate's verdict. Accepted: the lesson enters as a candidate. Rejected: it is kept as `failed`, so the idea is not tried again, and is not carried to other problems |
| **Senior** | After every round, from the full record | Checks that the evidence exists, counts uses, and rebuilds the views. The senior may revise or retire the trainer's lessons |

### Every item carries its own test

```
id: D-014 · kind: data · status: proven · scope: this problem
applies when: choosing the source for any date field
statement:    With several revisions in a case, the label follows the latest.
evidence:     61 of 64 multi-revision training cases (counted by code)
test:         T-D-014 re-runs the count; fails below 90%
exceptions:   cases 88, 131, 207, marked conflicting and not fitted
led to:       rule R-031, heuristic H-009
```

*(Values are illustrative.)*

A lesson the senior writes carries such a test. A lesson the trainer writes with a proposal has none: its evidence is the verdict of that proposal.

```mermaid
stateDiagram-v2
    [*] --> Unverified: carried in from an earlier run
    [*] --> Candidate: distilled by the senior
    Unverified --> Candidate: used here and passed the gate
    Candidate --> Proven: works on several clusters in two or more fields
    Proven --> Candidate: a re-test fails
    [*] --> Candidate: written by the trainer, proposal accepted
    [*] --> Failed: written by the trainer, proposal rejected
    Candidate --> Disputed: found false more often than it helped
    Disputed --> Candidate: helps again
    Disputed --> Retired: retired by the senior
    Candidate --> Retired: fails repeatedly
    Proven --> Retired: superseded
    note right of Retired
        Retired and failed items stay on file,
        so a failed idea is not re-learned.
    end note
```

### Where it is stored

Plain versioned files are the record. Two small embedded databases are rebuilt from them, so a view can never disagree with the record: SQLite for the tables of numbers, and a graph database for the journey. The files of one run are listed under [What is recorded](#what-is-recorded).

| View | Holds | Role |
| --- | --- | --- |
| **Quantitative** | Each cell's result across bundle versions, counts, accuracy per field, noise floor, cost | The numbers the gate judges by. The gate reads them from the records; the SQL tables are for a person. |
| **Graph** | The journey graph: error types, causes, solutions, approaches, experiments, lessons and how they are joined | What the agents read to decide what to try next. Described below. |
| **Semantic** | A meaning-based index of diagnoses, rules and lessons | Retrieval and grouping. It proposes; the trainer decides. Keyword search stands in for it. |

### The journey graph

Everything a run learns is also kept as a graph, in a graph database inside the workspace. The trainer writes its part, the trainer and the senior read it in the middle of a run, and code keeps it true to the records.

```mermaid
flowchart LR
    subgraph words["Written by the trainer · words"]
        NO["Note<br/>one per error cell"]
        CA(["Cause"])
        AP["Approach<br/>how it was tackled"]
        SO[/"Solution"/]
        RI["Rival explanation"]
    end
    subgraph facts["Written by code · facts"]
        ET{{"Error type"}}
        PA{{"Pattern<br/>with the instances seen"}}
        FK{{"Kind of fix"}}
        EX["Experiment<br/>verdict · gain"]
        BU[("Bundle version")]
        CO(("Consultation"))
        LE["Lesson"]
    end
    NO -- "shows" --> CA
    NO -- "matches" --> PA
    CA -- "has pattern" --> PA
    CA -- "of type" --> ET
    CA -- "related to" --> CA
    EX -- "addressed" --> CA
    EX -- "approached by" --> AP
    EX -- "proposed" --> SO
    SO -- "answers" --> CA
    SO -- "of kind" --> FK
    RI -- "rival of" --> CA
    EX -- "aimed at" --> ET
    EX -- "used fix" --> FK
    EX -- "rests on" --> NO
    EX -- "produced" --> BU
    EX -- "followed" --> CO
    LE -- "evidence" --> EX
```

| The graph records | As |
| --- | --- |
| **The error type** | A node per class of error that code can tell apart: label not in the documents, wrong candidate, reading error, empty output, format. Every note and experiment is joined to the types it concerns |
| **How to fix** | A node per kind of fix: rule, tool, memory value, keyed rule, mapping, extraction group, no edit. Each experiment is joined to the kinds it used, with its verdict and gain |
| **How errors relate to solutions** | Error type → cause → solution → experiment → measured outcome. For one error type this gives every kind of fix tried and how often it was accepted. For one cause it gives what was proposed and what became of it |
| **How to think about it and tackle it** | The trainer's account of the checks it made, in order, beside the tools it in fact called. Rival explanations with what ruled each out. Links between causes that share a mechanism |
| **What an earlier problem learned** | The method level of that problem's graph, marked with its name. Its notes and cases stay behind |

**Writing.** The trainer ends each fix with a journey entry: the causes, its approach, one solution per cause (or "none", with the reason), rivals it ruled out, and how causes relate. It never writes an outcome. The verdict and gain on a solution are the experiment's, attached by code. Code also credits each edit on its own: the cells its notes named, and how many of them turned right.

**Reading.** Each fix step opens with a few lines from the graph about the error types it faces. For depth the senior has three tools. The trainer has them only if the flow file offers them:

| Tool | Answers |
| --- | --- |
| `playbook` | For an error type or a field: the kinds of fix tried and how they fared, the causes found, the solutions for each cause with their outcome, how the accepted fixes were approached |
| `trace` | Everything joined to one record: an experiment, a note, a cause, a lesson, a bundle version |
| `graph` | Any read-only Cypher query |

```mermaid
flowchart LR
    R["Records<br/>notes · experiments · journey entries<br/>consultations · lessons · bundles"] --> F{"Changed since<br/>the graph was built?"}
    F -- "yes" --> B["Rebuild the whole graph<br/>into a new file, then swap it in"]
    F -- "no" --> G[("graph.lbug")]
    B --> G
    G --> Q["Read-only query<br/>trainer · senior · command line"]
    T["Trainer's journey entry"] --> R
```

- **The files stay the record.** Before every read, code checks whether the records have changed and rebuilds the graph if they have, in about half a second. So the graph is current in the middle of a run and cannot disagree with the record.
- **Reads cannot write.** Every query opens the database read-only.
- **It holds nothing an agent may not see:** no label value, no extractor output, and no case the trainer was not shown. `amls verify` checks this, and checks the graph against a fresh rebuild.
- **The engine** is [LadybugDB](https://ladybugdb.com/), the maintained continuation of Kùzu: embedded, one file, queried in Cypher, MIT licence. There is no server.

This is the journey graph of a whole real run, `G-medium`, drawn in layers from its records. Read it left to right: an error type, the causes the trainer named under it (with the number of cases that show each), the experiment that addressed each cause, and the solution proposed for it. Green is what the gate accepted. Grey is what was left alone. Each pink dot is a conversation with the senior.

![The journey graph of one real run](img/journey_graph.png)

The same graph, as the system itself draws it with `amls graph mermaid`: the part around the field `invoice_number`. Diamonds are error types, rounded boxes are causes the trainer named, slanted boxes are the solutions it proposed, the circle is a consultation with the senior, and green boxes are accepted experiments with their measured gain.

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

### How agents find it: code puts it in the step

An agent has no memory between sessions, and loading everything would bury it. So code puts what a step needs in front of the agent, and the agent pulls only detail.

The first version pushed one line per lesson and left the content to be pulled. The audit of the records showed that the pull did not happen: the trainer opened 4 of 809 pointers and cited lessons 158 times from the pointers alone, and a pointer cut the rule short in almost every lesson. The lessons that match a step are now printed whole.

**Lessons from an earlier run.** `amls init --kb-from` carries lessons in. From a different problem only the general form of a lesson travels. From another instance of the same problem, with the same fields, the whole lesson travels: the source's case names, its own codes and its record numbers are taken out, a check that reads only the data is run again on the new instance, and the lesson arrives unverified with the result of that check beside it. `--kb-carry general` keeps to general forms.

```mermaid
flowchart LR
    subgraph pushed["Put into every step by code"]
        JB["Journey brief<br/>one page of facts from the log"]
        HL["Matching lessons<br/>up to 5, each in full<br/>8 for the first bundle"]
        GR["From the graph<br/>the playbook and the pattern rows"]
    end
    subgraph pulled["Pulled when detail is needed"]
        IT["The evidence behind a lesson"] --> RAW["Raw slice<br/>transcript · output · document"]
    end
    pushed --> TR["Trainer step<br/>fresh context"]
    TR -- "case · transcript · crosstab · doc_search · kb_open" --> pulled
    TR -. "every list and open is logged" .-> LOG[("Experiment log")]
```

| Tool | Answers |
| --- | --- |
| `kb_open` | The evidence behind a lesson, its check, and where it came from |
| `kb_search`, `patterns`, `playbook`, `trace`, `graph`, `try`, `use_skill` | On offer only if the flow file names them in `trainer.offers`. Off by default: in 24 runs the trainer called these seven 3 times in 171 steps, and code already puts what they give into the step |
| `errors`, `crosstab`, `label_profile` | Counted facts about a field's errors and labels |
| `transcript` | Only the steps and sources for one field of one case |
| `doc_search` | Inside the documents |

The extractor does not get these. It gets its cards plus an exact-key memory lookup, because it is the cheap model and must never see labels or history.

`amls query` gives a person read-only SQL over the tables of numbers, for example "which cells in this field were wrong in both repeats?". The agents do not use it.

---

## 9. Does the meta level work?

This is the least certain part of the design, and the plan says so.

| Level | The expectation when the plan was written | What the runs have shown since |
| --- | --- | --- |
| Learning the task from zero | Probably, if Round 0 is favourable | **Shown** on five synthetic problems, in 82 runs |
| Learning what works here | Yes, but modestly, and mainly as saved effort | **Not shown.** With and without the knowledge base, runs end within noise of each other |
| Transfer to a new problem | Unproven. One dataset cannot show it | **Four tests, with pass marks written first, and not shown.** First test: +1.5 points, four of five pairs in favour, p = 0.094. Second test, on the system as it is now: -0.5 points, one of five in favour, which the registered rule reads as evidence against. Third test, with whole lessons carried between instances of one problem: +0.8 points, three of five in favour, p = 0.125. Fourth, with a weaker trainer that had room to improve: +2.2 points with nine lessons, four of five in favour, p = 0.22, and -0.1 points with a store built up over five runs |
| Inventing new methods | Unproven | Not attempted |

```mermaid
quadrantChart
    title Where the evidence is, and where the promise is
    x-axis "Little evidence available" --> "Plenty of evidence"
    y-axis "Refines known moves" --> "Finds something new"
    quadrant-1 "Worth it if it shows"
    quadrant-2 "Do not promise"
    quadrant-3 "Seeded belief for a long time"
    quadrant-4 "Should work"
    "Task rules and memory": [0.78, 0.2]
    "How to write for the extractor": [0.68, 0.4]
    "Which fix for which error": [0.42, 0.3]
    "Structural moves": [0.3, 0.56]
    "Transfer to a new problem": [0.26, 0.72]
    "Inventing new methods": [0.22, 0.9]
```

*(Positions are a judgement, not a measurement.)*

### Evidence shrinks at every level

```mermaid
flowchart LR
    A["6,400 labelled cells<br/>task level"] --> B["A few hundred experiments<br/>fix level"] --> C["A handful of trials<br/>per lesson"] --> D["15 pairs of runs so far<br/>transfer level"]
```

The training set holds roughly 40 to 70 error clusters. That is the whole sample for everything the knowledge base learns on one problem, so most meta-knowledge stays "candidate" for a long time.

### The one measure that cannot be gamed

Falling senior calls and a rising prediction hit rate can both be gamed, and easy errors get fixed first whatever the knowledge base does. The clean test is a randomised one.

```mermaid
flowchart TD
    CL["Error clusters in a round"] --> RND{"Assigned at random by code"}
    RND --> ON["Knowledge base ON"]
    RND --> OFF["Knowledge base OFF<br/>search returns nothing"]
    ON --> M1["Attempts per fixed cluster<br/>gain per attempt"]
    OFF --> M2["Attempts per fixed cluster<br/>gain per attempt"]
    M1 --> CMP["The difference is the value<br/>of the meta level"]
    M2 --> CMP
```

Three more changes follow from the same doubts:

- **Randomised exploration.** A fixed share of attempts uses a lesson that is not the top choice, so alternatives get evidence.
- **Distrust small counts.** A lesson keeps its starting rating until it has enough trials, and old results fade.
- **More problems.** Learning to learn needs a population of tasks, not one plus a second.

**Where this stands.** The coin flip per step is built (`amls init --kb random`) and has not been run. The three transfer tests in [section 12](#a-pre-registered-test-a-fresh-problem-and-transfer) compare whole runs instead: each has five instances of a new problem, learned once with nothing carried in and once with what an earlier run left. Randomised exploration and fading counts are not built.

---

## 10. Plan

### Build order

Build the measurement first, and prove the smallest learning loop on one field before adding anything else.

```mermaid
flowchart LR
    s1["1 · Measurement<br/>scoring, raw outputs,<br/>noise floor"] --> s2["2 · Label audit<br/>ceiling,<br/>nonsense-label test"] --> s3["3 · One field end to end<br/>one gain that<br/>beats the noise"] --> s4["4 · All fields<br/>cards, memory,<br/>status ledger"]
    s4 --> s5["5 · Senior and<br/>knowledge base"] --> s6["6 · Journey brief<br/>operator page"] --> s7["7 · Views<br/>quantitative, graph,<br/>semantic"] --> s8["8 · Meta-learning test<br/>held-out fields,<br/>second problem"]
```

Each component added after step 3 must earn its place in a with-and-without test.

**Where the build stands.** Steps 1, 3, 4 and 5 are built and were run on synthetic data. Of step 2 the label audit is built and the nonsense-label test is not. Of step 6 the journey brief is built and the operator page is not. Of step 7 the semantic view is not built. Step 8 was run as three transfer tests, two across problems and one within a family of problems; the held-out-fields test was not. A with-and-without comparison has been made for the knowledge base, the repair turn and carried knowledge, and for no other component. The rest of this section is the plan for the real dataset, as it was written.

### Expected lifecycle of the trainer

```mermaid
timeline
    title What the log should show over time
    Apprentice : Writes first field descriptions : Most fixes are first attempts : Knowledge base nearly empty
    Practitioner : Fixes come from extraction errors : Knowledge base grows : Fewer failed attempts per cluster
    Expert : Known problems solved from the knowledge base : Predictions mostly come true : New fields learn faster than the first ones did
```

### Data and cost decisions already made

| Decision | Value |
| --- | --- |
| Splits | 240 training, 80 validation, 80 locked test cases, split by case and frozen |
| Repeats | Two per change, two more when a gain or a loss is near its limit; three at every sealed bundle |
| Evidence bar | A support path, at least 3 consistent cases, and a pass on cases the fix was not derived from |
| Funding | Round 0 plus three rounds first; no accuracy target until Round 0 shows the ceiling |
| Stop rule | A field is stopped after two failed proposals in a row, or when its notes leave fewer than two cells a fix could turn right |

### Still needed before building on the real data

- [ ] The existing bundle schema, to map the procedure template and memory onto it
- [ ] The per-run results from the first attempt, if they exist
- [ ] Whether newly labelled cases will keep arriving after launch
- [ ] The Bedrock model for each tier

### Open decisions

| Question | Why it matters |
| --- | --- |
| Is a wrong value worse than a blank? | It changes the objective from accuracy to accuracy at a chosen coverage |
| What result after three rounds means "stop"? | Without it, "best bundle" is defined but "done" is not |
| Is tier 2 strong enough to be the trainer? | It is assumed, not measured |
| Select among known moves, or invent new ones? | The first is achievable on one dataset; the second is not something to promise |

---

## 11. How it is built

The proof of concept is one Python package, `amls`: about 9,900 lines of Python, 500 lines of written instructions for the agents, and 2,700 lines of tests. It needs Python 3.11 and one package, the embedded graph database. Charts need `matplotlib`. Real models are reached through the `claude` command line; without it a simulator stands in for the three models, which is how the 187 tests run.

### Four layers

```mermaid
flowchart TB
    CLI["cli.py<br/>every action starts here"] --> LOOP
    subgraph skeleton["Code skeleton · decides"]
        LOOP["loop.py<br/>round 0 · rounds · seal · test"]
        FLOW["flow.py<br/>reads and checks flow.toml"]
        RUN["runner.py<br/>runs the extractor · keeps every run"]
        AUD["audit.py<br/>label support · error hints · patterns"]
        BND["bundle.py<br/>applies edits · lint"]
        GATE["gate.py<br/>keeps or rejects a change"]
    end
    subgraph agents["Agents · call the models"]
        TR["trainer.py<br/>notes · proposals · its tools"]
        CO["consult.py<br/>the trainer asks, the senior answers"]
        SR["senior.py<br/>lessons · coaching · suspect labels"]
        EX["extractor.py<br/>fills the fields"]
        PR["protocol.py<br/>tagged text · tool loop"]
        LLM["llm.py<br/>one door for every model call"]
    end
    subgraph records["Records and memory"]
        WS[("store.py<br/>append-only logs · hash chain")]
        KB[("kb.py<br/>knowledge items")]
        GR[("graph.py<br/>journey graph")]
        IX[("index.py<br/>tables for SQL")]
    end
    subgraph checks["Checks and reports"]
        VER["verify.py<br/>16 checks"]
        REP["report.py<br/>charts and summaries"]
    end
    FLOW --> LOOP
    LOOP --> TR --> PR
    LOOP --> SR --> PR
    TR --> CO --> PR
    LOOP --> RUN --> EX --> LLM
    PR --> LLM
    LOOP --> AUD
    LOOP --> BND
    LOOP --> GATE
    LLM --> WS
    LOOP --> WS
    SR --> KB
    WS --> GR
    WS --> IX
    GR -. "read by" .-> TR
    KB -. "lessons put into each step" .-> TR
    WS --> VER
    WS --> REP
```

| Layer | Files | What it owns |
| --- | --- | --- |
| **Code skeleton** | `loop.py`, `gate.py`, `audit.py`, `bundle.py`, `scoring.py`, `flow.py`, `runner.py`, `sandbox.py`, `dataset.py`, `context.py`, `util.py` | The order of work, scoring, the label audit, the patterns, the lint, the gate, the split guard, safe execution of tools the trainer wrote |
| **Agents** | `trainer.py`, `senior.py`, `consult.py`, `extractor.py`, `protocol.py`, `llm.py`, `skills/*.md` | What each agent is shown, which tools it may call, how its answer is parsed and checked. The written instructions are Markdown files a person can edit |
| **Records and memory** | `store.py`, `kb.py`, `graph.py`, `index.py` | Append-only logs with a hash chain, knowledge items, the journey graph, tables for SQL |
| **Checking and reporting** | `verify.py`, `report.py`, `brief.py`, `cli.py` | Sixteen checks of a finished run against the hard rules, charts and summaries, the journey brief, the command line |
| **Test rig** | `sim.py`, `datagen*.py`, `tests/` | A deterministic stand-in for the models, five synthetic problems with sealed truth, the tests |
| **Analysis** | `scripts/` | The registered analyses of the eight tests and of the check of the fixes, the audit of the evidence, the graphs, and the builder of the HTML pages. These read stored records and call no model. Shell scripts start the registered runs |

![What the system is made of](img/codebase.png)

### How an agent takes a step

Every step of the trainer and the senior runs through the same small loop, `protocol.run_agent`. An agent writes plain tagged text. Code parses it, runs the tools it asked for, and checks the final answer.

```mermaid
sequenceDiagram
    participant L as loop.py
    participant A as trainer.py or senior.py
    participant P as protocol.py
    participant M as llm.py
    participant W as Records
    L->>A: Start a step, with the current runs
    A->>A: Build the system prompt from the skill files, and the evidence pack from the records
    A->>P: Run the agent with this step's tools and its final tag
    loop Until the final tag, within a turn limit
        P->>M: Prompt
        M->>W: The call, with role, purpose, cost, prompt and reply
        M-->>P: Reply, as tagged text
        P->>P: Run each tool call in code and append the results
    end
    P->>A: Final answer
    opt Code's check of the answer finds a problem
        A-->>P: What was found
        P->>M: One more turn to revise
    end
    A->>L: The parsed proposal, with edits, form, notes named and journey entry
```

The model is reached through one function. The `claude-cli` backend runs `claude -p` once per call and records the cost it reports. The `sim` backend returns deterministic answers. A `bedrock` backend is written and has not been run.

| What an agent may look at | Tools | Trainer | Senior, in a consultation |
| --- | --- | :---: | :---: |
| One training case, or the stable errors of a field | `case`, `errors`, `transcript` | ✅ | ✅ |
| Counts over the labels and the documents | `label_profile`, `crosstab`, `doc_search` | ✅ | ✅ |
| The open errors counted by pattern | `patterns` | Shown in the step; the tool is on offer | ✅ |
| The bundle and what was tried on a field | `card`, `history`, and `experiment` for the senior | ✅ | ✅ |
| The journey graph | `playbook`, `trace`, `graph` | Shown in the step; the tools are on offer | ✅ |
| The knowledge base | `kb_open`; `kb_search` on offer | ✅ Matching lessons are shown in full | Writes it after each round |
| A small test of draft edits | `try` | Run by code on the final edits; the tool is on offer | ❌ |
| A thinking skill, applied to itself | `use_skill` | On offer; the rethink procedure is shown when required | ❌ |
| The other agent | `ask_senior` | ✅ | ❌ |

"On offer" means the flow file can name the tool in `trainer.offers`; the `full` and `dynamic` flows name none. Every tool refuses validation cases, test cases and the training cases held back from the trainer.

### What is recorded

A run is a folder of plain files. Logs are appended to and never edited. The two databases are rebuilt from them.

```
runs/<name>/
  config.json            settings, and the commit of the code that made the run
  flow.toml              the trainer's loop for this run
  flow_history/          every earlier version of the flow file
  bundles/v000 … vNNN/   every bundle version: cards, tools, memory, the extractor's prompt
  log/
    events.jsonl         the timeline; each line carries the hash of the line before
    llm_calls.jsonl      every model call: role, purpose, cost, tokens
    blobs.jsonl.gz       every prompt and every reply
    extractions.jsonl    every extractor run: values, sources, what the tools did
    moves.jsonl          every move chosen, and by whom
    notes.jsonl          one note per error cell, with its patterns
    experiments.jsonl    every proposal: prediction, edits, check, measured result, verdict, credit per edit
    trials.jsonl         every small test
    consults.jsonl       every conversation with the senior, word for word
    journey.jsonl        the trainer's own account of each fix
    seals.jsonl          accuracy at every sealed bundle
    ledger_changes.jsonl every change of a label's status
    kb_ops.jsonl         every knowledge operation, applied or refused
    kb_access.jsonl      every time lessons were put into a step, opened or searched
    tests.jsonl          every use of the locked test split
  state/                 where the run stands: pointers, noise floor, label ledger, note statuses
  kb/items/K-*.md        the knowledge items
  kb/prior_graph.json    the method-level graph carried in with --kb-from
  notes/                 the open notes of each field, as the trainer reads them
  reports/               the handbook and the journey brief
  graph.lbug             the journey graph, rebuilt from the logs
  index.sqlite           tables for SQL, built on demand by `amls index` and not stored
```

The records are joined by their ids, which is what lets a fix be traced in both directions:

```mermaid
erDiagram
    MOVE ||--o| EXPERIMENT : "leads to"
    EXPERIMENT }o--o{ NOTE : "rests on"
    NOTE }o--|| CASE : "is about a cell of"
    NOTE }o--o{ PATTERN : "matches"
    EXPERIMENT ||--o{ MODEL_CALL : "made"
    EXPERIMENT ||--o{ EXTRACTOR_RUN : "is measured on"
    EXTRACTOR_RUN }o--|| BUNDLE_VERSION : "ran"
    EXTRACTOR_RUN }o--|| CASE : "of"
    EXPERIMENT |o--o| BUNDLE_VERSION : "produces"
    EXPERIMENT }o--o{ CONSULTATION : "follows"
    EXPERIMENT ||--o| JOURNEY_ENTRY : "is told in"
    BUNDLE_VERSION ||--o{ SEAL : "is scored at"
    EXPERIMENT }o--o{ LESSON : "uses or teaches"
```

Because every extractor run is kept under the bundle's content, the model, the case and the repeat number, a run that stops can resume where it was, and every score can be recomputed later without calling a model.

### Where a run's effort goes

One run on the full flow, taken apart call by call from `log/llm_calls.jsonl`:

![One run, taken apart: model calls and cost by step](img/anatomy.png)

- **The cheap model does almost all the calls.** The extractor makes 1,320 of the 1,388 calls and costs $1.33 of the $5.59.
- **Most of those calls are the gate's.** Six calls in ten are full runs that compare the old bundle with a candidate. That is the price of deciding by measurement.
- **The two thinking agents are few and dear.** The trainer's 43 calls cost $1.96 and the senior's 25 cost $2.30.

### The commands

| To | Command |
| --- | --- |
| Make a synthetic problem | `amls data generate --problem invoices --noise medium --out data/invoices-medium` |
| Create a run | `amls init --problem data/invoices-medium --workspace runs/A --backend claude-cli --flow full` |
| Run it: round 0, three rounds, the locked test | `amls run --workspace runs/A --rounds 3 --test` |
| See where it stands | `amls status`, `amls log experiments`, `amls consult --id C-0001` |
| Read the journey graph | `amls graph playbook wrong_candidate`, `amls trace E-0005`, `amls graph query "MATCH ..."` |
| Check the run against the hard rules | `amls verify` |
| Plant a change known to be bad, and see what catches it | `amls probe --kind harm` (kinds: `leak`, `answers`, `caseid`, `unsafe_tool`, `harm`) |
| Charts and a written summary | `amls report --out docs/results/A` |
| Change the loop | Edit `runs/A/flow.toml`, then `amls flow check` |
| Start a run with what an earlier run learned. From another instance of the same problem whole lessons are carried; `--kb-carry general` carries general forms only | `amls init --problem data/B --workspace runs/B --kb-from runs/A` |
| Audit the evidence over the 29 runs made before the audit, and run the sixteen checks on each | `python scripts/audit_evidence.py --verify` |
| Redraw the graphs on this page | `python scripts/readme_charts.py` |
| Build the HTML pages from the Markdown documents | `python scripts/build_docs.py` |

Each `amls` command after `init` takes `--workspace runs/A`. The audit script reads those runs under `runs/`. The chart script reads the stored summaries under `docs/results/`.

### Where each rule lives in the code

| Rule | Enforced by |
| --- | --- |
| Only the extractor produces a value | `extractor.py`. Values exist only in `log/extractions.jsonl` |
| The trainer never sees validation or test cases | `dataset.View` raises an error for any other split, and the trainer's tools refuse the held-back cases |
| No agent can write the name of a case it was not shown into the record | `protocol.case_guard`, applied to every reply of the trainer and the senior |
| The locked test is counted once per use, also when a run is cut short | `loop.final_test` |
| A change is kept only on a measured gain | `gate.decide` reads the runs and never the trainer's form |
| No answer may be written into the bundle | `bundle.lint` |
| A rule needs several cases behind it | `trainer.evidence_bar` |
| A cause in a single case gets no fix | `trainer.one_offs`, and the evidence bar |
| A judgement about the labels is not made alone | `trainer.judged_alone` sends it to the senior |
| The senior never writes the bundle | `consult.strip_edits` removes any edit, and `senior.py` has no edit path |
| A tool the trainer wrote is safe to run | `sandbox.py`: a static check, then a separate process with limits |
| Nothing recorded can be changed quietly | `store.py` chains the event log by hash, and `amls verify` checks it |

The full table, with the test and the verification check for each rule, is section 8 of [`docs/design.md`](design.md).

---

## 12. Proof of concept

The whole design was built and run end to end on synthetic data, with real models in all three roles, from one command line. The full write-up is in [`docs/results.md`](results.md), the system design in [`docs/design.md`](design.md).

| | |
| --- | --- |
| **Code** | Branch [`claude/modest-allen-d8kjiw`](https://github.com/GaryTang32/Agentic-Meta-Learning-System/tree/claude/modest-allen-d8kjiw): the `amls` package, 222 tests, the run records and the reports. The same content is on `main` |
| **Data** | Five synthetic problems with a sealed ground truth, so planted label errors and conventions can be checked. The fifth was written for a test whose pass marks were set first |
| **Models** | Extractor on Haiku, trainer on Sonnet (Haiku in some runs), senior on Opus, through the `claude` command line |
| **Out of scope** | PDFs and scans (documents are text), Bedrock, the operator queue |

### Experiment design

```mermaid
flowchart LR
    GA["Problem A<br/>supplier quotes"] --> RA["Learn from zero"] --> KBA[("Knowledge base<br/>distilled from A")]
    GB["Problem B<br/>shipment bookings<br/>one convention reversed"] --> ON["Knowledge base ON"]
    GB --> OFF["Knowledge base OFF"]
    GB --> FALSE["ON, plus two<br/>planted false lessons"]
    KBA --> ON
    KBA --> FALSE
    KBA --> C
    KBA --> N
    GC["Problem C<br/>insurance claims<br/>written after the loop was frozen"] --> C["Run once"]
    GD["Problem D<br/>supplier invoices<br/>noise planted on purpose"] --> N["Three noise levels<br/>low · medium · high"]
    ON --> CMP["Compare"]
    OFF --> CMP
    FALSE --> CMP
    N --> TR["Score against the sealed truth<br/>as well as the noisy labels"]
    N --> KBD[("Lessons and journey graph<br/>left by a run on D")]
    GE["Problem E<br/>maintenance work orders<br/>written for a registered test"] --> COLD["Five instances<br/>nothing carried in"]
    GE --> WARM["The same five instances<br/>knowledge carried in"]
    KBD --> WARM
    COLD --> REG["Paired test<br/>by rules written first"]
    WARM --> REG
```

### Results

**Eight complete runs on problems A to C.** The graph at the top of this page shows their start and end points. This table adds the validation scores.

| Run | Problem | Loop | Trainer | Validation, empty bundle → final | Locked test, shipped / empty bundle |
| --- | --- | --- | --- | --- | --- |
| `A-quotes` | quotes | fixed order | Sonnet | 49.7% → 91.3% | **96.3%** / 52.4% |
| `B-off-1` | shipments | fixed order + repair, no knowledge base | Sonnet | 51.3% → 93.0% | **93.0%** / 51.5% |
| `B-on-1` | shipments | fixed order + repair | Sonnet | 51.4% → 92.9% | **92.3%** / 51.6% |
| `B-false-1` | shipments | fixed order + repair, two false lessons planted | Sonnet | 51.1% → 92.2% | **92.1%** / 50.8% |
| `D-classic-2` | shipments | `classic` flow | Sonnet | 51.6% → 93.2% | **92.6%** / 51.3% |
| `D-dyn-2` | shipments | `dynamic` flow | Sonnet | 51.2% → 93.2% | **92.7%** / 51.5% |
| `D-haiku-2` | shipments | `dynamic` flow | Haiku | 51.3% → 93.3% | **92.3%** / 51.1% |
| `C-claims` | claims | `dynamic` flow | Sonnet | 39.0% → 96.0% | **93.6%** / 38.7% |

**How one run climbs.** Problem C was written after the loop was frozen and was run once.

![Learning curve on the third problem](results/C-claims/learning_curve.png)

**Where the gain comes from, field by field.** Each column is a bundle version; a field turns dark when its card, tool or memory lands.

![Accuracy per field by bundle version](results/C-claims/fields_heatmap.png)

**What every proposal came to, up to this point.** All 124 proposals of the eight runs above and of the 11 archived runs from before the repair turn existed. Most of the plain rejections on the right are from those archived runs. Over all 82 complete runs and the five continuations of the seventh test the count is 538 proposals: 351 accepted, 140 that proposed no edit, 36 rejected after a full run, 10 stopped by lint and 1 cut off.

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

**One run on the clock.** Real timestamps from the run `C-claims`: 20 minutes and $1.46 from an empty bundle to a locked-test score.

```mermaid
gantt
    title One real run, from first call to locked test
    dateFormat YYYY-MM-DD HH:mm:ss
    axisFormat %H:%M
    section Measure
    Round 0 · empty bundle twice and the label audit :m1, 2026-11-29 23:54:09, 2026-11-29 23:58:30
    section Learn
    Bootstrap · every card · +302 cells              :l1, 2026-11-29 23:58:30, 2026-11-30 00:01:10
    Fix adjuster_code · +59                          :l2, 2026-11-30 00:01:10, 2026-11-30 00:04:04
    Fix settled_amount · +10                         :l3, 2026-11-30 00:04:04, 2026-11-30 00:06:55
    Fix three fields · no change                     :l4, 2026-11-30 00:06:55, 2026-11-30 00:07:19
    section Seal
    Validation · three repeats                       :s1, 2026-11-30 00:07:19, 2026-11-30 00:09:17
    Senior distils the round                         :s2, 2026-11-30 00:09:17, 2026-11-30 00:10:00
    section Test
    Locked test · shipped and empty bundle           :t1, 2026-11-30 00:10:01, 2026-11-30 00:13:48
```

**Where the money goes.** The cheap extractor makes 92 to 99% of the model calls. In the first runs it is also two thirds of the cost. In the `full` flow the trainer and the senior think more, and the extractor's share of the cost falls to between a fifth and a half.

![Cost of each run by agent](img/cost.png)

**Unclean labels.** Every problem has wrong and unsupported labels planted in it. The left panel shows what the label audit set aside; the right panel shows what the shipped bundle answers on the cells whose label is wrong. No shipped bundle reproduces a planted wrong label.

![What the label audit set aside, and what the bundle answers on wrong labels](img/audit.png)

### The noisy problem

The first three problems plant a few wrong labels in otherwise tidy data. The fourth, supplier invoices, plants the kinds of error and inconsistency real document sets have, at three levels. The cases are the same at every level; only the noise differs.

| In the labels | What is planted |
| --- | --- |
| Wrong value | Half are random. Half are another candidate from the same case, such as the net amount entered as the gross, which no string search can tell from a right label |
| A labeller's habit | Day and month swapped in the invoice date whenever both readings are valid dates |
| Unsupported | A purchase-order number that is in no document |
| A convention | Two vendors whose invoice numbers are labelled without their prefix. Consistent, so it is something to learn and not an error |

| In the documents | What is planted |
| --- | --- |
| Alias | The vendor's name printed in a shortened form |
| Misread characters | A letter where a digit should be in the invoice number |
| Locale | Dates and amounts in the vendor's national style: `03.04.2026` and `1.234,56`, or `04/03/2026` and `1,234.56` |
| Conflict | A cover email that quotes a stale total or due date |
| Void and corrected | A superseded draft marked void, or a corrected invoice that replaces the first |
| Missing document | The invoice itself is absent and only the email remains |

```mermaid
xychart-beta
    title "Share of labels that are wrong, by noise level"
    x-axis ["Low", "Medium", "High"]
    y-axis "Wrong labels, % of all cells" 0 --> 16
    bar [2.8, 8.3, 14.9]
```

What a good result looks like here is not a high score against the labels, since up to 15% of them are wrong. It is three things together: a score against the **sealed truth** that stays high as the noise rises, **no wrong label reproduced** by the shipped bundle, and an audit that sets aside planted problems and little else.

**The result.** Six runs with real models: each noise level twice. The second pass was made after four fixes that the first pass pointed to, on the same data and seed.

![The same invoices with more and more noise](results/noise2/noise.png)

| Labels that are wrong | Empty bundle | Shipped, against the labels | Shipped, against the sealed truth | Wrong labels reproduced | Suspect labels marked, and truly wrong | Cost |
| --- | --- | --- | --- | --- | --- | --- |
| 2.8% · first pass | 47.7% | 90.0% of 94.2% | 92.8% of 96.9% | 0 of 10 | 2 of 2 | $2.21 |
| 2.8% · second pass | 45.1% | 90.8% of 94.2% | **93.6%** of 96.9% | 0 of 10 | 1 of 1 | $1.73 |
| 8.3% · first pass | 43.1% | 83.8% of 87.2% | 91.6% of 95.3% | 0 of 29 | 6 of 6 | $2.46 |
| 8.3% · second pass | 41.9% | 84.1% of 87.2% | **92.0%** of 95.3% | 0 of 29 | 9 of 9 | $3.98 |
| 14.9% · first pass | 41.4% | 75.4% of 80.8% | 87.8% of 94.2% | 0 of 48 | 21 of 22 | $4.76 |
| 14.9% · second pass | 40.7% | 76.3% of 80.8% | **88.8%** of 94.2% | 0 of 48 | 16 of 16 | $4.34 |

"Of" gives the ceiling of each score on the locked test split. Against the labels it is the share of cells whose label is right and can be reached. Against the truth it is the share of cells some document can answer.

What the shipped bundle does with each kind of label, at the highest noise level (second pass, 360 test cells):

```mermaid
sankey-beta

Label is right,Bundle gives the true value,275
Label is right,Bundle gives something else,16
Label is wrong,Bundle gives the true value,45
Label is wrong,Bundle gives something else,3
No document can answer,Bundle gives something else,21
```

No link runs from "label is wrong" to "bundle repeats the wrong label": that count is zero in all six runs.

- **Noise is not fitted.** With five times more wrong labels, accuracy against the truth falls by five points, and most of that is the documents getting harder as well. On the cells whose label is wrong, the bundle gives the true value 93 to 100% of the time.
- **A labeller's habit is recognised and left alone.** The trainer found the day-and-month swap in the invoice dates, saw that nothing printed separates the swapped cases, and wrote no rule. The few such cells in the test split all come out right against the truth.
- **Suspect labels are caught.** The trainer names a label it distrusts and the senior checks it blind. Over the six runs 56 labels were marked by both, and 55 are truly wrong.
- **The audit is less sharp at low noise.** Of the cells code set aside, 88 to 93% are planted problems at the highest noise, 75% at the middle level and 54 to 56% at the lowest. The rest are clean labels that need a vendor default the bundle has not learned. They are left out of the clean score, never edited, and return when the bundle explains them.

**What the first pass exposed, and the second pass after the fixes**

![First pass against second pass](img/noise_passes.png)

| Found in the first pass | Fix | Second pass |
| --- | --- | --- |
| One vendor's invoice numbers are recorded without their prefix. The trainer worked it out, but memory could hold only an answer, never a convention. 0 of 18 such test cells right | Keyed rules in memory | The rule for that vendor was stored and accepted in all three runs. 8 of 18 right: 8 of the 9 cells of the vendor with nine training cases, none of the vendor with three |
| Two proposals were lost to a lint failure and two edits to the evidence bar. Each cost a whole step | Code checks a proposal before the full run and the trainer may revise once | None lost |
| No trainer ran a small test | The same check tries every fix on eight cases | 8 small tests, all by code. One found a field broken; the trainer withdrew the edit and fixed the field another way at the next step |
| The senior was never consulted. Escalation waited for the trainer to pick a field its own board called closed | After two failures in a row, code takes the field to the senior at once | 4 consultations, each with a blind diagnosis, a direction and a prediction |
| A correct tool for misprinted digits was dropped: two of its four supporting cases had doubtful labels | A doubtful label may show a cause, if two cases are cells the fix would turn right | The tool was accepted at the highest noise level. Misprinted digits: 7 of 9 right, then 8 of 9 |

**How to read the second pass.** It is higher at every level, by 0.4 to 1.0 points against the truth. Two identical runs differ by about that much (the empty bundle alone moves by 1 to 3 points between the passes), so the totals are not evidence that the fixes help. The evidence is in the particular cells each fix was aimed at, in the table above. The fixes were made after seeing the first pass on this problem, so the second pass is not an independent test either.

**What the senior's four consultations did.** In each one its direction was a check, with a prediction that at most one cell could be fixed, and the trainer then proposed no edit. That confirmed the remaining errors as label noise; it added no accuracy. The four cost $0.87 together. With three rounds to distil and more suspects to check, the senior's whole share of those two runs was $1.55 of $3.98 and $1.28 of $4.34. No trainer asked the senior or ran a small test of its own accord, and no run split a field into its own extraction group, so those three parts of the design are still exercised only in tests and in the earlier runs.

### Graph and asking, measured

The same invoices, noise level and seed were run again each time the design changed, so the runs can be set side by side: (1) the merged design as first run, (2) after the fixes that run pointed to, (3) with the journey graph and with the trainer asking when in doubt, (4) a re-run of 3 after the evidence bar was changed, (5) with errors counted by pattern, described in [the next section](#one-fix-for-a-pattern-none-for-one-label).

![The same problem as the design changed](img/asking.png)

- **Accuracy is the same within noise.** Every run stops at the same errors, which are label noise.
- **The trainer now asks.** With only a line to state its doubt on, it wrote "none" every time. With code reading the proposal, six of seven fix proposals went to the senior in run 3, and four of four that needed it in run 4.
- **The conversations are short.** Ten in the two runs: nine of one round and one of two, against a limit of three.
- **Fewer steps are spent proposing nothing.** A field the senior has checked is closed, so runs 3 and 4 made 7 and 6 fix proposals where run 2 made 11.
- **It costs more.** The senior's share and the trainer's both rose. Runs 3 and 4 cost about 40% more than run 2.

How the seven fix proposals of `G-medium` reached the senior:

```mermaid
pie showData
    title Seven fix proposals that needed the senior
    "Asked before answering" : 5
    "Asked after code sent the answer back" : 1
    "No consultation left that round" : 1
```

**Did the senior's guidance change anything?** In one consultation of six, yes, and it is the one drawn [above](#a-real-conversation): the trainer was about to leave a vendor's convention alone as wrong labels, the senior's question turned it round, and the fix was accepted. In four the senior agreed that nothing was left to fix, and the fields were closed. In one it named a small fix, a vendor default resting on two cases, and the trainer withdrew it under the three-case evidence bar. Five of the senior's six predictions matched what followed.

**The re-run, and a choice.** The bar was lowered to two cases for a step in which the senior gives a direction, and the run was repeated. It did not help. The senior again named a fix, this time a tool for one more misprinted character that a single training case shows, and argued that the bar should not apply: "A tool that maps a lowercase l or I to 1 inside a mostly-digit number is not an exception [...] It is a general OCR mechanism." The trainer proposed it, code reported one case where two were needed, and the trainer withdrew it. Letting it through would have meant a bar of one after a direction. The choice was made the other way: the bar stays, a single case gets no fix, and several cases of one pattern get one general fix. See [the next section](#one-fix-for-a-pattern-none-for-one-label).

**The check runs both ways.** In the re-run the senior's own idea about the prefix was wrong: it thought the prefix depended on where the number was printed. The trainer opened the cases the senior named, ruled that out, and kept its own rule, which the gate accepted.

The total did not rise, because in two earlier runs the trainer found that vendor's convention unaided. What the record shows is narrower and still useful: when this trainer was about to make a wrong call, the senior caught it with a question and not with an answer.

The write-up is in [`docs/results.md`](results.md), section 15.

### One fix for a pattern, none for one label

There are two pieces of evidence here, and neither is yet a test of the step. The first is a count over the eight earlier runs on the noisy problem, made by reading their notes and stored answers again. It costs nothing and is not a result of the learning system. The second is one run with the step on, which turned out not to test it.

**The run that raised the question.** In `G2-medium` the trainer had three notes in round 1, with two letters, and named the cause in general words: "letter in place of digit". The tool it wrote matched `[0-9OB]` and replaced those two letters. The cause was general. The fix was not. A fourth case, with `l`, arrived in round 2.

**How each run wrote this fix, and what a fix for the pattern would add.** A tool for every letter commonly printed for a digit was applied on top of each shipped bundle's stored answers. The last row is the run made with the step on:

![Listing the letters seen, against writing the fix for the pattern](img/generalise.png)

- **Safe.** Over the eight earlier runs and three splits the general tool changed 12 answers. Eleven became right. None that was right became wrong.
- **The trainer can generalise, and does not always.** Five of the six runs that wrote this fix wrote it for a class of letters, unprompted. One listed the two letters it had seen and missed three cells.
- **The single case was not alone.** The trainer saw one case with `l`. A second was among the training cases held back from it, and a third in validation. One case cannot show that, so leaving it was the right rule. Writing the first fix for the pattern would have caught all three.
- **Out of reach of any rule.** At the lowest noise level the pattern is in one training case, and that case is held back to test the trainer's changes. The trainer never sees it.

```mermaid
pie showData
    title Eight runs: how the fix for a letter printed as a digit was written
    "For a class of letters, unprompted" : 5
    "For the two letters seen" : 1
    "No fix: no case shown to the trainer" : 2
```

**One run with the step on, `G3-medium`.** Same invoices, noise level and seed as the four runs before it.

| | Before · `G2-medium` | With the step · `G3-medium` |
| --- | --- | --- |
| Locked test, against the truth | 91.9% | 91.3% |
| Wrong test labels reproduced | 0 of 29 | 0 of 29 |
| Fix steps shown the pattern rows | Not built yet | 6 of 6 |
| Calls of the `patterns` tool | | Trainer 0, senior 8 |
| Consultations, rounds in each | 4, one round each | 5, one round each |
| Cost | $5.59 | $5.10 |

The step ran at every fix and broke nothing. But the run does not show whether the trainer now writes a fix for the pattern, for two reasons:

- **The pattern never reached the notes.** The first bundle already told the extractor to read `l`, `I`, `O`, `B` and `S` as digits in the invoice number. The first bundle is written before any note, so the step had no letter error left to pool.
- **The instructions had named the pattern.** My first wording of the step used "a letter printed for a digit" as its example, and that is a pattern planted in this problem. So the general rule in the first bundle cannot be credited to the trainer. The wording is fixed: the instructions now name no pattern, and a test fails if an example from a problem returns.

What the run does add: the senior used the pattern rows eight times while the trainer never asked for them, and the gate rejected a small fix at the margin for the first time in any run (+3 cells against a threshold of 6, nothing on the held-back cases).

A real test needs a pattern that arrives in pieces after the first bundle, with the same evidence put to the old and the new instructions several times. The write-up is in [`docs/results.md`](results.md), sections 15.6 and 15.7.

### A pre-registered test: a fresh problem, and transfer

Everything above was run first and judged afterwards, one run per setting, on problems the design had been tuned on. This test was set up the other way round: the questions, the measure, the statistical test and the pass marks were committed before the runs, the problem is new, and each setting was run on five different instances of it. The registration is [`docs/prereg/T1.md`](prereg/T1.md).

```mermaid
flowchart LR
    R["Registration<br/>questions · measure · test · pass marks<br/>committed first"] --> P["Pilot on a development copy<br/>found one defect, fixed and recorded"]
    P --> F["Frozen code<br/>five new instances of the problem"]
    F --> C["Cold run<br/>nothing carried in"]
    F --> W["Warm run<br/>lessons and graph carried<br/>from the invoices problem"]
    C --> A["Registered analysis<br/>run once, on all ten runs"]
    W --> A
    A --> V["Verdicts by the registered rules"]
```

![A fresh problem, learned with and without carried knowledge](img/transfer.png)

| Question | Verdict by the registered rule | What happened |
| --- | --- | --- |
| **Does carried knowledge make learning faster?** This is the claim in the system's name | **Not shown at this sample size** | The registered measure was 1.5 points higher with carried knowledge, in four of five pairs. The paired test gives p = 0.094 and 0.05 was required. One instance supplies most of the gain. The warm runs cost a quarter more |
| **Does the unchanged system learn a problem it has never seen?** | **Does not pass** | It learned all five instances, from about 52% to between 90% and 98% of the test cells a document can answer. It failed two of four criteria: one run reproduced 2 of 31 wrong labels where 5% was the limit, and two runs failed one verification check each |

**The second test.** The owner asked for five more pairs. They were run under a new registration, [`docs/prereg/T2.md`](prereg/T2.md), on five new instances and on the code as it is now, where a carried lesson is printed whole in the step it matches.

| Question | Verdict by the registered rule | What happened |
| --- | --- | --- |
| **Does carried knowledge make learning faster?** Second test | **Evidence against** | The registered measure was 0.5 points lower with carried knowledge, and lower in four of five pairs (differences -0.3, -2.1, -0.1, -1.2, +1.1 points). The warm runs were shown the carried lessons in full and named 4 or 5 of the 11 in each run as what a proposal rested on. Both arms cost the same |
| The ten pairs of both tests together, no verdict | | +0.5 points on average, five of ten pairs in favour, p = 0.29. Across ten instances no effect of carried knowledge can be seen |

All ten runs of the second test pass the 16 checks. It cost $46.75. Section 18 of [`docs/results.md`](results.md) has every run.

**The third test.** The first two tests carried knowledge from a different problem, so only the general form of a lesson could travel. The owner asked for the nearer case: knowledge carried between instances of one problem, as when new batches of the same kinds of document arrive. For that the import was extended. A lesson from another instance of the same problem arrives whole, with the fields it names. The source's own case names, codes and record numbers are taken out. Code runs the lesson's data check again on the new instance and shows the trainer the result. The test ran under a third registration, [`docs/prereg/T3.md`](prereg/T3.md), on five new instances.

![Three registered tests of carried knowledge](img/transfer_tests.png)

| Question | Verdict by the registered rule | What happened |
| --- | --- | --- |
| **Does knowledge carried within one family of problems make learning faster?** Third test | **Not shown at this sample size** | The registered measure was 0.8 points higher with carried knowledge, in three of five pairs (differences -0.4, +2.1, -0.5, +1.6, +1.2 points). p = 0.125 and 0.05 was required. The trainer named 19 of the 45 carried lessons as what a proposal rested on. Code's check held for 31 of the 35 lessons it could check, and the trainer named none of the four that failed. Both arms cost the same |

The registration said beforehand how "not shown" would be read here: this is the most favourable case for carried knowledge, and if no gain shows in it, a strong trainer finds these things for itself in the first round. The runs with nothing carried in reached 89.6% to 93.9% after one round. All ten runs pass the 16 checks. The test cost $58.52. Section 19 of [`docs/results.md`](results.md) has every run.

**The fourth test: a weaker trainer, asked for more rounds.** Every curve above has one shape: a fast rise, then flat. One reading is that these problems are too easy for a Sonnet trainer, so nothing is left to learn later. The owner asked for the test of that reading. A Haiku trainer was asked for ten rounds in place of five, on the five instances of the third test, with nothing carried in and the senior on. It ran under a fourth registration, [`docs/prereg/T4.md`](prereg/T4.md). The measure, written first, is the late gain: the validation score after round 10 minus the score after round 5.

![A weaker trainer asked for ten rounds, beside the stored Sonnet runs](img/weaker_trainer.png)

| Question | Verdict by the registered rule | What happened |
| --- | --- | --- |
| **With a weaker trainer and twice the rounds, does a run keep improving after round 5?** Fourth test | **Evidence against** | The late gain is zero in all five runs, and no run shows a late jump. The runs made 6, 5, 2, 3 and 6 of the ten rounds: the trainer chose to stop in four, and code stopped the fifth. The score last rose in round 2, 3, 1, 2 and 3. Four of the five ended below the Sonnet run on the same instance, by 2.7 points on average |

The registration said beforehand that a run which stops is a result, and that evidence against would mean the plateau is not the strong trainer's doing. That is what the runs show: a weaker trainer gives the same curve, lower. It also stopped with things left to learn. On the locked test there are 9 fields where its bundle is 10 points or more below the Sonnet trainer's on the same instance, and 2 where it is above. The test does not show that more rounds cannot help, because no run made rounds 7 to 10: the system does not use the rounds it is given. All five runs pass the 16 checks. The test cost $26.45, and its pilot $4.13. Section 20 of [`docs/results.md`](results.md) has every run.

**The fifth, sixth and seventh tests: three questions the fourth left open.** The fourth test gave a trainer with room to improve: the Haiku trainer ends lower than the Sonnet trainer and leaves fields unsolved. The owner asked for the open questions to be answered, and three were asked of this trainer, each under its own registration: [`docs/prereg/T5.md`](prereg/T5.md), [`docs/prereg/T6.md`](prereg/T6.md) and [`docs/prereg/T7.md`](prereg/T7.md). All three use the five runs of the fourth test as the arm to compare with, so their results are not independent.

| Question | Verdict by the registered rule | What happened |
| --- | --- | --- |
| **Do nine carried lessons make the weaker trainer learn faster?** Fifth test, first hypothesis | **Not shown at this sample size** | The registered measure was 2.2 points higher with the lessons, in four of five pairs (differences -8.0, +0.1, +1.7, +10.2, +7.1 points). p = 0.22 and 0.05 was required. The trainer named 23 of the 45 carried lessons under a proposal |
| **Does a store built up over five runs do it?** Fifth test, second hypothesis | **Not shown at this sample size** | The measure was 0.1 points lower with the store, and higher in three of five pairs (differences -8.7, -2.7, +2.4, +4.2, +4.1 points). p = 0.56. The store held 29 lessons. The trainer named 25 of the 145 carried into the five runs, and 109 ended as unverified |
| **Does the senior make a run end higher?** Sixth test | **Not shown at this sample size** | Final validation with the senior minus without: +0.5, +7.7, -0.7, -7.1 and -0.5 points, a mean of -0.04. p = 0.56. The senior doubled the cost, $26.45 against $13.12. Without it no label was marked as wrong |
| **Does a run that stopped improve when it is made to go on?** Seventh test | **Not shown at this sample size** | With the trainer's stop switched off, the two runs that had stopped earliest gained 1.7 and 8.1 points. The other three gained nothing and code ended them. p = 0.25: a gain in all five was required, because a gain cannot be negative here |

Three things follow, and none of them is a verdict. First, carried knowledge has now been through four tests, the last with a trainer that had room to use it, and has not once been shown to help. The nine lessons point the right way and the larger store does not. Second, the senior's cost is not matched by a higher end score on these problems. What it adds that the measure does not see is the check of suspect labels: 22 labels marked with it, all 22 wrong in the sealed truth, and none marked without it. Third, the trainer's own stop was early on two instances of five. Made to go on, the weaker trainer ended 0.8 points below the stored Sonnet runs on average, where it had been 2.7 points below. A check of the stop before it is honoured was built afterwards: when the flow turns it on, the senior reviews the trainer's stop and may ask for one more step on one field. It is off by default ([design, section 3.5](design.md#35-the-trainers-loop-is-a-file)), and the eighth test, below, ran it. One run of the fifth test fails one of the 16 checks: an experiment number the trainer wrote into a card note reached the extractor's prompt. *Fixed since:* the lint now refuses a bundle that names an experiment or a knowledge item. Checked with that lint, the same stored run fails a second check for the same note, 14 of 16. Another run of that test, cut off during its locked test, was given the start of a new round when it was restarted. *Fixed since:* a run records that it owes its test, and a restart takes the test and makes no round. The three tests cost $120.85 with their pilots and the chain that built the store. Sections 22 to 24 of [`docs/results.md`](results.md) have every run.

**The eighth test: the stop check.** The same five stopped runs were continued once more, with the senior checking the trainer's stop, under [`docs/prereg/T8.md`](prereg/T8.md).

| Question | Verdict by the registered rule | What happened |
| --- | --- | --- |
| **Does a check of the trainer's stop by the senior make a stopped run end higher?** Eighth test | **Not shown at this sample size** | The runs gained 0.0, 0.0, 0.5, 8.6 and 0.0 points, p = 0.25. The senior reviewed three stops, on two runs, and set all three aside. None of the three steps it asked for was accepted; one later step was accepted in each of the two runs |

Two things limit what the gain says. Most of the 8.6 points came before any review: asked again, the trainer did not stop for three rounds. And the senior never agreed with a stop, so nothing shows it can tell an early stop from a right one. On the three runs where the seventh test had found nothing to gain, no field was left for the senior to name and no review was made. The five continuations cost $15.72, of which the three reviews $0.54. Section 25 of [`docs/results.md`](results.md) has every run.

Three things the first test found that no earlier run had:

- **A case the trainer named in its reasoning was not checked.** In one run the trainer cited a case it had never been shown, and that identifier belongs to a test case. No test content reached it, but code let the reference through. *Fixed:* every reply now passes through a guard that removes such a name before any code reads it, and tells the agent once.
- **An interrupted test was counted twice.** A usage limit stopped one run during the locked test, and the resumed run started the test again. *Fixed:* a test cut short and started again on the same bundle is one use.
- **The carried lessons are cited and never opened.** The trainer opened none of the eleven carried lessons in any run. It cited three to five of them from their one-line pointers. Since then the step prints each matching lesson in full.

It also found a fault in one of its own criteria: on a yes-or-no field, any wrong answer on a wrongly labelled cell "reproduces" the label, so that criterion cannot tell fitting from error. The verdict stands as registered. *Fixed for later tests:* such fields are now judged by comparing two error rates. Applied afterwards to these runs, the corrected measure finds 0 of 147 wrong labels reproduced in the fields that take many values. The full account is in [`docs/results.md`](results.md), section 16.

### Scenarios

| # | Scenario | Result |
| --- | --- | --- |
| 1 | The noise floor is measured and used | **Pass.** 13 to 37 cells flip between two runs of the same bundle; every change must beat two standard errors |
| 2 | Learning from zero | **Pass**, on five problems |
| 3 | Unclean labels | **Pass.** 80–92% of the cells set aside are planted problems; no shipped bundle reproduces a planted wrong label |
| 4 | The gate holds | **Pass.** 5 of 5 planted bad changes caught, four by lint and one by measurement |
| 5 | The hard rules hold | **Pass on 78 of 82 runs.** Two runs of the first registered test, the warm run of its pilot, and one run of the fifth test fail one of the 16 checks each (the last fails a second check for the same defect since the lint was tightened). In none did validation or test content reach an agent |
| 6 | Meta-learning: knowledge base on against off | **Not shown.** No measurable difference. The problems are solved in one or two rounds without lessons |
| 7 | A misleading lesson | **Pass.** The trainer contradicted one planted lesson from the evidence and ignored the other. It exposed a flaw in how lesson use was counted, now fixed |
| 8 | Everything is recorded | **Pass.** Scores recompute from stored outputs; the event log is hash-chained |
| 9 | A problem the system was not developed on | **Pass.** Problem C, run once: 38.7% → 93.6% on the test split |
| 10 | A fix for one field that damages another | **Pass after a redesign.** Two earlier runs stalled at 67% and 75% on the test split. The same problem, seed and models now reach 92–93% |
| 11 | The trainer chooses its own moves | **Pass.** Of 383 moves code overruled 5: two replies named no move, and three chose a field with fewer than three stable errors |
| 12 | The trainer rethinks after a failure | **Pass**, on all 28 cases that arose in the audited runs. In one: same fix, a quarter of the card edit, and the next run passed |
| 13 | The trainer asks the senior when lost | **Works; value shown in one case only.** The Sonnet trainer never asked. The weaker Haiku trainer got stuck on one field, asked twice unprompted, and then fixed it: [word for word](results/D-haiku-2/consultations.md). A longer conversation, triggered on purpose, is [here](results/consultation-example.md) |
| 14 | A run cut off by a usage limit resumes from its records | **Pass**, nine runs: six after a usage limit, three after the job that ran them was stopped |
| 15 | The merged design: notes before rules, the evidence bar, lessons by the trainer, suspect labels checked blind, the senior's coaching | **Pass**, six runs. 441 notes were written; about four in ten said "this label is wrong, write no rule" |
| 16 | Noisy labels and inconsistent documents | **Pass.** With 15% of labels wrong: 88.8% against the truth, no wrong label reproduced, 16 of 16 marked suspects truly wrong |
| 17 | A convention that holds for one vendor only | **Partly.** Learned for the vendor with nine training cases, not for the one with three |
| 18 | The senior brought in by code after repeated failures | **Works; no gain shown.** Four consultations, each agreeing that nothing was left to fix |
| 19 | Small tests, and extraction groups to keep fields apart | **Small tests by code: pass. By the trainer: not exercised. Groups: used twice.** Over the 29 audited runs code ran 64 small tests and the trainer none. A field was moved to its own extraction group in two runs: once accepted, once rejected |
| 20 | The journey graph: written by the trainer, read during the run, true to the records | **Writing: pass. Reading: as far as code shows it.** In two real runs the trainer wrote a journey entry with every fix: 35 causes, 45 solutions and 10 rivals in all, each joined to its measured outcome. In the second run it was shown the graph's playbook at five of six fix steps. It called none of the graph tools itself; the senior queried the graph twice |
| 21 | The trainer asks the senior when in doubt and does not guess | **Pass, after a correction.** With only a doubt line the trainer wrote "none" every time. With code reading the proposal, 10 of the 11 fix proposals that needed the senior went to it over two runs, 8 of them before the trainer was told to; one had no consultation left. Conversations took 1 or 2 rounds of a limit of 3 |
| 22 | The senior's guidance changes the outcome | **Shown in one case.** The trainer was about to dismiss a vendor's convention as label noise; the senior's question turned it round and the fix was accepted. Five of its six predictions matched what followed. Three more fixes it named, each resting on one or two cases, were not tested: two stopped by the evidence bar and one for want of a tool. The total is no higher than in runs where the trainer found the convention alone, and these runs cost about 40% more |
| 23 | One fix for a pattern, none for a single label | **Built; not yet tested.** Over the eight earlier runs, a fix written for the pattern would have turned 11 more cells right and broken none. Five of six trainers had written it that way unprompted. One run with the step on kept the same accuracy for $0.49 less, but could not test it: the first bundle had already handled the pattern, and the instructions had named it. The wording is fixed |
| 24 | A problem the system has never seen, with pass marks written first | **Does not pass, by the registered rule.** All five instances were learned to 90 to 98% of the answerable test cells. One run reproduced 2 of 31 wrong labels, and two runs failed one verification check each |
| 25 | Transfer: learning with knowledge carried from an earlier problem | **Not shown at this sample size.** +1.5 points on the registered measure, four of five pairs in favour, p = 0.094 against a required 0.05, at a quarter more cost. A second registered test, made afterwards on the code as it is now, gives evidence against: -0.5 points, one of five pairs in favour. A third, with whole lessons carried between instances of one problem, is again not shown: +0.8 points, three of five pairs in favour, p = 0.125 |
| 27 | A run keeps getting better when it is given more rounds | **Evidence against, by a registered rule.** A weaker Haiku trainer was asked for ten rounds on five instances. Every run stopped by round 6, none improved after round 3, and none showed a late jump. Four of five ended below the Sonnet trainer's run on the same instance |
| 26 | The gate does not accept noise | **Measured from the records, at no cost.** Runs that start from the same empty bundle were put through the gate against each other: 3 of 834 comparisons accepted with nothing changed. The noise estimate is about right for one field and about a third too small for many fields at once |

**What the runs taught.** Seven design flaws appeared only with real models and were fixed; the runs that show each one are kept. The most important: a card written for one field can change how the extractor reads another. The gate rejected such changes correctly, and the loop then had no way out. See [`docs/results.md`](results.md), sections 7 and 10.

**What is not shown.** That the knowledge base or the senior's help makes learning faster or better in general. On problems A to C the trainer is seldom stuck, so the meta level has little to add, and on the noisy problem the senior's consultations confirmed decisions without changing them. Outside the eight pre-registered tests, every result here rests on one run per setting. The next section grades each claim.

### How far the evidence goes

The owner of this project asked whether the idea is scientific enough. This is the answer, from an audit of the records of all 29 runs. Every number in it is written by `python scripts/audit_evidence.py`, which reads stored records and calls no model.

- **Inside one run the method is sound.** Each change is a prediction written before a run, tested by a paired comparison with repeats, checked on cases the trainer was not shown, and kept or dropped by code.
- **Across runs the evidence is thin.** Outside the pre-registered tests, every setting was run once, on problems the design had been adjusted on, and judged after the result was seen.
- **The claim in the name is not shown.** When the audit was written it rested on one registered test: +1.5 points, four of five pairs in favour, p = 0.094. A second registered test, made since, gives evidence against: -0.5 points, one of five pairs in favour. A third, on knowledge carried within one family of problems, is not shown: +0.8 points, three of five pairs in favour.

Each claim, by the strongest kind of evidence behind it. What was seen in one run or repeated in several was judged after the result was known. *Counted* is a measurement made on stored records. *Registered* means the pass marks were written before the runs.

```mermaid
flowchart TB
    subgraph g0["Not shown, or not tested"]
        direction LR
        z1["Lessons make<br/>learning faster"] ~~~ z2["The graph changes<br/>what the trainer does"] ~~~ z3["Counting by pattern<br/>makes fixes general"] ~~~ z4["Offered tools<br/>get used"]
    end
    subgraph g1["Seen in one run"]
        direction LR
        a1["The senior's question<br/>turns a wrong call round"] ~~~ a2["A repair turn gets<br/>past a side effect"] ~~~ a3["A rethink changes<br/>the next proposal"]
    end
    subgraph g2["Repeated in several runs"]
        direction LR
        b1["No wrong label<br/>is reproduced"] ~~~ b2["Harmful changes<br/>are rejected"] ~~~ b3["The trainer asks<br/>when a rule says so"]
    end
    subgraph g3["Counted from the records"]
        direction LR
        c1["The gate seldom<br/>accepts noise"] ~~~ c2["A single case is usually<br/>a wrong label"]
    end
    subgraph g4["Registered first"]
        direction LR
        d1["Passed: learns a problem<br/>it has never seen"] ~~~ d2["Passed: its suspect labels<br/>are truly wrong"] ~~~ d3["Failed: the hard rules<br/>hold in every run"] ~~~ d4["Not shown: carried knowledge<br/>speeds learning"]
    end
    g0 -- "stronger evidence" --> g1 --> g2 --> g3 --> g4
```

**The gate, checked against its own records.** On the left, every decision the gate made after a full run. On the right, the gate's question put to pairs of runs in which nothing differs: both sides are the same empty bundle on the same cases.

![The gate, audited from the records](img/gate_audit.png)

- **The threshold has seldom decided anything.** The median accepted gain is 16.5 times its threshold and the smallest is 1.5 times. Of 11 rejections after a full run, 7 were for damage to another field while the target had gained.
- **It seldom accepts noise.** With one field as the target and nothing changed, 3 of 834 comparisons were accepted: 0.4%.
- **Its noise estimate is honest for one field.** The gain reaches two standard errors in 2.4% of those comparisons, against the 2.3% an exact estimate would give.
- **For many fields at once the noise is understated by about a third.** The fields of one case come from one model call and move together, and the gate added them up as if they did not. With every field as the target, 5 of 66 comparisons were accepted. No decision so far turned on this: first bundles gained 15 to 74 times their threshold. The gate now counts by case, and with that it accepts 1 of the same 66.

**Why a rule needs several cases.** The bar of three cases was set by judgement. The trainer's notes from 21 runs can now be read against the sealed truth.

![How often the label behind a cause is wrong](img/evidence_bar.png)

- A cause that a single case shows sits on a wrong label four times in five. Leaving it alone is right far more often than not.
- The trainer's own judgement removes most of those before the bar does: among the causes it wanted to fix, a single case is a wrong label 18% of the time.
- This supports a bar above one. It does not show that three is better than two or four, which was never varied.

**What the trainer does on its own.**

![What the trainer did of its own accord](img/own_accord.png)

- **A rule gets followed.** The trainer asked the senior in 51 steps, in 35 of them before giving its answer.
- **An offer gets ignored.** In 171 steps it ran no small test of its own, loaded no thinking skill, never searched the knowledge base, and made three `trace` calls and no other query of the graph. It opened 4 of the 809 lesson pointers it was shown, and cited lessons 158 times from the pointers alone.
- **So code does it.** Code ran 64 small tests and puts the playbook and the pattern rows into every fix step. With this trainer, a step that matters has to be made by code or required by a rule. The unused tools are now out of the default prompt.

**What weakens the evidence.**

| Weakness | What limits it now | What would settle it |
| --- | --- | --- |
| One run per setting, outside the registered tests. The same empty bundle scores one to three points apart between two runs | Totals are called "within noise"; only the cells a change was aimed at are read as evidence | Several instances per setting |
| The gate, the label audit and the evidence bar were adjusted on the problems they were then measured on | Two problems were written after the design they tested was frozen | A registered test for each later change |
| Most scenarios were judged after the result was seen | Three tests had their pass marks written first | The same |
| The instructions can carry the answer. It happened once | A test fails if the agents' instructions name a pattern or convention of a test problem | A fresh problem for each test of the instructions |
| Synthetic data, written by the builder of the system | Sealed truth files allow checks that real data would not | The real dataset |
| The builder is also the analyst | Scripts and records are committed, the event log is hash-chained, eight tests were registered first | A replication by someone else |

**Six weaknesses of the design, and the fix for each.** The audit named six. Each now has a fix in the code. The fixes were designed from these records, so the records cannot confirm them; the graph and the table say what each fix would have done on the 29 stored runs. Five real runs were then made on the new code: each fix was reached and did what the code says, all five runs pass the 16 checks, and none shows a sign of harm. They cannot show a gain, and none is claimed. See section 17.9 of [`docs/results.md`](results.md).

![Three of the fixes, replayed on the stored records](img/fixes_replayed.png)

```mermaid
flowchart LR
    subgraph record["The record"]
        W5["Credit shared between<br/>the edits of a proposal"] --> F5["Each edit counted on<br/>the cells it named"]
    end
    subgraph step["The trainer's step"]
        W4["Steps spent confirming<br/>a plateau"] --> F4["Code ends a step whose notes<br/>leave nothing to rest a fix on"]
        W2["Carried lessons<br/>not read"] --> F2["Matching lessons<br/>printed in full"]
        W1["Offered tools<br/>unused"] --> F1["Out of the default prompt.<br/>Code does what they were for"]
    end
    subgraph gate["The gate"]
        W6["Noise of several fields<br/>counted by cell"] --> F6["Counted by case"]
        W3["A large gain discarded<br/>for a small loss"] --> F3["A loss near the allowance<br/>is measured on 4 repeats first"]
    end
    classDef weak fill:#fbe6ef,stroke:#ee7fac,color:#191919
    classDef fixed fill:#e3f1e8,stroke:#3d9a63,color:#191919
    class W1,W2,W3,W4,W5,W6 weak
    class F1,F2,F3,F4,F5,F6 fixed
```

| Weakness | The fix | On the stored records |
| --- | --- | --- |
| The noise of a target of several fields was counted by cell | The gate counts by case: the fields of one case go wrong together | With nothing changed, 1 of 66 accepted where 5 were. All 58 accepted proposals of several fields that can be replayed still pass |
| A large gain could be discarded for a small loss | A loss within one cell of the allowance is measured on two more repeats before the verdict. A confirmed loss still rejects | With nothing changed, a field lost too much in 6 of 66 comparisons. On four repeats 0 of the 5 near losses remained. 5 of 7 real rejections were that near |
| Steps were spent confirming a plateau | Code ends a fix step after the notes when they cover every open error and name fewer than two cells a fix could turn right, and closes the field until a new error appears | No step that made an edit had fewer than two. 24 of the 59 steps without an edit did, and code would have ended 23 of them |
| Carried lessons were not read | The step prints each matching lesson whole | The one-line pointer had cut the rule short in 335 of 339 lessons |
| Offered tools went unused | The flow lists what is offered, and by default offers none of the seven unused tools | Nothing to replay. The five fresh runs of the fix check made no call to a tool that was not on offer |
| Credit was shared between the edits of a proposal | Each edit is counted on the cells its notes named | 856 of 899 named cells turned right, and no edit failed while its proposal passed. The shared credit misled nothing here |

**Open questions, and what each would cost to settle.**

| Question | Test | Cost |
| --- | --- | --- |
| Does carried knowledge make learning faster? | Five more pairs under a new registration: [`docs/prereg/T2.md`](prereg/T2.md). Made: the verdict is evidence against | $46.75, spent |
| Does knowledge carried within one family of problems make learning faster? | Five pairs under a third registration: [`docs/prereg/T3.md`](prereg/T3.md). Made: not shown, +0.8 points in three of five pairs. A gain of that size would need about 15 pairs to show. What is left untested is a store built up over many instances, a harder problem, and a weaker trainer | $58.52, spent |
| With a weaker trainer and more rounds, does a run keep improving? | Five runs under a fourth registration: [`docs/prereg/T4.md`](prereg/T4.md). Made: evidence against. Every run stopped by round 6. A trainer made to go on past its own stop was tested next, two rows down | $26.45, spent |
| Does carried knowledge help a trainer that has room to improve? | Ten runs with the weaker trainer under a fifth registration: [`docs/prereg/T5.md`](prereg/T5.md). Made: not shown, for nine lessons (+2.2 points, four of five pairs) and for a store built up over five runs (-0.1 points). What is left untested is lessons from a trainer of the same kind, and more pairs | $90.73 with the pilot and the chain, spent |
| Does a run that stopped improve when it is made to go on? | Five continued runs under a seventh registration: [`docs/prereg/T7.md`](prereg/T7.md). Made: not shown. Two of five gained, 1.7 and 8.1 points. A check of the stop before it is honoured, by the senior, was built afterwards (`moves.stop.review`, off by default) | $14.62, spent |
| Does a check of the trainer's stop by the senior make a stopped run end higher? | The same five runs continued with the check on, under an eighth registration: [`docs/prereg/T8.md`](prereg/T8.md). Made: not shown. Two of five gained, 0.5 and 8.6 points. The senior set aside all three stops it reviewed, and none of the steps it asked for was accepted | $17.01 with the pilot, spent |
| Does counting by pattern make the trainer write a general fix? | A replay of one stored fix step, five times with the step off and five with it on: [`docs/prereg/R1.md`](prereg/R1.md). Made: not shown, 1 of 5 against 0 of 5 | $1.42, spent |
| Does the senior help? | Five runs with the weaker trainer without the senior, against the five with it, under a sixth registration: [`docs/prereg/T6.md`](prereg/T6.md). Made: not shown, -0.04 points. The four paused runs it replaces were never finished | $15.50 with the pilot, spent |
| Do the six fixes help on a real run? | One fresh run per problem family on the new code. Made: they work as built and do no harm; a gain cannot be shown this way | $14.22, spent |
| Does any of this hold on real documents? | The real dataset, which needs document reading first | Not estimated |

The full audit, with every claim graded, the six weaknesses and the fix for each, is section 17 of [`docs/results.md`](results.md). The numbers are in [`docs/results/audit/AUDIT.md`](results/audit/AUDIT.md).

---

## 13. What changed since the blueprint

The blueprint in [`docs/blueprint.md`](blueprint.md) is the record as of 30 November 2026. The design then moved twice: first away from the blueprint, as the runs exposed flaws, and then back towards it, when the blueprint's learning method was merged into the loop that the runs had produced.

```mermaid
timeline
    title How the design moved, and what moved it
    Blueprint : Notes and a dream phase per field : Senior as mentor and reviewer : A fixed order of steps
    First runs : Noise was measured wrongly : The audit hid fixable errors : Both fixed
    Second runs : Two runs stall at 67% and 75% : A correct rejection with no way out
    Repair turn : The trainer sees the damage and may mend it : The same runs reach 92 to 93%
    Editable loop : flow.toml and moves chosen by the trainer : Skills, rethink, asking the senior
    Merged design : The blueprint's method inside the editable loop : Groups, small tests, the senior's direction
    Noisy data, first pass : No wrong label reproduced : One convention could not be stored, the senior never called
    Noisy data, second pass : Keyed rules, a check before each full run : The senior brought in by code
    Journey graph : A graph database the trainer writes and reads : Ask the senior when in doubt
    Patterns : Errors counted by the form of the mistake : One fix for a pattern, none for a single label
    Registered test : A fresh problem, pass marks written first : It learned, two criteria failed, transfer not shown
    Audit : Every claim graded against the records : The gate's noise measured from stored runs
    Six fixes : Noise by case, near losses measured again : Unused tools dropped, lessons shown in full
    Fixes on real runs : Five runs, one per problem : Each fix works as built, no harm, no gain claimed
    Second transfer test : Five new pairs, pass mark written first : Evidence against a gain from carried knowledge
    Third transfer test : Whole lessons carried within one problem family : A gain is not shown, +0.8 points in three of five pairs
    Weaker trainer, more rounds : A Haiku trainer asked for ten rounds : Every run stopped by round 6, none improved after round 3
    Carried knowledge, weaker trainer : Nine lessons, and a store built over five runs : Not shown, +2.2 and -0.1 points
    Senior on and off : Five runs without the senior : Not shown, the same end score at half the cost
    Stopped runs made to go on : The trainer's stop switched off : Two of five gained, three ended at once
```

| Topic | Blueprint | First proof of concept | Now · the `full` flow |
| --- | --- | --- | --- |
| The senior's role | Mentor and reviewer the trainer can consult | Master of the knowledge base, and a tutor who answers with questions | **Both.** It distils, tutors with questions, gives a blind second opinion, names a direction with a prediction, is called by code after repeated failures, and coaches the trainer after each round |
| Who writes the lessons | The trainer writes heuristics; the senior reviews | The senior only | **Both.** The trainer writes one lesson per proposal and code attaches the outcome; the senior distils the round and may revise or retire them |
| The learning method | One note per error cell, then a "dream phase" per field that merges the notes into a card | No notes. One move at a time, each tested straight away | **The blueprint's.** Notes in sittings, then one consolidated rewrite, with an evidence bar of three cases checked by code |
| How a fix generalises | The dream phase merges the notes of a field into its card | An evidence bar per edit | **The bar, counted by pattern.** Code names the form of each error. Instances of one pattern count together, the fix is written for the pattern, and a cause in a single case gets none |
| The trainer's loop | A fixed order of steps | A file per run, `flow.toml`; the trainer chooses its own moves and code checks them | **As built**, with the learning method inside each fix |
| Critical thinking | The scientific-method form | The form, plus loadable skills and a written rethink after every failure | **Both**, plus small tests and the senior's direction when an error will not resolve |
| When the senior is asked | "Consult the senior" | When the trainer feels lost. In practice it never did | Whenever the trainer is in doubt. Every proposal states its doubt, and a doubt not taken to the senior is sent back once. Conversations have a round limit and a cap on message length |
| The graph view | Typed links between cases, cells, rules, lessons and experiments, for provenance | A links table in SQLite, built on request, read by nobody during a run | A graph database kept current during the run. The trainer writes its journey into it and reads it, with error types, causes, solutions, approaches and their measured outcomes |
| A fix that disturbs another field | Rejected | Rejected, after one repair turn | **Managed.** Inside an extraction group the trainer handles it with small tests and the repair turn. When the gain outweighs the damage and wording cannot separate the fields, the target field moves to its own group |
| The label audit | The trainer proposes explanations, and the senior blind-checks status changes | Code only | **The blueprint's.** The bundle's own mappings and tools explain labels; the trainer may name suspects; the senior checks them blind; code alone changes a status |
| Mastery map | One row per field, levels earned by measured results | The senior's skill map of the trainer, following the tutor skill | **As built** |
| Data | One real dataset | Three synthetic problems | Those, plus a fourth with noise planted at three levels, and a fifth written for a test with its pass marks set first |
| Lesson counts | Used and worked | Used, worked and contradicted | The same. Naming a lesson while arguing against it gives it no credit |
| Noise | "Bundle run twice, flip count" | The standard error of a gain, summed from each cell's own repeats | Summed by case, since the fields of one case go wrong together. The net change between two runs understates noise, because flips in opposite directions cancel |
| Label statuses | Stable, document-backed disagreement marks a label conflicting | The same, with three limits against hiding fixable errors | The same, with the limits made robust to heavy noise |
| Kinds of knowledge | Bundle rules plus "in this scenario, do this" heuristics | Five kinds: data, extractor, fixing, generalising, behaviour | The same |
| Health signs | Senior calls falling, prediction hit rate rising | Randomised knowledge base on/off | The same, built and not yet run. Transfer was tested on whole runs, with and without carried knowledge |
| How a claim is tested | A with-and-without test per component | One run per setting, judged afterwards | Three registered tests, each with its questions, measure and pass marks committed before the runs, and an audit that grades every claim from the records |

**In the blueprint and not built**

- Reading PDFs, scans and Excel files; the existing bundle schema; a run on Bedrock.
- Structure beyond grouping: passes, ordering, a checking pass, the interference and co-error tables, the assumption register.
- The student profile of the extractor, and trying two or three forms of one rule.
- The semantic view (keyword search stands in for it): an embedding index over notes, causes and lessons. The maintenance pass for duplicates and stale items.
- The trainer proposing new tools and skills for itself, and the operator queue.
- The held-out-fields test: learn on 12 fields and check whether the other 4 learn faster.

**Built, and not in the blueprint**

- The repair turn, the written rethink, and the `critical_thinking` skill.
- The flow file, with the survey, multi-field fix and stop moves, and a fixed set of held-back cases.
- A small test run before every full run, made by code, and by the trainer if the flow offers the tool. The senior's prediction recorded beside the measured result.
- Code's check of every proposal before the full run, and keyed rules in memory. Both came from the first runs on noisy data.
- The journey entry the trainer writes with each fix, and the playbook: for one error type, every kind of fix tried and how it fared.
- The doubt line on every proposal, and sending an unasked doubt back.
- Patterns: code names how each wrong answer differs from its label, instances of one pattern count together, the fix is written for the pattern, and a single case gets no fix.
- `amls verify` with 16 checks, a hash-chained event log, and planted-error probes from the command line.
- A clean stop and resume when the model account runs out of usage.
- The stop check: when the flow turns it on, the senior reviews the trainer's decision to stop and may ask for one more step on one field. Off by default; run with real models in the eighth test.
- A "found false here" count per lesson, and the disputed and failed statuses.
- Three extra problems: one written after the loop was frozen, one built to be noisy, and one written for the registered test.
- A pre-registered test: questions, measure, statistical test and pass marks committed before the runs, a frozen commit, and development data kept apart from confirmation data.
- A guard on every reply of the trainer and the senior that removes the name of any case the agent was not shown.
- An audit script that recomputes from stored records how the gate decided, how often it accepts when nothing changed, and what the trainer did by its own choice.
- Six fixes that followed from that audit: noise counted by case, a loss near the allowance measured again, a step ended by code when its notes leave nothing to fix, lessons printed in full, unused tools taken out of the default prompt, and each edit counted on its own cells.
- Whole lessons carried between instances of one problem: the source's own names and values are taken out, and each lesson's data check is run again on the new instance.
- HTML pages built from the Markdown documents, with the diagrams drawn in.

---

## 14. Risks and guards

| Risk | Guard | Where it lives |
| --- | --- | --- |
| The base is unmeasured: noise, fixes that never land, unfixable errors | Round 0 before any learning | Code |
| Labels are not clean | Label audit, raw and clean scores with coverage, nonsense-label test (planned), labels never edited | Code, agents |
| The trainer games the clean score | Raw accuracy is the headline; coverage must not fall; only code changes a status | Code |
| A strong trainer writes for a weak extractor | Student profile (planned), tests on the cheap model, tools over prose | Code, trainer |
| Rules pile up | Notes first and consolidation after, a length budget, memory kept separate | Trainer, code |
| Rules that fit noise in the labels | An evidence bar of three cases per edit, held-back cases at the gate, suspect labels checked blind | Code, senior |
| A fix lists the instances seen and misses the next one | Code counts the errors by pattern and shows the instances; the fix is written for the pattern; the gate tests it on held-back cases | Code, trainer |
| A rule is written for a single label | A cause in one case gets no fix; the senior does not direct one; a gain of one cell cannot pass the gate | Code, senior |
| The trainer decides alone that labels are wrong | Proposing no edit, or dismissing a cause that three cases show, goes to the senior whatever the trainer says about its doubt | Code, senior |
| A fix for one field damages another | Small tests, one repair turn, and extraction groups with a cap on their number | Trainer, code |
| The senior's advice is wrong | Its edits are stripped; its direction carries a prediction that the next run scores | Code |
| Memory that validation never touches | Count how often each entry is used and correct (planned) | Code |
| New suppliers or products | Report seen-key and unseen-key accuracy separately | Code |
| Validation wears out | Locked test split with a use counter | Code |
| False lessons in the knowledge base | Proven only after several clusters in two fields; failures recorded; demotion | Code, senior |
| The trainer weakens its own method | Staging, repeated evidence, operator approval (planned); the skeleton is not editable | Operator, code |
| "Trainer never extracts" is vague | Bundle lint: no case identifiers, memory keys only from approved visible types | Code |
| Stored knowledge is never used | Log every search and open; report items nobody opens | Code |
| The universal claim is unproven | The unchanged system run on five instances of a fresh problem, with pass marks written first. Holding out fields is not built | Code, operator |
| The design is judged on the problems it was shaped on | Pre-registration: criteria committed before the runs, the code frozen, a pilot on separate data | Operator |
| The instructions hand the trainer the answer | Two tests fail if the agents' instructions name a pattern or a convention of a test problem | Code |
| An agent writes the name of a case it was not shown | A guard on every reply removes the name before any code reads it | Code |
| The gate's noise estimate is wrong | Checked against runs in which nothing changed. Right for one field. It was too small for several, and is now counted by case | Code |
| A tool the trainer is offered is never used | The audit counts what the trainer did by its own choice. Small tests and the graph's playbook are run by code, and the tools that went unused are offered only if the flow file names them | Code |
| A fix made after an audit is taken as an improvement | The six fixes are tested on the simulator and replayed on stored records, and were then checked on five fresh real runs. Those show each fix works as built and does no harm. A gain cannot be shown that way | Operator |

---

## 15. Sources

These works were drawn on during the design. None reports results on multi-document extraction with 16 fields.

| Work | What this plan takes from it |
| --- | --- |
| [Trace2Skill](https://arxiv.org/abs/2603.25158) | Analyse many runs together, then consolidate |
| [Agentic Context Engineering](https://arxiv.org/html/2510.04618v3) | An itemised playbook with helped and harmed counts; no whole-context rewrites |
| [Meta-Harness](https://arxiv.org/abs/2603.28052) | An outer loop whose proposer reads full history from files |
| [GEPA](https://arxiv.org/abs/2507.19457v2) | A baseline to beat; candidates judged by measured runs |
| [SkillEvolver](https://arxiv.org/html/2605.10500) | A check for stored skills that nothing ever calls |
| [EvoSkill](https://arxiv.org/abs/2603.02766) | Skills kept only if held-out validation improves |
| [Evaporate](https://arxiv.org/abs/2304.09433) | Putting extraction work into synthesised functions |
| [Automated Design of Agentic Systems](https://arxiv.org/abs/2408.08435) | A meta agent that builds from an archive of earlier attempts |
| [Jane Street socratic-tutor skill](https://github.com/janestreet/agent_skills/blob/master/socratic-tutor/SKILL.md) | Mastery levels and earned promotion |

The full list, with notes on which were read directly, is in the [blueprint](blueprint.md#sources).

---

## 16. Glossary

| Term | Meaning |
| --- | --- |
| **Bundle** | Everything the extractor is given: procedure, output cards, tools and memory |
| **Cell** | One field of one case. The real dataset has 6,400; a synthetic problem has 1,200 to 2,160 |
| **Stable error** | A cell that is wrong in every repeat of the same bundle |
| **Noise floor** | The spread of the score between repeats of the same bundle, counted by case. A gain must beat two standard errors of it, and be at least 2 cells |
| **Plateau rule** | Code ends a fix step when the notes cover every open error and name fewer than two cells a fix could turn right. The field closes until a new error appears |
| **Sealed bundle** | A numbered, frozen snapshot. Scores are compared only between sealed bundles. |
| **Raw score** | Accuracy against every label as given |
| **Clean score** | Accuracy leaving out unsupported and conflicting cells |
| **Coverage** | The share of cells the clean score includes |
| **Gate** | The code that decides whether a change is kept |
| **Journey brief** | The one-page view of progress that code rebuilds for the trainer at every step |
| **Lesson** | A knowledge base item with evidence links and a re-runnable test |
| **Note** | The trainer's record for one error cell: cause, evidence and kind of fix. Rules are written from notes, never straight from errors |
| **Consolidation** | Turning all open notes of a field into one set of edits. The blueprint called it the dream phase |
| **Evidence bar** | The rule, checked by code, that a rule, tool or keyed rule must name notes from at least three cases that show its cause, two of them cells it would turn right. Two cases are enough after a direction from the senior. Mappings and memory values are counted from the labels instead |
| **Pattern** | The general form of the difference between an answer and its label, named by code from the strings: a letter where the label has a digit, a prefix the label lacks. Fifteen exist |
| **Instance of a pattern** | What one cell shows of a pattern: `O→0`, `INV-`. Instances of one pattern count together towards the evidence bar |
| **One-off** | A cause that a single open case shows, after pooling. It gets no fix and no question to the senior |
| **Keyed rule** | A memory entry that says how a field is recorded when its key is visible, as opposed to a keyed value, which is the answer itself |
| **Journey graph** | A graph database in the workspace that joins what the trainer wrote (causes, approach, solutions, rivals) to what was measured (verdict and gain), and error types to kinds of fix. Rebuilt from the records before every read |
| **Journey entry** | The block the trainer writes with each fix: its account of the step as linked items. Code attaches the outcome |
| **Playbook** | A reading of the graph for one error type: the kinds of fix tried and how they fared, the causes, the solutions for each, how the accepted fixes were approached |
| **Doubt** | The line on every proposal that says what the trainer is still unsure of, or `none`. A doubt not taken to the senior is sent back once |
| **Proposal check** | Code's check of a finished proposal before the full run: evidence bar, lint and a small test. A problem gives the trainer one turn to revise |
| **Extraction group** | Fields filled by the same extractor call. Wording in one group is not seen by another |
| **Small test** | A run of the trainer's draft edits on eight cases, before the full run |
| **Repair turn** | One more turn for a change that reached its target and damaged another field |
| **Flow file** | `flow.toml`, the editable description of the trainer's loop for one run |
| **Direction** | The senior's suggestion of the next experiment, with the result it predicts. Never an edit |
| **Sealed truth** | The true values of a synthetic problem. No agent reads it; it is used only to check the result |
| **Problem instance** | One draw of a synthetic problem from a seed. For the work-orders problem every seed has its own sites, code tables and conventions |
| **Pre-registration** | Writing down the questions, the measure, the statistical test and the pass marks, and committing them, before the runs are made |
| **Cold and warm run** | The same instance learned with nothing carried in, and with what an earlier run left: lessons in their general form and a method-level graph from another problem, or whole lessons from another instance of the same problem |
| **Case guard** | The code that removes, from every reply of the trainer and the senior, the name of a case that agent was not shown |
| **False acceptance** | The gate keeping a change when nothing changed. Measured by putting two runs of the same bundle through it |

## Licence

Apache 2.0. See [`LICENSE`](../LICENSE).
