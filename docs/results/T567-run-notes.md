# Notes kept while the runs of T5, T6 and T7 were made

These notes are written during the runs, before any registered analysis. They list what did not go as the
registrations ([T5](../prereg/T5.md), [T6](../prereg/T6.md), [T7](../prereg/T7.md)) describe. The outcome sections
of the three registrations repeat them.

## Interruptions

| When (UTC) | What happened | Runs that were inside a round |
|---|---|---|
| 16 Dec 12:36 | The subscription's 5-hour usage limit stopped all three lanes. Nothing restarted them until 18 Dec 04:08, about 40 hours later. | `T5-111-warm` (round 5), `T6-111-nosenior` (round 5), `T5-link-108` (round 3) |
| 18 Dec 06:08 | The shell's two-hour limit stopped the job. The machine was then off until 28 Dec 08:07, about ten days. | `T5-111-store` (round 3), `T6-114-nosenior` (round 2) |
| 28 Dec 08:14 | I stopped two lanes by hand, a few minutes after their restart, to move them to the driver that has the check described below. They restarted at once. | `T5-111-store` (round 3), `T6-114-nosenior` (round 2) |
| 28 Dec, about 10:09 | The shell's two-hour limit stopped one lane. It restarted at 10:11. | `T5-115-warm` (round 3) |
| 28 Dec, about 10:15 | The shell's two-hour limit stopped another lane, while `T6-115-nosenior` was taking its locked test. Its rounds had ended in round 6, when the trainer chose to stop. The driver's check saw this and took only the locked test, with no new round. | none |
| 28 Dec, about 11:57 | The shell's two-hour limit stopped the lane of the store runs, a few minutes after `T5-114-store` had started. It restarted at 11:59. | `T5-114-store` (round 0, the baseline) |

Each of these runs continued from its records inside the round it was in. The records show every restart as an
event `run_resumed`.

## One run was given the start of a round it should not have had

`runs/T5-113-warm` had ended its rounds on 18 Dec: in round 3 the trainer chose to stop and no proposal was made, so
the code ended the rounds loop. The run was cut off a few minutes later, while it was taking its locked test.

On 28 Dec the driver restarted it as if it had been cut off inside a round, and the run began a round 4. This is a
defect of the driver, not of the system: `scripts/run_one.sh` reads only the round counter and cannot tell an ended
run from an interrupted one.

- I stopped the run by hand two minutes later, at 08:09.
- In those two minutes it made 13 model calls (`L-0770` to `L-0782`, about $0.04): one planning move, one notes call,
  one fix draft and six trial extractions. No proposal reached the gate, no experiment was recorded and no bundle was
  made. The working and shipped bundle stayed `v002`, the bundle the run had stopped with.
- I then took only the locked test (`amls test`), which completed the test use that had been counted on 18 Dec. It
  ran on `v002`.
- The records are left as they are. They show the `run_resumed` event, the start of round 4 and the 13 calls, and the
  round counter of the workspace says round 4 is open. `amls verify` passes 16 of 16.

The scores of rounds 1 to 3 and the tested bundle are what they would have been without the restart. The registered
measure of T5 uses rounds 1 to 5 of the sealed validation scores; round 4 has no sealed score, as in any run that
ended in round 3.

No other run was restarted after its rounds had ended: I checked every `run_resumed` event of every run of T4 to T7.
From 28 Dec 08:11 (the lane of `T5-113-warm`) and 08:15 (the other two lanes) the driver checks for an ended run before it restarts one and then takes only the locked test.
`scripts/` is frozen, so the check is in the driver outside the repository, not in `run_one.sh`.

## A run that reached its spending cap

`runs/T5-111-store` reached its cap of $10 on 28 Dec 09:13, inside round 6 (senior $6.76, extractor $2.74, trainer
$0.50; 2,296 model calls). Rounds 1 to 5 are sealed. The registration says "A run that reaches its budget cap is
analysed as it stands", so the run ends there. It has no locked test, because the test is paid from the same cap.
`amls verify` passes 16 of 16. The cap was not raised.

The driver waited for a locked test and so held the lane of the store runs from 09:13 to 09:58. From then it takes
a run stopped by its cap as finished, commits it as it stands and goes on.

## The order of the store runs

The store runs were to be made one after another in one lane. When the lane of the runs without the senior had
finished, on 28 Dec 10:53, I used it to start `T5-115-store` while `T5-112-store` was still running, so the store
runs are not made in the order of their seeds. The runs do not read each other.

## What was seen before the analysis

While checking progress I saw the last lines of the run logs: round lines with the training and validation scores
against the labels, the version of the shipped bundle, and for `T5-113-warm` the locked test score. I did not run any
analysis script on a test before all of its runs were in.
