# Fixed-grid cascade boundary audit

This package contains:

- `FIXED_GRID_CASCADE_BOUNDARY_REPORT.md` — report and structural lemma.
- `fixed_grid_cascade_boundary_audit.py` — reproducible exact toy tests.
- `fixed_grid_cascade_boundary_results.json` — raw sampled matrices and measurements.

Run:

```bash
python fixed_grid_cascade_boundary_audit.py --out fixed_grid_cascade_boundary_results.json
```

Requires Python 3.10+ and NumPy.

The tests are exact for the stated finite instances. They do not simulate quantum circuits or prove quantum lower bounds.

Additional redundant-encoding experiment:

- `monomial_lift_attack.py` tests whether all ANF monomials up to degree D form a closed feature representation under one transition.
- `monomial_lift_results.json` contains the exact outputs for 12 random k=8 maps.
