# Quantum Branching + Feedback Pruning + Collective Coupling

This repository contains a reproducible finite-dimensional simulation testing whether a discrete-time quantum walk, measurement-based selective survival, classical feed-forward, and two-walker interaction produce a useful coupled dynamical mechanism.

**Research status:** interesting dynamics demonstrated; no cryptographic hardness demonstrated.

## Run

Requirements: Python 3.10+, NumPy, Matplotlib.

```bash
python -m pip install -r requirements.txt
python src/run_experiment.py
```

The script runs 81 recorded configurations and writes deterministic outputs under `results/` and plots under `plots/`. The seed is fixed in the source.

## Main components

- Standard coined discrete-time quantum walk on a cycle.
- Two-walker contact-phase interaction.
- A valid diagonal POVM/measurement instrument with public logistic-map-derived bucket labels.
- Selective continuation (postselection) plus measurement-conditioned coin rotations.
- Fixed and shuffled-balanced mask controls.
- Weak-measurement controls.
- Classical path-tagged/decohered trajectory control.
- Exact path-sum versus state-vector validation.
- Exact Schmidt-rank diagnostics for temporal history registers and two-walker states.
- Exhaustive support-based preimage counts for small basis-state input spaces.

## Important interpretation

The model does not create literal extra physical particles. It creates a quantum state with multiple path amplitudes; measurement/environment registers can store distinguishable records of branch outcomes. The many-worlds interpretation is not required by, nor tested by, the mathematics.

The quantum calculations are simulated on a classical computer. No quantum hardware was used. No security proof or post-quantum analysis is claimed.

See `reports/GO_NO_GO_REPORT.md` for the complete design, results, limitations, and verdict.
