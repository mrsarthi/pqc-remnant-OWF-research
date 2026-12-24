# CryptoMiniSat locked-CSP attack report

CryptoMiniSat 5.18.1 was invoked through the installed `pycryptosat` binding.
The supplied JSON instances and DIMACS files were not modified. The runner
checked each DIMACS header and clause count before solving and independently
checked every SAT model against all original integer exact-6 constraints and
all original CNF clauses.

## Results

| n | seed | mode | solver seed | result | wall time (s) | valid model |
|---:|---:|---|---:|---|---:|---|
| 60 | 20261221060 | CNF-only | 1 | SAT | 0.2382 | yes |
| 60 | 20261221060 | automatic-XOR | 1 | SAT | 0.2419 | yes |
| 60 | 20261221060 | explicit-XOR | 1 | SAT | 0.3956 | yes |
| 72 | 20261221072 | CNF-only | 1 | SAT | 6.8951 | yes |
| 72 | 20261221072 | automatic-XOR | 1 | SAT | 7.1278 | yes |
| 72 | 20261221072 | explicit-XOR | 1 | SAT | 1.2992 | yes |
| 84 | 20261221084 | CNF-only | 1 | SAT | 8.1494 | yes |
| 84 | 20261221084 | automatic-XOR | 1 | SAT | 8.8702 | yes |
| 84 | 20261221084 | explicit-XOR | 1 | SAT | 28.7670 | yes |

No timeout or UNSAT result occurred. Every returned assignment passed the
independent exact-6 validator and CNF validation.

## Interpretation

At n=60, all modes are trivial at sub-second scale. At n=72 and n=84, plain
CNF and automatic XOR recovery remain under nine seconds on these single
instances. Explicit XOR constraints helped substantially at n=72 but hurt at
n=84, so no monotone improvement is established. The automatic XOR option did
not improve these runs.

The installed Python binding exposes `solve`, `add_clause`, `add_xor_clause`,
and `get_conflict`, but no general accumulated conflicts/decisions/
propagations statistics API. Those fields are therefore not reported.

These results are finite solver evidence only. They do not prove easy scaling
asymptotically, but they provide no indication of hardness through n=84 under
this genuine CDCL solver. Further testing at n=96 and n=108 with multiple
seeds is justified before any larger jump; an XOR-aware independent attack
remains useful because the current explicit-XOR behavior is non-monotone.
