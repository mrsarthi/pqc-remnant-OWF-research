# Current project context — 2026-12-15

## Latest authoritative model

The newest authoritative source supplied in the project is the Compact
Population + Particle Interaction v2 implementation, now copied to
`experiments/compact_population_v2/source_code.py` and originally located at
`files (2)/source_code.py`. It defines exact integer logistic state updates,
state-dependent offspring, pairwise position grouping and carry-based pairing,
decay limits, explicit simulation, and exact state-to-multiplicity aggregation.

Its accompanying report establishes:

- explicit and aggregate simulations matched in all tested checks;
- population magnitudes up to `2^256` were compact because the reachable state
  space was bounded;
- the N=4,Q=15, six-generation inversion audit collapsed all 128 inputs to the
  empty output;
- single-particle offspring is structurally capped at one by the specified
  formula, so sustained growth depends on pairing;
- no seed-to-population encoding exists yet;
- no cryptographic hardness or security claim is supported.

## Recent independent studies

The logistic v2 prototype and the Stage 9I.1 attack audit are independent
clean-room reproductions. They are valuable attack hypotheses, not direct
verification of `source_code.py`. Stage 9I.1 found that its reproduced
per-particle model decomposes into independent lineages, enabling an exact
meet-in-the-middle any-preimage attack. This must be checked against the
authoritative v2 source before transferring the conclusion.

The multi-route and compact-population folders are also independent studies;
their own reports warn against treating them as project-code verification.

## Organized copies

Designated copies are under `experiments/`. Originals remain in place. The
mapping and scope warnings are documented in `experiments/README.md`.

## Next research task

The pasted next task is controlled irreversibility/lossy transformations:
folding, low-bit erasure, quantization, and modular reduction applied to the
authoritative v2 internal `z` state at the specified insertion point. It also
requires a separate modular-squaring/factoring reference experiment. Before
implementation, the exact v2 source, its parameter domain, generation-0..6
behavior, and canonical state serializer should be treated as authoritative;
the existing clean-room prototypes must not silently replace it.

## Standing reporting rule

Each future experiment gets a dedicated report in `reports/`, a machine-readable
result under `data/`, and an entry in `reports/status.md`. Independent or
clean-room reproductions must be labeled as such.
