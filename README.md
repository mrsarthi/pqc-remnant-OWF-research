# PQC Remnant OWF Research

This repository explores whether new mathematical constructions can support compact, fast, and quantum-resistant cryptography.

The main direction is the `F_A(x) = -A G^-1(x) mod 2^ell` lattice-based candidate. The project investigates its sequential computation properties, reversible quantum circuits, preprocessing attacks, time-lock puzzle composition, and the possibility of building a practical Ed25519-class post-quantum signature scheme.

## Research areas

- `01_mobius_dynamics_falsification/` — Tests whether Möbius dynamics, branching, and lossy transformations provide credible cryptographic hardness.
- `02_time_remnant_hardness/` — Investigates remnant-based hardness assumptions and quantum/classical attacks.
- `03_Direction 1-State Dependent Hypergraph Rewriting/` — Studies L1, reversible computation, quantum preprocessing, and chained time-lock puzzles.
- `CONTEXT.md` — The master research record and governing roadmap.

This is exploratory cryptographic research. Several security claims and constructions remain unproven. Findings, negative results, experiments, and known limitations are documented for reproducibility and independent review.
