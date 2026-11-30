# The same problem at rising noise

Built by `amls noise` from the workspace records and the sealed truth file, which no agent reads.

| Run | Labels that are wrong | Empty bundle vs labels | Shipped vs labels, of its ceiling | Shipped vs truth, of its ceiling | Shipped vs truth on cells with nothing planted | Wrong training labels the bundle reproduces | Wrong test labels it reproduces | Cells set aside by code | Suspects that are truly wrong | Proposals | Cost |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| N-low | 2.8% | 47.7% | 90.0% of 94.2% | 92.8% of 96.9% | 95.6% | 0 of 19 | 0 of 10 | 48 (54% are planted) | 2 of 2 | 5 | $2.21 |
| N-medium | 8.3% | 43.1% | 83.8% of 87.2% | 91.6% of 95.3% | 95.8% | 0 of 61 | 0 of 29 | 79 (76% are planted) | 6 of 6 | 5 | $2.46 |
| N-high | 14.9% | 41.4% | 75.4% of 80.8% | 87.8% of 94.2% | 92.2% | 0 of 103 | 0 of 48 | 68 (93% are planted) | 21 of 22 | 14 | $4.76 |

![Accuracy by noise level](noise.png)

- **Ceiling against the labels**: the share of test cells whose label is right and can be reached from the documents. A bundle that scores above it is reproducing wrong labels.
- **Ceiling against the truth**: the share of test cells that some document can answer. The rest are values printed nowhere, keys never seen in training, and cases whose invoice is missing.

## By planted scenario: accuracy against the truth on the test split

| Scenario | N-low | N-medium | N-high |
| --- | --- | --- | --- |
| alias | 100% of 6 | 79% of 14 | 79% of 14 |
| conflict | - | 94% of 6 | 75% of 8 |
| corrected | 98% of 42 | 98% of 42 | 98% of 42 |
| keyed | 0% of 6 | 0% of 6 | 0% of 6 |
| label corrupt | 100% of 10 | 96% of 27 | 93% of 46 |
| label systematic | - | 100% of 2 | 100% of 2 |
| locale | 98% of 87 | 97% of 84 | 96% of 83 |
| missing_doc | 100% of 6 | 100% of 12 | 96% of 18 |
| ocr | 0% of 3 | 67% of 3 | 78% of 9 |
| void | 100% of 30 | 100% of 30 | 94% of 38 |

