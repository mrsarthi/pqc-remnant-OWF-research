# Branching + deterministic pruning experiment

This is the first modular experiment in the Time-Remnant Hardness phase. It
tests whether public deterministic duplication and state-dependent pruning can
make any-preimage reconstruction difficult.

The experiment is deliberately split so that increasing complexity cannot hide
which component caused an observed effect.

## Systems

- `src/systems/baseline/` — A: no duplication, no chaotic pruning.
- `src/systems/duplication/` — B: duplication without selective pruning.
- `src/systems/chaotic_pruning/` — C: duplication plus public deterministic pruning.
- `src/systems/interaction/` — D: optional interaction, isolated from C.
- `experiments/controls/` — fixed, pseudorandom, and random-pruning controls.

## Attack modules

`src/attacks/` contains separate implementations for brute force, canonical
preimages, forward history enumeration, backward search, dynamic programming,
meet-in-the-middle, collision analysis, structural analysis, pruning prediction,
and state compression.

## Data layout

- `data/raw/<system>/` — per-run records.
- `data/summaries/` — machine-readable comparison tables.
- `reports/` — mathematical definitions and conclusions.
- `plots/` — attack-cost and pruning diagnostics.

No result is classified as hard merely because histories are numerous or the
pruning looks chaotic. Any-preimage recovery is the primary attack objective.
