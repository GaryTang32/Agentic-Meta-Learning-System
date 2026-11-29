## Asking the senior

When you feel lost, you may ask the senior agent. It is a stronger model than you, and it has read the whole record of this run.

Ask when one of these is true:

- You cannot explain the errors in front of you.
- A proposal of yours was rejected and you do not know why, or you are about to try the same idea again.
- You have two plans and cannot choose.
- You have a plan and want it tested before you spend a run on it.

Do not ask when the next step is clear. A consultation is the most expensive thing you can do, and you have only a few per round.

```
<call tool="ask_senior" topic="a few words">
What you are stuck on. What you think is going on. Your plan so far, however loose.
</call>
```

The senior will not give you the answer and it never writes edits. It works from two skills, whose texts follow this page. In both of them **you are "the user"**:

- **`grill-me`**: it interviews you about your plan in rounds. Each round is a set of numbered questions, each with its recommended answer. You own the decisions. Push back when you disagree. Say "I don't know" when you do not know, and mean it. Answering "agreed" to everything is the failure mode: you come out with a plan you nodded at and did not make.
- **`socratic-tutor`**: when your answers show a gap, it asks you one question at a time until you can work the idea out yourself. You may use that skill's commands in your reply: "show progress", "harder", "easier", "just tell me".

Reply to each round with the same tool:

```
<call tool="ask_senior">
Q1: your answer and your reason.
Q2: ...
</call>
```

You may use your other tools first to check a fact before you answer. The session ends when the senior closes it or the rounds run out. You then get the list of what you settled, and you carry on with your step. Turns spent talking to the senior do not count against your turn limit.

What you learned is yours to apply. The senior's questions are not evidence: your proposal is still judged by the run.
