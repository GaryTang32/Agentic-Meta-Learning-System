| Data seed | Rounds run of 10 | How the run ended | Last round with an accepted proposal | Proposals: accepted, no change, rejected, other | Proposals after the last accepted one | Moves (overruled by code) | Consultations | Final validation, Haiku / Sonnet | Locked test, Haiku / Sonnet | Calls | Cost: extractor, trainer, senior | Resumed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 111 | 6 | code: the trainer asked for fix, and code stopped (warranty is closed: its open errors are diagnosed and fewer than two could carry a fix) | 2 | 3, 5, 1, 0 | 5 | 12 (4) | 9 | 94.0% / 95.9% | 94.0% / 95.4% | 1,793 | $2.09, $0.33, $3.93 | no |
| 112 | 5 | the trainer chose to stop | 3 | 6, 1, 1, 0 | 2 | 10 (1) | 9 | 94.9% / 93.4% | 95.8% / 94.0% | 1,900 | $2.45, $0.34, $5.22 | no |
| 113 | 2 | the trainer chose to stop | 1 | 2, 0, 1, 0 | 1 | 6 (1) | 4 | 93.5% / 96.6% | 91.5% / 95.6% | 907 | $1.12, $0.16, $0.94 | yes |
| 114 | 3 | the trainer chose to stop | 2 | 3, 0, 0, 0 | 0 | 6 (1) | 2 | 87.9% / 95.8% | 87.5% / 96.4% | 986 | $1.21, $0.12, $1.40 | yes |
| 115 | 6 | the trainer chose to stop | 3 | 5, 4, 1, 0 | 4 | 12 (1) | 10 | 91.7% / 94.1% | 94.3% / 97.1% | 1,654 | $2.10, $0.33, $4.73 | no |

Five runs: 7,240 model calls, $26.45 (extractor $8.97, trainer $1.28, senior $16.22). The five stored Sonnet runs cost $29.73.

Proposals: 33, of which 19 accepted, 10 with no edit that changed anything, 4 rejected. 12 were made after the run's last accepted one. Consultations: 34. Moves: 46, of which code overruled 8.

Runs that ended before round 6: 3 of 5. Most rounds any run made: 6. Runs whose last accepted proposal came by round 5: 5 of 5.

Final validation against the truth, mean: Haiku 92.4%, Sonnet 95.2%; Haiku lower in 4 of 5. Locked test, mean: Haiku 92.6%, Sonnet 95.7%; Haiku lower in 4 of 5.

Labels both agents marked as wrong: 22, of which 22 are wrong in the sealed truth. Wrong test labels reproduced by the shipped bundle, by run: [0, 1, 0, 0, 0].

Fields on which the two shipped bundles are 10 points or more apart on the locked test, against the labels (Haiku trainer / Sonnet trainer):

- 111: `asset_tag` 70.0% / 93.3%
- 112: `asset_tag` 90.0% / 66.7%, `priority` 86.7% / 73.3%
- 113: `asset_tag` 60.0% / 83.3%, `priority` 57.8% / 93.3%, `warranty` 60.0% / 73.3%
- 114: `asset_tag` 70.0% / 86.7%, `follow_up` 74.4% / 96.7%, `priority` 0.0% / 71.1%, `warranty` 56.7% / 90.0%
- 115: `warranty` 71.1% / 86.7%

In all: 9 fields where the Haiku trainer's bundle is lower, 2 where it is higher.
