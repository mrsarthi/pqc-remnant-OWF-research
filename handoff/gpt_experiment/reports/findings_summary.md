# Detailed findings summary

## Model reconstructed

The experiment uses two ordered initial particle states `(v,X,d)` on a
discrete `2×N` Möbius ladder, with `d=0`. Each particle has three public route
choices: forward, backward, and rung. Forward/backward crossing the seam flips
the lane. For edge `(src,dst,j)`, the exact source code computes
`delta=(1+17*dst+29*src+13*j) mod (Q+1)`, shifts `X`, applies the integer
fixed-point map `floor((4/1)*x*(Q-x)/Q)`, and adds the public edge cost
`1+((3*src+5*dst+7*j) mod 5)` to decay. A child survives iff its normalized
logistic value is at least `1/2` and decay is below the limit. Multiplicities
are retained by the aggregate implementation.

## Attack problem

The attacker receives public model parameters and the final survivor
multiset. A valid path consists of an initial state and one edge identifier per
generation, with every replayed child surviving. The attacker is allowed to
find ANY valid path; recovering the original path is a separate and stronger
problem. Exact replay is the validity test. If the final survivor set is empty,
there is no surviving-history witness.

## What was tested

The harness imports the unchanged model functions and tests exhaustive forward
path enumeration from a fixed initial state plus exact backward predecessor
traversal. Every backward witness is checked against the same transition and
pruning predicate. It records raw branch count, valid forward paths, operation
counts, timing, target state, recovered root, edge witness, and verification.

## Results

All four cases produced a valid surviving path and backward recovery:

| N,T,p | raw histories | valid paths from selected root | backward found |
|---|---:|---:|---|
| 2,2,3 | 9 | 5 | yes |
| 2,3,3 | 27 | 8 | yes |
| 3,3,3 | 27 | 4 | yes |
| 3,4,4 | 81 | 12 | yes |

Backward checks were 10,800; 15,120; 29,160; and 596,700 respectively.
These are small-instance measurements, not an asymptotic security result.

## What worked and failed

Forward replay and exact validity checking are well-defined. The path-level
backward attack worked in every tested case. The current harness does not yet
implement full two-particle population matching, meet-in-the-middle, global
dynamic programming, or constraint solving over the complete final multiset.
Those remain untested and must not be inferred from this path-level result.

The existing public output is a final survivor multiset, not a commitment to
ancestry. Therefore exponential raw branch count alone does not imply a hard
history-recovery problem. The next audit must compare exhaustive and optimized
attacks on the complete two-particle population, preserve multiplicities, and
measure whether a compact witness can be found without reconstructing all
branches.

## Classification of evidence

* Demonstrated: exact transition replay and exact path validity.
* Experimentally supported: small path-level any-history recovery by backward
  traversal.
* Plausible: public deterministic pruning may be exploitable through reverse
  search or state aggregation, but scaling is untested.
* Untested: full-population any-history recovery, MITM, global DP, algebraic
  constraint solving, and large-parameter complexity.
* Not established: cryptographic hardness or security.
