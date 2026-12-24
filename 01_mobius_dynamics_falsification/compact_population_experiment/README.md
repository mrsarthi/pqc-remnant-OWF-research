# Compact Population Experiment

Files:
- `compact_population_results.json` — full machine-readable results
- `scaling_results.csv` — 2^16 through 2^256 population scaling
- `state_space_growth.csv` — effect of state-space size
- `exactness_checks.csv` — explicit vs aggregated correctness checks
- `compact_population_report.md` — short interpretation

The experiment tests whether a huge initial particle count can be represented by
a compact `state -> multiplicity` map.

Important: this is an independent sandbox prototype, not the user's project code.
