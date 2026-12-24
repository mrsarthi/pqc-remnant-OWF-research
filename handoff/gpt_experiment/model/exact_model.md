# Exact model and attack problem

A particle state is `(v,X,d)`, with `v` a vertex of the discrete `2×N`
Möbius ladder, `X∈[0,2^p]`, and accumulated integer decay `d`. Two ordered
initial states have `d=0`. Each state takes the public forward, backward
(seam-flipping), and rung edges. For edge `(src,dst,j)`, the frozen code uses
`delta=(1+17*dst+29*src+13*j) mod (Q+1)`, the exact fixed-point logistic map
`X'=floor((a/b)*(X+delta)*(Q-(X+delta))/Q)`, and
`d'=d+1+((3*src+5*dst+7*j) mod 5)`.

A child survives iff `X'/Q >= theta_num/theta_den` and `d' < decay_limit`.
Multiplicity is preserved. A valid surviving history is an initial state plus
one edge identifier at every generation whose replayed children all survive.
The public output in the frozen model is a final survivor multiset, not a
history commitment. The attacker receives public parameters and that output,
and succeeds by returning ANY compatible surviving path. Empty output has no
surviving-history witness. Verification is exact forward replay.
