# System design: the proof of concept

This document describes what was built in the `amls` package, how its parts connect and talk to each other, and where each hard rule is enforced. The concept and the plan are in the [overview](overview.md), which also has a shorter tour of the code in its section 11 and one real error followed end to end in its section 5. The measured results are in [results.md](results.md).

## 1. Scope

| Built and run | Not built |
| --- | --- |
| All three agents on real models, the code skeleton, the gate, the label audit, the knowledge base, logging, verification, reporting | Reading PDFs, scans and Excel files (documents are plain text) |
| Five synthetic problems with known ground truth: one built to be noisy at three levels, and one written for a pre-registered test, where every seed is its own instance | The real dataset and the existing bundle schema |
| A `claude -p` backend (used for every result here) and a deterministic simulator (used for tests) | The Bedrock backend is written but was not exercised: no AWS credentials were available |
| Knowledge transfer from one problem to another, for lessons and for the method level of the journey graph | The operator queue; an embedding index |
| The trainer's loop as an editable file; the trainer choosing its own moves; loadable skills; a required rethink after a failure; asking the senior | Structural moves beyond grouping: passes, ordering, a checking pass |
| The blueprint's learning method: a note per error cell, then one consolidated rewrite per field, with an evidence bar | The student profile of the extractor |
| Extraction groups, small-sample test runs, the senior's blind opinion, direction, escalation and coaching, lessons written by the trainer, a blind check of suspect labels | |
| The journey graph, asking the senior when in doubt, and counting errors by pattern so that a fix is written for the pattern and a single case gets none | |
| A pre-registered test with its analysis script, and an audit of the evidence computed from the records (section 13) | The fixes the audit points to: noise counted by case, lessons put in front of the trainer |

## 2. Components

```mermaid
flowchart TB
    CLI["cli.py<br/>every action starts here"] --> LOOP["loop.py<br/>init · round0 · round · seal · test"]

    subgraph agents["Agents: the only places a model is called"]
        EX["extractor.py<br/>inner loop"]
        TR["trainer.py<br/>chooses moves, proposes edits"]
        SR["senior.py<br/>writes knowledge"]
        CO["consult.py<br/>the senior answers the trainer<br/>with questions"]
    end
    FLOW[("flow.toml + skills/*.md<br/>the trainer's loop, editable")]

    subgraph skeleton["Code skeleton: no agent can edit it"]
        RUN["runner.py<br/>runs and run cache"]
        GATE["gate.py<br/>accept or reject"]
        AUD["audit.py<br/>label support, hints, statuses"]
        BND["bundle.py<br/>apply edits · lint"]
        SBX["sandbox.py<br/>runs bundle tools"]
        SCORE["scoring.py"]
        DS["dataset.py<br/>split guard"]
    end

    subgraph records["Records: plain files"]
        WS[("store.py<br/>workspace, logs, hash chain")]
        KB[("kb.py<br/>knowledge items, checks, search")]
        GR[("graph.py<br/>journey graph, rebuilt from the logs")]
    end

    LOOP --> TR --> PROTO["protocol.py<br/>tagged text, tool loop"]
    LOOP --> SR --> PROTO
    TR -- "ask_senior" --> CO --> PROTO
    FLOW --> LOOP
    FLOW --> TR
    FLOW --> CO
    PROTO --> LLM["llm.py<br/>one door for every model call"]
    LOOP --> RUN --> EX --> LLM
    EX --> SBX
    LOOP --> BND --> SBX
    LOOP --> GATE --> SCORE
    LOOP --> AUD
    TR --> DS
    SR --> KB
    TR -. "search only" .-> KB
    LLM --> WS
    LOOP --> WS
    WS --> GR
    GR -. "read during a run" .-> TR
    GR -. "read in a consultation" .-> CO
    VER["verify.py"] --> WS
    REP["report.py · index.py · brief.py"] --> WS
```

| Module | Responsibility |
| --- | --- |
| `datagen.py`, `datagen_claims.py`, `datagen_invoices.py`, `datagen_workorders.py` | Generate the five synthetic problems and their sealed truth (section 9) |
| `dataset.py` | Read access to a problem. A `View` limited to the training split raises `AccessError` for any other case |
| `scoring.py` | Exact match after trimming, collapsing whitespace and ignoring case |
| `audit.py` | Label support classes, error hints, the pattern of each error (section 3.10), memory-key discovery, mapping detection, cell statuses |
| `bundle.py` | The bundle model, applying itemised edits, and the hard-rule lint |
| `sandbox.py` | Static check and isolated execution of trainer-written tools |
| `extractor.py` | Builds the extractor's prompt, parses its answer, runs the bundle's tools and memory |
| `runner.py` | Runs the extractor over cases and repeats in parallel; caches every run |
| `gate.py` | Cell-by-cell comparison, noise, and the accept or reject decision |
| `protocol.py` | Parses calls, edits and knowledge operations; drives one agent step |
| `flow.py` | Reads and validates `flow.toml`, keeps every version that ran, and builds each system prompt from the skill files the flow lists |
| `trainer.py` | Evidence packs, the trainer's tools, and its steps: plan, survey, bootstrap, notes, fix and repair. Also code's checks of a finished proposal: the evidence bar, decisions not taken alone, one-offs |
| `consult.py` | A consultation: the trainer asks, the senior answers with questions. Removes any edit the senior writes. Stores the conversation |
| `stopcheck.py` | The stop check: when the flow asks for it, the senior reviews the trainer's decision to stop before code honours it (section 3.5) |
| `senior.py` | The round digest, the senior's tools, validation of knowledge operations |
| `kb.py` | Knowledge items as Markdown, checks, counts, search, transfer, the handbook |
| `loop.py` | Orchestrates everything above |
| `context.py`, `util.py` | One object that opens a workspace with its dataset, models, run cache and knowledge base; small helpers |
| `llm.py` | Backends, cost tracking, the budget cap, and a record of every call |
| `store.py` | The workspace: append-only logs, the hash-chained event log, stored prompts |
| `graph.py` | The journey graph: a graph database rebuilt from the records, read by the trainer and the senior during a run (section 3.9) |
| `brief.py`, `index.py`, `report.py`, `verify.py` | Views and audits built from the records |
| `sim.py` | A deterministic stand-in for the three models, for tests |

## 3. How the parts communicate

### 3.1 One round

```mermaid
sequenceDiagram
    autonumber
    participant L as loop.py
    participant R as runner.py
    participant X as Extractor (Haiku)
    participant T as Trainer (Sonnet)
    participant G as gate.py
    participant S as Senior (Opus)
    L->>R: ensure(working bundle, training cases, 2 repeats)
    R->>X: one call per case per repeat
    X-->>R: JSON, one value per field with source
    L->>T: brief + field's stable errors (half held back) + matching lessons
    loop up to 5 turns
        T->>L: call tags
        L-->>T: tool results, training split only
    end
    T->>L: diagnosis, form, edits
    L->>L: apply_edits, then lint
    L->>R: ensure(candidate, training cases, 2 repeats)
    L->>G: compare old and new, decide
    G-->>L: accept or reject with reasons
    opt target reached, another field damaged
        L->>T: the damaged cells before and after, scope widened to those fields
        T->>L: repair edits
        L->>R: ensure(repaired candidate, training cases, 2 repeats)
        L->>G: compare and decide again, damaged fields count as targets
        G-->>L: accept or reject
    end
    L->>R: ensure(working bundle, validation, 3 repeats)
    L->>L: update label statuses, write the seal record
    L->>S: round digest
    loop up to 4 turns
        S->>L: call tags
        L-->>S: tool results
    end
    S->>L: knowledge operations
    L->>L: validate evidence, run each check, write items
```

This is a round in the fixed order of the `classic` flow, which is the skeleton every flow shares. In the `dynamic` flow two things are added. Before each step the trainer takes a planning turn and chooses its move (section 3.5). Inside any step it may load a skill, and it may ask the senior (section 3.6). The `full` flow, which is the default, adds the learning method inside each fix: notes, patterns, consolidation and code's check before the full run (sections 3.7 to 3.10). Its round is drawn in section 4 of the [overview](overview.md#4-one-learning-round).

### 3.2 The protocol is tagged text

Agents and code exchange plain text with tags, so the same loop works on any backend that takes text and returns text.

| Direction | Tag | Meaning |
| --- | --- | --- |
| Agent to code | `<call tool="..." .../>` | Run a search tool. Several per turn are allowed. |
| Code to agent | `<result tool="...">` | The tool's output, clipped to 7,000 characters |
| Trainer to code | `<diagnosis>`, `<form>`, `<edits>`, `<note>` | The final answer of a step |
| Trainer to code | `<rethink>` | Required before `<edits>` when the field's last proposal failed |
| Trainer to code | `<move name="..." fields="...">` | The final answer of a planning turn |
| Trainer to code | `<plan>` | The final answer of a survey |
| Senior to trainer, through code | `<ask>`, `<close>` | One round of a consultation, or its end |
| Senior to code | `<kb_ops>` | The final answer of a distil step |

The trainer's `<form>` is the scientific-method template: claim, evidence, predicted fixes, predicted breakage, what would disprove it, one rival explanation, and the knowledge items it relied on. Code stores the prediction before the run and scores it afterwards.

### 3.3 What the trainer can change

| Edit | Effect |
| --- | --- |
| `set_card` | Replace sections of one field's output card |
| `add_tool kind="post"` | A Python function applied to the extractor's value for one field |
| `add_tool kind="pre"` | A Python function that reads the documents and adds a short note for the extractor |
| `learn_mapping` | Code builds memory entries from training labels: key value → majority label |
| `add_memory`, `remove_memory`, `remove_tool` | Single entries. A memory entry holds a keyed **value** ("for this vendor the code is V-1", which must agree with two training cases) or a keyed **rule** ("for this vendor the number is recorded without its prefix", whose key must be in three training cases and whose text may not contain an answer) |
| `set_shared_rules` | Rules for every field (first step only) |
| `split_group`, `join_group` | Move fields between extraction groups (section 3.8) |

The first step may only write cards. Tools and memory come later, one field per step, so each change can be tested on its own. Code drops any edit that reaches outside the step's field. The one exception is the repair turn (section 4): there the fields the gate measured as damaged are in scope too.

### 3.4 What the extractor receives

```mermaid
flowchart LR
    B[("Sealed bundle")] --> SYS["System prompt<br/>task · shared rules · 1 card per field · output contract"]
    D["Case documents"] --> K{"Key text visible<br/>in the documents?"}
    B --> K
    K -- yes --> MEM["Known facts<br/>from memory"]
    D --> PRE["pre tools<br/>run in the sandbox"] --> NOTES["Tool notes"]
    SYS --> CALL["One model call"]
    MEM --> CALL
    NOTES --> CALL
    D --> CALL
    CALL --> RAW["Value, source, snippet, how<br/>per field"]
    RAW --> POST["post tools<br/>run in the sandbox"] --> OUT["Final values"]
```

The extractor never receives a label, a case identifier, the experiment log or the knowledge base. The lint refuses a bundle that names a case, an experiment or a knowledge item, and `amls verify` scans every stored extractor prompt for the same three kinds of identifier. Both read one list in `bundle.py`. Until the fifth registered test the lint looked for case identifiers only, and one run of that test put an experiment identifier into a memory note, which reached 73 extractor prompts. That stored run now fails two checks for the one note: the scan of extractor prompts, and the lint of its stored bundle version.

When the bundle's plan has several extraction groups, the picture above happens once per group: each call gets the task, the shared rules and only its own group's cards, and the values are merged afterwards. A memory key counts as visible when it is printed in the documents or written into a tool note by a `pre` tool, so a name that documents print in several forms can still key a memory entry.

### 3.5 The trainer's loop is a file

Each workspace has a `flow.toml`. It says what the trainer may do, how often, and which skill files make up each prompt. A person edits it with a text editor. `amls init --flow full|dynamic|classic|<path>` writes the first version.

```mermaid
flowchart TD
    S(["Start of a step"]) --> E{"Bundle empty?"}
    E -- yes --> BO["bootstrap<br/>a first card for every field"]
    E -- no --> PL["Planning turn<br/>the trainer reads the situation board"]
    PL --> CH{"Its choice"}
    CH -- survey --> SU["survey<br/>all fields' errors together,<br/>writes a plan, changes nothing"] --> PL
    CH -- "fix (1 to 3 fields)" --> CK{"Code checks the choice<br/>against the flow"}
    CH -- stop --> RV{"Stop check on,<br/>and a review due?"}
    RV -- no --> END(["Round ends"])
    RV -- yes --> SN["The senior reviews the stop"]
    SN -- agrees --> END
    SN -- "names one field<br/>and a direction" --> FX
    CK -- allowed --> FX["fix step"]
    CK -- "not allowed" --> OV["Code's own choice<br/>recorded as overruled"] --> FX
    BO --> G["Lint, run, gate<br/>repair turn if another field was damaged"]
    FX --> G
    G --> N{"Steps left?"}
    N -- yes --> S
    N -- no --> END
```

There are three presets. `full` is the default and is the merged design: the blueprint's learning method inside the loop in which the trainer chooses its moves. `dynamic` is that loop without the learning method, as first run. `classic` is the fixed order.

| Setting | What it controls | `full` | `dynamic` | `classic` |
| --- | --- | --- | --- | --- |
| `round.planner` | Who chooses each move | `trainer` | `trainer` | `code` |
| `round.max_steps` | Proposals tested per round | 5 | 5 | 3 |
| `method.notes`, `evidence_min_cases` | A note per error cell before any rule, and how many cases a rule needs behind it (section 3.7) | on, 3 | off | off |
| `method.evidence_min_cases_after_direction` | How many cases are enough in a step where the senior gave a direction (section 3.7) | 2 | 3 | 3 |
| `method.generalise` | Code counts the errors by pattern before each fix; the fix is written for the pattern; a cause in a single case gets no fix and no consultation (section 3.10) | on | off | off |
| `method.heuristics` | The trainer writes a lesson with each proposal | on | off | off |
| `trial.*` | Small-sample test runs the trainer may request, and code's check of each fix before the full run (section 3.8) | 2 per step, 8 cases, check on | off | off |
| `plan.max_groups` | How many extraction groups a bundle may have (section 3.8) | 3 | 1 | 1 |
| `consult.blind_opinion`, `direction`, `escalate_after_rejections` | The senior's own diagnosis first, a direction with a prediction, and escalation by code (section 3.6) | on, on, 2 | off | off |
| `audit.suspects` | The trainer may name suspect labels; the senior checks them blind (section 5) | on | off | off |
| `graph.*` | The journey graph: kept during the run, written to by the trainer, read by the trainer and the senior, shown at each fix step (section 3.9) | all on | off | off |
| `consult.ask_when_in_doubt`, `max_question_chars`, `max_answer_chars` | Every proposal states its doubt; an unasked doubt is sent back once. Each message is cut at a fixed length (section 3.6) | on, 1500, 2000 | off, no cap | off |
| `round.stall_after`, `reopen_after_consult` | A field closes after this many failed proposals in a row, and reopens when the trainer has asked the senior and chooses it again | 2, yes | 2, yes | 2, no |
| `round.holdout` | `fixed`: one part of the training cases is hidden from the trainer for the whole run and is what every proposal is tested on as "unseen". `per_step`: a fresh part at each step | `fixed` | `fixed` | `per_step` |
| `moves.*` | Which moves exist, their limits, and the guidance shown to the trainer for each | bootstrap, fix (up to 3 fields), survey, stop | the same | bootstrap, fix (1 field) |
| `moves.stop.review`, `review_max` | The stop check: the senior reviews the trainer's stop before code honours it, and how many stops it may review in a run | off, 3 | off, 3 | off, 3 |
| `skills.trainer` | Skills the trainer may load and apply to itself | critical_thinking, grilling, socratic-tutor | the same | none |
| `rethink.required_after_rejections` | When a written rethink is required | 1 | 1 | never |
| `consult.*` | Whether the trainer may ask the senior, how often, and how many rounds | on, 3 per round, 3 rounds | on, 2 per round, 3 rounds | off |
| `prompts.*` | The skill files that make up each system prompt, in order | | | |

Rules that keep an edited flow safe:

- **Validated before anything runs.** An unknown setting, a value out of range or a combination that cannot work stops the run with a message that names the line. `amls flow check` does the same without running.
- **Read once per round.** An edit takes effect at the next round.
- **Every version that ran is kept** in `flow_history/`, and the event log records which one each round used. `amls verify` checks the copies.
- **A setting the file leaves out takes the `classic` value**, so a flow file written for an older version keeps working.
- **The gate, the lint, the split guard and the label audit are not in the file.** No edit to the flow can make a change easier to accept.

Skills are Markdown files. A file `<workspace>/skills/<name>.md` replaces the built-in skill of the same name, and `amls flow edit-skill <name>` copies a built-in one there for editing. Every system prompt is stored with each call, so a run remains readable after its skills change.

**The planning turn.** The trainer is shown a situation board built by code: for each field the stable errors, the mix of error hints, whether its card is empty, the last proposal and why it failed, and whether the field is closed. It answers with one `<move>`. Code checks the move: the name must be open now, the fields must exist, a group may not be larger than the flow allows, a field with fewer than two stable errors is dropped, and a closed field is refused unless the trainer asked the senior in that turn. A choice that fails the check is replaced by the fixed-order choice, and `moves.jsonl` records what was asked for and why it was overruled.

**The stop check.** A run ends when a round makes no proposal, and the usual way to that is the trainer choosing `stop`. The seventh registered test switched the stop off in five runs that had stopped. Its verdict was "not shown": two of the five gained. Those two had stopped earliest, after rounds 2 and 3, and then had seven more proposals accepted between them; the other three had none (section 24 of [results.md](results.md)). So a stop can be early, in some runs. Switching it off is not a design: it takes the choice away and spends a step where the stop was right.

With `moves.stop.review = true` the choice stays the trainer's and is checked once. Code gives the senior the journey brief, the trainer's reason, the situation board, the list of fields a proposal could still be judged on, and the open errors, card and history of the three fields with the most. The senior has the same read-only tools as in a consultation, on the training cases the trainer may see. It answers `stop` or `go_on`. With `go_on` it names one field from the list and gives a direction: the smallest next experiment, with its own prediction. Code then sets the stop aside, and the next step is a fix on that field with the direction at the top of the trainer's evidence pack. The move is recorded as chosen by the senior.

| Rule | Why |
| --- | --- |
| The senior writes no edit. Code removes any edit block from its answer | The senior never writes the bundle (section 8) |
| It may name only a field with enough stable errors for the gate to judge a change, and not one already left as it is after a consultation | A step on any other field could not be judged |
| An answer code cannot act on (no field, an unknown field, no direction, no verdict) leaves the stop standing | The default is the trainer's choice |
| The step it asks for is judged by the gate like any other, and the evidence bar is not lowered for it | The senior read the trainer's reason first, so it is not the independent opinion that a consultation's blind opinion is |
| One review in a round, at most `review_max` in a run, and none while nothing has been accepted since the last stop it set aside | The check cannot keep a run alive |
| A run without the senior (`--no-senior`) reviews nothing | |

Every review is stored in `log/reviews.jsonl` with the trainer's reason, the candidates, the verdict, the direction, the senior's calls and the cost. `amls log reviews` prints them, and `amls verify` checks them with the consultations. If a run is cut off between a review and the step it asked for, the restarted run uses the stored answer and does not ask the senior again.

The setting is **off in all three presets**. `scripts/flows/full-stop-check.toml` is the `full` flow with this one line changed. The eighth registered test ran the check with real models on the same five stopped runs (section 25 of [results.md](results.md)). Its verdict was "not shown". The senior reviewed three stops, on two runs, and set all three aside. None of the three steps it asked for was accepted, and one later step was accepted in each of the two runs. On the other three runs no field was left for the senior to name, so no review was made. A review cost $0.16 to $0.21.

**The fixed holdout.** In the `dynamic` flow the planning turn, the survey and the senior all read training cases, and a plan written from them is carried into later steps. If the gate's "unseen" cases changed at every step, some of them would already have been seen. So one third of the training cases is reserved for the whole run: no tool shows them, in any step, to the trainer or to the senior, and every proposal is tested on them.

**Tools on offer.** `trainer.offers` lists the further tools the trainer may call on top of its standing search tools: any of `try`, `use_skill`, `kb_search`, `patterns`, `playbook`, `trace`, `graph`. A tool is in the prompt only if it is named here and the feature behind it is on. The list is empty in the `full` and `dynamic` flows, because in 24 recorded runs these seven were called 3 times in 171 steps (section 3.6). The `classic` flow names them all, so a flow file written before the setting existed behaves as it did.

### 3.6 Ways the trainer thinks harder

```mermaid
flowchart LR
    T["The trainer<br/>in any step"] --> A["1 · Load a skill<br/>use_skill<br/>cheap, any time"]
    T --> B["2 · Rethink<br/>required after a failed proposal"]
    T --> C["3 · Ask the senior<br/>ask_senior<br/>whenever it is in doubt; a few per round"]
    T --> D["4 · Try it small<br/>try<br/>draft edits on 8 cases"]
    T --> E["5 · Read the journey graph<br/>playbook · trace · graph"]
    A --> P["Its proposal"]
    B --> P
    C --> P
    D --> P
    E --> P
    P --> G{"The gate<br/>judges the run, not the reasoning"}
```

The first three are described here, small tests in section 3.8 and the graph in section 3.9.

**What the records say about the five.** Over 171 steps of the 24 runs in which the trainer chooses its moves, it used what a rule requires and not what is only offered. It wrote all 28 required rethinks, and asked the senior in 51 steps. It loaded no skill, ran no small test of its own, and made no playbook or graph query; code ran 64 small tests and put the playbook into each fix step. Section 17.4 of the [results](results.md) has the counts. The practical rule that follows: a step that matters is made by code or required by a rule.

**What followed from it.** The `full` and `dynamic` flows no longer offer the tools that went unused. The setting `trainer.offers` in the flow file lists the further tools the trainer may call, and it is empty in both: `try`, `use_skill`, `kb_search`, `patterns`, `playbook`, `trace` and `graph` are out of the trainer's prompt. Nothing the loop relies on went with them. Code still runs a small test of the final edits, prints the pattern rows, the playbook and the matching lessons in each fix step, and puts the rethink procedure in front of the trainer when one is required. The senior keeps its tools. To offer a tool again, name it in `trainer.offers`. The numbered ways below describe each mechanism; where one needs a tool, it needs the offer too.

**1. Skills it applies to itself.** The system prompt lists the skills of `skills.trainer`, one line each. `use_skill` returns the full text. Three ship with the system: `critical_thinking`, written for it, and two published skills, `grilling` and `socratic-tutor`, which the trainer applies to its own plan by playing both parts. To add a skill, put its file in the workspace and name it in the flow.

**2. The rethink.** Once a field's proposal has failed, the next proposal for that field must contain a `<rethink>` block. The `critical_thinking` skill defines it and is placed in the evidence pack:

| Line | What it holds |
| --- | --- |
| `believed` | The earlier claim |
| `observed` | What the run measured |
| `wrong_assumption` | The assumption the result contradicts |
| `rivals` | At least three explanations: the rule is wrong; the rule is right and was not followed; it was followed and something else broke |
| `checked` | What the trainer looked at just now, with its tools, to tell the rivals apart |
| `decision` | What it will do differently, and what would prove it wrong again |

Code sends an answer without the block back once. The rethink is stored with the experiment and shown to the senior when it distils the round.

**3. Asking the senior.** `ask_senior` opens a consultation of a few rounds.

```mermaid
sequenceDiagram
    participant T as Trainer
    participant C as consult.py
    participant S as Senior
    T->>C: ask_senior with what I am stuck on and my plan so far
    C->>S: the request, the step, the saved skill map
    S->>S: looks up facts with its own tools
    S->>C: numbered questions with recommended answers
    C->>C: remove any edit block
    C->>T: the questions
    T->>C: my answers, my push-back, I don't know
    C->>S: the conversation so far
    S->>C: one question that exposes a gap, no hints
    C->>T: the question
    T->>C: my answer
    C->>S: the conversation so far
    S->>C: closes with what the trainer settled and the skill map
    C->>C: store the conversation and the skill map
    C->>T: what you settled, then carry on with your step
```

The senior follows two published skills, copied unchanged into `amls/skills/vendor/` (both MIT licensed; sources and commits are in `NOTICE.md` there). In both, the trainer is "the user".

| Skill | From | What the senior does with it |
| --- | --- | --- |
| `grilling` (the skill behind `grill-me`) | [mattpocock/skills](https://github.com/mattpocock/skills) | Maps the trainer's plan as a tree of decisions and asks every question that can be asked now, in one round, each with a recommended answer. Looks up facts itself. The decisions stay the trainer's. |
| `socratic-tutor` | [janestreet/agent_skills](https://github.com/janestreet/agent_skills) | When an answer shows a gap, asks one question at a time and does not give the answer. Keeps a skill map of the trainer with levels 0 to 5. The map is saved when the consultation closes and handed back at the next one. |

The trainer's side is the `grill-me` guide for the person being interviewed: you own the decisions, push back, say "I don't know" and mean it, and do not answer "agreed" to everything.

What a consultation cannot do:

- **The senior never writes the bundle.** Code removes any `<edit>` block from its message before the trainer sees it and counts the removals. The senior's role file also forbids handing over a card's content. That part is discipline and not enforcement, and it is why every consultation is stored word for word.
- **The senior sees what the trainer may see.** Its tools in a consultation are the trainer's own tools for that step, so they refuse validation, test and held-back cases.
- **The conversation is not evidence.** The proposal that follows goes through the same lint and gate as any other.
- **It is rationed.** The flow sets how many consultations a round may have and how many rounds each lasts. Turns spent in one do not count against the trainer's tool turns.

A first consultation run with real models is in [results.md](results.md).

**Asking when in doubt, not only when lost.** In the first runs on noisy data no trainer asked the senior of its own accord. It decided alone, including on questions such as "is this pattern a rule or label noise?". It was usually right, and nothing in the design made it check. The `full` flow now makes doubt explicit and acts on it.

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

- **The trainer is told to ask instead of guessing**, and what counts as doubt: two explanations that fit, a pattern that may be a rule or noise, a cause it is about to leave alone, a choice between two fixes, a prediction that is a guess. It is also told to settle with its own tools what its own tools can settle.
- **The form has a `doubt:` line**: `none`, or the one thing the trainer is still unsure of.
- **Two decisions go to the senior whatever that line says.** The first real run with the doubt line showed why: the trainer wrote `doubt: none` on every proposal, including two that left all the errors of a field unfixed as label noise. A model does not report its own doubt reliably. So code reads the proposal itself. Proposing no edit for a field with errors, and leaving alone as wrong labels a cause that three or more cases show, are judgements about the labels, and the trainer does not make them alone.
- **Code enforces it once per step.** A stated doubt or one of those two decisions, with no consultation in that step, sends the answer back with one instruction: ask the senior to check it. The trainer then holds the conversation and answers again. If the senior agrees, the same answer stands.
- **A field is asked about once.** After the senior has been consulted on a field, the same judgement is not taken to it again. If the step still ends with no edit, the field closes: its remaining errors are left as they are with the senior's knowledge, and no further step is spent proposing nothing for it.
- **A conversation cannot grow long.** It has a fixed number of rounds (`consult.max_rounds`, three), each message of the trainer is cut at `max_question_chars` and each answer of the senior at `max_answer_chars`, and a round has a fixed number of consultations (`max_per_round`, three). The senior is told to answer the doubt first and to ask at most three questions.
- **Everything is recorded** with the experiment: the doubt as first stated, whether the senior was asked, whether code had to send the answer back, and what was still open at the end.

**What the `full` flow adds to a consultation.** These come from the blueprint, where the senior is a mentor and reviewer as well as a tutor.

| Addition | What happens | Why |
| --- | --- | --- |
| Blind opinion | When the consultation is about particular fields, the senior is first shown the evidence without the trainer's message and writes its own diagnosis. Only then does it read the trainer's | A second opinion that has read the first is an echo |
| Direction | The senior may end a round with the smallest next experiment: what to check or change, on which cases, and what result would decide. Never card text, tool code or an answer | Questions do not always unblock |
| Prediction | With a direction the senior states what it expects, as a number. The experiment that follows is recorded beside it | The senior's advice is a hypothesis like any other, and this is its track record |
| Escalation | When a field's proposals have failed twice in a row and it still has errors a proposal could be judged on, code makes the next step itself: a fix on that field, opened with a consultation, with the senior's direction in the trainer's evidence pack. Once per run of failures | The trainer may not notice that it is stuck. In the first runs on noisy data this waited for the trainer to choose a field its own board called closed, and so never happened |
| Repeated ground | A consultation about fields that were consulted on before is given the earlier outcome and told not to repeat it | A lesson that was not usable the first time will not be usable the second |
| Coaching | After each round the senior may write up to three one-line notes on how the trainer works. They are in the trainer's brief at every step of the next round | Repeated gaps should not depend on the trainer searching for them |

### 3.7 The learning method: notes first, rules after

In the `full` flow a fix is the blueprint's learning round. The trainer does not go from an error list to an edit. It writes down what it sees for each error first, and writes rules only from all of that together.

```mermaid
flowchart TD
    E["Stable errors of the field<br/>on cases the trainer may see"] --> S["Sittings of 6 cells,<br/>similar errors together"]
    S --> N["One note per cell<br/>cause · what was seen · suggested fix"]
    N --> Q{"fix = none?<br/>the trainer thinks the label is wrong"}
    Q -- yes --> SUS["No rule for this cell.<br/>The senior checks it blind"]
    Q -- no --> G["Consolidation<br/>group the notes by cause, count the cases,<br/>resolve contradictions, choose the form"]
    G --> ED["Itemised edits,<br/>each naming its notes"]
    ED --> BAR{"Notes from at least<br/>3 different cases?"}
    BAR -- no --> BACK["The trainer is told,<br/>one turn to revise"]
    BACK --> DROP["Still short: edit dropped by code"]
    BAR -- yes --> GATE["Lint, small test, run, gate"]
    GATE --> SET["Each note is settled:<br/>cell now right, or the fix failed for it"]
    SET -- "failed" --> S
```

- **A note** has a cause in a few words, the evidence, and a suggested kind of fix: `rule`, `tool`, `memory`, `mapping` or `none`. The trainer is told to reuse the same words for the same cause so that notes can be counted, and code shows it the causes already named for the field.
- **A sample, in sittings.** At most twelve new notes per field per move, six cells to a sitting, sorted so that similar errors sit together.
- **The evidence bar is checked by code.** An edit that writes a rule, a tool or a keyed rule must name notes from at least three different cases that show its cause. A cause seen in one or two cells is more likely a wrong label than a rule, and a rule written for it would fit noise. This was a judgement when the bar was set and has since been counted from the notes of 21 runs against the sealed truth: the label is wrong behind 78% of the causes that one case shows, 44% of those two cases show, and 16% of those three or more show (section 17.4 of the [results](results.md)). The count supports a bar above one. Whether three is better than two or four was never varied.
- **Instances of one pattern count together.** Three causes of one case each, which share the form of their error, are one cause of three cases, and the fix is written for that form. A cause that stays alone in one case gets no fix. Section 3.10.
- **Mappings and memory values keep their own bar.** For those, code counts from the labels how many training cases with the key agree, and two are enough. That count is the evidence, so notes are not asked for as well.
- **After a direction from the senior, two cases are enough** in that step (`method.evidence_min_cases_after_direction`). The senior forms its diagnosis before it reads the trainer's, so it is one independent confirmation of the cause. This was added after three consultations in which the senior named a real two-case pattern and the bar stopped the trainer from testing it. The gate still decides.
- **A doubtful label can still show a cause.** A note marked `none` says the trainer distrusts that cell's label. If the documents of the case show the same cause, such as a letter printed where a digit belongs, the note counts towards the three. At least two of the cases must be cells the fix would turn right, so suspect labels are never most of the evidence. Without this, a correct and tested tool was dropped in the first high-noise run.
- **Notes are settled by the run.** After an accepted proposal, each note it named is `resolved` if its cell is now right and `failed` if not. A cell with a failed note is diagnosed again, and the trainer is shown the note that did not work.
- **The first bundle needs no notes.** It is written from reading cases, as in the blueprint's day one.
- With notes on, a field needs at least three stable errors before a fix for it can be chosen.

**The trainer's own lesson.** With each proposal the trainer writes one lesson: the scenario, the action, and a general form with this problem's words removed. Code attaches the outcome. If the gate accepted the proposal the lesson enters the knowledge base as a candidate. If the gate rejected it the lesson is kept as `failed`, so that the idea is not tried again, and it is not carried to other problems. The senior sees the round's new lessons when it distils, and may revise or retire them.

**A step can end after the notes.** When the notes are written, code counts the cells they say a fix could turn right: the open notes of the step's fields whose suggested fix is not `none`. A fix needs two. The evidence bar asks for two, and the gate accepts no gain below two cells. With fewer, and a note on every open error of the step's fields, code ends the step there: no consolidation turn is spent, and the senior is not asked, because the count is code's and not a judgement. The field is closed and no move may choose it; it opens again when an error appears that the count did not cover. If a field has more errors than one move takes notes for, the notes are a sample and the step goes on as before: what to make of the rest is a judgement, so the trainer decides and the senior is asked. The notes that doubt a label go to the senior's blind check of labels at the end of the round, which also takes the notes an earlier round did not reach.

In the 29 recorded runs every step that made an edit had at least two such cells. Of the 59 steps that made none, 24 had fewer, and in 23 of those every open error had a note: those are the steps code now ends. A step whose notes do name two or more fixable cells is the trainer's to judge, and code does not end it.

### 3.8 Extraction groups, and small tests inside a group

The extractor reads one prompt. Every card in that prompt can change how any field is read. Two things follow from that.

**Groups.** The bundle carries a plan: which fields are filled together. The default is one group, one call per case. A field moved to its own group is filled by a separate call that sees only that group's cards.

```mermaid
flowchart LR
    subgraph one["Default plan: one call"]
        A1["cards of all 12 fields"] --> X1["Extractor"]
    end
    subgraph two["After split_group"]
        B1["cards of 10 fields"] --> X2["Extractor · call 1"]
        B2["cards of 2 fields"] --> X3["Extractor · call 2"]
        X2 --> M["values merged"]
        X3 --> M
    end
```

- Wording in one group cannot disturb a field in another. That is the structural answer to a fix that helps its target more than it hurts a neighbour, and it is offered in the repair turn when the proposal is ahead over all fields.
- Each group is one more model call per case. `plan.max_groups` is the cost limit, and lint enforces it.
- Fields that fail for a shared reason belong together: there the trainer is told to fix the wording.
- A bundle with one group is stored exactly as before, so earlier runs keep their identity.

**Small tests.** Inside a group the trainer manages side effects itself. `try` runs the extractor with the trainer's edits on eight training cases, half of them cases its target fields get wrong, and shows for every field how many cells were right before and after and which broke. Two test runs per step. The runs are extractor runs like any other and are recorded. The gate still runs every case twice.

**The check before the full run** (`trial.preflight`). In the first three runs on noisy data no trainer called `try`, two proposals were lost to a lint failure and two edits to the evidence bar, each costing a whole step. So code now checks every finished fix proposal before the full run, in the order the gate would meet the problems:

| Check | What the trainer is told |
| --- | --- |
| Evidence bar | Which edits would be dropped, and how many cases they are short |
| Lint | What the gate would refuse without a run |
| Small test | Run by code on the final edits, unless the trainer tried exactly those edits itself. Which cells broke, field by field |

A clean check costs no turn. A problem gives the trainer one turn to revise, and its second answer stands. It may send the same edits again and say why.

### 3.9 The journey graph

Everything a run learns is also kept as a graph, in a graph database inside the workspace. The trainer writes to it, the trainer and the senior read it in the middle of a run, and code keeps it true.

**What it joins.** The left side is written by the trainer, as words. The right side is written by code, as facts. The relationships between them are what make it useful: a cause is joined to the solutions proposed for it, and each solution to what the gate measured.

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
| **The error type** of every error | An `ErrorType` node per class code can tell apart by string matching (label not in the documents, wrong candidate, reading error, empty output, format). Every note and every experiment is joined to the types it concerns |
| **The pattern** of every error | A `Pattern` node per form of difference between the answer and the label (section 3.10). Each note is joined to its patterns with the instance seen, and each cause to the patterns of its notes. Causes that share a pattern are one cause with several faces |
| **How to fix** | A `FixKind` node per kind of fix (rule, tool, memory value, keyed rule, mapping, extraction group, no edit). Each experiment is joined to the kinds it used, with its verdict and gain |
| **How errors relate to solutions** | Error type → cause → solution → experiment → measured outcome. Asked at the method level it gives, for one error type, every kind of fix tried with how often it was accepted and its mean gain. Asked at the cause level it gives the solutions proposed for that cause and what became of each |
| **How to think about it and tackle it** | An `Approach` node per step: the trainer's account of the checks it made, in order, beside the tools it in fact called, whether it rethought and whether it asked the senior. Rival explanations with what ruled each out. Links between causes that share a mechanism |
| **What an earlier problem learned** | The method level of that problem's graph, marked with its name |

**How the trainer writes its part.** It ends each fix with a `<journey>` block:

```
<journey>
<cause name="letter printed for a digit" error="wrong_candidate">A letter sits inside the digit run of the number.</cause>
<approach>label_profile for the shapes, then two transcripts: the extractor copies the page, so the fault is on the page.</approach>
<solution for="letter printed for a digit" kind="tool" expect="2">Post tool mapping lookalike letters to digits.</solution>
<solution for="label drops the prefix" kind="none">No visible cue separates the cases, so no rule.</solution>
<rival for="letter printed for a digit" ruled_out="the transcript shows an exact copy">The extractor misreads the digits.</rival>
<related from="letter printed for a digit" to="vendor name shortened" how="the page prints a degraded form of the value"/>
</journey>
```

The block is stored in `log/journey.jsonl`. The trainer never writes an outcome: the verdict and the gain on a solution are the experiment's, attached by code. Cause names are the join: the trainer is told to reuse the name from its notes, and a name used in two fields makes one cause joined to both.

**How it is read during a run.**

| Reader | How |
| --- | --- |
| The trainer, pushed | Each fix step opens with a few lines from the graph: for the error types it faces, which kinds of fix were accepted how often, in this run and earlier, and the causes already named for its fields |
| The trainer and the senior, pulled | `playbook` for an error type or a field: kinds of fix tried, the causes under it, the solutions for each cause with their outcome, how the accepted fixes were approached, the lessons that rest on them |
| | `trace` for one record: everything joined to it |
| | `graph` for any read-only Cypher query. The schema is in the trainer's prompt |
| A person | `amls graph ...` and `amls trace` |

**How it is kept true.**

```mermaid
flowchart LR
    R["Records<br/>notes · experiments · journey entries<br/>consultations · lessons · bundles"] --> F{"Changed since<br/>the graph was built?"}
    F -- "yes" --> B["Rebuild the whole graph<br/>into a new file, then swap it in"]
    F -- "no" --> G[("graph.lbug")]
    B --> G
    G --> Q["Read-only query<br/>trainer · senior · command line"]
    T["Trainer's journey block"] --> R
```

- **The files are the record.** Before every read, code compares a fingerprint of the record files with the one stored beside the graph and rebuilds the graph when they differ. A rebuild takes about half a second. So the graph is current at every read, in the middle of a run, and cannot disagree with the record. Delete the file and it comes back.
- **Reads cannot write.** Every query opens the database read-only.
- **It holds nothing an agent may not see.** There is no column for a label value or an extractor output. Cases appear only where a note names them, and notes are written only about cases the trainer was shown. `amls verify` checks both, and checks the graph against a fresh rebuild.
- **Only the method travels.** A workspace created with `--kb-from` receives the earlier run's error types, kinds of fix, causes, approaches, solutions and experiment outcomes, each id prefixed with that problem's name. Notes, cases, bundles and label statuses stay behind.

The engine is [LadybugDB](https://ladybugdb.com/), the maintained continuation of Kùzu: an embedded property-graph database queried in Cypher, under the MIT licence. It runs inside the process and stores one file; there is no server to run.

**Credit by edit.** The gate measures a proposal once, so its verdict and its gain belong to all its edits together. The notes say more. Each edit names the cells it was written for, and the run shows which of those are right afterwards. Every experiment records this per edit (`credit`), and the graph carries it: the relationship from an experiment to a kind of fix holds the cells that kind named and how many turned right, and a solution holds the same for the cells of the cause it answers. The playbook prints both counts: "accepted 3 of 4" for the proposals, "own cells 9 of 12" for the kind. Where two edits name the same note the credit for that cell stays shared, and the record says how many such notes there are. Lessons are still counted by proposal.

### 3.10 Generalise before you fix

Two rules, decided after the re-run in which the senior asked for a tool to be widened by one letter that a single case showed:

1. **A fix is never written for one label.** A cause that a single open case shows is a one-off. It gets no fix. Among a few hundred cases it is not worth a rule, a gain of one cell cannot pass the gate, and the label may be wrong.
2. **Several single cases can be one cause.** `O` printed for `0` in one case, `l` for `1` in a second and `S` for `5` in a third are three cases of "a letter printed for a digit". They count together, and the fix is written for that pattern and not for the three letters.

The evidence bar is unchanged: three cases, or two in a step where the senior gave a direction. What changes is what is counted and what is written.

```mermaid
flowchart TD
    N["Open notes of the step<br/>one per error cell"] --> P["Code names the pattern of each cell<br/>how the answer differs from the label"]
    P --> T["Rows by field and pattern<br/>cases · cells a fix could turn right · instances seen"]
    T --> Q{"Does a cause, or a pattern,<br/>reach the evidence bar<br/>when its instances are pooled?"}
    Q -- "yes" --> F["One fix for the pattern<br/>the class, under a guard<br/>one edit names all the notes"]
    Q -- "no, a single case" --> O["One-off<br/>no fix · no question to the senior<br/>recorded with the experiment"]
    F --> G["Evidence bar, lint, small test, gate"]
    O --> W["The note stays open.<br/>If a second case appears later,<br/>the two are pooled"]
```

**What code does.** `audit.diff_patterns` compares an answer with its label, as strings, and returns the general form of the difference with the instance seen. One cell can show two patterns.

| Pattern | Meaning | Instance recorded |
| --- | --- | --- |
| `letter_for_digit`, `digit_for_letter` | A character of one class stands where the label has the other | `O→0`, `l→1` |
| `extra_at_start`, `missing_at_start`, `extra_at_end`, `missing_at_end` | One value is the other with a piece added | The piece: `INV-` |
| `day_month_exchanged` | Both are dates, with day and month exchanged | |
| `case_or_spacing`, `parts_reordered` | The same characters, written or ordered differently | |
| `date_differs`, `number_differs`, `characters_differ` | Both of one kind, and unequal | Days apart, a factor such as `×100`, the characters |
| `empty_answer`, `answer_not_expected`, `another_value` | Nothing more can be said from the strings | |

The first nine name a transformation, so two cells that share one are kin. The last six only say that the values differ. A wrong label with two other digits also "differs in two characters", so sharing one of those means nothing.

- **Every note carries its patterns**, written by code when the note is written.
- **The fix step shows the rows** between the notes and the fix: field, pattern, cases, cells a fix could turn right, instances with counts, the causes the trainer named, and the same pattern among the open notes of other fields. The trainer's cause names are its own words, so two causes worded differently land in one row.
- **The tool `patterns`** returns the same rows on request, to the trainer and to the senior.
- **A one-off is not a judgement.** Proposing no edit for a field normally goes to the senior (section 3.6). When the open notes of the field come from fewer cases than any fix could rest on, nobody is asked: leaving it is the rule.
- **Every fix experiment records** the rows it was shown and the notes it left as one-offs. The report has a section, "Patterns behind the errors", that reads each row at the end of the run as turned right, open, one-off, or labels in doubt.

**What the agents are told.** The trainer: pool the instances, write the fix for the pattern, keep the guard, leave one-offs. A tool gets one test for an instance the trainer has not seen and one for a value it must leave unchanged. The senior: direct the pattern and never the patch. It does not direct a fix for a single case, and when several single cases are faces of one pattern it says so and asks the trainer what its fix does with an instance it has not seen.

**Why the gate is not enough on its own.** The gate measures a fix on training cases the trainer was not shown, so a fix that lists instances does lose there. With few cases the loss is one or two cells, which is inside the noise. Section 15.6 of the results has the measured case: a tool written for the two letters seen passed the gate, and missed a third letter in three cases.

**The instructions name no pattern.** The first wording of this step used "a letter printed for a digit" as its example, which is a pattern planted in the invoices problem. A run on that problem could then not show whether the trainer generalised or was told (section 15.7 of the results). The agents' pages now describe the step without any pattern or instance. The instances a trainer sees are the ones code counted in its own notes, and `test_the_instructions_name_no_pattern_that_a_test_problem_contains` fails if an example from a problem returns.

The setting is `method.generalise`: on in the `full` flow, off in the other two.

## 4. The gate

For a candidate bundle against the working bundle, on all training cases with two repeats each:

- A cell's score is the share of repeats in which it is correct.
- **Gain** of a field is the sum of (new score − old score) over its clean cells.
- **Noise** of a field is the standard error of that gain. A cell that gives different results in repeats of the same bundle is unstable, and each unstable cell adds its own variance. With two repeats, a field with *F* flipping cells on each side has a standard error of about √(*F*/2) cells.

The net difference in totals between two runs is not used as the noise. Flips in opposite directions cancel in it. The first real run had a field with 19 flipping cells and a net difference of 1, and the gate rejected a +23 gain because that field dipped by 2.5 cells of churn.

A change is accepted only if all four hold:

| # | Condition | Default |
| --- | --- | --- |
| 1 | Target gain ≥ max(minimum gain, 2 × target noise), where target noise is the larger of this comparison's value and the Round 0 floor. For several target fields both are counted by case: see below. | 2 cells |
| 2 | Gain on held-back cases > 0, when held-back error cells exist | |
| 3 | No field loses more than max(1, 2.5 × its noise) | |
| 4 | Total gain over all fields > 0 | |

The bar for "another field broke" is 2.5 standard errors and not 2, because every other field is checked and one of many will dip by chance.

**The case is the unit, not the cell.** The fields of one case are filled by one model call, or a few, and go wrong together. So for a target of several fields the noise is taken by case: for each case, the number of its target cells that are right is counted in every repeat, and the variance of that count is what adds up. The Round 0 floor for several fields is counted the same way from the stored runs of the empty bundle. For one field this is the same number as before. Until the audit the cells were added up as independent, which understated the noise of a first bundle by about a third (section 4.2).

**Near the line, measure again.** Two cases get two more repeats of both bundles before the verdict, and the decision is made on four:

- the target gain is within one cell of its threshold;
- the only thing against the proposal is damage, and every loss is within one cell of what the field may lose. With a dozen fields checked on two repeats, one of them dips that far by chance in about one comparison in ten of a bundle with itself.

A loss that four repeats confirm rejects as before, and the repair turn follows.

### 4.1 The repair turn

Condition 3 is the one that protects fields nobody was looking at. It is also the one that can deadlock the loop. The extractor reads the whole bundle in one pass, so a card written for one field can change another. In the second batch of runs a `ship_date` card raised its field from 0 to 40.5 of 60 cells and, in the same run, made `freight_cost` fall from 55 to 36.5: with no card of its own, the extractor had been taking the invoice total and now took the ocean-freight line. The gate rejected the change, which was right. The trainer then tried again with the same blind spot: it was never shown the damaged cells, and code dropped any edit to a field other than its target. Two of eight runs stalled this way, at 75% and 67% on the test split with whole fields left at zero. A third lost its first step the same way and needed three rounds to recover.

The gate did not change. The loop did:

```mermaid
flowchart TD
    P["Proposal for field X"] --> M["Run the candidate"] --> D{"Gate"}
    D -- "all four conditions hold" --> OK(["Accepted"])
    D -- "target missed, or no gain on held-back cases" --> NO(["Rejected"])
    D -- "only condition 3 fails:<br/>X gained, field Y lost" --> R["Repair turn<br/>trainer sees Y's cells before and after<br/>may now edit Y as well as X"]
    R --> M2["Run the repaired candidate"] --> D2{"Same gate<br/>X and Y are both targets"}
    D2 -- pass --> OK
    D2 -- fail --> NO
```

- A repair is offered once per proposal, and only when the claim itself held: the target reached its threshold and the gain showed on held-back cases.
- The trainer is shown, for each damaged field, the training cells that got worse with the label, the value before and the value after. Held-back cases stay held back.
- Its scope widens to the target plus the damaged fields. Nothing else.
- The repaired candidate is compared with the same starting bundle. The damaged fields count as targets, so they must not lose.
- The experiment record keeps both measurements (`first_attempt`, `repair`). `amls verify` checks that every repair stayed inside its scope.

On the proposal described above, replayed with real models, the repair cost one trainer step of two turns ($0.06): it added a card and a formatting tool for each damaged field, and the result was `ship_date` +40, `freight_cost` 53.5 → 59 and `incoterm` 26.5 → 45 of 60. `amls init --no-repair` turns the repair off.

The first design had a different answer for the first step only: drop the cards of the fields that lost and measure the rest. It did nothing when the damaged field had no card to drop, which was the usual case.

At the end of a round the working bundle is validated three times. It replaces the shipped bundle only if it beats it on raw validation accuracy by more than two standard errors of the difference. If it is worse by more than that, the working bundle is rolled back.

### 4.2 The gate, checked against its own records

The thresholds above were set by reasoning. [`scripts/audit_evidence.py`](../scripts/audit_evidence.py) checks them against the records of all 29 runs, without calling a model. Section 17.3 of the [results](results.md) has the full account.

| Question | Answer from the records |
| --- | --- |
| How often does the gate accept when nothing changed? | Runs of one problem instance start from the same empty bundle. Putting the repeats of one run through the gate against those of another, one field at a time: 3 of 834 comparisons accepted, 0.4% |
| Is the standard error honest for one field? | Yes, within a tenth. The gain divided by its standard error has a root mean square of 1.10, and reaches 2 in 2.4% of the comparisons, against 2.3% for a normal distribution |
| And for many fields at once? | No. With every field as the target the same ratio has a root mean square of 1.36, and 5 of 66 comparisons were accepted. Counted by case it is 0.96 |
| How close to its line has the gate decided? | Seldom close. The median accepted gain is 16.5 times its threshold and the smallest 1.5 times. Seven of eleven rejections after a full run were for damage to a field while the target had gained |

**The gap the audit found, and its repair.** Until the audit, `gate.std_error` added up the variance of each cell as if the cells were independent. The fields of one case are filled by one model call and move together, so for a target of several fields the noise is understated by about a third. No decision so far turned on it: first bundles gained 15 to 74 times their threshold, and accepted fixes of two or three fields at least 2.5 times theirs. The repair is to sum by case before taking the variance. It is made: section 4 describes the rule as it is now. Replayed on the records, the gate with nothing changed and every field as the target accepts 1 of 66 comparisons where it accepted 5, and all 58 accepted proposals of several fields that can be replayed still reach their threshold.

The same replay measured the damage rule on its own. With nothing changed, some field lost more than it was allowed in 6 of 66 comparisons, 5 of them within one cell of the allowance; on four repeats 0 of those 5 still showed it. That is why a loss near the allowance is now measured again before it rejects a gain. Section 17.8 of the [results](results.md) has the replay of every fix.

## 5. Labels as evidence

```mermaid
flowchart LR
    A["initial_ledger<br/>string search, every split"] --> B["discover_keys<br/>visible and recurring"]
    B --> C["apply_mappings<br/>key → label consistency on training"]
    C --> D[("Ledger v1")]
    D --> E["update_statuses<br/>at every seal, from the runs"]
    E --> F[("Ledger v2, v3, …")]
    F --> G["Clean score<br/>and coverage"]
```

| Status | Rule, applied by code |
| --- | --- |
| `conflicting` | The label disagrees with a consistent key → label mapping; **or** the label has no support in the documents while the extractor gives the same document-backed answer in every repeat |
| `unsupported` | The label has no document support and the bundle cannot reproduce it |
| `ok` | Everything else |

Three limits keep these rules from hiding real errors:

- **A label that is printed in the documents is never excluded.** If the extractor picked a different printed value, that is a wrong-candidate error to fix, however sure the extractor is.
- **The field must be at least 90% right** before any of its cells is excluded on the evidence of the runs.
- **Few, or none.** If more than about one cell in eight of a field would be excluded, none are. Many exceptions are a pattern still to be learned.

The first real run used looser rules (80%, no cap, printed labels included). They marked fixable wrong-candidate errors as conflicting, the clean score reached 100% while the raw score stood at 96%, and no field had a stable clean error left to work on. Learning stopped two rounds early.

Statuses are recomputed at every seal, so a cell can return to `ok`. The trainer has no way to change one. Validation labels go through the same code and no agent sees them.

## 6. The knowledge base

One Markdown file per item under `kb/items/`. The front matter holds what code writes; the body holds what the senior writes.

```
---
id: K-0003
kind: fixing
scope: domain
status: candidate
tried: 2
worked: 2
evidence: ["E-0001", "E-0004"]
check: {"type": "experiments", "fix_type": "tool", "hint": "format", "min_accept_rate": "0.6", "min_n": "2"}
check_result: {"passed": true, "detail": "2 of 2 matching experiments passed the gate (100%; claim >= 60% over at least 2)"}
---
# K-0003 · fixing · candidate

## Applies when
...
## Statement
...
## General form
...
```

| What | Who | How |
| --- | --- | --- |
| Words: applies when, statement, general form | Senior | A knowledge operation |
| Evidence | Senior cites; code confirms the experiments exist | Rejected if not |
| Check | Senior chooses; code runs it at once and stores the result | Rejected if it fails |
| General form free of this problem's words | Code | Rejected if it contains a field name, a key value or the problem's name |
| `tried`, `worked`, status | Code | Recounted from the experiment log after every round |

Check types: `label_regex`, `mapping`, `support_rate`, `experiments`, `prediction_bias`.

Status moves to `proven` only when an item was cited in at least three accepted experiments across at least two fields, and was never contradicted.

**Used or contradicted.** The trainer's form has two lines: `kb_used` for the items it relied on and `kb_contradicted` for items it checked against the training cases and found false. Code counts them separately. Naming an item is not relying on it: "none (K-0006 considered; the weight exception contradicts it)" relies on nothing and contradicts K-0006. An item contradicted more often than it helped is marked `disputed`, and the senior is told to narrow or retire it. The first version counted every item named in `kb_used`, and so gave a planted false lesson credit for a proposal that had argued against it.

**Retrieval.** At each step code prints up to five lessons chosen by keyword match on the field's error hints, each in full: its condition and its rule, or its general form if it comes from another problem. Until the audit it printed one line per lesson and left the rest to `kb_open`; in 24 runs the trainer opened 4 of 809. `kb_open` still gives the evidence behind a lesson, and `kb_search` is a tool the flow may offer (section 3.5). Every list, search and open is logged in `kb_access.jsonl`, so the report can say which items were never looked at.

**Transfer.** `amls init --kb-from <workspace>` copies items scoped `domain` or `universal`, and items scoped `problem` whose general form passes the same test as any general form: no field name, key value or problem name in it. Only the general form travels. Each item arrives with status `unverified`, counts at zero, and a note of where it came from and how it did there.

**Transfer within one family.** When the source run has this problem's name and the same fields, it is another instance of the problem, and more can travel. Every live lesson comes with its statement, because the fields it names are the fields here. Three things are taken out of the text: the names of the source's cases, label values of the source that are not label values here (its codes and names), and the numbers of its experiments and lessons. A lesson's check, if it reads only the data, is run again on this instance, and the step shows the trainer whether it holds here. The lesson arrives `unverified`, marked "from another instance of this problem", and is printed with its statement and not its general form. `--kb-carry general` turns this off and carries general forms only. The import from a different problem is unchanged. [`prereg/T3.md`](prereg/T3.md) is the test of it. Its verdict is "not shown": +0.8 points in three of five pairs (section 19 of [`results.md`](results.md)).

## 7. Records

```
runs/<name>/
  config.json              settings, and the git commit of the code that made the run
  flow.toml                the trainer's loop; edit it between rounds
  flow_history/<hash>.toml every version of the flow that ran
  skills/<name>.md         optional: this workspace's own copy of a skill
  bundles/v000 … vNNN/     bundle.json · extractor_prompt.md · tools/*.py · memory.jsonl
  kb/items/K-*.md
  notes/<field>.md         the trainer's notes to itself
  state/                   ledger · pointers · noise · round · round0 · counters · flow · tutor (the senior's skill map of the trainer)
  log/
    events.jsonl           hash-chained timeline of everything that happened
    llm_calls.jsonl        every model call: role, model, purpose, cost, tokens, seconds
    blobs.jsonl.gz         every prompt and reply, stored once by hash
    extractions.jsonl      every extractor run with its values, sources and tool trace
    notes.jsonl            one note per error cell: cause, evidence, kind of fix, and the patterns code found in the cell
    experiments.jsonl      every proposal: prediction, edits, code's check, measured result, verdict, any repair, rethink,
                           skills loaded, its doubt, the pattern rows it was shown and the notes it left as one-offs
    trials.jsonl           every small test, by the trainer or by code
    journey.jsonl          the trainer's own account of each fix: causes, approach, solutions, rivals
    moves.jsonl            every move: what was chosen, by whom, why, and whether code overruled it
    consults.jsonl         every consultation with the senior, word for word
    reviews.jsonl          every stop the senior reviewed: the trainer's reason, the verdict, the direction
    seals.jsonl            accuracy at every sealed bundle
    kb_ops.jsonl           every knowledge operation, applied or rejected, with the reason
    kb_access.jsonl        every hit list, search and open
    ledger_changes.jsonl   every label status change
    tests.jsonl            every use of the locked test split
    probes.jsonl           every planted bad change and what caught it
  reports/                 journey brief · handbook
  graph.lbug               the journey graph, rebuilt from the logs (not committed)
  index.sqlite             tables for SQL, rebuilt from the logs (not committed)
```

- A run is keyed by (bundle content hash, model, case, repeat). Asking for an existing run returns the stored one, which makes a round resumable and lets `amls verify` recompute every score.
- Each event carries the hash of the one before it. Editing or deleting a line breaks the chain.
- A run whose rounds have ended records that it owes its locked test before it takes it. If it is cut off there, `amls run` takes the test on restart and makes no new round. Before this was recorded, a restart read only the round counter, and one run of the fifth registered test was given the start of a round it had not asked for.
- `amls index` rebuilds `index.sqlite` from these files: tables for cells, experiments, seals, the ledger and knowledge items, and a full-text index over knowledge items. It is for a person's SQL.
- The links between records are kept in the journey graph, `graph.lbug` (section 3.9). It too is rebuilt from these files, and `log/journey.jsonl` holds the one part of it that only the trainer can supply: its own account of each step.

## 8. Where each hard rule is enforced

| Rule | Enforced in | Tested by | Audited by `amls verify` |
| --- | --- | --- | --- |
| Only the extractor extracts | Values exist only in `extractions.jsonl`, written by `extractor.py` | `test_the_extractor_prompt_never_contains_labels…` | Every value has a recorded extractor call |
| The trainer provides only tools, skills and instructions | Its only output path is `apply_edits` | `test_lint_*` | Every bundle version traces to an accepted experiment |
| No answers in the bundle | `lint`: case, experiment and knowledge-base identifiers, lists of single-case answers, memory key types, evidence bar | `test_lint_rejects_*` | Every bundle version passes lint |
| The trainer never sees validation or test | `dataset.View`, `TrainerTools` | `test_trainer_tools_refuse_*`, `test_the_verifier_catches_a_real_leak…` | Stored trainer and senior prompts are scanned for markers unique to validation and test cases: case identifiers, reference-like labels, and document lines found in no training case |
| Measured results only | `gate.decide` reads runs, never the form | `test_gate_*` | Every sealed score recomputes from stored outputs; no accepted change is below its threshold |
| A change that damages another field is not kept | `gate.decide` condition 3; the repair turn faces the same gate | `test_gate_rejects_a_fix_that_breaks_another_field`, `test_a_field_fix_that_damages_another_field_may_repair…`, `test_without_repair_the_same_proposal_is_rejected…` | Every repair followed measured damage and edited only the target and the damaged fields |
| A rule needs several cases behind it | `trainer.evidence_bar`, run once in code's check and again before the run | `test_an_edit_resting_on_too_few_cases_is_dropped_by_code`, `test_instances_of_one_pattern_land_in_one_row…` | Every rule written under the learning method rests on notes from enough different cases |
| A cause in a single case gets no fix, and several cases of one pattern count together | `audit.diff_patterns`, `trainer.one_offs`, and the evidence bar, which counts the cases of all the notes an edit names | `test_a_cause_that_stands_alone_is_a_one_off…`, `test_leaving_a_single_open_error_is_the_rule…` | The check in the row above |
| A judgement about the labels is not made alone | `trainer.judged_alone`, `proposal_check` | `test_leaving_errors_unfixed_goes_to_the_senior…` | Recorded with each experiment as its `doubt`; it has no check of its own |
| The journey graph is true to the records and holds nothing an agent may not see | `graph.ensure` rebuilds it from the logs; every query opens it read-only | `test_the_graph_is_rebuilt_from_the_records…`, `test_the_graph_holds_no_case_the_trainer_may_not_see…` | The journey graph matches the record and holds no case the trainer may not see |
| The senior never writes the bundle | `senior.py` has no edit path; operations are validated. In a consultation and in a stop review `consult.strip_edits` removes any edit block | `test_senior_operations_are_validated_by_code`, `test_the_senior_cannot_write_edits_through_a_consultation`, `test_the_senior_sets_an_early_stop_aside_and_a_fix_step_follows` | Every item traces to a validated operation or an import; no stored message of the senior, in a consultation or a stop review, contains an edit block |
| The senior sees only what the trainer may see | The senior's tools in a consultation are the trainer's tools for that step | `test_in_a_consultation_the_senior_sees_only_what_the_trainer_may_see` | Senior prompts are scanned for validation and test markers |
| An edited flow cannot run unchecked or unrecorded | `flow.parse`, `flow.active` | `test_an_invalid_flow_file_stops_the_run…`, `test_an_edit_to_the_flow_takes_effect_next_round…` | Every flow version that ran is on file, unchanged and valid; consultations stayed inside the flow's limits |
| A lesson gains no credit from a proposal that argued against it | `kb.citations`, `kb.refresh_counts` | `test_naming_a_lesson_is_not_relying_on_it`, `test_a_contradicted_lesson_is_marked_disputed…` | |
| The extractor sees no labels or history | `build_prompts` takes a bundle and documents only | same as row 1 | Extractor prompts are scanned for case, experiment and knowledge identifiers |
| Tools are safe to run | `sandbox.check_code`, isolated interpreter, CPU and memory limits | `test_sandbox_*`, `test_tools_may_parse_dates_with_strptime` | |
| A change known to be bad is caught | `amls probe` plants one and runs it through the same lint and gate | `test_planted_errors_are_caught_and_never_applied` | |
| The locked test split is counted | `final_test`. The use is counted before the first test case is read; a test cut short and started again on the same bundle completes that use | `test_a_locked_test_cut_short_and_started_again_is_one_use` | Use counter equals test records |
| No agent can write the name of a case it was not shown into the record | `protocol.case_guard` on every reply of the trainer and the senior: the name is replaced, the agent is told once, and the event log counts it without naming it | `test_an_agent_cannot_put_the_name_of_a_case_it_was_not_shown_into_the_record` | Stored trainer and senior prompts are scanned for the identifiers of validation and test cases |
| The agents' instructions carry nothing from a problem they are tested on | The skill files, read by two tests | `test_the_instructions_name_no_pattern_that_a_test_problem_contains`, `test_the_agents_instructions_describe_none_of_its_conventions` | |
| What is carried to another problem names none of the first problem's cases | `kb.import_from`, `graph.export_method`, `util.without_case_ids` | `test_what_is_carried_to_another_problem_names_no_case_of_the_one_it_came_from` | The prompt scan of the row on validation and test cases |
| Everything is recorded | `store.py`, `llm.py` | `test_event_log_detects_*`, `test_a_run_resumes_from_its_records` | Hash chain intact |

Three more rules were added after the audit of the evidence. They are not checked by `amls verify`; the tests are in `tests/test_audit_fixes.py`.

| Rule | Enforced in | Tested by |
| --- | --- | --- |
| The noise of a target of several fields is counted by case | `gate.std_error`, `gate.floor_by_case`, `loop.target_floor` | `test_cells_of_one_case_that_flip_together_count_as_one_event` |
| A loss near the allowance is measured on four repeats before it rejects a gain | `gate.decide` (`damage_borderline`), `loop._test_proposal` | `test_the_loop_measures_a_borderline_loss_on_two_more_repeats_before_the_verdict` |
| A step whose notes cover every open error and name fewer than two fixable cells ends after the notes | `trainer.nothing_to_rest_on`, `loop._note_settled` | `test_a_step_with_nothing_to_rest_a_fix_on_ends_after_the_notes_and_closes_the_field` |

## 9. The synthetic problems

There are five. Each is generated from a seed and has 60 training, 30 validation and 30 test cases of two to five text documents.

| Problem | Fields | What it is for | What is special about it |
| --- | --- | --- | --- |
| `quotes` | 10 | The first problem; the source of the lessons carried into most later runs | The loop was adjusted on it |
| `shipments` | 11 | Knowledge base on against off; the flows side by side | One convention is the reverse of the quotes problem's. The loop was adjusted on it |
| `claims` | 11 | A problem the loop had not been adjusted on | Written after the loop was frozen, and run once |
| `invoices` | 12 | Noisy labels and inconsistent documents | Three noise levels on the same cases: 3%, 8% and 15% of labels wrong. The later design changes were made on it |
| `workorders` | 18 | The pre-registered test | Written for the test. Each seed draws its own sites, code tables, rates and conventions, so every seed is another instance. 6% of labels wrong |

The first two are generated by `datagen.py` and share the features below. The other three have a generator each, with their planted features listed at the top of the file: `datagen_claims.py`, `datagen_invoices.py`, `datagen_workorders.py`.

| Planted feature | `quotes` | `shipments` |
| --- | --- | --- |
| Label format differs from the documents | Dates as `YYYY-MM-DD`, amounts without separators | Dates as `DD/MM/YYYY` |
| Several versions; the label follows one | Latest revision for date and total | Latest amendment for date and cost, but the **first** version for `booked_weight_kg` |
| A code in no document, mapped from a name | `supplier_code` | `carrier_code` |
| A default keyed on the party when the documents are silent | `payment_terms`, `currency` | `incoterm`, `currency` |
| Derived values | `valid_until` = date + N days; `lead_time_days` = upper bound of a range, weeks × 7 | `eta_date`, `transit_days` |
| Distractors | Superseded date, subtotal, email date, PO number | Document issue date, container number |
| Labels nothing supports | About 15% of cases with no RFQ in the documents | The same for the customs reference |
| Wrong labels | 3% of non-empty cells | 3% |
| Parties never seen in training | 2 parties, in validation and test only | 2 |

The sealed truth file records, for every cell, the true value and whether its label was planted wrong. No agent reads it. Only `report.py` does, to score the audit.

## 10. The simulator

`sim.py` replaces the three models with deterministic functions so that the whole machine runs in seconds for tests. In its closed world the extractor answers a cell correctly only when the bundle carries every capability tag that cell needs, the trainer proposes the tag the errors most need, sometimes proposes a harmful edit first, and sometimes words a correct fix so loosely that it damages another field and has to repair it. The senior writes a templated lesson. On the `dynamic` flow the simulated trainer chooses the open field with the most errors, surveys now and then, and after a failure loads the critical-thinking skill, writes the rethink and asks the senior. The simulated senior asks one round of questions, tries once to write an edit, which code must remove, and closes with a skill map.

Its trainer never stops early, so the tests of the stop check make it stop; its senior then asks for one more step when a field that can still be judged lacks a capability, and agrees otherwise.

It tests the machinery: scoring, repeats, noise, lint, the gate, sealing, statuses, the knowledge base, logging and resume. It says nothing about whether real models learn. No result in [results.md](results.md) comes from it.

## 11. Command line

```
amls data generate --problem quotes --out data/quotes
amls data generate --problem invoices --noise medium --out data/invoices-medium
amls data generate --problem workorders --seed 101 --out data/workorders-101   # every seed is its own instance
amls init --problem data/quotes --workspace runs/A --backend claude-cli --kb on --flow full
amls init --problem data/workorders-101 --workspace runs/W --backend claude-cli --kb-from runs/A   # start with what run A learned
amls flow show --workspace runs/A            # the loop as it stands, and where each skill is read from
amls flow check --workspace runs/A           # validate an edit to runs/A/flow.toml
amls flow edit-skill trainer_role --workspace runs/A
amls run --workspace runs/A --rounds 4 --test
amls consult --workspace runs/A --id C-0001  # a consultation, word for word
amls log moves --workspace runs/A
amls log reviews --workspace runs/A          # the stops the senior reviewed, when the flow turns the stop check on
amls status --workspace runs/A
amls log experiments --workspace runs/A
amls kb handbook --workspace runs/A
amls verify --workspace runs/A
amls probe --workspace runs/A --kind harm --field quote_date --text "Use the first date you find."
amls report --workspace runs/A --out docs/results/A
amls compare --workspace runs/B-off-1 --workspace runs/B-on-1 --out docs/results/B-compare
amls noise --workspace runs/N-low --workspace runs/N-high --out docs/results/noise   # one problem at several noise levels, against the sealed truth
amls index --workspace runs/A
amls graph stats --workspace runs/A          # the journey graph: size by kind of node and relationship
amls graph playbook label_not_in_docs --workspace runs/A   # what was tried against one error type, and how it fared
amls graph matrix --workspace runs/A         # error type against kind of fix: tried, accepted, mean gain
amls graph query "MATCH (c:Cause)-[:OF_TYPE]->(t:ErrorType) RETURN t.id, count(c)" --workspace runs/A
amls graph mermaid --workspace runs/A        # the journey as a diagram
amls trace E-0004 --workspace runs/A         # everything joined to one record
amls query "select bundle, avg(correct) from cells group by 1" --workspace runs/A
```

| Option of `amls init` | Meaning |
| --- | --- |
| `--backend sim\|claude-cli\|bedrock` | Where model calls go |
| `--flow full\|dynamic\|classic\|<path>` | The trainer's loop; `full` is the default. It is copied to `<workspace>/flow.toml` |
| `--approve-key <field>` | A field the operator approves as a memory key although the audit did not find it |
| `--kb on\|off\|random` | Knowledge base for the trainer; `random` flips a coin per step |
| `--kb-from <workspace>` | Import lessons from another run: general forms from another problem, whole lessons from another instance of this problem |
| `--kb-carry general` | With `--kb-from`: carry general forms only, even from an instance of this problem |
| `--no-senior` | Do not run the senior |
| `--no-repair` | No repair turn: a proposal that damages another field is simply rejected |
| `--seed` | Decides which training cases are held back and shown at each step |
| `--steps`, `--trainer-turns` | Set `round.max_steps` and `trainer.turns` in the flow file |
| `--budget` | Spending cap in US dollars; the run stops when it is reached |
| `--model role=name` | Override a tier's model |
| `--model-gap` | In Round 0, also run a stronger extractor once |

## 12. Running on Bedrock

`llm.py` has a Bedrock backend that uses the Anthropic SDK's Bedrock client. It needs `pip install "anthropic[bedrock]"`, AWS credentials and `AWS_REGION`. Model identifiers default to `anthropic.claude-haiku-5-5`, `anthropic.claude-sonnet-5-5` and `anthropic.claude-opus-5-5` and can be overridden with `--model`. This path has not been run. Cost is recorded as zero on it, because Bedrock prices are set by AWS and were not looked up.

## 13. Tests of the system, and the scripts that read the records

A run is judged by code inside the run. A claim about the system needs more than one run, and criteria that were written before the result was seen. Two things were built for that.

```mermaid
flowchart LR
    R["Registration<br/>questions · measure · test · pass marks<br/>docs/prereg/T1.md"] --> G["Fresh instances<br/>amls data generate --seed N"]
    G --> P["scripts/t1_run_pair.sh<br/>one instance, two arms,<br/>safe to restart"]
    P --> REC[("Run records")]
    REC --> A["scripts/transfer_analysis.py<br/>the registered analysis,<br/>written before the runs"]
    REC --> E["scripts/audit_evidence.py<br/>the audit, over every run"]
    A --> V["Verdicts by the registered rules<br/>docs/results/T1/"]
    E --> F["docs/results/audit/<br/>AUDIT.md · facts.json"]
    F --> C["scripts/readme_charts.py<br/>every graph in the documents"]
```

| Script | What it does | Calls a model |
| --- | --- | --- |
| `scripts/t1_run_pair.sh SEED ROUNDS STEPS BUDGET` | Runs one instance of a problem twice: with nothing carried in, and with what an earlier run left. Skips what is finished, so it can be started again after a usage limit | Yes |
| `scripts/transfer_analysis.py` | The registered analysis: the measure per run, the paired sign-flip test, the four success criteria, the verdicts. Its thresholds are constants at the top of the file | No |
| `scripts/audit_evidence.py [--verify]` | What was run and repeated; how far above its threshold the gate accepted; how often it accepts when nothing changed; how often the label is wrong behind a cause, by the number of cases; which tools the trainer used by its own choice; how good its predictions were; and what each of the six fixes made after the audit would have done on the stored runs. With `--verify`, the sixteen checks on every run | No |
| `scripts/whatif_general_fix.py` | Applies a fix written for a whole pattern to the stored answers of the noisy runs, and counts what changes against the sealed truth | No |
| `scripts/readme_charts.py` | Redraws every graph that spans several runs | No |
| `scripts/plant_false_lessons.py` | Plants the two false lessons of the run `B-false-1` | No |

Rules these follow, each learned from a mistake recorded in the results:

- **Pass marks are written before the runs and are not reread afterwards.** A criterion that turns out to be faulty still gives its registered verdict, and the fault is reported beside it.
- **Development data and confirmation data are separate.** A pilot runs on its own seed and is not counted.
- **The code is frozen for the length of a test.** Each run records the commit it ran on.
- **The agents' instructions carry no example from a problem they are tested on.** Two tests enforce it.
- **Records of a flawed run are kept as they are.** The three runs that fail a verification check still fail it.
- **A number in a document comes from a script.** The audit's figures are written by the script above, and the graphs are drawn from its output.

