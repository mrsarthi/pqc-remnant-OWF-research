# Organized experiment sources

These folders are preserved working copies of pasted or independent experiment
packages. Original pasted locations remain untouched for provenance.

## Authority and scope

- `compact_population_v2/` — authoritative v2 source copied from `files (2)\source_code.py`; exact explicit/aggregate compact population simulator.
- `logistic_branching_v2/` — independent clean-room logistic branching prototype copied from the root files; not verification of the authoritative v2 source.
- `compact_population_legacy/` — earlier independent compact-population study.
- `multi_route_branching/` — independent variable-offspring/initial-population study; its own README warns it is not direct project verification.
- `stage9i1_attack_audit/` — independent clean-room meet-in-the-middle audit; its report explicitly requires checking independence against the authoritative implementation.

The main reusable Python framework remains under `mobius_crypto_experiment/`.
Human-readable cumulative reports remain under `reports/`; machine-readable
results remain under `data/`.
