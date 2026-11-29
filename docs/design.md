# System design: the proof of concept

This document describes what was built in the `amls` package, how its parts connect and talk to each other, and where each hard rule is enforced. The concept and the plan are in the [README](../README.md); the measured results are in [results.md](results.md).

## 1. Scope

| Built and run | Not built |
| --- | --- |
| All three agents on real models, the code skeleton, the gate, the label audit, the knowledge base, logging, verification, reporting | Reading PDFs, scans and Excel files (documents are plain text) |
| Two synthetic problems with known ground truth | The real dataset and the existing bundle schema |
| A `claude -p` backend (used for every result here) and a deterministic simulator (used for tests) | The Bedrock backend is written but was not exercised: no AWS credentials were available |
| Knowledge transfer from one problem to another | Structural moves (passes, grouping), the student profile, the operator queue, an embedding index |

## 2. Components

```mermaid
flowchart TB
    CLI["cli.py<br/>every action starts here"] --> LOOP["loop.py<br/>init · round0 · round · seal · test"]

    subgraph agents["Agents: the only places a model is called"]
        EX["extractor.py<br/>inner loop"]
        TR["trainer.py<br/>proposes edits"]
        SR["senior.py<br/>writes knowledge"]
    end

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
    end

    LOOP --> TR --> PROTO["protocol.py<br/>tagged text, tool loop"]
    LOOP --> SR --> PROTO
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
    VER["verify.py"] --> WS
    REP["report.py · index.py · brief.py"] --> WS
```

| Module | Responsibility |
| --- | --- |
| `datagen.py` | Generates the two synthetic problems and their sealed truth |
| `dataset.py` | Read access to a problem. A `View` limited to the training split raises `AccessError` for any other case |
| `scoring.py` | Exact match after trimming, collapsing whitespace and ignoring case |
| `audit.py` | Label support classes, error hints, memory-key discovery, mapping detection, cell statuses |
| `bundle.py` | The bundle model, applying itemised edits, and the hard-rule lint |
| `sandbox.py` | Static check and isolated execution of trainer-written tools |
| `extractor.py` | Builds the extractor's prompt, parses its answer, runs the bundle's tools and memory |
| `runner.py` | Runs the extractor over cases and repeats in parallel; caches every run |
| `gate.py` | Cell-by-cell comparison, noise, and the accept or reject decision |
| `protocol.py` | Parses calls, edits and knowledge operations; drives one agent step |
| `trainer.py` | Evidence packs, the trainer's search tools, and the three kinds of step: bootstrap, fix and repair |
| `senior.py` | The round digest, the senior's tools, validation of knowledge operations |
| `kb.py` | Knowledge items as Markdown, checks, counts, search, transfer, the handbook |
| `loop.py` | Orchestrates everything above |
| `llm.py` | Backends, cost tracking, the budget cap, and a record of every call |
| `store.py` | The workspace: append-only logs, the hash-chained event log, stored prompts |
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
    L->>T: brief + field's stable errors (half held back) + pointers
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

### 3.2 The protocol is tagged text

Agents and code exchange plain text with tags, so the same loop works on any backend that takes text and returns text.

| Direction | Tag | Meaning |
| --- | --- | --- |
| Agent to code | `<call tool="..." .../>` | Run a search tool. Several per turn are allowed. |
| Code to agent | `<result tool="...">` | The tool's output, clipped to 7,000 characters |
| Trainer to code | `<diagnosis>`, `<form>`, `<edits>`, `<note>` | The final answer of a step |
| Senior to code | `<kb_ops>` | The final answer of a distil step |

The trainer's `<form>` is the scientific-method template: claim, evidence, predicted fixes, predicted breakage, what would disprove it, one rival explanation, and the knowledge items it relied on. Code stores the prediction before the run and scores it afterwards.

### 3.3 What the trainer can change

| Edit | Effect |
| --- | --- |
| `set_card` | Replace sections of one field's output card |
| `add_tool kind="post"` | A Python function applied to the extractor's value for one field |
| `add_tool kind="pre"` | A Python function that reads the documents and adds a short note for the extractor |
| `learn_mapping` | Code builds memory entries from training labels: key value → majority label |
| `add_memory`, `remove_memory`, `remove_tool` | Single entries |
| `set_shared_rules` | Rules for every field (first step only) |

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

The extractor never receives a label, a case identifier, the experiment log or the knowledge base. `amls verify` scans every stored extractor prompt to confirm it.

## 4. The gate

For a candidate bundle against the working bundle, on all training cases with two repeats each:

- A cell's score is the share of repeats in which it is correct.
- **Gain** of a field is the sum of (new score − old score) over its clean cells.
- **Noise** of a field is the standard error of that gain. A cell that gives different results in repeats of the same bundle is unstable, and each unstable cell adds its own variance. With two repeats, a field with *F* flipping cells on each side has a standard error of about √(*F*/2) cells.

The net difference in totals between two runs is not used as the noise. Flips in opposite directions cancel in it. The first real run had a field with 19 flipping cells and a net difference of 1, and the gate rejected a +23 gain because that field dipped by 2.5 cells of churn.

A change is accepted only if all four hold:

| # | Condition | Default |
| --- | --- | --- |
| 1 | Target gain ≥ max(minimum gain, 2 × target noise), where target noise is the larger of this comparison's value and the Round 0 floor. For several target fields the floors add in quadrature. | 2 cells |
| 2 | Gain on held-back cases > 0, when held-back error cells exist | |
| 3 | No field loses more than max(1, 2.5 × its noise) | |
| 4 | Total gain over all fields > 0 | |

The bar for "another field broke" is 2.5 standard errors and not 2, because every other field is checked and one of many will dip by chance.

If the target gain is within one cell of its threshold, both bundles get two more repeats and the decision is made again on four.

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

Status moves to `proven` only when an item was cited in at least three accepted experiments across at least two fields.

**Retrieval.** At each step code pushes up to five index lines chosen by keyword match on the field's error hints. The trainer pulls with `kb_search` and `kb_open`. Every list, search and open is logged in `kb_access.jsonl`, so the report can say which items were never looked at.

**Transfer.** `amls init --kb-from <workspace>` copies items scoped `domain` or `universal`, and items scoped `problem` whose general form passes the same test as any general form: no field name, key value or problem name in it. Only the general form travels. Each item arrives with status `unverified`, counts at zero, and a note of where it came from and how it did there.

## 7. Records

```
runs/<name>/
  config.json              settings, and the git commit of the code that made the run
  bundles/v000 … vNNN/     bundle.json · extractor_prompt.md · tools/*.py · memory.jsonl
  kb/items/K-*.md
  notes/<field>.md         the trainer's notes to itself
  state/                   ledger · pointers · noise · round · round0 · counters
  log/
    events.jsonl           hash-chained timeline of everything that happened
    llm_calls.jsonl        every model call: role, model, purpose, cost, tokens, seconds
    blobs.jsonl.gz         every prompt and reply, stored once by hash
    extractions.jsonl      every extractor run with its values, sources and tool trace
    experiments.jsonl      every proposal: prediction, edits, measured result, verdict, and any repair
    seals.jsonl            accuracy at every sealed bundle
    kb_ops.jsonl           every knowledge operation, applied or rejected, with the reason
    kb_access.jsonl        every hit list, search and open
    ledger_changes.jsonl   every label status change
    tests.jsonl            every use of the locked test split
    probes.jsonl           every planted bad change and what caught it
  reports/                 journey brief · handbook
```

- A run is keyed by (bundle content hash, model, case, repeat). Asking for an existing run returns the stored one, which makes a round resumable and lets `amls verify` recompute every score.
- Each event carries the hash of the one before it. Editing or deleting a line breaks the chain.
- `amls index` rebuilds `index.sqlite` from these files: tables for cells, experiments, seals, the ledger and knowledge items; a `links` table for the graph view; a full-text index over knowledge items.

## 8. Where each hard rule is enforced

| Rule | Enforced in | Tested by | Audited by `amls verify` |
| --- | --- | --- | --- |
| Only the extractor extracts | Values exist only in `extractions.jsonl`, written by `extractor.py` | `test_the_extractor_prompt_never_contains_labels…` | Every value has a recorded extractor call |
| The trainer provides only tools, skills and instructions | Its only output path is `apply_edits` | `test_lint_*` | Every bundle version traces to an accepted experiment |
| No answers in the bundle | `lint`: case identifiers, lists of single-case answers, memory key types, evidence bar | `test_lint_rejects_*` | Every bundle version passes lint |
| The trainer never sees validation or test | `dataset.View`, `TrainerTools` | `test_trainer_tools_refuse_*`, `test_the_verifier_catches_a_real_leak…` | Stored trainer and senior prompts are scanned for markers unique to validation and test cases: case identifiers, reference-like labels, and document lines found in no training case |
| Measured results only | `gate.decide` reads runs, never the form | `test_gate_*` | Every sealed score recomputes from stored outputs; no accepted change is below its threshold |
| A change that damages another field is not kept | `gate.decide` condition 3; the repair turn faces the same gate | `test_gate_rejects_a_fix_that_breaks_another_field`, `test_a_field_fix_that_damages_another_field_may_repair…`, `test_without_repair_the_same_proposal_is_rejected…` | Every repair followed measured damage and edited only the target and the damaged fields |
| The senior does not help build the bundle | `senior.py` has no edit path; operations are validated | `test_senior_operations_are_validated_by_code` | Every item traces to a validated operation or an import |
| The extractor sees no labels or history | `build_prompts` takes a bundle and documents only | same as row 1 | Extractor prompts are scanned for case, experiment and knowledge identifiers |
| Tools are safe to run | `sandbox.check_code`, isolated interpreter, CPU and memory limits | `test_sandbox_*`, `test_tools_may_parse_dates_with_strptime` | |
| A change known to be bad is caught | `amls probe` plants one and runs it through the same lint and gate | `test_planted_errors_are_caught_and_never_applied` | |
| The locked test split is counted | `final_test` | | Use counter equals test records |
| Everything is recorded | `store.py`, `llm.py` | `test_event_log_detects_*`, `test_a_run_resumes_from_its_records` | Hash chain intact |

## 9. The synthetic problems

Both problems are generated by `datagen.py` from a seed. Each has 60 training, 30 validation and 30 test cases, with two to five text documents per case.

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

`sim.py` replaces the three models with deterministic functions so that the whole machine runs in seconds for tests. In its closed world the extractor answers a cell correctly only when the bundle carries every capability tag that cell needs, the trainer proposes the tag the errors most need, sometimes proposes a harmful edit first, and sometimes words a correct fix so loosely that it damages another field and has to repair it. The senior writes a templated lesson.

It tests the machinery: scoring, repeats, noise, lint, the gate, sealing, statuses, the knowledge base, logging and resume. It says nothing about whether real models learn. No result in [results.md](results.md) comes from it.

## 11. Command line

```
amls data generate --problem quotes --out data/quotes
amls init --problem data/quotes --workspace runs/A --backend claude-cli --kb on
amls run --workspace runs/A --rounds 4 --test
amls status --workspace runs/A
amls log experiments --workspace runs/A
amls kb handbook --workspace runs/A
amls verify --workspace runs/A
amls probe --workspace runs/A --kind harm --field quote_date --text "Use the first date you find."
amls report --workspace runs/A --out docs/results/A
amls compare --workspace runs/B-off-1 --workspace runs/B-on-1 --out docs/results/B-compare
amls index --workspace runs/A
amls trace E-0004 --workspace runs/A
amls query "select bundle, avg(correct) from cells group by 1" --workspace runs/A
```

| Option of `amls init` | Meaning |
| --- | --- |
| `--backend sim\|claude-cli\|bedrock` | Where model calls go |
| `--kb on\|off\|random` | Knowledge base for the trainer; `random` flips a coin per step |
| `--kb-from <workspace>` | Import transferable lessons from another run |
| `--no-senior` | Do not run the senior |
| `--no-repair` | No repair turn: a proposal that damages another field is simply rejected |
| `--seed` | Decides which training cases are held back and shown at each step |
| `--steps`, `--trainer-turns` | Trainer steps per round, and turns per step |
| `--budget` | Spending cap in US dollars; the run stops when it is reached |
| `--model role=name` | Override a tier's model |
| `--model-gap` | In Round 0, also run a stronger extractor once |

## 12. Running on Bedrock

`llm.py` has a Bedrock backend that uses the Anthropic SDK's Bedrock client. It needs `pip install "anthropic[bedrock]"`, AWS credentials and `AWS_REGION`. Model identifiers default to `anthropic.claude-haiku-5-5`, `anthropic.claude-sonnet-5-5` and `anthropic.claude-opus-5-5` and can be overridden with `--model`. This path has not been run. Cost is recorded as zero on it, because Bedrock prices are set by AWS and were not looked up.
