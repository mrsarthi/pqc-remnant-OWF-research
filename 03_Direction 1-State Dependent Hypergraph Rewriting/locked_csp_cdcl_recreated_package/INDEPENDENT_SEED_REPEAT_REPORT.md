# Seed-repeat audit: n=96, seed 20261222097

All six runs on the unchanged instance are checkpointed in `independent_instances_checkpoint.json` and CSV. The four requested additional runs were executed sequentially with CryptoMiniSat 5.18.1, one thread and a 60-second limit.

| Configuration | Solver seed | Result | Wall seconds | Validation |
|---|---:|---|---:|---|
| CNF-only | 1 | TIMEOUT/UNKNOWN | 60.002 | — |
| Explicit XOR | 1 | TIMEOUT/UNKNOWN | 60.325 | — |
| CNF-only | 2 | TIMEOUT/UNKNOWN | 60.002 | — |
| Explicit XOR | 2 | TIMEOUT/UNKNOWN | 60.007 | — |
| CNF-only | 3 | TIMEOUT/UNKNOWN | 60.011 | — |
| Explicit XOR | 3 | TIMEOUT/UNKNOWN | 60.012 | — |

No SAT or UNSAT result occurred, so no assignment validation was applicable. The result is consistent across all three tested solver seeds and both encodings for this independently generated hypergraph. It remains an UNKNOWN result, not a hardness proof. No 300-second tests or later instances were started.
