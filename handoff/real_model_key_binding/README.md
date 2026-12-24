# Experiment 4 — Real-model Ed25519 key binding

This package binds an Ed25519 public-key control to the unchanged compact-
population v2 time-remnant simulation. Ancestry is observational metadata only;
it is not fed back into the transition. Run:

```text
python src/run_experiment.py
```

Requires Python 3 and the `cryptography` package. Results are written to
`data/results.json`.
