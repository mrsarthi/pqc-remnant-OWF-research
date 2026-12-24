# 300-second tests — n=96 seed 20261222097

The unchanged JSON/CNF pair was tested with fresh CryptoMiniSat 5.18.1 solver processes, one thread, solver seed 1.

| Configuration | Solver seed | Wall time | Result | Validation |
|---|---:|---:|---|---|
| CNF-only | 1 | 300.002 s | TIMEOUT/UNKNOWN | no model |
| Explicit XOR | 1 | 156.898 s | SAT | exact-6: yes; CNF: yes; other-valid |

The explicit-XOR run found a valid assignment different from both the planted assignment and its complement. The CNF-only run exhausted the 300-second wall limit without returning a result; it is UNKNOWN, not UNSAT.

The checkpoint was saved after each run. A clean restart was then executed and skipped both completed 300-second record IDs, confirming recovery. No later instance or attack was started.
