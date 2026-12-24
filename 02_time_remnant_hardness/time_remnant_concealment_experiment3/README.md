# Time-Remnant Concealment Experiment 3

This package tests the user's six-route concealment proposal in an isolated signal model:

- One original speedster uses one hidden genuine route.
- Five remnants each have a decoy route.
- One remnant additionally emits a cover signal along the genuine route.
- The original itself emits no observable signal.
- The attacker sees candidate-route signals and tries to identify the genuine route.

The experiment does **not** modify or simulate the earlier particle dynamics. It tests the signal-concealment layer only.

## Run

Requires Python 3 and NumPy.

```bash
python src/run_concealment_experiment3.py
```

The script writes `data/results.json` using fixed seed `20261219`.

## Included tests

A. Five signals for six routes: whether the missing signal identifies the original.

B. Six statistically exchangeable signals: the ideal concealment control.

C. Repeated observations: whether a small persistent distributional difference accumulates into a reliable classifier.

D. Persistent source IDs: whether the fact that one remnant emits two signals narrows the genuine route to a pair.

E. Stable source fingerprints: whether source linkage can be inferred even after explicit IDs are removed.

F. Public geometry: whether visible route geometry and a known destination reveal the original independently of the signals.

## Interpretation limits

These are controlled statistical simulations. They do not prove cryptographic indistinguishability, do not model a real network or physical pursuers, and do not demonstrate that the particle system can generate the required signal distributions. The results identify leakage channels the actual remnant implementation would need to test.
