# Lattice-based particle movement experiment

This package tests replacing Möbius movement with a q-ary lattice, using an actual small-secret LWE equation, multiple shared-secret branches, intermediate additive noise, and deterministic branch-pruning flags.

## Run

Requirements: Python 3, NumPy, SymPy, Matplotlib.

```bash
python src/run_lattice_particle_experiment.py
```

Results are written to `results/` and plots to `plots/`.

## Main conclusion

The lattice/LWE representation is mathematically sound, but the additive particle movement collapses to standard LWE. Different branch orders collapse to the same endpoints; multiple branch matrices stack into one LWE instance; intermediate additive noise collapses to its total; pruning flags add cheap public constraints but no new hardness assumption.

All parameters are deliberately tiny and insecure. This is a falsification/structure study, not a cryptographic implementation or security claim. See `reports/GO_NO_GO_REPORT.md`.

## Key measured results

- Noiseless modular equations were solved by Gaussian elimination for `n=2..8`.
- LLL + Babai found a lattice point within the error bound in all 7 main-sweep cases and 48/48 additional seeded trials (`n=3..6`). These are deliberately weak toy parameters.
- MITM found an any-valid bounded-secret LWE preimage in 48/48 seeded replication trials (`n=3..6`).
- With 4 branches and `n=8`, the number of possible branch-order histories is `(8!)^4 ~= 2.6429e18`, but each branch endpoint is just `A_r*s`; all branches stack into one matrix-vector relation.
- Repartitioning the same 18 LWE samples into 1, 2, 3, or 6 branches left the exact preimage set and MITM work unchanged.
- Eight public branch flags reduced an underdetermined toy example from 145 LWE-consistent secrets to 3. A tailored early-stop MITM attack still found an acceptable secret in 32/32 additional trials across 2/4/8/12 flags.
- Intermediate additive noise summed exactly to a single final error vector.
