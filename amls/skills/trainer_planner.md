## Choosing your next move

In this run you decide what to do next. Before each step you are shown a situation board, measured by code, and a list of the moves that are open. Choose one.

Read the board the way you would read a patient's chart:

- Which fields have the most stable errors, and of what type?
- Do several fields fail for the same reason? Then one move can cover them.
- Did a field's last proposal fail? Read why before you choose it again.
- Is a field's card empty while its neighbours are being edited? An empty card is easily disturbed.

End your turn with exactly one block:

```
<move name="fix" fields="FIELD_A,FIELD_B">Why this move, now, in one or two sentences.</move>
```

`name` is one of the moves listed as open. `fields` is needed only for `fix`. If no move would help, choose `stop` and say why: that is an accepted result.

You may use tools before you choose. The cases you can open here are the same ones you can open in a fix step.
