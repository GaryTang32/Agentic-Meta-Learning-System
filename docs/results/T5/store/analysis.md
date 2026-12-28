| Data seed | Arm | Rounds run | Validation against the truth, by round | Mean over rounds (primary) | Test, answerable cells | Test, all cells | Empty bundle | Wrong test labels reproduced | Checks | Proposals (accepted) | Consultations | Carried lessons opened | Cost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 111 | cold | 6 | 84.0% → 94.0% → 94.0% → 94.0% → 94.0% | 92.0% | 95.6% | 94.0% | 52.8% | 0 of 30 | 16 of 16 | 9 (3) | 9 | 0 of 0 | $6.35 |
| 111 | warm | 5 | 68.4% → 78.8% → 85.9% → 89.4% → 94.1% | 83.3% | - | - | - | 0 of 30 | 16 of 16 | 11 (9) | 14 | 0 of 29 | $10.01 |
| 112 | cold | 5 | 90.6% → 91.5% → 94.9% → 94.9% → 94.9% | 93.3% | 97.2% | 95.8% | 52.9% | 1 of 32 | 16 of 16 | 8 (6) | 9 | 0 of 0 | $8.01 |
| 112 | warm | 4 | 80.4% → 91.4% → 93.8% → 93.8% → 93.8% | 90.6% | 96.1% | 94.9% | 53.0% | 1 of 32 | 16 of 16 | 6 (4) | 6 | 0 of 29 | $6.08 |
| 113 | cold | 2 | 93.5% → 93.5% → 93.5% → 93.5% → 93.5% | 93.5% | 93.0% | 91.5% | 52.5% | 0 of 31 | 16 of 16 | 3 (2) | 4 | 0 of 0 | $2.21 |
| 113 | warm | 4 | 93.5% → 96.5% → 96.5% → 96.5% → 96.5% | 95.9% | 96.9% | 95.4% | 51.9% | 2 of 31 | 16 of 16 | 5 (4) | 5 | 0 of 29 | $5.37 |
| 114 | cold | 3 | 82.5% → 87.9% → 87.9% → 87.9% → 87.9% | 86.8% | 88.0% | 87.5% | 52.9% | 0 of 36 | 16 of 16 | 3 (3) | 2 | 0 of 0 | $2.72 |
| 114 | warm | 5 | 79.3% → 92.1% → 93.8% → 94.8% → 94.8% | 91.0% | 95.2% | 94.7% | 53.0% | 0 of 36 | 16 of 16 | 8 (7) | 6 | 4 of 29 | $6.96 |
| 115 | cold | 6 | 73.4% → 89.5% → 91.7% → 91.7% → 91.7% | 87.6% | 95.9% | 94.3% | 52.8% | 0 of 31 | 16 of 16 | 10 (5) | 10 | 0 of 0 | $7.16 |
| 115 | warm | 7 | 87.0% → 88.9% → 94.1% → 94.4% → 94.4% | 91.8% | 97.3% | 95.7% | 52.7% | 0 of 31 | 16 of 16 | 12 (7) | 10 | 0 of 29 | $9.91 |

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

Transfer: 5 pairs, differences (warm minus cold) [-0.0869, -0.0271, 0.0242, 0.0417, 0.0413], mean -0.0014, 3 positive, one-sided p = 0.5625 (smallest possible 0.0312). Verdict by the registered rule: not shown at this sample size.
