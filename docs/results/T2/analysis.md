| Data seed | Arm | Rounds run | Validation against the truth, by round | Mean over rounds (primary) | Test, answerable cells | Test, all cells | Empty bundle | Wrong test labels reproduced | Checks | Proposals (accepted) | Consultations | Carried lessons opened | Cost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 106 | cold | 5 | 89.4% → 91.6% → 93.2% → 93.2% → 93.2% | 92.1% | 95.0% | 93.4% | 53.2% | 1 of 41 | 16 of 16 | 7 (6) | 4 | 0 of 0 | $7.16 |
| 106 | warm | 4 | 88.9% → 92.4% → 92.5% → 92.5% → 92.5% | 91.8% | 94.2% | 92.7% | 53.5% | 1 of 41 | 16 of 16 | 6 (5) | 4 | 0 of 11 | $5.79 |
| 107 | cold | 3 | 89.2% → 94.7% → 94.7% → 94.7% → 94.7% | 93.6% | 97.4% | 95.9% | 56.0% | 0 of 23 | 16 of 16 | 5 (4) | 3 | 0 of 0 | $4.58 |
| 107 | warm | 4 | 87.2% → 92.5% → 92.5% → 92.5% → 92.5% | 91.5% | 96.5% | 95.1% | 55.7% | 0 of 23 | 16 of 16 | 5 (4) | 3 | 0 of 11 | $4.61 |
| 108 | cold | 4 | 90.7% → 97.2% → 97.2% → 97.2% → 97.2% | 95.9% | 97.2% | 95.6% | 53.0% | 1 of 34 | 16 of 16 | 5 (4) | 2 | 0 of 0 | $4.46 |
| 108 | warm | 4 | 91.2% → 97.0% → 97.0% → 97.0% → 97.0% | 95.9% | 97.6% | 96.0% | 52.8% | 1 of 34 | 16 of 16 | 5 (4) | 3 | 0 of 11 | $5.18 |
| 109 | cold | 4 | 94.4% → 96.8% → 96.8% → 96.8% → 96.8% | 96.3% | 95.2% | 93.6% | 53.8% | 0 of 30 | 16 of 16 | 5 (3) | 2 | 0 of 0 | $4.01 |
| 109 | warm | 4 | 92.5% → 94.6% → 96.2% → 96.2% → 96.2% | 95.2% | 97.7% | 96.0% | 53.5% | 0 of 30 | 16 of 16 | 6 (4) | 3 | 0 of 11 | $4.66 |
| 110 | cold | 3 | 91.2% → 92.8% → 92.8% → 92.8% → 92.8% | 92.5% | 95.4% | 93.1% | 51.0% | 0 of 27 | 16 of 16 | 4 (3) | 1 | 0 of 0 | $3.07 |
| 110 | warm | 3 | 87.5% → 95.1% → 95.1% → 95.1% → 95.1% | 93.5% | 96.7% | 94.0% | 51.4% | 0 of 27 | 16 of 16 | 3 (3) | 0 | 0 of 11 | $3.23 |

{
 "S1 learns from zero": {
  "met_in": 5,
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
  "marked": 24,
  "truly_wrong": 24,
  "pass": true
 }
}

Transfer: 5 pairs, differences (warm minus cold) [-0.0034, -0.0212, -0.0005, -0.0115, 0.0107], mean -0.0052, 1 positive, one-sided p = 0.875 (smallest possible 0.0312). Verdict by the registered rule: evidence against.
