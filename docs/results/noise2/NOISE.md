# The same problem at rising noise

Built by `amls noise` from the workspace records and the sealed truth file, which no agent reads.

| Run | Labels that are wrong | Empty bundle vs labels | Shipped vs labels, of its ceiling | Shipped vs truth, of its ceiling | Shipped vs truth on cells with nothing planted | Wrong training labels the bundle reproduces | Wrong test labels it reproduces | Cells set aside by code | Suspects that are truly wrong | Proposals | Cost |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| N2-low | 2.8% | 45.1% | 90.8% of 94.2% | 93.6% of 96.9% | 96.2% | 0 of 19 | 0 of 10 | 50 (56% are planted) | 1 of 1 | 5 | $1.73 |
| N2-medium | 8.3% | 41.9% | 84.1% of 87.2% | 92.0% of 95.3% | 95.8% | 0 of 61 | 0 of 29 | 87 (75% are planted) | 9 of 9 | 12 | $3.98 |
| N2-high | 14.9% | 40.7% | 76.3% of 80.8% | 88.8% of 94.2% | 94.4% | 0 of 103 | 0 of 48 | 72 (88% are planted) | 16 of 16 | 10 | $4.34 |

![Accuracy by noise level](noise.png)

- **Ceiling against the labels**: the share of test cells whose label is right and can be reached from the documents. A bundle that scores above it is reproducing wrong labels.
- **Ceiling against the truth**: the share of test cells that some document can answer. The rest are values printed nowhere, keys never seen in training, and cases whose invoice is missing.

## By planted scenario: accuracy against the truth on the test split

| Scenario | N2-low | N2-medium | N2-high |
| --- | --- | --- | --- |
| alias | 100% of 6 | 79% of 14 | 100% of 14 |
| conflict | - | 83% of 6 | 75% of 8 |
| corrected | 97% of 42 | 97% of 42 | 98% of 42 |
| keyed | 50% of 6 | 33% of 6 | 50% of 6 |
| label corrupt | 100% of 10 | 99% of 27 | 93% of 46 |
| label systematic | - | 100% of 2 | 100% of 2 |
| locale | 96% of 87 | 96% of 84 | 96% of 83 |
| missing_doc | 83% of 6 | 100% of 12 | 98% of 18 |
| ocr | 56% of 3 | 100% of 3 | 89% of 9 |
| void | 100% of 30 | 100% of 30 | 94% of 38 |

