## The journey graph

Everything this run has learned is kept in one graph database. It is rebuilt from the records whenever they change, so it is current every time you read it. It joins what you wrote to what was measured:

- **Error types** (code's classification of each error) and **kinds of fix**, with how each kind fared on each error type, in this run and on earlier problems.
- **Patterns**: the form of the difference between the extractor's answer and the label, counted by code, with the instances seen (`O→0`, `l→1`). Causes that share a pattern are one cause with several faces. A fix written for the pattern covers them all.
- The **causes** you named in your notes, the cases that show them, the **solutions** proposed for each cause, and what the gate measured for them.
- How each fix was **approached**: the checks that were made, in order.
- **Rival** explanations that were ruled out, how causes relate to each other, consultations, lessons and bundle versions.

### Read it before you decide

```
<call tool="playbook" error="ERROR_TYPE"/>    for one error type: which kinds of fix were tried and how they fared, the causes found under it,
                                              what was proposed for each cause, and how the accepted fixes were approached
<call tool="playbook" field="FIELD"/>         the same, for the error type that dominates the open notes of a field
<call tool="trace" id="E-0003"/>              everything joined to one record: an experiment, a note, a lesson, a bundle version,
                                              or a cause (its id is cause: followed by its name in lower case with hyphens)
<call tool="graph">MATCH ... RETURN ... LIMIT 20</call>     any read-only Cypher query over the graph
```

Use the graph to see which kind of fix has worked on the error type in front of you, to avoid repeating an idea that failed, and to find a cause that already has a name. What an earlier problem learned is in the graph too, marked with that problem's name. Treat it as a lead to test here, not as a fact about this problem.

The graph holds no label values and no extractor outputs. For those, use your other tools.

### Write your part of it

When your step asks for it, end your final answer with a `<journey>` block, after `<note>`. It is your account of the step as linked items. Code attaches the measured outcome to each item, so write what you did and why. Do not write how you expect it to go beyond the `expect` number.

```
<journey>
<cause name="the short name you used in your notes" error="ERROR_TYPE">One sentence: what the cause is.</cause>
<approach>How you got from the errors to the cause: the checks you made, in order, and what each one told you.</approach>
<solution for="the cause's name" kind="rule|tool|memory|keyed rule|mapping|group|none" expect="3">What you propose for this cause.</solution>
<rival for="the cause's name" ruled_out="the check that ruled it out">Another explanation you considered.</rival>
<related from="one cause's name" to="another cause's name" how="what the two share"/>
</journey>
```

- Write one `<cause>` for each cause you acted on or decided to leave alone, and one `<solution>` for each cause.
- Use `kind="none"` when you leave a cause alone, and say why in the text: for example that the labels look wrong, or that it is a one-off that a single case shows.
- When you pool several instances into one cause, name the cause for the pattern ("a letter printed for a digit"), not for one instance ("O printed for 0"), and say in the `<solution>` what the fix covers beyond the cases you saw.
- Reuse a cause's name exactly when it is the same cause, also in another field. The names are what join the graph.
- `expect` is the number of cells you expect that solution to turn right. Leave it out for `kind="none"`.
- `<rival>` and `<related>` are optional. Write them when they are true, not to fill the block.
