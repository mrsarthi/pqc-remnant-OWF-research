# Version 1 collision-only analytical inversion

## Derivation

For particle `i`, with nonnegative integer speed `s_i`, the implemented rule is

`u_i(t) = (u_i(0) + s_i t) mod N`

and its side is

`v_i(t) = v_i(0) (-1)^floor((u_i(0)+s_i t)/N)`.

The floor counts boundary crossings. Equality of longitudinal positions for
`s1=1, s2=2` requires

`u1+t = u2+2t (mod N)`, hence

`t = u1-u2 (mod N)`.

Let `d=(u1-u2) mod N`, so the only possible collision times in a `2N` window
are `d` and `d+N`. At `d`, side equality is checked using the crossing parity:

`v1 (-1)^floor((u1+d)/N) = v2 (-1)^floor((u2+2d)/N)`.

If this holds, the signature is `(d,)`; otherwise it is `(d+N,)`. The extra
`N` changes the relative crossing parity and therefore flips collision status.

For an observed first collision `tau`, define `d=tau mod N`. The candidate

`P1=(d,+1)`

has `P2=(0,+1)` when `tau<N`, and `P2=(0,-1)` when `tau>=N`. Direct
substitution gives a collision at exactly `tau` and no other collision in the
window. Therefore this is a valid preimage construction.

## Exhaustive result

All `1,353,396` initial states for `N=2..100` were tested. Every candidate
generated exactly the same collision signature as its source state. There were
zero failures. Each `N` had `2N` signatures and exactly `2N` states per
signature.

## Complexity

The analytical attack uses one reduction modulo `N`, one comparison with `N`,
and constant-size integer arithmetic: `O(1)` arithmetic operations, or
`O(log N)` bit complexity up to multiplication/division costs. It does not
enumerate states.

Naive brute-force reconstruction checks `4N^2` hidden states per query, so it
is `Theta(N^2)` state tests. A precomputed lookup table costs `Theta(N^2)`
states and storage. The exhaustive validation itself is `Theta(N^2)` states
per N; summing N=2..100 is `Theta(100^3)` state instances.

## Classification

The collision observation is a phase value in a `2N`-periodic collision
sequence. Collision-only Version 1 is efficiently invertible in the
one-way-function sense: finding any valid preimage is easy. The `2N`-to-`1`
ambiguity is information ambiguity, not computational difficulty.
