# GPT experiment handoff package

This package is a self-contained handoff for independent audit of the frozen
pre-lattice/pre-hashing time-remnant experiment. It contains the exact model
source copied from the project, the path-level attack harness, raw JSON output,
mathematical specification, attack notes, and findings.

## Reproduction

From this directory run:

```text
python src/run_history_audit.py
```

The runner uses only the copied model in `model/` and rewrites
`data/path_audit_results.json`. Python 3.10+ is recommended; no third-party
packages are required. The recorded seed is `20261219`.

## Scope

The harness tests a single-particle root-to-survivor path using the unchanged
transition functions. The `population_audit/` subfolder additionally contains
the complete interacting population source, exhaustive two-particle output
enumeration, exact explicit/aggregate validation, population any-preimage
search, midpoint aggregation, and individual-path/global-history comparison.
Run it with `cd population_audit` followed by `python src/run_population_audit.py`.
