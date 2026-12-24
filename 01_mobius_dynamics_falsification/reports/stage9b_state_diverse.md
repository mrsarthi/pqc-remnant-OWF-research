# Stage 9B — State-diverse branching

Status: implemented; explicit experiments run. Compact aggregation remains deferred.

The proper models do not store child index in physical state. Child differences
arise from one public rule: velocity offset, orientation transformation,
decay-state update, position/velocity combination, or collision-dependent
transformation. An explicit-index negative control stores the index in an
internal state field.

The analysis layer separately retains path multiplicity and parent sets. Thus
ancestry accounting does not accidentally turn branch identity into a physical
state variable. The Möbius and simple-cycle controls use the same child rules.

Run `python -m mobius_crypto_experiment.branching_diverse_cli`. Results are in
`data/branching_diverse.json`. Explicit history growth remains `Theta(k^T)`;
whether state diversity grows is measured per generation. No hashing,
randomness, encryption, noise, or quantum algorithm is used.

## Initial measured result

At `N=12,T=8,k=2`, velocity-offset branching on Möbius produced 512 histories,
156 distinct final physical states, duplicate rate 69.5%, and 148 merge points.
Orientation branching collapsed to 4 final states and 99.2% duplicates.
Decay-state branching produced 18 final states and 96.5% duplicates. The
position/velocity rule produced the highest tested diversity: 248 final states
from 512 histories, with 170 merge points. The explicit-index control remains
separate and makes branch identity observable by construction.

Simple-cycle controls and deterministic pruning were also run. Position and
orientation pruning reduced the population while retaining multiple histories;
the first decay-threshold control removed the population at generation one.
These are state-space effects, not hardness evidence.
