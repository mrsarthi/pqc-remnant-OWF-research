# CryptoMiniSat seed variability and scaling

The existing JSON/CNF pairs were used unchanged. CryptoMiniSat 5.18.1 was run sequentially with one thread. Each invocation had a 60-second solver limit plus an external 65-second worker guard; a guard termination is recorded as `TIMEOUT/UNKNOWN`, never UNSAT. Every SAT model was checked against the original exact-6 integer constraints and all CNF clauses.

Raw results: `cryptominisat_seed_scaling_results.json`. Runner: `run_seed_scaling.py`.

| n | mode | seed 1 | seed 2 | seed 3 | median successful time (s) |
|---:|---|---|---|---|---:|
|84|CNF-only|SAT 9.051|TIMEOUT|SAT 44.963|27.007|
|84|explicit-XOR|SAT 30.784|SAT 1.883|SAT 32.921|30.784|
|96|CNF-only|TIMEOUT|TIMEOUT|TIMEOUT|—|
|96|explicit-XOR|TIMEOUT|SAT 39.622|TIMEOUT|39.622|
|96|automatic-XOR|TIMEOUT|—|—|—|
|108|CNF-only|TIMEOUT|TIMEOUT|TIMEOUT|—|
|108|explicit-XOR|TIMEOUT|TIMEOUT|TIMEOUT|—|
|108|automatic-XOR|TIMEOUT|—|—|—|

All seven SAT models were independently valid and classified as `other-valid`: none was the planted assignment or its complement. No UNSAT result occurred.

## Interpretation

The data show strong solver-seed and encoding dependence. At n=84, CNF-only varies from 9.05 s to timeout, while explicit XOR varies from 1.88 s to 32.92 s. At n=96, explicit XOR has one successful seed at 39.62 s, while the other tested configurations timed out. At n=108, no tested configuration/seed completed within the limit.

This is evidence of an observed performance wall, not proof of computational hardness. The fastest successful run is the relevant attack cost for the tested configurations: 1.883 s at n=84 with explicit XOR and seed 2, and 39.622 s at n=96 with explicit XOR and seed 2. Timeout results are UNKNOWN and cannot be interpreted as UNSAT or as a lower bound on all attacks. The next justified step is an independent XOR-aware/algebraic attack and additional seeds at the n=96 boundary; these results alone do not establish security.
