# Runs side by side

Problem `shipments`. Built by `amls compare` from the workspace records.

| Run | Trainer | Flow | Knowledge base | Seed | Validation raw by round | Gain of the first step (cells) | Proposals accepted | Rejected by gate | Rejected by lint or empty | Repairs accepted | Asked the senior | Fields fixed on first try | Lessons cited | Locked test | Cost |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B-off-1 | sonnet | classic (from config.json) | off | 1 | 52.0% → 87.8% → 91.2% → 91.2% → 91.2% | 181.5 | 4 of 7 | 1 | 2 | 0 of 0 | 0 | 2 of 4 | 0 | 91.6% | $1.43 |
| B-off-2 | sonnet | classic (from config.json) | off | 2 | 52.0% → 77.4% → 81.9% → 92.8% → 92.8% | 187.5 | 8 of 12 | 4 | 0 | 0 of 0 | 0 | 4 of 7 | 0 | 92.3% | $2.83 |
| B-on-1 | sonnet | classic (from config.json) | on | 1 | 51.3% → 93.3% → 93.3% | 190.5 | 4 of 4 | 0 | 0 | 0 of 0 | 0 | 3 of 3 | 3 | 93.0% | $1.31 |
| B-on-2 | sonnet | classic (from config.json) | on | 2 | 51.7% → 51.7% → 66.2% → 68.1% → 75.1% → 76.1% | 190.0 | 5 of 16 | 8 | 3 | 0 of 0 | 0 | 2 of 7 | 8 | 75.0% | $4.75 |
| Bh-off-1 | haiku | classic (from config.json) | off | 1 | 52.1% → 84.1% → 93.3% → 93.3% | 182.0 | 4 of 5 | 1 | 0 | 0 of 0 | 0 | 2 of 3 | 0 | 92.5% | $1.26 |
| Bh-off-2 | haiku | classic (from config.json) | off | 2 | 51.6% → 91.7% → 91.7% | 207.0 | 4 of 4 | 0 | 0 | 0 of 0 | 0 | 3 of 3 | 0 | 92.9% | $0.97 |
| Bh-on-1 | haiku | classic (from config.json) | on | 1 | 51.6% → 93.2% → 93.2% | 184.5 | 4 of 4 | 0 | 0 | 0 of 0 | 0 | 3 of 3 | 3 | 92.8% | $1.51 |
| Bh-on-2 | haiku | classic (from config.json) | on | 2 | 51.5% → 51.5% → 65.3% → 65.3% → 69.0% → 69.0% | 120.0 | 4 of 17 | 9 | 4 | 0 of 0 | 0 | 1 of 8 | 6 | 66.9% | $4.18 |

