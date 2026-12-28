# The documents

Every document here is Markdown. The four main ones are also built into HTML pages with a menu and a list of sections: open [`index.html`](index.html) in a browser. `python scripts/build_docs.py` builds the pages from the Markdown, and only the Markdown is edited.

| Markdown | Page |
| --- | --- |
| [`overview.md`](overview.md) | `index.html` |
| [`design.md`](design.md) | `design.html` |
| [`results.md`](results.md) | `results.html` |
| [`blueprint.md`](blueprint.md) | `blueprint.html` |

| To find out | Read |
| --- | --- |
| What the system is, how to set it up and how to run it | [`../README.md`](../README.md) |
| What the idea is, how one round works, and what was shown | [`overview.md`](overview.md) |
| One real error followed from the page to the shipped bundle | [`overview.md`, section 5](overview.md#5-one-error-from-the-page-to-the-shipped-bundle) |
| How the code is laid out, what a run records, and which commands exist | [`overview.md`, section 11](overview.md#11-how-it-is-built) |
| How each part works and why it is built that way, setting by setting | [`design.md`](design.md) |
| What was measured, run by run, with what it does and does not establish | [`results.md`](results.md) |
| The original plan, kept as it was written | [`blueprint.md`](blueprint.md) |
| A test whose criteria were written before it was run, and its outcome | [`prereg/T1.md`](prereg/T1.md), and section 16 of [`results.md`](results.md) |
| The plan for the first real runs with the six fixes, written before they were started | [`prereg/F1.md`](prereg/F1.md) |
| What those runs showed, fix by fix | [`results/F1/F1.md`](results/F1/F1.md), and section 17.9 of [`results.md`](results.md) |
| The second transfer test, five new pairs, registered before its runs | [`prereg/T2.md`](prereg/T2.md) |
| The outcome of that test, run by run | [`results/T2/analysis.md`](results/T2/analysis.md), and section 18 of [`results.md`](results.md) |
| The third transfer test: knowledge carried within one family of problems, registered before its runs | [`prereg/T3.md`](prereg/T3.md) |
| The outcome of that test, run by run | [`results/T3/analysis.md`](results/T3/analysis.md), [`results/T3/facts.md`](results/T3/facts.md), and section 19 of [`results.md`](results.md) |
| The outcome of the weaker-trainer test, run by run | [`results/T4/analysis.md`](results/T4/analysis.md), [`results/T4/facts.md`](results/T4/facts.md), and section 20 of [`results.md`](results.md) |
| A registered test of carried knowledge with the weaker trainer: nine lessons, and a store built up over five instances | [`prereg/T5.md`](prereg/T5.md) |
| The outcome of that test, run by run | [`results/T5/warm/analysis.md`](results/T5/warm/analysis.md), [`results/T5/store/analysis.md`](results/T5/store/analysis.md), [`results/T5/facts.md`](results/T5/facts.md), and section 22 of [`results.md`](results.md) |
| A registered test of the weaker trainer with and without the senior | [`prereg/T6.md`](prereg/T6.md) |
| The outcome of that test, run by run | [`results/T6/analysis.md`](results/T6/analysis.md), and section 23 of [`results.md`](results.md) |
| A registered test of a run that stopped and is made to go on | [`prereg/T7.md`](prereg/T7.md) |
| The outcome of that test, run by run | [`results/T7/analysis.md`](results/T7/analysis.md), and section 24 of [`results.md`](results.md) |
| A registered test of the stop check: the senior reviews the trainer's stop | [`prereg/T8.md`](prereg/T8.md) |
| The outcome of that test, run by run | [`results/T8/analysis.md`](results/T8/analysis.md), and section 25 of [`results.md`](results.md) |
| What did not go as registered while the runs of those three tests were made | [`results/T567-run-notes.md`](results/T567-run-notes.md) |
| A registered replay of one stored step, with the pattern step off and on | [`prereg/R1.md`](prereg/R1.md) |
| The replay's outcome, and the gate checked on trained bundles with nothing changed | [`results/R1/analysis.md`](results/R1/analysis.md), [`results/gate-null-trained/facts.md`](results/gate-null-trained/facts.md), and section 21 of [`results.md`](results.md) |
| A weaker trainer run for more rounds: does a run keep improving, or jump late? Registered before its runs | [`prereg/T4.md`](prereg/T4.md) |
| How strongly each claim is supported, and what weakens the evidence | Section 17 of [`results.md`](results.md), and [`overview.md`, "How far the evidence goes"](overview.md#how-far-the-evidence-goes) |
| The six weaknesses the audit named, the fix for each, and what the records say about it | Section 17.8 of [`results.md`](results.md) |
| The audit's numbers, as the script wrote them | [`results/audit/AUDIT.md`](results/audit/AUDIT.md) |
| One run in full: its report, graphs and numbers | `results/<run>/REPORT.md` |
| A conversation between the trainer and the senior, word for word | [`results/D-haiku-2/consultations.md`](results/D-haiku-2/consultations.md), [`results/consultation-example.md`](results/consultation-example.md) |

## Where a topic is described

| Topic | `overview.md` | `design.md` | `results.md` |
| --- | --- | --- | --- |
| The three agents and the code skeleton | 1, 3 | 2 | |
| One learning round | 4 | 3.1 | |
| The trainer's loop as a file | 4, "The loop is a file" | 3.5 | 8 |
| Notes first, then rules; the evidence bar | 4, "Notes first, rules after" | 3.7 | 14 |
| One fix for a pattern, none for a single label | 4, "Generalise before you fix" | 3.10 | 15.6 |
| The gate, and a fix that disturbs another field | 4, "The gate" | 4, 4.1, 3.8 | 4, 7 |
| Asking the senior | 4, "Asking the senior" | 3.6 | 15.2 |
| Labels that may be wrong | 6 | 5 | 5, 14 |
| The bundle | 7 | 3.3, 3.4 | |
| The knowledge base | 8 | 6 | 9 |
| The journey graph | 8, "The journey graph" | 3.9 | 15.3 |
| The records of a run | 11, "What is recorded" | 7 | 12 |
| Where each hard rule is enforced | 11, "Where each rule lives in the code" | 8 | 6 |
| Cost | 11, "Where a run's effort goes" | | 11 |
| The gate, checked against its own records | 12, "How far the evidence goes" | 4.2 | 17.3 |
| What the trainer does by its own choice | 3, 12 | 3.6 | 17.4 |
| The synthetic problems | 12 | 9 | 1, 14, 16 |
| A test with pass marks written first, and the scripts that read the records | 12, "A pre-registered test" | 13 | 16 |
| What weakens the evidence, and what would settle each open question | 12, "How far the evidence goes" | | 17.5 to 17.7 |

## Graphs

Every graph in the documents is drawn from the committed records by [`../scripts/readme_charts.py`](../scripts/readme_charts.py), and can be redrawn at any time without calling a model. The three graphs of the audit read `results/audit/facts.json`, which [`../scripts/audit_evidence.py`](../scripts/audit_evidence.py) writes from the same records.

| File | Shows |
| --- | --- |
| `img/overview.png` | Every run, from an empty bundle to the shipped bundle |
| `img/cost.png` | What each run cost, by agent |
| `img/anatomy.png` | One run taken apart: model calls and cost by step of the loop |
| `img/codebase.png` | The source files by the job each does |
| `img/audit.png` | The label audit against the sealed truth |
| `img/repair.png` | Two stalled runs, before and after the repair turn |
| `img/noise_passes.png` | The noisy problem at three noise levels, in two passes |
| `img/asking.png` | The same problem as the design changed: accuracy, cost, who was asked |
| `img/journey_graph.png` | The journey graph of one real run |
| `img/generalise.png` | A fix for the letters seen against a fix for the pattern |
| `img/transfer.png` | The pre-registered test: a fresh problem learned with and without carried knowledge |
| `img/transfer_tests.png` | The three registered tests of carried knowledge: the difference it made on each instance |
| `img/weaker_trainer.png` | A Haiku trainer asked for ten rounds, beside the stored Sonnet run on each of five instances |
| `img/gate_audit.png` | Every decision the gate made, as a multiple of its threshold, and the gate's question put to runs in which nothing changed |
| `img/evidence_bar.png` | How often the label behind a cause is wrong, by the number of cases that show the cause |
| `img/own_accord.png` | What the trainer did by its own choice, and what code did for it |
| `img/fixes_replayed.png` | Three of the six fixes made after the audit, replayed on the stored records |
