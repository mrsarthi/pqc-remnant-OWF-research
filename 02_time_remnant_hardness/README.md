# Time-Remnant Hardness

Phase 2 of the research project.

This phase investigates whether a forward process can discard or expose only a
time-remnant of its history while remaining efficiently computable and whether
finding any valid preimage becomes difficult.

This phase is independent of the Phase 1 implementations. Phase 1 remains
available under `../01_mobius_dynamics_falsification/` and is not modified by
work in this folder.

## Structure

- `src/` — implementation modules
- `data/` — machine-readable experiment outputs
- `reports/` — mathematical definitions, attack results, and status records

No security, one-wayness, or post-quantum claim is implied. Every experiment
must distinguish information loss, computational cost, and any-preimage
recoverability.
