# Möbius Research Experiment Archive

This folder is the authoritative human-readable status archive. Each report records the mathematical definition, implementation, experiments run, attacks, measured results, limitations, and current classification. Machine-readable outputs remain in `data/`.

## Reports

1. [Version 0 — Möbius baseline](version0.md)
2. [Version 1 — hidden-state observations](version1.md)
3. [Version 1.1 — analytical collision inversion](version1_1.md)
4. [Version 1.2 — generalized constant velocities](version1_2.md)
5. [Framework and benchmark infrastructure](framework.md)
6. [Stage 3 — velocity campaign](stage3_velocity.md)
7. [Stage 4 — decay campaign](stage4_decay.md)
8. [Stage 5 — combined velocity and decay](stage5_combined.md)
9. [Stage 6 — collision interactions](stage6_interactions.md)
10. [Stage 6.1 — interaction scaling audit](stage6_1_audit.md)
11. [Stage 7 — alternative spaces](stage7_spaces.md)
12. [Experiment status ledger](status.md)
13. [Future report template](TEMPLATE.md)
14. [Stage 8A specification](stage8a_specification.md)

## Update policy

Every new experiment must add or update a dedicated report and append an entry to `status.md`. Existing conclusions must not be overwritten; revisions are recorded with dates and reasons. Reports must distinguish information ambiguity, computational cost, and evidence for hardness.
