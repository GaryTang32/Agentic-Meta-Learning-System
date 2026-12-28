### Carried in: the nine lessons

| Data seed | Mean over rounds 1 to 5, nothing | carried | points | After round 1, nothing | carried | points | Final, nothing | carried | points | Locked test, nothing | carried | Rounds made, nothing / carried | How the carried run ended | Carried checks that held here | Carried lessons the trainer named | Cost, nothing | carried |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 111 | 92.0% | 84.0% | -8.0 | 84.0% | 73.6% | -10.4 | 94.0% | 93.9% | -0.1 | 94.0% | 94.2% | 6 / 8 | the trainer chose to stop | 7 of 7 | 4 of 9 | $6.35 | $9.09 |
| 112 | 93.3% | 93.4% | +0.1 | 90.6% | 92.3% | +1.7 | 94.9% | 93.7% | -1.2 | 95.8% | 94.5% | 5 / 4 | code found nothing left to fix | 6 of 8 | 6 of 9 | $8.01 | $5.40 |
| 113 | 93.5% | 95.2% | +1.7 | 93.5% | 95.2% | +1.7 | 93.5% | 95.2% | +1.7 | 91.5% | 93.2% | 2 / 3 | the trainer chose to stop | 5 of 7 | 2 of 9 | $2.21 | $2.71 |
| 114 | 86.8% | 97.0% | +10.2 | 82.5% | 94.2% | +11.7 | 87.9% | 97.8% | +9.9 | 87.5% | 97.4% | 3 / 4 | the trainer chose to stop | 7 of 7 | 5 of 9 | $2.72 | $6.67 |
| 115 | 87.6% | 94.8% | +7.1 | 73.4% | 94.1% | +20.7 | 91.7% | 95.2% | +3.5 | 94.3% | 97.2% | 6 / 3 | the trainer chose to stop | 7 of 7 | 6 of 9 | $7.16 | $6.09 |
| **Mean or total** | | | **+2.2** | | | +5.1 | | | +2.7 | | | | | 32 of 36 | 23 of 45 | $26.45 | $29.96 |

Locked test, carried minus nothing: +2.7 points over 5 pairs (4 positive). Carried lessons at the end of the five runs: {'candidate': 18, 'disputed': 6, 'unverified': 16, 'retired': 5}.

### Carried in: the built-up store

| Data seed | Mean over rounds 1 to 5, nothing | carried | points | After round 1, nothing | carried | points | Final, nothing | carried | points | Locked test, nothing | carried | Rounds made, nothing / carried | How the carried run ended | Carried checks that held here | Carried lessons the trainer named | Cost, nothing | carried |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 111 | 92.0% | 83.3% | -8.7 | 84.0% | 68.4% | -15.6 | 94.0% | 94.1% | +0.1 | 94.0% | none | 6 / 5 | reached its spending cap | 16 of 16 | 9 of 29 | $6.35 | $10.01 |
| 112 | 93.3% | 90.6% | -2.7 | 90.6% | 80.4% | -10.2 | 94.9% | 93.8% | -1.1 | 95.8% | 94.9% | 5 / 4 | the trainer chose to stop | 13 of 15 | 3 of 29 | $8.01 | $6.08 |
| 113 | 93.5% | 95.9% | +2.4 | 93.5% | 93.5% | +0.0 | 93.5% | 96.5% | +3.0 | 91.5% | 95.4% | 2 / 4 | code found nothing left to fix | 11 of 16 | 3 of 29 | $2.21 | $5.37 |
| 114 | 86.8% | 91.0% | +4.2 | 82.5% | 79.3% | -3.1 | 87.9% | 94.8% | +6.9 | 87.5% | 94.7% | 3 / 5 | the trainer chose to stop | 15 of 17 | 3 of 29 | $2.72 | $6.96 |
| 115 | 87.6% | 91.8% | +4.1 | 73.4% | 87.0% | +13.6 | 91.7% | 94.4% | +2.6 | 94.3% | 95.7% | 6 / 7 | the trainer chose to stop | 13 of 16 | 7 of 29 | $7.16 | $9.91 |
| **Mean or total** | | | **-0.1** | | | -3.0 | | | +2.3 | | | | | 68 of 80 | 25 of 145 | $26.45 | $38.33 |

Locked test, carried minus nothing: +2.9 points over 4 pairs (3 positive). Carried lessons at the end of the five runs: {'retired': 10, 'unverified': 109, 'candidate': 22, 'disputed': 4}.

### The chain that built the store

| Run | Lessons carried in | Carried lessons the trainer named | Lessons it held at the end | Rounds | Proposals (accepted) | Locked test against the labels | Model calls | Cost |
|---|---|---|---|---|---|---|---|---|
| `runs/T-106-cold` | 0 | 0 | 10 | 5 | 7 (6) | 86.2% | 1,480 | $7.16 |
| `runs/T5-link-107` | 9 | 3 | 16 | 4 | 5 (4) | 90.9% | 1,116 | $5.04 |
| `runs/T5-link-108` | 16 | 3 | 20 | 3 | 5 (4) | 90.1% | 1,105 | $4.20 |
| `runs/T5-link-109` | 19 | 5 | 22 | 3 | 4 (2) | 90.2% | 754 | $3.07 |
| `runs/T5-link-110` | 21 | 7 | 31 | 4 | 6 (4) | 89.5% | 1,920 | $5.63 |

The mean over rounds 1 to 5 is the registered measure. Everything else is reported beside it and not tested. Scores are against the sealed truth unless the column says otherwise. "Nothing" is the stored run of T4 on the same instance.
