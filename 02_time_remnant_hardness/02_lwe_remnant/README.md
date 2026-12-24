# LWE / time-remnant one-shot audit

This is an independent go/no-go experiment. It does not modify the earlier
branching/pruning campaign. The construction uses the genuine modular relation
`b = A*s + e (mod q)` and compares plain LWE observations with a public
deterministic remnant post-processing layer.

Run from `src` with `python run_experiment.py`. Fixed parameters are declared
in `EXPERIMENT_DESIGN.md` before execution. Toy exhaustive results are not a
security claim and do not establish LWE hardness.
