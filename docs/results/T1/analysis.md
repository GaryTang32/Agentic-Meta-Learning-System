| Data seed | Arm | Rounds run | Validation against the truth, by round | Mean over rounds (primary) | Test, answerable cells | Test, all cells | Empty bundle | Wrong test labels reproduced | Checks | Proposals (accepted) | Consultations | Carried lessons opened | Cost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 101 | cold | 5 | 88.0% → 94.6% → 96.0% → 96.7% → 96.7% | 94.4% | 97.1% | 95.7% | 53.6% | 2 of 40 | 16 of 16 | 9 (6) | 7 | 0 of 0 | $7.33 |
| 101 | warm | 5 | 87.4% → 94.6% → 96.5% → 96.5% → 96.5% | 94.3% | 97.1% | 95.7% | 54.0% | 2 of 40 | 15 of 16 | 9 (6) | 5 | 0 of 11 | $8.17 |
| 102 | cold | 5 | 85.7% → 88.0% → 88.0% → 89.9% → 89.9% | 88.3% | 93.1% | 90.6% | 52.8% | 0 of 31 | 15 of 16 | 8 (4) | 6 | 0 of 0 | $8.03 |
| 102 | warm | 4 | 85.4% → 94.7% → 95.9% → 95.9% → 95.9% | 93.5% | 98.4% | 95.9% | 52.7% | 0 of 31 | 16 of 16 | 6 (5) | 3 | 0 of 11 | $9.17 |
| 103 | cold | 4 | 88.2% → 93.0% → 93.0% → 93.0% → 93.0% | 92.0% | 95.9% | 95.4% | 53.0% | 2 of 31 | 16 of 16 | 5 (4) | 1 | 0 of 0 | $4.19 |
| 103 | warm | 5 | 89.0% → 93.0% → 93.0% → 93.8% → 93.8% | 92.5% | 97.6% | 97.1% | 52.8% | 1 of 31 | 16 of 16 | 8 (5) | 4 | 0 of 11 | $7.13 |
| 104 | cold | 4 | 88.5% → 94.2% → 94.2% → 94.2% → 94.2% | 93.1% | 97.8% | 95.4% | 50.4% | 1 of 32 | 16 of 16 | 5 (3) | 3 | 0 of 0 | $4.20 |
| 104 | warm | 4 | 89.5% → 93.7% → 94.1% → 94.1% → 94.1% | 93.1% | 97.4% | 95.1% | 50.1% | 1 of 32 | 16 of 16 | 6 (5) | 2 | 0 of 11 | $5.56 |
| 105 | cold | 4 | 82.6% → 86.0% → 86.0% → 86.0% → 86.0% | 85.3% | 89.6% | 87.7% | 52.7% | 0 of 35 | 16 of 16 | 5 (4) | 5 | 0 of 0 | $5.23 |
| 105 | warm | 5 | 83.5% → 87.7% → 87.7% → 87.7% → 87.7% | 86.9% | 91.7% | 89.6% | 52.6% | 0 of 35 | 16 of 16 | 6 (4) | 5 | 0 of 11 | $6.19 |

{
 "S1 learns from zero": {
  "met_in": 4,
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
  "met_in": 4,
  "of": 5,
  "needed": 5,
  "pass": false
 },
 "S4 suspects are truly wrong": {
  "marked": 21,
  "truly_wrong": 19,
  "pass": true
 }
}

Transfer: 5 pairs, differences (warm minus cold) [-0.0012, 0.0521, 0.0053, 0.0006, 0.0155], mean +0.0145, 4 positive, one-sided p = 0.0938 (smallest possible 0.0312). Verdict by the registered rule: not shown at this sample size.
