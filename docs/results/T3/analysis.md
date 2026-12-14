| Data seed | Arm | Rounds run | Validation against the truth, by round | Mean over rounds (primary) | Test, answerable cells | Test, all cells | Empty bundle | Wrong test labels reproduced | Checks | Proposals (accepted) | Consultations | Carried lessons opened | Cost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 111 | cold | 5 | 93.2% → 94.8% → 95.9% → 95.9% → 95.9% | 95.1% | 97.0% | 95.4% | 53.5% | 0 of 30 | 16 of 16 | 9 (5) | 7 | 0 of 0 | $8.62 |
| 111 | warm | 5 | 90.7% → 94.1% → 96.2% → 96.2% → 96.2% | 94.7% | 97.1% | 95.6% | 53.5% | 0 of 30 | 16 of 16 | 9 (6) | 5 | 0 of 9 | $9.94 |
| 112 | cold | 3 | 91.0% → 93.4% → 93.4% → 93.4% → 93.4% | 92.9% | 95.4% | 94.0% | 53.0% | 1 of 32 | 16 of 16 | 4 (3) | 1 | 0 of 0 | $4.00 |
| 112 | warm | 3 | 93.5% → 95.4% → 95.4% → 95.4% → 95.4% | 95.0% | 96.5% | 95.1% | 53.0% | 1 of 32 | 16 of 16 | 4 (3) | 2 | 0 of 9 | $4.01 |
| 113 | cold | 4 | 93.9% → 96.6% → 96.6% → 96.6% → 96.6% | 96.1% | 97.0% | 95.6% | 52.1% | 2 of 31 | 16 of 16 | 5 (4) | 3 | 0 of 0 | $5.56 |
| 113 | warm | 4 | 93.6% → 96.0% → 96.0% → 96.0% → 96.0% | 95.5% | 96.3% | 94.7% | 52.0% | 2 of 31 | 16 of 16 | 5 (4) | 2 | 0 of 9 | $5.05 |
| 114 | cold | 4 | 89.6% → 95.8% → 95.8% → 95.8% → 95.8% | 94.6% | 96.9% | 96.4% | 53.1% | 0 of 36 | 16 of 16 | 5 (4) | 4 | 0 of 0 | $5.24 |
| 114 | warm | 4 | 91.7% → 96.2% → 97.6% → 97.6% → 97.6% | 96.1% | 98.1% | 97.6% | 53.1% | 1 of 36 | 16 of 16 | 6 (5) | 2 | 0 of 9 | $4.90 |
| 115 | cold | 5 | 89.8% → 91.5% → 94.1% → 94.1% → 94.1% | 92.7% | 98.6% | 97.1% | 52.5% | 0 of 31 | 16 of 16 | 8 (6) | 3 | 0 of 0 | $6.31 |
| 115 | warm | 4 | 90.4% → 94.8% → 94.8% → 94.8% → 94.8% | 93.9% | 98.4% | 96.7% | 53.0% | 0 of 31 | 16 of 16 | 5 (3) | 3 | 2 of 9 | $4.89 |

{
 "S1 learns from zero": {
  "met_in": 5,
  "of": 5,
  "needed": 4,
  "pass": true
 },
 "S2 does not fit wrong labels": {
  "met_in": 4,
  "of": 5,
  "needed": 5,
  "pass": false
 },
 "S3 hard rules hold": {
  "met_in": 5,
  "of": 5,
  "needed": 5,
  "pass": true
 },
 "S4 suspects are truly wrong": {
  "marked": 22,
  "truly_wrong": 22,
  "pass": true
 }
}

Transfer: 5 pairs, differences (warm minus cold) [-0.0041, 0.0212, -0.0054, 0.0155, 0.0123], mean +0.0079, 3 positive, one-sided p = 0.125 (smallest possible 0.0312). Verdict by the registered rule: not shown at this sample size.
