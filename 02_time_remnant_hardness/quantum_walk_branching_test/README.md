# Quantum Walk Branching Test

This repository contains a reproducible toy-model study of whether quantum walks, path sums, and tensor-network representations create a meaningful shared-past / divergent-futures mechanism.

## Run

Requires Python 3.10+ and NumPy. Matplotlib is only needed to regenerate plots.

```bash
python src/quantum_walk_test.py --out .
```

## Main result

The plain coined quantum walk creates exponentially many path histories and real interference, but the path sum contracts efficiently by dynamic programming for this finite-cycle construction. The full state is unitary/reversible. A history-tagged version creates orthogonal path records, but those records either reveal the branch label or, when discarded, leave an easy any-valid-path problem.

See `reports/RESULTS_AND_GO_NO_GO.md` for the full report and caveats.
