# Construction

For each secret `s` and error vector `e`, compute the actual LWE sample
`b=A*s+e mod q`. Plain variants expose `b`. Remnant variants transform each
coordinate through `T(r)=(r²+3r+1) mod q`, duplicate with child offsets 0 and
1, and aggregate the resulting multiset. Coupled variants update a child with
the aggregate residue of all current states before scoring. Pruning retains a
state iff its public score is below `q/2`.

The update order is: LWE relation, optional final noise; for each stage,
transform, duplicate, optional intermediate error, optional coupling, then
public pruning. All arithmetic is exact modulo q.

The remnant state is a deterministic function of `b` and public parameters.
Therefore an attacker can always enumerate the finite secret/error domain at
toy sizes, and any extra output is public deterministic post-processing.
