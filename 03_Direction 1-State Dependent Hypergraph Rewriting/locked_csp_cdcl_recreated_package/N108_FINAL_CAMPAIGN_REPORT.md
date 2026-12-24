# Final n=108 independent locked-CSP campaign

Four existing exact-uniform instances were validated and attacked unchanged with CryptoMiniSat 5.18.1, one thread, solver seeds 1–3, and a 60-second limit. No automatic or extended tests were run.

## Integrity

All four instances had n=108, 45 hyperedges, 12 distinct variables per hyperedge, degree 5 for every variable, a balanced planted assignment of 54 ones, valid exact-6 planted constraints, and matching JSON/CNF representations. Each had GF(2) rank 45 and nullity 63 (=7n/12).

## Solver results

| Seed | Configuration | Solver seeds 1 / 2 / 3 |
|---:|---|---|
|20261222108|CNF-only|TIMEOUT / TIMEOUT / TIMEOUT|
|20261222108|Explicit XOR|TIMEOUT / SAT 34.381 s / TIMEOUT|
|20261222109|CNF-only|TIMEOUT / TIMEOUT / TIMEOUT|
|20261222109|Explicit XOR|TIMEOUT / TIMEOUT / TIMEOUT|
|20261222110|CNF-only|TIMEOUT / TIMEOUT / TIMEOUT|
|20261222110|Explicit XOR|TIMEOUT / TIMEOUT / TIMEOUT|
|20261222111|CNF-only|TIMEOUT / TIMEOUT / TIMEOUT|
|20261222111|Explicit XOR|TIMEOUT / TIMEOUT / TIMEOUT|

There were 24 runs: 1 SAT and 23 TIMEOUT/UNKNOWN. The SAT assignment for seed 20261222108, explicit XOR, solver seed 2 passed exact-6, CNF, and explicit parity validation and was classified as `other-valid`, not planted or complement. No UNSAT result occurred.

## Interpretation

The campaign shows strong instance and solver-seed variability: one independently generated n=108 instance was solved in 34.381 seconds with explicit XOR, while the other 23 tested configurations reached the 60-second limit. This is a demonstrated any-solution attack on at least one n=108 instance, and the timeout results are UNKNOWN rather than hardness evidence. The data do not justify a cryptographic-security claim or an asymptotic conclusion.

The checkpoint runner was restarted after completion and recovered all 24 records without duplication.
