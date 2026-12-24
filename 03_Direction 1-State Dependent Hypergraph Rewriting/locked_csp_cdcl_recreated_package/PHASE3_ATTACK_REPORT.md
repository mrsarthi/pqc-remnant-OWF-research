# Phase 3 exact-uniform locked-CSP attack run

## Execution status

The ZIP package was extracted without changing its supplied JSON instances or
CNF files. Integrity and GF(2) diagnostics were run on all 11 instances.

PySAT/CDCL could not be run: `python -m pip install python-sat` failed because
the configured package index was unreachable (`getaddrinfo failed`) and no
`pysat` module was installed. The package contains no DPLL source; only the
historical `lockedCSP/dpll_scaling_results.csv` exists outside this package.
No substitute solver result is reported as CDCL.

## Integrity results

All instances passed:

- every factor has 12 distinct in-range variables;
- every variable has degree exactly 5;
- every planted assignment satisfies every exact-6 constraint;
- JSON dimensions and seeds agree with the manifest;
- every CNF variable count agrees with `n`;
- every CNF clause count equals `m * 2 * C(12,7)`;
- the planted assignment is in the GF(2) parity kernel.

The manifest's `clauses: 1584` field is a per-factor count, not the total CNF
clause count. The actual totals are 39,600 for n=60 through 142,560 for n=216;
the CNF headers and files agree with those totals.

## GF(2) results

For every instance the factor rows were independent over GF(2), so rank equals
`m=5n/12` and nullity equals `n-m=7n/12`:

| n | seed | m/rank | nullity | parity-space size |
|---:|---:|---:|---:|---:|
| 60 | 20261221060 | 25 | 35 | 2^35 |
| 72 | 20261221072 | 30 | 42 | 2^42 |
| 84 | 20261221084 | 35 | 49 | 2^49 |
| 96 | 20261221096 | 40 | 56 | 2^56 |
| 108 | 20261221108 | 45 | 63 | 2^63 |
| 120 | 20261221120 | 50 | 70 | 2^70 |
| 132 | 20261221132 | 55 | 77 | 2^77 |
| 144 | 20261221144 | 60 | 84 | 2^84 |
| 168 | 20261221168 | 70 | 98 | 2^98 |
| 192 | 20261221192 | 80 | 112 | 2^112 |
| 216 | 20261221216 | 90 | 126 | 2^126 |

This is a diagnostic only. `2^nullity` is the size of the linear parity
kernel, not the number of exact-6 solutions and not a cryptographic work
factor.

## Solver results

| n | seed | solver | status | time | conflicts | decisions | propagations | valid solution |
|---:|---:|---|---|---:|---:|---:|---:|---|
| all supplied sizes | listed in manifest | PySAT CDCL | NOT RUN | — | — | — | — | — |
| all supplied sizes | listed in manifest | corrected DPLL | NOT RUN | — | — | — | — | — |

The requested CDCL scaling experiment remains blocked by the missing PySAT
installation. No timeout, UNSAT, or hardness conclusion is inferred.

## Verdict

**UNTESTED / BLOCKED for the requested solver comparison.** The fresh exact-
uniform instances are structurally valid and reproduce the expected `7n/12`
GF(2) nullity pattern. CDCL evidence is not available in this environment.
