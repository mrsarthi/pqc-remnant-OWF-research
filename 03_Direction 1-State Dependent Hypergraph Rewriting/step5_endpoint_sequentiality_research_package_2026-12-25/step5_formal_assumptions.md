# Step 5 — Formal Security Games and Assumption Hierarchy

## A. Parameters

Security parameter lambda.

q = 2^ell.
k = n ell.
A <-$ Z_q^{n x k}.
T = polynomial(lambda) (current research target may later instantiate T = k^2).

F_A(x) = -A G^{-1}(x) mod q.

## B. Model A: fixed-A preprocessing endpoint game

1. Sample A uniformly.
2. Give A and T to preprocessing P.
3. P runs for polynomial total resources and outputs state/advice s. Quantum state advice is allowed if we want the strongest model.
4. Sample fresh x uniformly from Z_q^n.
5. Give (A,T,x,s) to online quantum Q.
6. Q outputs y.
7. Win iff y = F_A^T(x).

The security condition is negligible success for online depth below the chosen sequentiality threshold.

## C. Proposed assumption

Q-FAS-Endpoint(T, sigma): for every polynomial-resource P and quantum Q with online depth < sigma(lambda,T),

Pr[Q(A,T,x,s) = F_A^T(x)] <= negl(lambda).

The strongest intended regime is sigma corresponding to every o(T) round-equivalent online algorithm.

## D. Gate-depth normalization

The currently known reversible implementation can evaluate one round in depth

    d_step(k,ell) = O(log k log ell)

with polynomial workspace under a balanced arithmetic implementation.

Therefore a gate-level statement can use

    sigma_gate(lambda,T) = o(T d_step(k,ell))

provided the sequentiality definition is explicitly normalized to the chosen gate model.

## E. Exact staircase relation

For x_0=x, define

u_i = G^{-1}(x_i)

and

x_{i+1} = -A u_i mod q.

A stacked linear system B_T(A) u = (-x_0,0,...,0,y)^T mod q encodes the chain (up to a fixed sign convention).

Because G^{-1} is exact and q is a power of two, a valid binary trajectory is uniquely determined by x_0 and y whenever y is the honest endpoint.

This proves relation correctness/uniqueness, not a fast extractor from y.

## F. Relationship to SIS-Seq

Existing exact SIS-Seq assumptions quantify hardness of producing a valid endpoint/witness relation below a depth threshold.

Our endpoint game asks only for y.

A reduction of the form

    fast endpoint Q -> fast SIS-Seq solver

requires a depth-preserving witness extractor E such that

    Depth(E(Q)) <= Depth(Q) + poly(lambda).

No such extractor is currently known for a bare endpoint computation.

## G. Three security levels

S1: random-instance exact sequentiality.
S2: fixed-A preprocessing sequentiality.
S3: fixed-A preprocessing endpoint-only quantum sequentiality.

S3 is the target assumption for this research.
