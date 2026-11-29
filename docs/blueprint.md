# Meta-learning trainer for document extraction: plan, discussion record and key notes

Nov 30, 2026 · @Gary Tang

## Summary

The plan is a trainer that learns to produce an extraction bundle from labelled cases alone, and keeps improving it as data and fields change. It is at design stage: nothing in this document has been built or measured yet.

- **What it does.** A tier-2 trainer studies documents, labels and extractor errors, then writes rules, tools and memory for a cheap tier-3 extractor. A top-tier senior agent mentors it.
- **What judges it.** Measured extraction runs, scored by code and compared against a noise floor. No agent's opinion counts as a result.
- **What makes it meta-learning.** A playbook of which fixes work in which situations, so known problems get solved without help and new fields learn faster. It also learns how the work should be divided, from measured interference between outputs.
- **Where it starts.** Round 0, a measurement pass that includes a label audit, because the labels are a final snapshot and are not clean.
- **What is still needed.** Four inputs, listed under Decisions. Every design choice was settled in an audit round on 29 November.

## Objective and scope

The objective is a meta-learning loop that builds and evolves its own knowledge base, using graph information, semantic analysis and quantitative analysis.

- **Start from zero task knowledge.** The trainer is given a method for learning, not knowledge of the extraction task. One prompt starts the run.
- **Keep evolving.** It improves generic rules, edge-case rules and memorised facts as new data and new fields arrive.
- **Be general within a limit.** The same core should work on any problem that supplies enough training and validation data with both inputs and labels. No claim is made beyond that.
- **Be operable.** Non-specialists should be able to run it and read why it did what it did, over roughly four years.

The first problem is 400 cases with over 1,600 raw documents (PDF, PNG, Excel and others) and 16 fields per case, which is 6,400 labelled cells.

"0 to 1" here means zero knowledge of the task, not zero method. "Universal" is a claim to test by running the unchanged core on a second problem.

## Background: the first attempt

The first design could not improve: each fix flipped about as many cells to wrong as to right, for example 5 gained and 6 lost. It had two loops. An outer loop read the extraction loop's results, transcripts and raw documents, kept a memory, and proposed fixes.

The cause has not been measured. Six explanations were put forward, in the order they should be checked.

| # | Hypothesis | Check |
| --- | --- | --- |
| 1 | No noise floor: cells flip between identical runs | Run the same bundle twice and count the flips |
| 2 | Fixes do not reach the extractor | For each past fix, did its target cells flip, and does the transcript show the rule being used? |
| 3 | One prompt covers 16 fields, so any edit disturbs all of them | Are the broken cells in the same field as the fix? |
| 4 | The remaining errors cannot be fixed by a bundle (labels or scoring) | Search the documents for each label value; classify 50 wrong cells by hand |
| 5 | Fixes were written from single cases | Count the supporting cases behind each past fix |
| 6 | Net-zero fixes were kept, so the bundle bloated | Compare bundle size per iteration with the noise floor |

The working view is that the first loop proposed changes but had no selection stronger than noise. It also ran an improvement method on a bundle whose task had never been worked out from the data.

## Constraints and principles

Seven principles bound the design. Six came from you. "Measured results only" was proposed in discussion to keep the code-versus-agent line safe.

| Principle | What it means |
| --- | --- |
| Only the extractor extracts | The trainer produces the bundle and never performs or assists an extraction. Every reported score comes from an extraction-loop run. |
| Three model tiers | Senior: top-tier model. Trainer: tier-2 model. Extractor: cheap tier-3 model. The runtime is AWS Bedrock. |
| Code for checks, agents for judgement | Checking and deterministic work is code: scoring, splits, the gate, counting, logging. Diagnosis, writing, merging and review are agents. |
| Scientific mindset for all three roles | Evidence, prediction, control, rival explanations, update. |
| Measured results only | An agent's statement about a result never counts as the result. Only a measured run does. |
| Memorisation is allowed | Facts that cannot be generalised are stored as keyed memory, as long as validation accuracy holds. |
| The method is given | The learning method is supplied up front. What the trainer learns is stored persistently and written so that it can transfer. |

### Scientific mindset in practice

Telling a model to think critically changes little, so each habit is turned into something the role's output must show.

| Habit | Senior | Trainer | Extractor |
| --- | --- | --- | --- |
| Evidence | Checks claims against the log, not the trainer's summary | Each diagnosis cites the case and transcript; each rule cites its supporting cases | Each value comes with its source: document, page and text snippet |
| Prediction | Asks what would prove the idea wrong | Writes the expected flips before the run | Not asked of it |
| Rival explanations | Offers a cause the trainer missed | Names one other cause and why it was rejected | Where two candidates exist, lists both and applies the precedence rule |
| Update | Its advice is logged and tested like any hypothesis | Retires rules that fail | Returns "not found" instead of guessing |

Critical thinking is the hardest part, because models tend to agree with the framing they are given and a plausible diagnosis is cheap to write. The design therefore builds criticism into the structure:

- **Runs do the criticising.** The trainer predicts before each run and the result scores the prediction.
- **Blind second opinion.** On escalations the senior forms its own diagnosis from the evidence before reading the trainer's.
- **Criticism must name a case.** "May be too broad" is not accepted; "gives the wrong answer on case 212" is.
- **Planted errors.** Occasionally a rule known to be wrong is given to the trainer or senior. The share they catch measures critical thinking directly.
- **Failure is an accepted result.** "I don't know" and "this did not work" are recorded without penalty.
- **Templates, not exhortation.** Trainer and senior fill a form: claim, evidence, prediction, what would disprove it, alternative, result. Code checks only that the form is complete and the references exist.
- **Bounded review.** Each review has a fixed number of questions and ends in a decision.

## Roles and architecture

Five parties share the work: three agents on three model tiers, a code skeleton that none of them can edit, and an operator who approves method changes and releases.

&#91;embedded content: architecture · 7 parts, one loop\]

The loop runs from the trainer to the bundle, the extractor, the code skeleton and back. The senior advises the trainer and the operator approves method changes; neither touches a score.

| Role | Model | Does | Does not |
| --- | --- | --- | --- |
| Extractor | Tier 3 | Runs the sealed bundle on a case and returns values with their sources | Learn, or see labels |
| Trainer | Tier 2 | Diagnoses errors, writes bundle items and heuristics, asks for experiments | Decide what counts as success, or see validation contents |
| Senior | Top tier | Reviews plans, gives a blind second opinion, mentors, proposes new approaches, checks generalisations | Write the bundle, or act as the guardrail |
| Code skeleton | None | Scores, splits, gates, counts, logs, lints the bundle, builds the journey brief | Judge the quality of reasoning |
| Human | None | The operator or owner: approves method changes and releases. No domain expert is available | Judge labels or business meaning |

## Starter kit

The trainer starts with eight primitive tools and seven short base skills, and no knowledge of the task. This is the one part a person writes and reviews by hand, because everything learned later is built on it.

**Primitive tools**

- Read training cases (inputs and labels).
- Run the extractor with a bundle and get outputs and transcripts.
- Score outputs and compare two runs.
- Search inside documents.
- Write bundle items to a staging area.
- Run Python in a sandbox. With this one the trainer can build any further tool it needs.
- Read and write the experiment log and the playbook.
- Ask the senior.

**Base skills, each about a page**

1. Scientific method. Shared word for word by the senior and the trainer, with a reduced version for the extractor.
2. Look at the data.
3. Trace each label back to where it appears in the input.
4. Measure a baseline.
5. Diagnose errors from the extractor's transcripts.
6. Propose one fix and test it.
7. Record what happened, and ask when stuck.

**Day one**

1. Read 10 to 20 cases with their labels and write a first description of each field.
2. Trace where the labels come from.
3. Build the simplest bundle, holding only those field descriptions, and run the tier-3 extractor on the training set.
4. Run Round 0.
5. Start on the largest error cluster.

At any moment, what to do is the biggest measured gap. How to do it is answered in this order: the playbook, then a base skill, then the senior.

## Round 0: baseline and label audit

Round 0 runs before any learning and answers two questions: how noisy is the measurement, and how far can each label be trusted. The baseline costs about three passes over the training set; the audit is extra.

### Baseline measurements

1. **Noise floor.** Run the same bundle twice and count the cells that flip. The gate accepts no gain smaller than this.
2. **Model gap.** Run the same bundle once with a stronger model as the extractor. The difference is what no rule can fix on the cheap model.
3. **Student profile.** Probe the tier-3 extractor: how many rules it can hold before accuracy drops, whether it calls tools reliably, how it reads scans, long documents and Excel sheets, and how stable it is.
4. **Error hints.** Compare label, output and document text by string matching. The result is a first guess at the error type; the trainer assigns the final type.

| Pattern found by string matching | Likely error type | Likely fix |
| --- | --- | --- |
| Output equals label after normalising | Scoring or format | Normaliser or scoring rule |
| Label and output both appear in the documents | Wrong candidate chosen | Rule or memory entry |
| Label appears in the documents, output does not | Reading error | Tool |
| Output is empty | Value not located | Tool or rule |
| Label appears nowhere in the documents | See the label audit | See the label audit |

### Label audit

The labels are a final snapshot and are not clean, so each label is treated as evidence with a support class, not as truth. The audit assigns every cell a class.

| Class | Meaning | How it is found | How it is used |
| --- | --- | --- | --- |
| Direct | The value appears in the documents after normalising | Code: string search | Learned from first, at full weight |
| Pattern | The value follows a fixed format built from document text | Code profiles label formats per field; the trainer confirms | Becomes a normaliser or validator tool |
| Mapped | The value is an internal code for something in the documents | The trainer proposes the mapping; code measures how consistently one document value leads to one code | A lookup tool from a business code table if one exists; otherwise learned memory keyed on the document value |
| Derived | The value is computed or inferred: a sum, a date plus terms, the latest revision | The trainer proposes the derivation; code tests it across cases | A derivation rule or tool |
| Unsupported | Nothing in the documents leads to the value | What remains after the classes above | Excluded from rule-writing; sets the ceiling |
| Conflicting | The documents clearly say something else, or similar cases disagree | Trainer and senior | Marked; never fitted |
| Unknown | Not yet explained | Default | Revisited each round |

### Learning from unclean labels

- **Explain fields, not cells.** The trainer proposes one explanation per field, such as "this is the supplier code, mapped from the letterhead name". Code measures how many cells it accounts for.
- **Cleanest first.** Rules are induced from direct and pattern cells, then mapped, then derived.
- **Exceptions are suspects.** When a rule explains 46 of 50 cases, the other 4 are marked conflicting. They get no exception rule unless a visible key explains them.
- **Two scores.** The raw score uses every label as given. The clean score leaves out unsupported and conflicting cells. Per change, the clean score for the field decides. At each sealed bundle the raw score is the headline and must not fall.
- **The ceiling is known.** The unsupported share caps the raw score. If 8% of cells are unsupported, raw accuracy levels off near 92%.
- **Likely label errors are marked, not reviewed.** No domain reviewer is available. A cell where the extractor gives the same answer in every repeat, the document supports it, and the label disagrees is marked conflicting and never fitted.
- **Labels are never edited.** The original stays. Status is added beside it with a version number.
- **The trainer cannot grade its own exam.** Marking a label unsupported raises the clean score. Code applies the deterministic status changes and the senior gives a blind check on the rest. Coverage is reported beside the clean score.
- **Validation is audited by code only.** Code applies the support check and the learned mappings to validation labels. No agent sees them.
- **Check the "final snapshot" directly.** Where a case has several document versions, test whether labels match the latest one. If they do, that is a learnable precedence rule.

Cell status and the dead list are one ledger. "Dead" means a cell whose status is unsupported, conflicting, or beyond the extractor model.

### Settled in the audit round

- **The target is the label, learned as the majority convention.** No one who knows the business is available, and there is no labeller or date information. A convention that is wrong but applied consistently will be learned faithfully. This is an accepted limit.
- **Support has four levels:** verified by code, proposed by the trainer and reproduced by code across cases, judged by an LLM only, and unexplained so far. The clean score uses the first two. "Unsupported" is never final.
- **Evidence bar.** A rule or memory entry needs a support path, at least 3 consistent cases, and a pass on cases it was not derived from.
- **Defaults are tested hypotheses.** "When the documents are silent, the label is usually Y" is kept if it holds at a measured rate on cases it was not derived from.
- **Every output says how it was obtained:** found, derived, mapped or default. Scores are broken down the same way.
- **Mixed conventions are found from the labels themselves.** If one rule explains most cases and a different rule explains a consistent minority, a visible key that separates them makes a conditional rule. Without one, the majority is learned and the minority is marked conflicting.
- **Nonsense-label test.** On a separate copy of about 40 training cases, code swaps a small known share of labels for wrong values and hides the source document in a few others. The system passes if it flags most planted cells and writes nothing to fit them. It runs in Round 0 and every few rounds.
- **No reference tables exist.** Mappings are learned from consistent pairs in the data, and an unseen value returns "unknown code".
- **Splits and keys.** 240 training, 80 validation and 80 locked test cases, split by case and frozen. Memory keys are discovered here from attributes that recur and predict labels, and the operator approves the list.

## The learning round

Each round turns stable errors into tested fixes, one cluster at a time, and seals a new bundle only for fields that measurably improve. It keeps the shape you proposed (propose per case, merge per field, validate with repeats, keep a ledger, mark the unsolvable) with the changes agreed in discussion.

1. **Run and separate.** Run the extractor on the training set, then re-run the error cases. Cells wrong both times are stable errors; cells that change are noise and get no fix.
2. **One note per error cell.** The trainer records the cause, the evidence and a suggested fix. Nothing is installed yet. Similar cases are diagnosed together in small batches.
3. **Which errors.** All errors in rounds one and two, to map the landscape. After that, only new errors and those whose last fix failed.
4. **Dream phase, per field.** The trainer groups the notes by cause with support counts, resolves contradictions, chooses the form for each group, and rewrites that field's output card as a whole procedure.
5. **Evidence bar.** A group becomes a rule or memory entry only with a support path, at least 3 consistent cases, and a pass on cases it was not derived from.
6. **Replay.** Old bundle against new, with equal repeats, on the affected cases. All 16 fields are checked on those cases, and again on a random sample of unaffected cases.
7. **Seal and validate.** Full validation with three repeats, only at a sealed bundle. Validation is frozen; between seals code may run read-only subsets and return counts only.
8. **Gate.** Per change, clean accuracy for the field decides. At each sealed bundle, raw accuracy and coverage must not fall. The shipped bundle changes only when a challenger beats it.
9. **Re-run training and sort.** Each cell is now fixed, still wrong (the fix did not work) or newly broken (a fix did damage).
10. **Record.** The experiment log, the counts, the heuristic in specific and general form, and a short reflection.

Three guards keep the dream phase from drifting. It produces itemised edits, each linked to the notes behind it, never a free rewrite. Each card has a length budget from the student profile. A shorter card with the same score replaces a longer one.

A fix that validation cannot see, because no validation case matches, is tested on a held-out half of its training cluster and marked "training-verified". "Best" means the sealed bundle with the highest raw validation accuracy, with ties going to the simpler procedure. Every few rounds each step is tested by removal.

| Fix type | Used when | Stored as |
| --- | --- | --- |
| Generic rule | A cause shared across a cluster | A line in that field's output card, under a length budget from the student profile |
| Tool | Reading, parsing, format, arithmetic or lookup problems | Python with tests |
| Memory entry | A business fact tied to one visible key, such as a supplier | Keyed lookup, loaded only on a match |
| Cell status | No path from the documents to the label, or beyond the model | The status ledger, with evidence |

Three notes from the discussion:

- **Scale.** Your example of about 3 errors per case is 1,200 errors over 6,400 cells, which means starting near 81% accuracy.
- **Rule count.** Generic rules should flatten in number over rounds. Memory may keep growing, but with the number of distinct suppliers or products, not with the number of cases.
- **A memory entry needs a visible key.** "For supplier X, payment terms are 30 days" is usable. "For case 137, the total is 5,000" can never fire again and leaks an answer.

## SOP template

The procedure has two levels and is written for any problem that turns an input into a set of outputs. For extraction, the outputs are the 16 fields of one form, filled in a single pass.

**Task SOP, one per problem**

1. **Goal:** what one unit of work is.
2. **Inputs:** what arrives, and which tool opens each kind.
3. **Order of work:** the plan, meaning how many passes, which output cards load in each, and in what order. The default is one pass.
4. **Shared rules:** the few rules that apply to every output.
5. **Output contract:** the format, how each value was obtained (found, derived, mapped, default), and "not found".
6. **Final check:** the validator to call and when to retry.

**Output card, one per output** (a field, a class or a decision)

1. **Definition:** what the output means, with one example and one near-miss.
2. **Where to look:** sources in priority order.
3. **How to get it:** numbered steps, naming the tool for each.
4. **How to choose:** rules for picking among candidates.
5. **Known cases:** when to call the memory lookup, and on which key.
6. **When nothing is found:** a tested default with its condition, or "not found".
7. **Format and check:** the normaliser, the validator and the allowed values.
8. **Limits:** patterns known to be unsolved, so the extractor does not guess.

- **One call, sixteen cards.** The extractor fills the whole form in one pass by default, with no field groups. The length budget therefore applies to the whole procedure. Each card keeps a short core in the prompt, and long tails such as known cases sit behind the memory lookup tool.
- **Edits can cross fields.** Because all cards load together, a change to one card can disturb another field. That is why every replay checks all 16 fields. If the interference table shows edits to one field often breaking others, a structure review tests another plan.
- **Traceable lines.** Every line in a card has an identifier that links it to the notes and experiments behind it. The identifiers stay in the store and are not shown to the extractor.

## Learning structure, not only content

The system also learns how the work should be divided, and it is meant to reach ideas such as grouping related fields by itself. Grouping is the extraction form of a general rule: separate parts that disturb each other, and handle together parts that share a cause. An idea like that appears when a measured symptom, a general move and permission to try it meet.

**Symptoms, measured by code for any problem with several outputs**

| Measure | What it shows |
| --- | --- |
| Interference table | For each change aimed at one output, how many cells of every other output flipped beyond noise |
| Co-error table | Which outputs are wrong together in the same case |
| Shared-source table | Which outputs draw on the same inputs or tools |
| Not-followed share | Errors where the instruction existed and was ignored |
| Plateau | Content fixes stop being accepted while stable errors remain |

**Structural moves, seeded in the playbook as unproven**

- Split the work into passes.
- Group outputs that share a source.
- Order prerequisites first.
- Separate finding from deciding.
- Add a checking pass.
- Route input types differently.
- Move a step into a tool.

**The plan.** The task SOP carries a plan: how many passes, which output cards load in each, and in what order. The default is one pass with all 16 fields. The trainer may propose another plan as an experiment, and only the extraction loop runs it.

**Assumption register.** Every fixed design choice is listed as tested or untested: one call, all outputs at once, this order, one model tier.

**Structure review.** The senior asks these questions with the tables in front of it:

1. Where did a fix for one output change another, and what do those pairs have in common?
2. Which outputs fail together, and do they share a source or a step?
3. Are the remaining errors missing knowledge, or the extractor not following what it has?
4. Which choice about how the work is divided have we never tested?
5. If you could change how the work is divided, not what the instructions say, what would you change and which number would move?
6. What is the smallest experiment that would show it?

**How it runs**

1. Each round, code rebuilds the tables from the experiment log.
2. Code triggers a structure review when interference stays above noise for two rounds, when a field plateaus, or every few rounds regardless.
3. The senior proposes one to three structural hypotheses, each with a predicted number.
4. The trainer builds the alternative plan. Code runs old plan against new on training, then full validation at a sealed bundle, because a structural change touches every case.
5. The gate includes cost. More passes mean more calls per case, so the added cost must stay within a limit the operator sets.
6. The result is stored as a general heuristic, such as "when interference is high between outputs that share no source, isolate them in separate passes".

Step 6 is the meta-learning: the idea is found once from a symptom, and on the next problem it is already in the playbook.

**Limits.** The catalogue of moves bounds most of what will be found; the open fifth question allows something new, at a low expected hit rate. Structural experiments are the most expensive kind, so they are rare and triggered by evidence.

## Knowledge model and storage

Everything the system learns lives in four records, kept as plain versioned files, with the experiment log as the source of truth.

| Record | Holds | Written by |
| --- | --- | --- |
| Bundle | Rules, tools and memory for the extractor, in your existing interchange schema | Trainer, through the gate |
| Experiment log | Every attempt: scenario, change, prediction, measured result, verdict | Code, append-only |
| Playbook | Heuristics: in this scenario, do this | Trainer writes the text; code updates the counts |
| Cell status ledger | Each label's support level and the dead cells | Code for deterministic changes; the senior's blind check for the rest |

### Every lesson carries its own test

Whatever the type, each item has the same envelope:

- **Statement:** the content, in plain language or code.
- **When it applies:** one line an agent reads to decide whether to open it.
- **Evidence:** links to the experiments, with tried and worked counts.
- **Tests:** the cases that prove it, re-runnable at any time.
- **Verified on:** which extractor model and which problem.
- **Status and version:** seed, candidate, proven or retired.

Each lesson is written at two levels. The specific version is the bundle item for this problem. The general version is the heuristic with the problem's own words removed. The senior reviews the general version for over-reach, and a code check confirms it holds no field or supplier names.

### Layout

```
learner/
  core/              given method: base skills, primitive tools
  playbook/          heuristics scoped "universal" or "domain"
  problems/quotes/
    adapter/         loader, scoring config, splits
    bundle/          what the extractor loads
    student/         profile of the extractor model
    state/           mastery map, cell status ledger, baseline
    log/             experiments, append-only
```

- **Format.** Markdown with a short header for knowledge, Python with tests for tools, one line per experiment in the log.
- **Loading.** An agent has no memory between sessions. Each session loads the core plus an index of one-line descriptions, and opens items on demand.
- **History.** Nothing is deleted. Retired items stay, marked retired, so a failed idea is not re-learned.
- **Releases.** Each bundle the extractor uses is a sealed, numbered snapshot.

### Transfer

Transferred knowledge arrives as a hypothesis and must be re-earned. Its status resets to "unverified here", it is tried first, and its counts are kept per context.

| Knowledge | New field | New dataset | New problem type | New extractor model |
| --- | --- | --- | --- | --- |
| Memory entries | Sometimes | No | No | Yes |
| Field rules | Partly | Partly | No | Re-test |
| Tools | Yes | Yes | Partly | Yes |
| Student profile | Yes | Yes | Yes | No, re-measure |
| Playbook heuristics | Yes | Yes | Universal ones | Mostly |

When the extractor model is replaced, code re-runs every item's tests on the new model and demotes what fails. The knowledge is kept and re-verified, which is far cheaper than re-learning.

## Knowledge base views: graph, semantic, quantitative

There is one store and three views of it. Each view is an index that code rebuilds from the files and the log, so a view can never disagree with the record.

| View | Holds | Questions it answers | Role |
| --- | --- | --- | --- |
| Quantitative | Tables: each cell's result across bundle versions, counts per rule and heuristic, accuracy per field, the interference, co-error and shared-source tables, noise floor, cost | Did this change help beyond noise? Which field is weakest? Is the trainer improving? | The only judge. It feeds the gate. |
| Graph | Links between cases, cells, documents, fields, keys such as supplier or product, rules, tools, memory, heuristics, experiments and bundle versions | Why does this rule exist? What depends on this tool? Which rules rest on labels now marked unsupported? What broke when this changed? | Provenance and impact |
| Semantic | A meaning-based index of diagnoses, rule statements and heuristic scenarios | Have I seen a problem like this? Are these two rules duplicates? Do these diagnoses share a cause? Do these rules contradict? | Retrieval and grouping. It proposes; the trainer decides. |

**Link types in the graph view:** supports (case to rule), tested by (rule to cases), applies to (rule to field or key), depends on (rule to tool), produced in (item to experiment to bundle version), supersedes, contradicts, broke (change to cell), explains (label explanation to cells).

### How the views work together in one trainer step

1. Quantitative picks the target: the largest stable error cluster in the weakest field.
2. Semantic retrieves similar past diagnoses and the heuristics that were used on them.
3. Graph shows what a candidate fix would touch: dependent items and cases at risk.
4. The experiment runs, and its result updates all three views.

### How the knowledge base evolves itself

Changes are itemised operations only: add, revise, merge, retire, link. Each is logged. A maintenance pass runs between rounds:

- **Semantic** finds near-duplicates and possible contradictions. The trainer merges or resolves them, and a merge must pass its tests before it replaces the originals.
- **Graph** finds orphans: rules whose supporting cells changed status, or items that depend on a retired tool.
- **Quantitative** finds stale items: not used for several rounds, or with a falling success rate.

The graph view also connects the label audit to the rules. When a label's status changes, code finds every rule whose evidence included that cell and re-runs its tests.

**Build note.** Start with one small embedded database holding the tables, a link table and an embedding index. Move to managed graph or vector services only when a measured need appears. Similarity and graph structure help the agents think; they never decide whether a change is accepted.

## Senior agent, escalation and the operator queue

The senior is a mentor, reviewer and lead on the top-tier model. It is not the guardrail; the guardrails are code.

**What the senior does**

- **Plan review,** adapted from the grill-me skill. Before an experiment it questions the plan: the cause, the evidence, which correct cases could break, how it will be tested.
- **Mastery map,** adapted from Jane Street's Socratic tutor skill. One row per field, with levels earned by measured results on two separate checks, re-tested without warning and demoted on failure.
- **Blind second opinion** on escalations.
- **New approaches** when the trainer's methods run out, including a new trainer tool or skill.
- **Review** of generalised heuristics and of proposed label-status changes.

Both source skills were written for a human on the other side, who brings knowledge. A trainer agent brings only a model's guesses, so every answer it gives the senior must point to a case, a log entry or a run.

**Charter** (fixed, given in the starter kit, not self-edited)

- **Duties:** protect the method; unblock with the smallest next experiment, not the solution; develop the trainer; set the order of work, easiest fields first.
- **Philosophy:** evidence over opinion, including its own; numbers before narratives; the smallest test that could prove us wrong; the data is the domain expert.
- **Seniority in method, not domain.** Neither agent knows the business. Anything the senior says about it is labelled a hypothesis and comes with a test.

**Its own records**

- **Consultation log:** each question, the advice, the senior's own prediction and the measured outcome. This is the senior's track record.
- **Trainer profile:** counts of recurring weaknesses, questions by topic, and which coaching worked.
- **A reflection each round.**

Code assembles these into a brief at each consult. The blind second opinion is formed before the senior sees the profile.

**Repeated questions**

1. **First time:** direction plus a worked example.
2. **Second time:** no new answer. The stored lesson was evidently not usable, so the senior asks what blocked the trainer and repairs the lesson.
3. **Third time:** change the form. The advice becomes a checklist or tool the trainer must run, or that class of problem is routed to the senior permanently.

**Proactive duty**

- Each round the senior reviews the trainer's reflection and blind-audits a small sample of its diagnoses.
- A submission without numbers (cluster size, supporting and contradicting counts, predicted flips) is returned with the specific measurement that is missing.
- Repeated gaps become coaching notes in the trainer's brief, and their effect is measured in the trainer's prediction hit rate.
- If the senior's own advice succeeds rarely, its role narrows to process review.

**Structure review.** When code triggers it, the senior reads the interference, co-error and shared-source tables and proposes one to three structural hypotheses, each with a predicted number. The questions are under Learning structure.

**The ladder**

1. **Playbook.** The trainer reads the playbook and picks the heuristics that fit. It reports which ones it drew on, so the counts stay meaningful. It is free to combine or invent.
2. **Senior.** The trainer can call the senior whenever it wants. As a backstop, code escalates after a set number of failed attempts on the same cluster. The senior's first question is always what the playbook says and what has been tried.
3. **Senior's answer becomes a heuristic.** If the approach passes the gate it is recorded as a candidate, so the trainer handles that scenario alone next time.
4. **Status ledger.** A business-meaning question is logged as unknown and the majority convention is followed. Otherwise the cells are marked in the status ledger with evidence.

**The playbook**

- A heuristic states a scenario in the trainer's own words with a few tags, an action, its evidence counts, a scope (universal, domain or this problem) and a status.
- It becomes "proven" only after working on several separate clusters in at least two fields.
- Failures are recorded too, so a failed approach is not repeated.
- Scenarios stay coarse, because few trials per heuristic are available.

**Self-evolution**

The trainer may propose new trainer tools, skills and instructions for future use. Proposals go to staging and need repeated evidence in the log. The operator approves changes to the method itself. The trainer cannot edit the scorer, the splits, the gate, the log or the senior's instructions.

**The operator queue** holds method changes awaiting approval and bundle releases. No domain expert is available, so business-meaning questions are logged as unknown.

## Writing for the tier-3 extractor

The trainer does not imagine how the cheap model thinks; it observes and tests it. The tier-3 run is the only judge of whether a bundle item works.

| Kind of work | Form in the bundle |
| --- | --- |
| Deterministic: parsing, dates, currency, arithmetic, lookups | A tool. The extractor only has to call it. |
| Multi-step reasoning | A numbered procedure: steps, not principles |
| Judgement that remains | Worked examples from training cases: snippet, reasoning, answer |
| Output format | A validator tool that returns a specific error so the extractor can retry |

- **Profile first.** The student profile from Round 0 sets the length budget for the whole procedure and shows what the extractor reads badly.
- **Let the extractor choose the form.** For one fix the trainer writes two or three versions, such as a prose rule, a checklist and an example. The own-case test keeps the one the extractor follows best, and the playbook records which forms work.
- **Separate "not followed" from "followed but wrong".** If a rule was ignored, change its form; do not add another rule. If it was followed and gave the wrong answer, the rule is wrong.
- **Read-back as a hint.** Asking the extractor to restate a rule can reveal a misunderstanding. It is a hint only; the test run is the evidence.
- **When it still cannot.** A tool that does the step in code, or the status ledger with the reason "beyond this model". Version one keeps the extractor on tier 3; the model-gap measure shows what a stronger step would buy.

## Journey brief: real-time input to the trainer

The journey lives in the store, and code rebuilds a one-page view of it for the trainer at every step. Each result reaches the trainer at its next step, and a restart loses nothing.

The trainer works in small steps, one cluster or one experiment at a time. Around each step code builds the brief, hands it over with the evidence for the task, runs the requested experiment, writes the result to the log and rebuilds the brief.

Field names below are placeholders.

```
JOURNEY BRIEF · round 4 · phase: practitioner

FACTS (from the log)
  Mastery    quote_date L4 up · total_amount L3 flat · payment_terms L1 down
  Now        cluster C-17 (payment_terms, 23 cases), attempt 2 of 3
  Last 3     E-051 predicted +6, got +1
             E-050 predicted +4, got +5
             E-049 failed on its own cases
  Knowledge  41 rules · 7 tools · 112 memory · 18 heuristics (2 new, 1 retired)
  Open       1 senior answer waiting · 9 status changes to review
  Budget     38% of the round left

MY NOTES (written by the trainer)
  C-17: precedence rule did not hold for scanned PDFs. Suspect a
  reading error; check the tool output next.
```

- **Facts are pushed, detail is pulled.** The brief carries counts and identifiers. For detail the trainer uses tools to query the log, the playbook and the three knowledge base views.
- **The trainer keeps a journal.** It writes notes to itself at the end of each step and a short reflection at the end of each round. The senior reads the reflection.
- **The facts half cannot be edited by the trainer.** Counts come from the log, so its account cannot drift from what happened.
- **One brief, three readers.** The trainer at each step, the senior when consulted, and the operators as their progress page.

## Comparing results across iterations

Results are compared between sealed bundles, not between trainer sessions, so it does not matter how often the senior was consulted. The senior is never in the extraction loop; its influence reaches the score only through what ends up in a bundle.

- **An iteration is a sealed bundle version.** Senior consultations and own-case tests happen between seals. Iteration scores are taken only at seals.
- **One thing changes at a time.** A comparison is valid when everything except the bundle is identical: the cases, the scoring function version, the label-status version, the extractor model and its settings, and the number of repeats.
- **Compare cell by cell.** On the same cases, each cell is fixed, broken or unchanged between two bundles. The net is read against the noise floor, per field.
- **Two reference points.** Each bundle is compared with the previous one and with the Round 0 baseline.
- **Keep every raw output.** When the scoring function or the label status changes, code re-scores all past runs from the stored outputs. No re-run is needed and the history stays on one scale.
- **Name the label version.** The clean score's cell set changes as the audit improves, so every comparison states which label-status version it used.
- **A new extractor model is a new baseline.** Stored outputs cannot be reused; the bundle is re-run and the comparison restarts from there.
- **Record where each change came from.** The log marks each accepted change as playbook, trainer's own idea, or senior advice. That gives a success rate per source and shows senior involvement falling over time.

| Versioned item | Why |
| --- | --- |
| Bundle | It is the thing being compared |
| Scoring function | A scoring fix would otherwise look like a learning gain |
| Label status | The clean score depends on it |
| Case splits | Moving a case between splits invalidates history |
| Extractor model and settings | A model change shifts every score |
| Raw outputs per run | They make re-scoring possible |

Because validation is used as the gate every round, it slowly becomes training data. A locked test split with a use counter checks for that: if the test score falls below validation by more than the noise floor, a second validation set is added from new data, and the first stays unchanged for history.

## Lifecycle and health measures

The trainer is expected to move through three phases, and the log shows which one it is in.

| Phase | What the trainer does | What the log shows |
| --- | --- | --- |
| Apprentice | Asks the senior often; writes first field descriptions and a first procedure | Senior calls are high; most fixes come from senior advice |
| Practitioner | Fixes from extraction errors, improves its own tools, asks when tools or methods run out | Senior calls fall; the playbook grows |
| Expert | Solves known problems from the playbook; asks only about new ones | Most clusters are solved without the senior; predictions mostly come true |

**Signs it is learning**

- Errors fall each round, and the number of generic rules flattens.
- The share of clusters escalated to the senior falls.
- Attempts needed per fixed cluster fall.
- The trainer's prediction hit rate rises.
- Held-out fields, started with only the general heuristics, learn faster than the first fields did.

**Signs something is wrong**

- The rule count keeps growing while accuracy stalls.
- The same scenario is escalated twice.
- The log holds no failed experiments.
- The unsupported share grows round after round.
- The test score sits below validation by more than the noise floor.

Three guards apply along the way. The senior must not hand over finished solutions, or the trainer never learns. A playbook fix skips the senior but never the test. Early senior advice is itself a guess, and is logged and tested like any hypothesis.

## Risks and guards

The largest risk is building upward on an unmeasured base, and Round 0 exists to remove it. The others each have a guard.

| Risk | Guard | Where it lives |
| --- | --- | --- |
| The base is unmeasured: noise, fixes that never land, unfixable errors | Round 0 before any learning | Code |
| Labels are not clean | Label audit with support levels, raw and clean scores with coverage, a nonsense-label test, labels never edited | Code, agents |
| The trainer games the clean score by marking labels unsupported | Raw accuracy as the headline, coverage that must not fall, a blind check by the senior | Code, senior |
| A strong trainer writes for a weak extractor | Student profile, own-case test on tier 3, tools over prose | Code, trainer |
| The senior is treated as an authority | Its advice is logged and tested; its track record is kept | Code |
| The trainer does not notice it is stuck | It may ask at any time; code escalates after repeated failures | Code |
| Rules pile up | Notes first and a dream phase after, a length budget, memory kept separate | Trainer, code |
| Memory entries that validation never touches | Count how often each entry is used and correct; mark the rest unverified | Code |
| New suppliers or products | Hold out some keys; report seen-key and unseen-key accuracy separately | Code |
| Validation wears out | Locked test split with a use counter | Code |
| False lessons in the playbook | Proven only after several clusters in two fields; failures recorded; demotion | Code, senior |
| The trainer weakens its own method | Staging, repeated evidence, operator approval; the code skeleton is not editable | Human, code |
| "Trainer never extracts" is vague | Bundle check: no case identifiers, memory keys only from approved document-visible types, scores only from extraction runs | Code |
| Cost per round | Cache parsing; re-run only cases whose loaded items changed; diagnose a sample per cluster; adaptive repeats | Code |
| Too complex for operators | Each component must earn its place in a with-and-without test; operators have three actions: start, approve the queue, release | Code, human |
| The universal claim is unproven | Hold out 4 of the 16 fields; later run the unchanged core on a second dataset | Code |

## Decisions and what is still needed

Every design choice was settled in an audit round on 29 November. Four inputs are still needed before building.

### Decided by you

- Two loops. Only the extraction loop extracts; the trainer produces the bundle.
- Three model tiers: senior on the top tier, trainer on tier 2, extractor on tier 3.
- Checking and deterministic components are code; judgement stays with agents.
- The learner is limited to problems with sufficient training and validation data, with inputs and labels.
- Memorisation is acceptable while validation accuracy holds.
- The learning method is given up front.
- Senior, trainer and extractor all follow a scientific mindset with critical thinking.
- The trainer can consult a senior agent built on the Jane Street tutor skill and the grill-me skill.
- The trainer keeps past experiments as heuristics and asks the senior when its methods are exhausted.
- The learning round: per-case analysis, per-field merging, validation with repeats (three at sealed bundles), a ledger, and marking unsolvable cells dead.
- A scoring function exists from the start.
- The objective: a self-evolving knowledge base with graph, semantic and quantitative analysis.

### Agreed in discussion

- The senior is a mentor and reviewer; guardrails are code.
- The trainer may ask the senior at any time, and code adds a backstop after repeated failures.
- Per-case notes are raw material; rules are formed only in the dream phase.
- Changes to the trainer's own method are staged and approved.

### Confirmed in the audit round

- **Labels.** The target is the label as the majority convention; four support levels; the evidence bar; tested defaults; the nonsense-label test. Details are under Round 0.
- **No domain expert, labeller data or reference tables.** The operator approves method changes and releases.
- **Scores.** Clean accuracy per field decides each change. Raw accuracy is the headline at sealed bundles, and coverage must not fall.
- **Testing.** Targeted replay per change, full validation with three repeats at sealed bundles, frozen validation, "training-verified" status. Two repeats per change, with two more near the threshold.
- **Learning round.** One note per error cell, a dream phase per field, itemised edits, and the definition of best.
- **Procedure.** The generic two-level template, filled in a single call with no field groups.
- **Senior.** A fixed charter, its own records, the repeated-question response and a proactive duty.
- **Safety.** The shipped bundle changes only when beaten. The playbook is advisory until a with-and-without test proves it.
- **Data and build.** Splits of 240, 80 and 80; memory keys discovered in Round 0; extractor on tier 3 in version one; a plain Python skeleton with files and one embedded database; a fresh context per trainer step; a seeded playbook. Generated tools run in a sandbox with no network, and document text is treated as data.
- **Cost.** Round 0 plus three rounds funded first; a cap on senior calls; clusters ranked by expected gain per cost; a field stopped after two rounds with no accepted change; no accuracy target until Round 0 shows the ceiling.
- **Earlier proposals, now confirmed:** Round 0 and the student profile, keyed memory, the lesson envelope, the three knowledge base views, the journey brief, and the comparison rules.

**Added on 30 November.** The system also learns structure. Code measures interference between outputs, the playbook is seeded with general structural moves, and the bundle carries a plan the trainer may change by experiment. The single pass with all 16 fields is the starting plan and is listed in the assumption register as untested.

### Still needed

- [ ] Your existing bundle schema, to map the procedure template and memory onto it.
- [ ] The per-run results from the first attempt, if they exist.
- [ ] Whether newly labelled cases will keep arriving after launch.
- [ ] The Bedrock model for each tier.

## Build order and next steps

Build the measurement first and prove the smallest learning loop on one field before adding the senior, the playbook or the knowledge base views.

1. **Measurement.** Confirm the scoring function, store raw outputs for every run, and measure the noise floor and model gap.
2. **Label audit.** Classify every training cell, compute the ceiling, and run the nonsense-label test.
3. **One field, end to end.** Starter kit, diagnose, cluster, fix, own-case test, per-field gate. The goal is one gain that clearly beats the noise floor.
4. **All fields.** One output card per field, keyed memory, the cell status ledger.
5. **Senior and playbook.** The ladder, heuristics with counts, the mastery map, the structure review.
6. **Journey brief** and the operator's progress page.
7. **Knowledge base views.** Quantitative first, then graph, then semantic.
8. **Meta-learning test.** Learn on 12 fields and check whether the 4 held-out fields learn faster. Later, run the unchanged core on a second dataset.

Each component added after step 3 must earn its place in a with-and-without test.

**Immediate next step:** the per-run results from the first attempt, if they still exist. They are enough to measure the noise floor and the error mix, and to show which of the six hypotheses in Background holds.

## Sources

These works were drawn on during the discussion. Three pages were opened directly (marked); the rest were read as search excerpts, so check the paper before relying on a detail. None reports results on multi-document extraction with 16 fields.

| Work | What this plan takes from it |
| --- | --- |
| [Trace2Skill](https://arxiv.org/abs/2603.25158) | Analyse many runs together, then consolidate; avoid one narrow entry per lesson |
| [Agentic Context Engineering (ACE)](https://arxiv.org/html/2510.04618v3) | An itemised playbook with helped and harmed counts; no whole-context rewrites |
| [Meta-Harness](https://arxiv.org/abs/2603.28052) (opened) | An outer loop over harness code whose proposer reads full history from files |
| [GEPA](https://arxiv.org/abs/2507.19457v2) and [optimize\_anything](https://arxiv.org/html/2605.19633) | A pool of candidates instead of one lineage; a baseline to beat |
| [SkillEvolver](https://arxiv.org/html/2605.10500) | One meta-skill that writes and refines skills; a fresh-session auditor |
| [EvoSkill](https://arxiv.org/abs/2603.02766) | Skills built from failure analysis and kept only if held-out validation improves |
| [Skill-V](https://arxiv.org/pdf/2610.11781) | Re-verifying stored skills, not only adding new ones |
| [Evaporate](https://arxiv.org/abs/2304.09433) | Putting extraction work into synthesised functions |
| [Automated Design of Agentic Systems](https://arxiv.org/abs/2408.08435) | A meta agent that builds new agents from an archive of earlier ones |
| [MLE-bench](https://github.com/openai/mle-bench) | Evidence that general learners work across many problems, and that they still fail on a share of them |
| [Bedrock AgentCore optimization](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/optimization.html) (opened) | Versioned configuration bundles and A/B tests on your runtime; it rewrites prompts and tool descriptions only |
| [Jane Street socratic-tutor skill](https://github.com/janestreet/agent_skills/blob/master/socratic-tutor/SKILL.md) (opened) | Mastery levels, earned promotion, spaced review, final assessment |
| The grill-me skill by Matt Pocock | A bounded interview that stress-tests a plan before work starts |

Also reviewed and judged less close to this design: [Agent Lightning](https://github.com/microsoft/agent-lightning), [EvoAgentX](https://arxiv.org/abs/2507.03616v2) and [OpenEvolve](https://github.com/codelion/openevolve).
