# Runs side by side

Problem `shipments`. Built by `amls compare` from the workspace records.

| Run | Trainer | Flow | Knowledge base | Seed | Validation raw by round | Gain of the first step (cells) | Proposals accepted | Rejected by gate | Rejected by lint or empty | Repairs accepted | Asked the senior | Fields fixed on first try | Lessons cited | Locked test | Cost |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B-off-1 | sonnet | classic (from config.json) | off | 1 | 51.3% → 91.7% → 93.0% → 93.0% | 195.0 | 5 of 5 | 0 | 0 | 1 of 1 | 0 | 3 of 3 | 0 | 93.0% | $1.57 |
| B-on-1 | sonnet | classic (from config.json) | on | 1 | 51.4% → 92.9% → 92.9% | 182.0 | 4 of 4 | 0 | 0 | 0 of 0 | 0 | 3 of 3 | 2 | 92.3% | $1.58 |
| B-false-1 | sonnet | classic (from config.json) | on | 1 | 51.1% → 90.3% → 92.2% → 92.2% | 183.5 | 5 of 5 | 0 | 0 | 0 of 0 | 0 | 3 of 3 | 5 | 92.1% | $1.83 |
| D-classic-2 | sonnet | classic | on | 2 | 51.6% → 93.2% → 93.2% | 201.0 | 4 of 4 | 0 | 0 | 1 of 1 | 0 | 3 of 3 | 1 | 92.6% | $1.73 |
| D-dyn-2 | sonnet | dynamic | on | 2 | 51.2% → 93.2% → 93.2% | 200.5 | 3 of 4 | 1 | 0 | 0 of 1 | 0 | 1 of 2 | 2 | 92.7% | $1.70 |
| D-haiku-2 | haiku | dynamic | on | 2 | 51.3% → 90.0% → 93.3% → 93.3% | 172.0 | 6 of 8 | 0 | 2 | 0 of 0 | 2 | 3 of 4 | 4 | 92.3% | $2.31 |

