## 32. Kernel Distance, Direction-Finding Cost, and Multi-Direction Audit

This section completes most of the immediate follow-up tasks from Section 31.8.

### 32.1 Random-code asymptotic model

For the mod-4 setting `A=A0+2A1 mod 4` with `k=2n`, condition on full row rank of random `A0`. Then `C=ker(A0)` is a uniformly random binary `[2n,n]` code.

Let `N=2n`.

The random-code minimum-distance threshold is governed by

\[
H_2(\delta)=1/2,
\]

with

\[
\delta=0.11002786443835955\ldots
\]

so

\[
 d_0=(0.1100278644+o(1))N=(0.2200557289+o(1))n.
\]

The fixed all-ones coset `1+C` has the same first-order low-weight threshold, so

\[
 d_1=(0.1100278644+o(1))N=(0.2200557289+o(1))n.
\]

This should be treated as the random-code asymptotic prediction for the candidate's generic `A0` sampling, not as a theorem for arbitrary deterministic matrices.

### 32.2 Consequence for directional rank

The exact identity remains

\[
r(v)=rank(A_{0,S})+rank(A_{0,\bar S})-n,
\]

with `s=Vv` and `S=supp(s)`.

For random `A0`, low-weight kernel directions and near-all-ones directions generically attain the codeword-based upper bounds. This predicts

\[
\min_{v\ne0}r(v)
=(0.1100278644+o(1))N
=(0.2200557289+o(1))n.
\]

Thus the useful directions are linear-rank directions, not `o(n)`-rank directions.

### 32.3 Direction-finding cost

Finding a low-weight vector in `1+C` is syndrome decoding:

\[
A_0t=A_0\mathbf 1.
\]

Finding a minimum nonzero codeword in `C` can be reduced to syndrome decoding by puncturing one coordinate and trying all `2n` coordinates.

Therefore generic information-set decoding applies.

The literature search found quantum full-distance ISD around

\[
\tilde O(2^{0.058326N}),
\]

which becomes roughly

\[
\tilde O(2^{0.116652n})
\]

for `N=2n`, up to subexponential factors. Current 2026 work improves concrete ISD implementations and classical attack costs but does not change the qualitative conclusion that direction-finding remains exponential.

### 32.4 Many directions can exist

Finite exhaustive experiments on uniform random `[2n,n]` codes (`n=8..24`, 20 samples per dimension) show that once the weight threshold is moderately above GV, the low-weight codewords can span most or all of the kernel.

At `n=24`, `N=48`:

- threshold 8: mean low-weight-codeword span ≈ 21.9/24;
- threshold 9: mean span = 24/24;
- threshold 10: mean span = 24/24;
- threshold 12: mean span = 24/24.

The analogous kernel directions from the all-ones coset behave similarly.

Therefore the attack cannot be dismissed by saying that there are too few directions.

### 32.5 Why this still does not produce a fast MQ solver

Every useful direction still has directional rank `Theta(n)`. The prior elimination procedure has branch behaviour governed by this rank, and previous tests found that common radicals disappear rather than form a large invariant subspace.

Hence no polynomial-time or demonstrated subexponential end-to-end inversion algorithm follows from collecting many such directions.

Status:

- **PROVEN:** exact directional-rank identity.
- **PROVEN:** codeword-weight upper bound.
- **STRONGLY SUPPORTED:** `d0,d1` have GV-scale linear distance for random `A0`.
- **STRONGLY SUPPORTED:** minimum useful directional rank is linear for random `A0`.
- **EXPERIMENTALLY SUPPORTED:** low-weight codewords above GV can span the full kernel.
- **NOT ESTABLISHED:** faster public-target MQ inversion.
- **NOT FOUND:** any `o(T)` forward endpoint algorithm.

### 32.6 Reverse-graph implication

A generic inversion solver does not automatically give a forward fast-forwarding algorithm. An explicit reverse cache with polynomially many stored states covers only a polynomial-sized subset of the exponentially large challenge space, consistent with the prior random-map-like cache experiments.

The remaining Step-4 question is therefore whether a **compressed** reverse representation, using the inversion structure in a nontrivial way, can answer fresh fixed-`A` endpoint challenges in sublinear online depth.

That is the next research target.
