# Variable-Offspring and Initial-Population Experiment

This package contains an independent deterministic prototype testing state-dependent offspring counts and initial population sizes 1, 2, and 4.

## Files

- `multiroute_branching_experiment.py` — complete reproducible experiment and attacks.
- `multi_route_branching_results.json` — machine-readable output.
- `population_scaling.csv` — 100-trial population-size comparison.
- `threshold_sweep.csv` — pruning threshold sweep.
- `multi_route_branching_report.md` — experiment design, results, caveats and interpretation.
- `PROMPT_FOR_PROJECT_LLM.md` — instructions to reproduce and compare with the actual project.
- `STATUS_LEDGER_APPEND.md` — suggested status-ledger entry.

## Run

Requires Python 3.10+ and the standard library only.

```bash
python multiroute_branching_experiment.py
```

All randomness is seeded. The model is a transparent toy experiment, not a cryptographic primitive and not a direct verification of the user's project code.
