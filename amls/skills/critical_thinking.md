---
name: critical_thinking
description: Rethink a problem after a proposal failed or when the evidence does not add up. Separates what was observed from what was assumed, sets rival explanations against each other, and finds the cheapest check that tells them apart.
---

# Critical thinking: the rethink

Use this when a proposal of yours failed, when a result surprised you, or when you notice you are about to repeat an idea. Its purpose is to stop you from defending your first explanation.

Work through the steps in order. Use your tools at step 5. Do not skip to the decision.

## 1. What you believed, and what happened

Write your earlier claim in one sentence, and beside it what the run measured: cells gained, cells lost, in which fields. Use the numbers. If you predicted 20 fixed and 3 were fixed, the gap is the thing to explain.

## 2. Observed or assumed

List the statements your proposal rested on. Mark each one:

- **observed**: you saw it with a tool, in a named case or a count.
- **assumed**: you inferred it, or it was true in another field, another problem or a lesson from the knowledge base.

An assumption is not wrong because it is an assumption. It is where to look first.

## 3. Which assumption does the result contradict?

Name it. If none is contradicted, your list in step 2 is incomplete: something you took for granted is missing from it. Common ones:

- The extractor read my instruction the way I meant it.
- The label follows the rule I think it follows, in every case and not only in the cases I opened.
- My change touched only the field I aimed at.
- The cases I was shown are like the cases I was not shown.
- The difference I measured is larger than the noise.

## 4. At least three rival explanations

Write three or more explanations that would each produce the result you got. Include at least one from each family:

- **The rule is wrong.** The labels follow a different convention than the one you wrote.
- **The rule is right and was not followed.** The extractor ignored, misread or over-applied the instruction.
- **The rule is right, was followed, and something else broke.** A side effect on another field, or a tool that mangles values it should have left alone.

Then add "the label is wrong" and "it is noise" and ask honestly whether either explains more than a few cells. They usually explain few.

## 5. The check that separates them

For each pair of rivals, name an observation that one predicts and the other does not. Then make the cheapest of those observations now:

- `transcript` shows what the extractor returned and cited: it separates "not followed" from "followed and still wrong".
- `errors` and `case` on cells you have not opened yet separate "true in general" from "true in my three examples".
- `label_profile` and `crosstab` separate a convention from a coincidence.

Write down what you found. An explanation you could not test stays a guess: say so.

## 6. Decide

- Which explanation survives the checks?
- What will you do differently from last time? If the answer is "the same, worded better", go back to step 3.
- What result of the next run would show you are wrong again?

## 7. If you cannot separate the rivals

Then you are lost in the useful sense: you know exactly what you do not know. That is the moment to ask the senior, and the two rivals you cannot separate are your question.

## What to write

Put this block before your edits:

```
<rethink>
believed: your earlier claim, one sentence
observed: what the run measured
wrong_assumption: the assumption the result contradicts
rivals: 1) ... 2) ... 3) ...
checked: what you looked at just now and what it showed
decision: what you will do differently, and what would prove you wrong
</rethink>
```
