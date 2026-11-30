# Agentic Meta-Learning System

> Given only labelled examples and a method for learning, can a system work out a task for itself, keep getting better at it, and get better at *learning* along the way?

This repository holds the design and a working proof of concept of a **meta-learning trainer**.

- A mid-tier **trainer** agent studies labelled cases and the mistakes of a cheap **extractor** agent. It writes the rules, tools and memory the extractor runs with.
- A top-tier **senior** agent distils everything that happened into a **knowledge base** the trainer can search next time. When the trainer feels lost it may ask the senior, who answers with questions and never with edits.
- The trainer's loop is a **file you can edit**: which moves it may make, which thinking skills it can load, and when it may ask for help.
- **Code**, not an agent, decides whether a change is kept.

The first problem is document extraction: 400 cases, over 1,600 raw documents and 16 fields per case, which is 6,400 labelled cells.

| | |
| --- | --- |
| **Design** | Settled. Full record in [`docs/blueprint.md`](docs/blueprint.md); this page explains it. |
| **Proof of concept** | Built and run on synthetic data. See [Proof of concept](#10-proof-of-concept). |
| **Not built yet** | Reading PDFs, scans and Excel files; the Bedrock runtime; the real dataset. |

## Contents

1. [The idea in one picture](#1-the-idea-in-one-picture)
2. [Why this exists](#2-why-this-exists)
3. [The hard rules](#3-the-hard-rules)
4. [One learning round](#4-one-learning-round)
5. [Round 0: measure before learning](#5-round-0-measure-before-learning)
6. [The bundle: what the extractor loads](#6-the-bundle-what-the-extractor-loads)
7. [Knowledge: what the system remembers](#7-knowledge-what-the-system-remembers)
8. [Does the meta level work?](#8-does-the-meta-level-work)
9. [Plan](#9-plan)
10. [Proof of concept](#10-proof-of-concept)
11. [What changed since the blueprint](#11-what-changed-since-the-blueprint)
12. [Risks and guards](#12-risks-and-guards)
13. [Sources](#13-sources)
14. [Glossary](#14-glossary)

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
        S["Score · Gate · Log"]
    end
    subgraph meta["Meta level · learns how to learn"]
        SR["Senior<br/>top-tier model"]
        KB[("Knowledge base")]
    end
    OP(["Operator"])

    T -- "proposes edits" --> S
    S -- "accepted edits only" --> B
    B --> X
    X -- "outputs and transcripts" --> S
    S -- "measured errors" --> T
    S -- "full history" --> SR
    SR -- "distils lessons" --> KB
    KB -- "searched by" --> T
    T -- "asks when lost" --> SR
    SR -- "answers with questions" --> T
    OP -. "approves releases and method changes" .-> S
    OP -. "edits the loop and the skills" .-> T
```

Three things hold the design together:

- **Only the extractor extracts.** The trainer never fills in a field. It can only change what the extractor is given.
- **Only measured runs count.** An agent saying "this helped" is a prediction. The result is whatever the next extraction run scores.
- **What is learned is written down with its evidence.** Every rule, tool, memory entry and lesson links to the runs that justify it and carries a test that can be re-run.
- **Help comes as questions.** The senior may tutor the trainer and stress-test its plan. It never writes the bundle, and the trainer's proposal is still judged by the run alone.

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
| **Trainer** · tier 2 | ❌ | Proposes only | ✅ | ❌ | ❌ | Notes only |
| **Senior** · top tier | ❌ | ❌ · asks questions only | ✅ | ❌ | ❌ | ✅ through code checks |
| **Code skeleton** | ❌ | Applies accepted edits | ✅ | Scores only | ✅ | Counts and tests |
| **Operator** | ❌ | Releases | ❌ | ❌ | Method changes | ❌ |

The senior has two jobs. After each round it distils the record into the knowledge base. During a round it answers when the trainer asks, and only then, and only with questions: code removes any edit it writes, and it reads nothing the trainer may not read.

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

Code checks that the form is complete and every reference exists. The run does the criticising.

After a failed proposal the form is not enough. The next proposal for that field must carry a written **rethink**: what was believed, what the run measured, which assumption the result contradicts, at least three rival explanations, what was checked just now to tell them apart, and the decision.

### Three ways the trainer thinks harder

```mermaid
flowchart LR
    T["Trainer<br/>in any step"] --> A["Load a skill<br/>and apply it to itself<br/>cheap, any time"]
    T --> B["Rethink<br/>required after a failure"]
    T --> C["Ask the senior<br/>when it feels lost<br/>a few times per round"]
    A --> P["Proposal"]
    B --> P
    C --> P
    P --> G{"Gate<br/>judges the run,<br/>not the reasoning"}
```

| | What it is | Where it comes from |
| --- | --- | --- |
| **Skills** | Written procedures for thinking that the trainer loads on demand: `critical_thinking`, and two it applies to its own plan, `grilling` and `socratic-tutor` | `critical_thinking` was written for this system. The other two are published skills, copied unchanged |
| **Rethink** | The block described above, required after a failure | The `critical_thinking` skill |
| **Asking the senior** | A conversation of a few rounds. The senior interviews the trainer about its plan and, where an answer shows a gap, teaches by asking one question at a time. It keeps a skill map of the trainer from one consultation to the next | [`grill-me`](https://github.com/mattpocock/skills/blob/main/docs/productivity/grill-me.md) by Matt Pocock and [`socratic-tutor`](https://github.com/janestreet/agent_skills/tree/master/socratic-tutor) by Jane Street, both MIT licensed |

Which skills exist, when a rethink is required and how often the trainer may ask are settings in the flow file. Details are in [`docs/design.md`](docs/design.md), section 3.6.

---

## 4. One learning round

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
    C->>T: Journey brief, one error cluster, pointers to past lessons
    T->>C: Search history, transcripts, documents, knowledge base
    C-->>T: Slices only, training split only
    T->>C: Diagnosis, prediction and itemised edits
    C->>C: Lint the edits against the hard rules
    C->>X: Run the candidate bundle on the same cases
    X-->>C: Outputs
    C->>C: Gate. Gain beyond noise, nothing else broken
    C->>X: Sealed bundle on validation, three repeats
    X-->>C: Outputs
    C->>S: Full record of the round
    S->>C: Knowledge base operations with evidence
    C->>C: Check the evidence, update counts, rebuild views
```

### The gate

```mermaid
flowchart TD
    P["Proposed change"] --> L{"Passes lint?<br/>no case IDs · no leaked answers<br/>tools pass their own tests"}
    L -- no --> RJ["Rejected and logged"]
    L -- yes --> E{"Evidence bar met?<br/>3 or more consistent cases"}
    E -- no --> RJ
    E -- yes --> RUN["Replay old bundle against new<br/>equal repeats · every field checked"]
    RUN --> G1{"Target field gains<br/>more than the noise floor?"}
    G1 -- no --> RJ
    G1 -- yes --> G2{"Holds on cases the trainer<br/>was not shown?"}
    G2 -- no --> RJ
    G2 -- yes --> G3{"Another field broken<br/>beyond noise?"}
    G3 -- no --> AC["Accepted into the working bundle"]
    G3 -- "yes, first time" --> RP["Repair turn, once<br/>trainer sees the damaged cells<br/>and may edit the damaged field too"]
    RP --> RUN
    G3 -- "yes, after a repair" --> RJ
    AC --> SEAL["Seal · validate three times"]
    SEAL --> CH{"Beats the shipped bundle<br/>on raw validation accuracy?"}
    CH -- yes --> SHIP["Becomes the shipped bundle"]
    CH -- no --> KEEP["Shipped bundle unchanged"]
```

A rejected change is not thrown away. It is logged with its prediction and its measured result, so the same idea is not tried again.

**The repair turn** was added after the proof of concept showed why it is needed. The extractor reads the whole bundle in one pass, so a card written for one field can change how it reads another. When a change reaches its target but damages another field, the gate's rule stays as it is, and the trainer gets one more turn: it is shown the damaged cells before and after, and may then edit the damaged field as well. The repaired change faces the same gate. Without this, the loop could stall with a field stuck at zero. The measurements are in [`docs/results.md`](docs/results.md).

### Four kinds of fix

| Fix | Used when | Stored as |
| --- | --- | --- |
| Generic rule | A cause shared across a cluster | A line in that field's output card |
| Tool | Reading, parsing, format, arithmetic or lookup problems | Python with tests |
| Memory entry | A business fact tied to one visible key, such as a supplier | Keyed lookup, loaded only on a match |
| Cell status | No path from the documents to the label | The status ledger, with evidence |

A memory entry needs a visible key. "For supplier X, payment terms are 30 days" is usable. "For case 137, the total is 5,000" can never fire again and leaks an answer, so lint rejects it.

---

## 5. Round 0: measure before learning

Round 0 runs before any learning and answers two questions: how noisy is the measurement, and how far can each label be trusted?

| Measurement | How | What it is for |
| --- | --- | --- |
| Noise floor | Run the same bundle twice and count the cells that flip | The gate accepts no gain smaller than this |
| Model gap | Run the same bundle once with a stronger extractor | What no rule can fix on the cheap model |
| Student profile | Probe the cheap extractor's limits | Sets the length budget for the bundle |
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
| Label appears nowhere in the documents | See the label audit | See the label audit |

### The label audit

The labels are a final snapshot and are not clean. Each label is treated as evidence with a support class, not as truth.

```mermaid
flowchart TD
    C["One labelled cell"] --> Q1{"Label text found<br/>in the documents?"}
    Q1 -- yes --> D["Direct"]
    Q1 -- no --> Q2{"Found after normalising<br/>dates, numbers, case?"}
    Q2 -- yes --> PT["Pattern"]
    Q2 -- no --> Q3{"A visible key maps<br/>consistently to it?"}
    Q3 -- yes --> M["Mapped"]
    Q3 -- no --> Q4{"A tested derivation<br/>reproduces it?"}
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

- **Labels are never edited.** Status is added beside the original with a version number.
- **The trainer cannot grade its own exam.** Marking a label unsupported raises the clean score, so only code changes a status.
- **Two scores.** The *raw* score uses every label as given and is the headline. The *clean* score leaves out unsupported and conflicting cells and decides each change. *Coverage* is reported beside it and must not fall.
- **The ceiling is known.** If 8% of cells are unsupported, raw accuracy levels off near 92%.

---

## 6. The bundle: what the extractor loads

The bundle is everything the extractor is given. It has two levels of procedure, plus tools and memory.

```mermaid
flowchart TB
    subgraph SOP["Task SOP · one per problem"]
        direction LR
        g["Goal"] --- i["Inputs"] --- o["Order of work"] --- sr["Shared rules"] --- oc["Output contract"] --- fc["Final check"]
    end
    subgraph CARD["Output card · one per field"]
        direction LR
        d1["1 Definition"] --- d2["2 Where to look"] --- d3["3 How to get it"] --- d4["4 How to choose"]
        d5["5 Known cases"] --- d6["6 When nothing is found"] --- d7["7 Format and check"] --- d8["8 Limits"]
    end
    SOP --> CARD
    CARD --> TOOLS["Tools<br/>Python with tests"]
    CARD --> MEM["Memory<br/>keyed · loaded only on a match"]
```

| Kind of work | Form in the bundle |
| --- | --- |
| Deterministic: parsing, dates, currency, arithmetic, lookups | A tool. The extractor only has to call it. |
| Multi-step reasoning | A numbered procedure: steps, not principles |
| Judgement that remains | Worked examples from training cases |
| Output format | A validator that returns a specific error so the extractor can retry |

The trainer does not imagine how the cheap model thinks. It observes and tests it. If a rule was ignored, change its form; if it was followed and gave the wrong answer, the rule is wrong.

---

## 7. Knowledge: what the system remembers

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

```mermaid
stateDiagram-v2
    [*] --> Seed: given in the starter kit
    [*] --> Candidate: distilled by the senior
    Seed --> Candidate: first measured use
    Candidate --> Proven: works on several clusters in two or more fields
    Proven --> Candidate: a re-test fails
    Candidate --> Retired: fails repeatedly
    Proven --> Retired: superseded
    note right of Retired
        Kept on file and marked retired,
        so a failed idea is not re-learned.
    end note
```

### Where it is stored

Plain versioned files are the record. A small embedded database is only a search index that code rebuilds from them, so a view can never disagree with the record.

```
learner/
  core/              given method: base skills, primitive tools
  playbook/          lessons scoped "universal" or "domain"
  problems/<name>/
    adapter/         loader, scoring config, splits
    bundle/          what the extractor loads
    student/         profile of the extractor model
    state/           cell status ledger, baseline
    log/             experiments, append-only
```

| View | Holds | Role |
| --- | --- | --- |
| **Quantitative** | Each cell's result across bundle versions, counts, accuracy per field, noise floor, cost | The only judge. It feeds the gate. |
| **Graph** | Typed links between cases, cells, rules, tools, memory, lessons, experiments and bundle versions | Provenance and impact |
| **Semantic** | A meaning-based index of diagnoses, rules and lessons | Retrieval and grouping. It proposes; the trainer decides. |

```mermaid
erDiagram
    CASE ||--o{ CELL : has
    FIELD ||--o{ CELL : has
    EXPERIMENT }o--o{ CELL : "fixed or broke"
    EXPERIMENT ||--o| BUNDLE_VERSION : produced
    BUNDLE_VERSION ||--o{ RULE : contains
    BUNDLE_VERSION ||--o{ TOOL : contains
    BUNDLE_VERSION ||--o{ MEMORY_ENTRY : contains
    RULE }o--|| FIELD : "applies to"
    RULE }o--o{ CASE : "supported by"
    RULE }o--o{ TOOL : "depends on"
    MEMORY_ENTRY }o--|| KEY : "keyed on"
    LESSON }o--o{ EXPERIMENT : "evidence"
    LESSON |o--o{ LESSON : supersedes
```

### How agents find it: push pointers, pull content

An agent has no memory between sessions, and loading everything would bury it. Code pushes a small brief; the agent pulls the rest.

```mermaid
flowchart LR
    subgraph pushed["Pushed by code at every step"]
        JB["Journey brief<br/>one page of facts from the log"]
        HL["Hit list<br/>up to 5 past items, one line each"]
    end
    subgraph pulled["Pulled by the trainer when it needs depth"]
        IX["Index<br/>one line per item"] --> IT["Item<br/>about a page"] --> RAW["Raw slice<br/>transcript · output · document"]
    end
    pushed --> TR["Trainer step<br/>fresh context"]
    TR -- "search · open · query · trace" --> pulled
    TR -. "every search and open is logged" .-> LOG[("Experiment log")]
```

| Tool | Answers |
| --- | --- |
| `search` | "Have I seen a problem like this?" Returns index lines only. |
| `open` | The full item |
| `query` | Read-only questions over results: "which cells in this field were wrong in both repeats?" |
| `trace` | Why an item exists, what depends on it, what it broke |
| `transcript` | Only the steps and sources for one field of one case |
| `doc_search` | Inside the documents |

The extractor does not get these. It gets its cards plus an exact-key memory lookup, because it is the cheap model and must never see labels or history.

---

## 8. Does the meta level work?

This is the least certain part of the design, and the plan says so.

| Level | Will it work? |
| --- | --- |
| Learning the task from zero | Probably, if Round 0 is favourable |
| Learning what works here | Yes, but modestly, and mainly as saved effort |
| Transfer and inventing new methods | Unproven. One dataset cannot show it. |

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
    A["6,400 labelled cells<br/>task level"] --> B["A few hundred experiments<br/>fix level"] --> C["A handful of trials<br/>per lesson"] --> D["1 problem<br/>transfer level"]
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

---

## 9. Plan

### Build order

Build the measurement first, and prove the smallest learning loop on one field before adding anything else.

```mermaid
flowchart LR
    s1["1 · Measurement<br/>scoring, raw outputs,<br/>noise floor"] --> s2["2 · Label audit<br/>ceiling,<br/>nonsense-label test"] --> s3["3 · One field end to end<br/>one gain that<br/>beats the noise"] --> s4["4 · All fields<br/>cards, memory,<br/>status ledger"]
    s4 --> s5["5 · Senior and<br/>knowledge base"] --> s6["6 · Journey brief<br/>operator page"] --> s7["7 · Views<br/>quantitative, graph,<br/>semantic"] --> s8["8 · Meta-learning test<br/>held-out fields,<br/>second problem"]
```

Each component added after step 3 must earn its place in a with-and-without test.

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
| Repeats | Two per change, two more near the threshold; three at every sealed bundle |
| Evidence bar | A support path, at least 3 consistent cases, and a pass on cases the fix was not derived from |
| Funding | Round 0 plus three rounds first; no accuracy target until Round 0 shows the ceiling |
| Stop rule | A field is stopped after two rounds with no accepted change |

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

## 10. Proof of concept

The whole design was built and run end to end on synthetic data, with real models in all three roles, from one command line. The full write-up is in [`docs/results.md`](docs/results.md), the system design in [`docs/design.md`](docs/design.md).

| | |
| --- | --- |
| **Code** | Branch [`claude/modest-allen-d8kjiw`](https://github.com/GaryTang32/Agentic-Meta-Learning-System/tree/claude/modest-allen-d8kjiw): the `amls` package, 100 tests, the run records and the reports |
| **Data** | Three synthetic problems with known ground truth, so planted label errors and conventions can be checked |
| **Models** | Extractor on Haiku, trainer on Sonnet (Haiku in some runs), senior on Opus, through the `claude` command line |
| **Out of scope** | PDFs and scans (documents are text), Bedrock, structural moves, the operator queue |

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
    GC["Problem C<br/>insurance claims<br/>written after the loop was frozen"] --> C["Run once"]
    ON --> CMP["Compare"]
    OFF --> CMP
    FALSE --> CMP
```

### Results

![Learning curve on the third problem](docs/results/C-claims/learning_curve.png)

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

Each run cost about $1.50 to $2.30 and stopped after one or two rounds because no fixable error was left.

| # | Scenario | Result |
| --- | --- | --- |
| 1 | The noise floor is measured and used | **Pass.** 13 to 37 cells flip between two runs of the same bundle; every change must beat two standard errors |
| 2 | Learning from zero | **Pass**, on three problems |
| 3 | Unclean labels | **Pass.** 80–92% of the cells set aside are planted problems; no shipped bundle reproduces a planted wrong label |
| 4 | The gate holds | **Pass.** 5 of 5 planted bad changes caught, four by lint and one by measurement |
| 5 | The hard rules hold | **Pass.** `amls verify`: 13 checks on 8 runs, no failure |
| 6 | Meta-learning: knowledge base on against off | **Not shown.** No measurable difference. The problems are solved in one or two rounds without lessons |
| 7 | A misleading lesson | **Pass.** The trainer contradicted one planted lesson from the evidence and ignored the other. It exposed a flaw in how lesson use was counted, now fixed |
| 8 | Everything is recorded | **Pass.** Scores recompute from stored outputs; the event log is hash-chained |
| 9 | A problem the system was not developed on | **Pass.** Problem C, run once: 38.7% → 93.6% on the test split |
| 10 | A fix for one field that damages another | **Pass after a redesign.** Two earlier runs stalled at 67% and 75% on the test split. The same problem, seed and models now reach 92–93% |
| 11 | The trainer chooses its own moves | **Pass.** Code overruled none of its choices |
| 12 | The trainer rethinks after a failure | **Pass**, on the three cases that arose. In one: same fix, a quarter of the card edit, and the next run passed |
| 13 | The trainer asks the senior when lost | **Works; value shown in one case only.** The Sonnet trainer never asked. The weaker Haiku trainer got stuck on one field, asked twice unprompted, and then fixed it: [word for word](docs/results/D-haiku-2/consultations.md). A longer conversation, triggered on purpose, is [here](docs/results/consultation-example.md) |
| 14 | A run cut off by a usage limit resumes from its records | **Pass**, three runs |

**What the runs taught.** Seven design flaws appeared only with real models and were fixed; the runs that show each one are kept. The most important: a card written for one field can change how the extractor reads another. The gate rejected such changes correctly, and the loop then had no way out. See [`docs/results.md`](docs/results.md), sections 7 and 10.

**What is not shown.** That the knowledge base or the senior's help makes learning faster or better in general. On these problems the trainer is seldom stuck, so the meta level has little to add. Testing it needs problems that take many rounds, and several runs per setting.

---

## 11. What changed since the blueprint

The blueprint in [`docs/blueprint.md`](docs/blueprint.md) is the record as of 30 November 2026. These points were decided afterwards.

| Topic | Blueprint | Now |
| --- | --- | --- |
| The senior's role | Mentor and reviewer the trainer can consult | Master of the knowledge base, and a tutor the trainer may ask when it feels lost. It answers with questions, following two published skills. It never writes the bundle. |
| The trainer's loop | A fixed order of steps | A file per run, `flow.toml`, that a person can edit. In the `dynamic` flow the trainer reads a situation board and chooses its own next move; code checks the choice. The fixed order is kept as the `classic` flow. |
| Thinking skills | The scientific-method form | The form, plus skills the trainer loads on demand and a written rethink after every failed proposal |
| Lesson counts | Used and worked | Used, worked and contradicted. Naming a lesson while arguing against it gives it no credit. |
| Kinds of knowledge | Bundle rules plus "in this scenario, do this" heuristics | Five kinds: data, extractor, fixing, generalising, behaviour |
| Retrieval | "Facts are pushed, detail is pulled" | Designed: pushed pointers, three levels of depth, six search tools, every search logged |
| Document reading | Not designed | Comes before Round 0, because the audit depends on it |
| Health signs | Senior calls falling, prediction hit rate rising | Randomised knowledge base on/off, which difficulty and gaming cannot distort |
| "Proven" | Several clusters in two fields | Same rule, plus distrust of small counts and randomised exploration |
| Noise | "Bundle run twice, flip count" | The standard error of a gain, summed from each cell's own repeats. The net change between two runs understates noise, because flips in opposite directions cancel. |
| A fix that breaks another field | Rejected | Rejected, after one repair turn in which the trainer sees the damage and may edit the damaged field |
| Label statuses | Stable, document-backed disagreement marks a label conflicting | The same, with three limits: a printed label is never excluded, the field must already be 90% right, and if many cells would be excluded, none are |
| The learning round | One note per error cell, then a "dream phase" per field that merges the notes into a card | The first step writes every card at once. After that one move at a time, each tested straight away. No notes and no dream phase |
| The label audit | The trainer proposes explanations, and the senior blind-checks status changes | Code only |
| Mastery map | One row per field, levels earned by measured results | The senior's skill map of the trainer's own skills, judged in conversation. The per-field view is the situation board |

**In the blueprint and not built in the proof of concept**

- Reading PDFs, scans and Excel files; the existing bundle schema; a run on Bedrock.
- Learning structure: passes, grouping, the interference and co-error tables, the structure review, the assumption register.
- The student profile of the extractor, and trying two or three forms of one rule.
- The dream phase: analysing all error notes of a field together and consolidating them before a run.
- The senior's blind second opinion, forced escalation after repeated failures, its own track record, and its audits of the trainer's diagnoses.
- The semantic view (keyword search stands in for it) and the maintenance pass for duplicates and stale items.
- The trainer proposing new tools and skills for itself, and the operator queue.
- The held-out-fields test: learn on 12 fields and check whether the other 4 learn faster.

**Built, and not in the blueprint**

- The repair turn, the written rethink, and the `critical_thinking` skill.
- The flow file, with the survey, multi-field fix and stop moves, and a fixed holdout.
- `amls verify` with 13 checks, a hash-chained event log, and planted-error probes from the command line.
- A clean stop and resume when the model account runs out of usage.
- A "found false here" count per lesson, and the disputed status.
- A third problem, written after the loop was frozen.

---

## 12. Risks and guards

| Risk | Guard | Where it lives |
| --- | --- | --- |
| The base is unmeasured: noise, fixes that never land, unfixable errors | Round 0 before any learning | Code |
| Labels are not clean | Label audit, raw and clean scores with coverage, nonsense-label test, labels never edited | Code, agents |
| The trainer games the clean score | Raw accuracy is the headline; coverage must not fall; only code changes a status | Code |
| A strong trainer writes for a weak extractor | Student profile, tests on the cheap model, tools over prose | Code, trainer |
| Rules pile up | Notes first and consolidation after, a length budget, memory kept separate | Trainer, code |
| Memory that validation never touches | Count how often each entry is used and correct | Code |
| New suppliers or products | Report seen-key and unseen-key accuracy separately | Code |
| Validation wears out | Locked test split with a use counter | Code |
| False lessons in the knowledge base | Proven only after several clusters in two fields; failures recorded; demotion | Code, senior |
| The trainer weakens its own method | Staging, repeated evidence, operator approval; the skeleton is not editable | Operator, code |
| "Trainer never extracts" is vague | Bundle lint: no case identifiers, memory keys only from approved visible types | Code |
| Stored knowledge is never used | Log every search and open; report items nobody opens | Code |
| The universal claim is unproven | Hold out fields; run the unchanged core on a second problem | Code |

---

## 13. Sources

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

The full list, with notes on which were read directly, is in the [blueprint](docs/blueprint.md#sources).

---

## 14. Glossary

| Term | Meaning |
| --- | --- |
| **Bundle** | Everything the extractor is given: procedure, output cards, tools and memory |
| **Cell** | One field of one case. The first problem has 6,400. |
| **Stable error** | A cell that is wrong in every repeat of the same bundle |
| **Noise floor** | How many cells flip between two runs of the same bundle |
| **Sealed bundle** | A numbered, frozen snapshot. Scores are compared only between sealed bundles. |
| **Raw score** | Accuracy against every label as given |
| **Clean score** | Accuracy leaving out unsupported and conflicting cells |
| **Coverage** | The share of cells the clean score includes |
| **Gate** | The code that decides whether a change is kept |
| **Journey brief** | The one-page view of progress that code rebuilds for the trainer at every step |
| **Lesson** | A knowledge base item with evidence links and a re-runnable test |

## Licence

Apache 2.0. See [`LICENSE`](LICENSE).
