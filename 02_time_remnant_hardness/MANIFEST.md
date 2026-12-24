# Phase 2 manifest

The active branch is `01_branching_pruning/`. It is intentionally separate from
Phase 1 and has no dependency on Möbius, decay, or prior particle machinery.

Security-parameter sweep:

```text
lambda = 6, 8, 10, 12, 14
optional: 16, 18, 20 when feasible
```

Every run must record input bits, output bits, population size, generated
histories, distinct states, pruning statistics, forward cost, attack cost,
memory, randomness semantics, and independent classifications. The output of a
public lossy observation is never treated as hard solely because it is
many-to-one.
