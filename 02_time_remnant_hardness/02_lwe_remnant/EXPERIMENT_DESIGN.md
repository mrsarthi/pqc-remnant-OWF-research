# Experiment design

Security parameter λ is the matrix dimension: `n=m=λ`; `q=2^(λ+2)`; secret
coordinates are sampled from `{0,1}`; error coordinates are sampled from the
fixed public set `{-1,0,1}`. `A` is public and generated deterministically from
seed 20261218. The public input is `(λ,A,q)` and the observation is the exact
integer tuple produced by the selected variant.

The core relation is `b_j = sum_i A[j,i]s_i + e_j mod q`.

The remnant layer starts with one state per coordinate of `b`, duplicates each
state into two children, applies `r -> (r²+3r+1) mod q`, and optionally adds
the public child index. It may add public intermediate error from the same
fixed error set, and it may prune by the public score threshold `q/2`.
The final output is `(count mod q, sum(states) mod q, sum(scores) mod q)`.
No hidden seed or randomness is used.

Variants are the requested ablations: plain relation, final-output error,
remnants only, noise only, intermediate noise, pruning only, coupling only,
remnants+noise, remnants+pruning, remnants+coupling, and all mechanisms.
The sweep is fixed at λ=2,3,4 for exhaustive inversion. These sizes are only
correctness and structural tests.
