| Run | The shipped fix | Split | Cases | Answers the general tool changes | Instances it corrects | Right against the truth, before → after | Right against the labels, before → after | Right answers it breaks |
|---|---|---|---|---|---|---|---|---|
| N-low | none | train | 60 | 1 | O→0 ×1 | 48 → 49 | 47 → 48 | 0 |
| N-low | none | val | 30 | 1 | l→1 ×1 | 20 → 21 | 20 → 21 | 0 |
| N-low | none | test | 30 | 3 | O→0 ×2, l→1 ×1 | 22 → 24 | 21 → 23 | 0 |
| N-medium | card rule: I O l | train | 60 | 0 | - | 48 → 48 | 44 → 44 | 0 |
| N-medium | card rule: I O l | val | 30 | 0 | - | 21 → 21 | 21 → 21 | 0 |
| N-medium | card rule: I O l | test | 30 | 0 | - | 24 → 24 | 21 → 21 | 0 |
| N-high | tool: B G I O S Z l o s | train | 60 | 0 | - | 49 → 49 | 44 → 44 | 0 |
| N-high | tool: B G I O S Z l o s | val | 30 | 0 | - | 21 → 21 | 19 → 19 | 0 |
| N-high | tool: B G I O S Z l o s | test | 30 | 0 | - | 24 → 24 | 22 → 22 | 0 |
| N2-low | none | train | 60 | 1 | O→0 ×1 | 57 → 58 | 56 → 57 | 0 |
| N2-low | none | val | 30 | 1 | l→1 ×1 | 25 → 26 | 23 → 24 | 0 |
| N2-low | none | test | 30 | 2 | O→0 ×2 | 25 → 27 | 24 → 26 | 0 |
| N2-medium | card rule: B I O l | train | 60 | 0 | - | 56 → 56 | 51 → 51 | 0 |
| N2-medium | card rule: B I O l | val | 30 | 0 | - | 24 → 24 | 24 → 24 | 0 |
| N2-medium | card rule: B I O l | test | 30 | 0 | - | 25 → 25 | 22 → 22 | 0 |
| N2-high | tool: B I O S Z l o s | train | 60 | 0 | - | 58 → 58 | 53 → 53 | 0 |
| N2-high | tool: B I O S Z l o s | val | 30 | 0 | - | 26 → 26 | 24 → 24 | 0 |
| N2-high | tool: B I O S Z l o s | test | 30 | 0 | - | 27 → 27 | 24 → 24 | 0 |
| G-medium | card rule: B I O l | train | 60 | 0 | - | 58 → 58 | 53 → 53 | 0 |
| G-medium | card rule: B I O l | val | 30 | 0 | - | 26 → 26 | 25 → 25 | 0 |
| G-medium | card rule: B I O l | test | 30 | 0 | - | 27 → 27 | 23 → 23 | 0 |
| G2-medium | tool: B O | train | 60 | 2 | l→1 ×2 | 56 → 58 | 51 → 53 | 0 |
| G2-medium | tool: B O | val | 30 | 1 | l→1 ×1 | 25 → 26 | 24 → 25 | 0 |
| G2-medium | tool: B O | test | 30 | 0 | - | 26 → 26 | 23 → 23 | 0 |
| G3-medium | card rule: B I O S l | train | 60 | 0 | - | 56 → 56 | 51 → 51 | 0 |
| G3-medium | card rule: B I O S l | val | 30 | 0 | - | 26 → 26 | 25 → 25 | 0 |
| G3-medium | card rule: B I O S l | test | 30 | 0 | - | 27 → 27 | 23 → 23 | 0 |

All runs and splits together: 12 answers changed, +11 cells right against the truth, +11 against the labels, 0 right answers broken.
