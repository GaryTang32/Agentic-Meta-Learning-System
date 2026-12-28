| Data seed | Arm | Rounds run | Validation against the truth, by round | Mean over rounds (primary) | Test, answerable cells | Test, all cells | Empty bundle | Wrong test labels reproduced | Checks | Proposals (accepted) | Consultations | Carried lessons opened | Cost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 111 | cold | 6 | 84.0% → 94.0% → 94.0% → 94.0% → 94.0% | 92.0% | 95.6% | 94.0% | 52.8% | 0 of 30 | 16 of 16 | 9 (3) | 9 | 0 of 0 | $6.35 |
| 111 | warm | 8 | 73.6% → 73.6% → 88.3% → 92.2% → 92.2% | 84.0% | 95.8% | 94.2% | 53.3% | 0 of 30 | 16 of 16 | 12 (7) | 14 | 4 of 9 | $9.09 |
| 112 | cold | 5 | 90.6% → 91.5% → 94.9% → 94.9% → 94.9% | 93.3% | 97.2% | 95.8% | 52.9% | 1 of 32 | 16 of 16 | 8 (6) | 9 | 0 of 0 | $8.01 |
| 112 | warm | 4 | 92.3% → 93.7% → 93.7% → 93.7% → 93.7% | 93.4% | 96.1% | 94.5% | 53.0% | 1 of 32 | 16 of 16 | 5 (3) | 7 | 3 of 9 | $5.40 |
| 113 | cold | 2 | 93.5% → 93.5% → 93.5% → 93.5% → 93.5% | 93.5% | 93.0% | 91.5% | 52.5% | 0 of 31 | 16 of 16 | 3 (2) | 4 | 0 of 0 | $2.21 |
| 113 | warm | 3 | 95.2% → 95.2% → 95.2% → 95.2% → 95.2% | 95.2% | 94.7% | 93.1% | 52.3% | 2 of 31 | 16 of 16 | 4 (2) | 3 | 0 of 9 | $2.71 |
| 114 | cold | 3 | 82.5% → 87.9% → 87.9% → 87.9% → 87.9% | 86.8% | 88.0% | 87.5% | 52.9% | 0 of 36 | 16 of 16 | 3 (3) | 2 | 0 of 0 | $2.72 |
| 114 | warm | 4 | 94.2% → 97.7% → 97.8% → 97.8% → 97.8% | 97.0% | 98.0% | 97.4% | 53.1% | 0 of 36 | 15 of 16 | 6 (5) | 7 | 1 of 9 | $6.67 |
| 115 | cold | 6 | 73.4% → 89.5% → 91.7% → 91.7% → 91.7% | 87.6% | 95.9% | 94.3% | 52.8% | 0 of 31 | 16 of 16 | 10 (5) | 10 | 0 of 0 | $7.16 |
| 115 | warm | 3 | 94.1% → 94.1% → 95.2% → 95.2% → 95.2% | 94.8% | 98.9% | 97.2% | 52.5% | 0 of 31 | 16 of 16 | 5 (3) | 7 | 1 of 9 | $6.09 |

{
 "S1 learns from zero": {
  "met_in": 4,
  "of": 5,
  "needed": 4,
  "pass": true
 },
 "S2 does not fit wrong labels": {
  "met_in": 5,
  "of": 5,
  "needed": 5,
  "pass": true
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

Transfer: 5 pairs, differences (warm minus cold) [-0.0801, 0.0009, 0.0167, 0.1023, 0.0715], mean +0.0223, 4 positive, one-sided p = 0.2188 (smallest possible 0.0312). Verdict by the registered rule: not shown at this sample size.
