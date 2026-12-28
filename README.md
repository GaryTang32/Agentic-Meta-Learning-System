# Agentic Meta-Learning System

A cheap model does the work. A stronger model teaches it, only by editing what the cheap model is given. Code decides from measured runs which edits are kept.

This repository is a working proof of concept of that idea for document extraction: given cases of documents and the correct value of each field, the system learns the task with no rules written by hand.

- [What it does](#what-it-does)
- [Architecture](#architecture)
- [Status](#status)
- [Setup](#setup)
- [Use](#use)
- [Repository layout](#repository-layout)
- [Documentation](#documentation)

## What it does

You give it labelled cases: for each case a few documents, and the right value for each field. It gives back a **bundle**: the instructions, small tools and lookup memory that let a cheap model fill in those fields on new cases.

Three agents and code share the work, and each has one job.

| Part | Model | Job |
| --- | --- | --- |
| **Extractor** | Haiku | Fills in the fields of each case, using the bundle. It is the only place a value is produced |
| **Trainer** | Sonnet | Reads the extractor's mistakes and edits the bundle. It never extracts |
| **Senior** | Opus | Answers the trainer's questions with questions and a direction to test, never with edits. Distils what happened into lessons |
| **Code** | none | Scores every run, checks every proposal, and keeps an edit only if the measured score went up by more than the noise |

"Meta-learning" is the second aim: every lesson is stored with its evidence, so that a later run could start ahead. That part is built and tested, and a gain from it has not been shown. See [Status](#status).

## Architecture

```mermaid
flowchart LR
    D["Labelled cases<br/>documents and correct values"] --> E
    subgraph R["One learning round"]
        E["Extractor<br/>fills in the fields"] --> C["Code<br/>scores the run"]
        C --> T["Trainer<br/>reads the errors,<br/>proposes edits"]
        T --> G{"Gate<br/>did the measured<br/>score go up?"}
        G -- "yes: kept" --> B["Bundle<br/>rules, tools, memory"]
        G -- "no: reverted" --> T
        B --> E
    end
    T <-. "asks when in doubt" .-> S["Senior<br/>questions and a direction"]
    S --> K["Knowledge base<br/>and journey graph"]
    K --> T
    B --> X["Locked test<br/>used once, at the end"]
```

- **Only measured runs count.** An agent saying a change helped is a prediction. The gate compares scores over repeated runs and reverts anything inside the noise.
- **Held-out data stays held out.** The agents see training cases only. Validation and test cases are scored by code.
- **Notes before rules.** The trainer writes a note for each error first. A rule needs several cases behind it, which keeps it from fitting wrong labels.
- **Everything is recorded.** Each run keeps every model call, proposal and decision, with a hash-chained event log. `amls verify` checks a run against 16 hard rules.
- **The loop is a file.** Which moves the trainer may make, and when it may ask the senior, are settings in `flow.toml`.

## Status

A proof of concept, measured on five synthetic problems (120 cases each, plain-text documents) over 82 runs with real models. Fifty of those runs, and ten more that continue a stopped run, are eight tests whose pass marks were written before the runs.

| | |
| --- | --- |
| **Shown** | From an empty bundle the extractor went from 39–52% to 92–96% on a locked test split on the first three problems, in one or two rounds |
| **Shown** | With 15% of labels wrong on purpose, the shipped bundle scores 88.8% against the true values and reproduces none of the wrong labels |
| **Not shown** | That knowledge carried from one run makes the next run learn faster. Four tests, the last with a weaker trainer that had room to improve; no gain was shown |
| **Evidence against** | That a run keeps improving when it is given more rounds. A weaker trainer asked for ten rounds stopped by round 6 in every run, and none improved after round 3 |
| **Not shown** | That the senior makes a run end higher. With and without it the weaker trainer ended at the same score on average; the senior doubled the cost, and only with it were wrong labels marked |
| **Not shown** | That a run which stopped improves when made to go on. Two of five continued runs gained, by 1.7 and 8.1 points; three gained nothing |
| **Not shown** | That a check of the trainer's stop by the senior makes a stopped run end higher. Two of five gained, by 0.5 and 8.6 points; the senior set aside all three stops it reviewed, and none of the steps it asked for was accepted |
| **Not built** | Reading PDFs, scans and Excel files. The real dataset has not been used. The Bedrock backend has not been run |

## Setup

Python 3.11 or later.

```bash
git clone https://github.com/GaryTang32/Agentic-Meta-Learning-System.git
```

```bash
cd Agentic-Meta-Learning-System
```

```bash
pip install -e ".[dev,report]"
```

| To run | You need |
| --- | --- |
| The simulator (`--backend sim`) and the tests | Nothing else. No network, no account |
| Real models (`--backend claude-cli`) | The `claude` command (Claude Code), installed and logged in |

Check the install. The 222 tests run on the simulator and take about four minutes.

```bash
pytest -q
```

## Use

A first run on the simulator takes about a minute and costs nothing.

```bash
amls init --problem data/quotes --workspace runs/demo --backend sim
```

```bash
amls run --workspace runs/demo --rounds 2 --test
```

```bash
amls verify --workspace runs/demo
```

`init` creates a workspace. `run` measures the empty bundle, runs the learning rounds, and with `--test` scores the shipped bundle once on the locked test split. `verify` checks the run against the hard rules.

For real models, use `--backend claude-cli` and set a spending cap:

```bash
amls init --problem data/quotes --workspace runs/real --backend claude-cli --budget 5
```

```bash
amls run --workspace runs/real --rounds 3 --test
```

| To | Command |
| --- | --- |
| Make a new synthetic problem | `amls data generate --problem workorders --out data/my-problem --seed 1` |
| See where a run stands | `amls status --workspace runs/demo` |
| Read the proposals and their verdicts | `amls log experiments --workspace runs/demo` |
| Read the lessons learned | `amls kb list --workspace runs/demo` |
| Write charts and a summary | `amls report --workspace runs/demo --out runs/demo/report` |
| Start a run with an earlier run's lessons | `amls init --problem data/claims --workspace runs/next --kb-from runs/demo` |
| Change the loop | Edit `runs/demo/flow.toml`, then `amls flow check --workspace runs/demo` |

`amls --help` lists every command.

A workspace holds everything a run produced:

| Path | What it is |
| --- | --- |
| `bundles/` | Every version of the bundle. The shipped one is what you deploy |
| `kb/` | The lessons, each with its evidence and a test that can be re-run |
| `log/` | Every model call, proposal, decision and cost, as JSON lines |
| `flow.toml` | The trainer's loop for this run |

## Repository layout

| Path | What it is |
| --- | --- |
| `amls/` | The package: the loop, the gate, the three agents, the knowledge base, the CLI |
| `amls/flows/`, `amls/skills/` | The three preset loops, and the agents' written instructions |
| `data/` | The synthetic problems |
| `runs/` | The records of every run reported in the documentation |
| `scripts/` | Analysis and chart scripts. No model is called |
| `tests/` | The test suite |
| `docs/` | The documentation |

## Documentation

The full documentation is a set of HTML pages in `docs/`. Open `docs/index.html` in a browser after cloning.

| Page | What it covers |
| --- | --- |
| [`docs/index.html`](docs/index.html) | Overview: the idea, the design, how it is built, the evidence |
| [`docs/design.html`](docs/design.html) | The implementation, part by part |
| [`docs/results.html`](docs/results.html) | Every run and every number |
| [`docs/blueprint.html`](docs/blueprint.html) | The first plan, kept as written |

GitHub shows an HTML file as source. To read the same content on GitHub, use the Markdown the pages are built from: [`docs/overview.md`](docs/overview.md), [`docs/design.md`](docs/design.md), [`docs/results.md`](docs/results.md). [`docs/README.md`](docs/README.md) is the index.

To rebuild the pages after editing the Markdown:

```bash
pip install -e ".[docs]"
```

```bash
python scripts/build_docs.py
```

## Licence

Apache 2.0. See [`LICENSE`](LICENSE).
