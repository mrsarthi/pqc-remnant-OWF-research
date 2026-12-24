# Stage 9 — Branching and pruning baseline

Status: minimal explicit-tree implementation complete; compact representation not yet started.

## Definition

The initial population contains two particles. A particle `(u,v,s,d,h)` creates
`k` children. Each child moves once with the existing constant-velocity Möbius
rule, receives decay `d' = alpha*d`, and appends a child index to ancestry `h`.
Passive collisions do not modify state. Pruning keeps exactly particles with
`d >= threshold`. The fixed-generation output is `H(S_T)` with full states,
positions, count, or decay values. A simple cyclic geometry control uses the same
longitudinal movement without Möbius side flips.

## First experiment

The explicit tree is generated directly. Before pruning, the population obeys
`|S_t| = 2 k^t`; total generated nodes through generation T are
`2 * sum(k^t, t=1..T)`. With `threshold=0` and `alpha=1`, pruning is inactive,
so this growth is measured exactly. Duplicate physical states may exist even
when histories differ; ancestry is retained explicitly.

## Current status

The requested minimal baseline and Möbius/cycle control are implemented in
`mobius_crypto_experiment/branching_baseline.py`. Run
`python -m mobius_crypto_experiment.branching_cli`.

The first run used `N=12`, `T=8`, `k=2`, inactive pruning, and Möbius geometry.
It generated 512 surviving leaves and 1,020 child nodes across generations.
The number of distinct physical states per generation stayed at 1 or 2 while
the explicit ancestry count doubled, reaching a duplicate rate above 99.6%.
The scaling driver correctly skipped `k=8,T>=6` once the predicted leaf count
exceeded the 200,000-node explicit budget; for example `k=8,T=8` would create
33,554,432 leaves. This demonstrates exponential explicit growth but also an
extreme state-aggregation opportunity in this deliberately duplicated baseline.

No compact representation, cryptographic digest, randomness, encryption, or
additional branching/pruning variation has been implemented. The next decision
depends on the measured explicit growth.
