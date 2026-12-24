# Stage 9E — Mathematical compression of branching dynamics

Status: initial exact recurrence investigation complete.

The unchanged position/velocity rule creates k children from each parent with
child velocity `v+i`, internal update `(internal+u+i) mod N`, and Möbius movement
after the velocity update. The population is a multiset; multiplicity is the
number of branch histories reaching a state.

## Closed statistics

Population count closes exactly:

```text
P_(t+1) = k P_t.
```

For the tested child velocity rule, velocity sum also closes:

```text
V_(t+1) = k V_t + P_t * k(k−1)/2.
```

These are constant-size polynomial recurrences and are trivially invertible or
have canonical valid witnesses under public parameters.

## Non-closing statistics

Position sums depend on modular wrap and on the joint residue/velocity/side
distribution. Orientation counts depend on boundary-crossing parity. Cross
moments and polynomial moments generate further distribution terms; the tested
moment hierarchy does not close at fixed order. Exact generating functions and
transfer operators are possible, but their support grows with reachable states,
so they are not yet compact in lambda.

The exact comparison is in `data/branching_compression.json`. It verifies the
count and velocity recurrences against the aggregate output for small and
lambda-scaled samples. No approximation is used.

## Current conclusion

Compact outputs split into two classes: count/velocity summaries have exact
polynomial-size recurrences and are easily invertible; position/orientation and
distribution-sensitive summaries still require a growing state distribution in
the current exact representation. No output has produced evidence of a hard
any-preimage problem.
