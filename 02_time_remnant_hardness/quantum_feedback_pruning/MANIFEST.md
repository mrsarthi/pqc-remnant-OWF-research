# Manifest

- `src/run_experiment.py` — complete experiment code.
- `EXPERIMENT_DESIGN.md` — formal model, operations, selection measurement, and attack diagnostic.
- `reports/GO_NO_GO_REPORT.md` — results, caveats, and go/no-go conclusion.
- `results/results.json` — complete machine-readable result bundle.
- `results/experiment_matrix.csv` — all 81 recorded configurations plus controls/scaling rows.
- `results/toy_size_scaling.csv` — cycle-size sweep.
- `results/toy_stage_scaling.csv` — stage-count sweep.
- `results/path_sum_validation.csv` — direct path enumeration validation.
- `results/pair_entanglement_sweep.csv` — contact-phase sweep.
- `results/pair_time_entanglement_sweep.csv` — entanglement versus stage count.
- `results/history_register_mps_validation.csv` — explicit path-record MPS rank diagnostics.
- `results/long_walk_demo.json` — 40-step, 2^40-history walk summarized by its compact state vector.
- `plots/` — result figures.

Reproducibility: fixed seed `20261218`. Runtime and Python/NumPy versions are included in `results/results.json`.
