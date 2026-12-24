# Locked CSP CDCL attack package

This package recreates the *required experimental inputs* for the next attack:
the exact configuration-model planted regular 6-in-12 CSP at variable degree
L=5, plus a solver-independent CNF encoding and validation tooling.

## Important reproducibility note

The Library currently contains the research log describing the sampler and
finite results, but not the original saved instance files from the earlier
run. Therefore these are **fresh regenerated instances**, not byte-identical
copies of the missing originals.

The mathematical distribution is the same intended distribution:
- n divisible by 12
- L=5
- m=5n/12 constraints
- every factor has 12 distinct variables
- planted assignment has 6 ones per factor
- each variable has degree 5
- independent simple biregular planted halves
- random public vertex permutation
- random public factor ordering

## Included

- `tools/exact_uniform_sampler.py`
- `tools/cnf_encode.py`
- `tools/validate.py`
- `tools/pysat_cdcl_runner.py`
- `instances/*.json` fresh instances
- CNF files for each instance
- `manifest.json`

## Attack plan

1. Run plain CDCL on the direct exact-6 CNF.
2. Validate every SAT model against the original integer constraints.
3. Record SAT/timeout, wall time and solver statistics.
4. Then add GF(2)/XOR-aware encoding as a separate attack; do not treat
   direct CNF performance as proof of hardness.

A timeout is **UNKNOWN**, never UNSAT, because the instances are satisfiable
by construction.

## PySAT

On a machine with Python:
`python -m pip install python-sat`

Then:
`python tools/pysat_cdcl_runner.py instances/instance_n120_seed120001.json`

The runner defaults to CaDiCaL. Change `--solver` if your PySAT build exposes
another solver.

## Why direct CNF?

For each 12-variable factor:
- every 7 variables cannot all be 1 (at-most 6)
- every 7 variables cannot all be 0 (at-least 6)

That is exactly equivalent to sum = 6 and creates 1584 clauses per factor.
