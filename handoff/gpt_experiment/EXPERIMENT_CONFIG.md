# Configuration

The copied audit runs these exact cases:

| N | T | p | Q | decay limit | threshold | logistic a/b |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 2 | 3 | 8 | 20 | 1/2 | 4/1 |
| 2 | 3 | 3 | 8 | 20 | 1/2 | 4/1 |
| 3 | 3 | 3 | 8 | 20 | 1/2 | 4/1 |
| 3 | 4 | 4 | 16 | 30 | 1/2 | 4/1 |

The model itself supports the public parameters in the copied source. No
randomness is used by the transition or runner; the metadata seed is
`20261219` for reproducibility bookkeeping.
