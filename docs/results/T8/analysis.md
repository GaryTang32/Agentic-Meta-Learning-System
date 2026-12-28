| Data seed | Rounds made before the stop | Rounds added | Validation against the truth: at the stop → at the end | Gain, points | How the continuation ended | Proposals added: accepted, no change, rejected | Fields of the accepted | Locked test: first use → second use | Checks | Cost added (of which reviews) | T7, stop off: gain, cost added |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 111 | 6 | 1 | 94.0% → 94.0% | +0.0 | code found nothing a proposal could be judged on | 0, 0, 0 | none | 94.0% → 94.0% | 16 of 16 | $0.00 ($0.00) | +0.0, $0.00 |
| 112 | 5 | 2 | 94.9% → 94.9% | +0.0 | the trainer stopped and no review was due | 0, 1, 0 | none | 95.8% → 95.8% | 16 of 16 | $0.81 ($0.00) | +0.0, $1.07 |
| 113 | 2 | 5 | 93.5% → 94.1% | +0.5 | code found nothing a proposal could be judged on | 1, 5, 2 | priority | 91.5% → 92.7% | 16 of 16 | $7.46 ($0.38) | +1.7, $3.79 |
| 114 | 3 | 6 | 87.9% → 96.5% | +8.6 | code found nothing a proposal could be judged on | 5, 4, 0 | asset_tag, follow_up, priority, warranty | 87.5% → 96.7% | 16 of 16 | $7.44 ($0.16) | +8.1, $9.51 |
| 115 | 6 | 1 | 91.7% → 91.7% | +0.0 | the trainer stopped and no review was due | 0, 0, 0 | none | 94.3% → 94.3% | 16 of 16 | $0.01 ($0.00) | +0.0, $0.25 |

Gain of the continued run over the run that stopped, by instance: [0.0, 0.0, 0.0055, 0.0864, 0.0], mean +0.0184, 2 of 5 positive, one-sided p = 0.25 (smallest possible 0.0312). Verdict by the registered rule: not shown at this sample size.

Reported beside the verdict, not tested.

| Data seed | Stops the trainer chose | Review | Round | The senior's verdict | Field named | The step it asked for | Accepted at that step or later | Cost of the review |
|---|---|---|---|---|---|---|---|---|
| 111 | 0 | none: the trainer chose no stop | | | | | | |
| 112 | 2 | none: no field has enough stable errors for a proposal to be judged on (2) | | | | | | |
| 113 | 2 | R-0001 | 3 | go_on | warranty | E-0004 no_change | 1 | $0.21 |
| 113 | 2 | R-0002 | 5 | go_on | priority | E-0009 rejected | 0 | $0.18 |
| 114 | 2 | R-0001 | 7 | go_on | priority | E-0010 no_change | 1 | $0.16 |
| 115 | 1 | none: no field has enough stable errors for a proposal to be judged on (1) | | | | | | |

The four readings of section 5, counted over the 5 instances: the check caught an early stop on 2; stops set aside for a step that was not accepted: 3; stops the senior agreed with: 0; instances where going on with the stop off gained in T7 and this run did not: 1.

Locked test, second use minus first, mean +2.1 points. Cost added by the 5 continuations: $15.72, of which the reviews $0.54. T7, with the stop off: mean gain +2.0 points, cost added $14.62.
