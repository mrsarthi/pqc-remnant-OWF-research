# Step 5 — Endpoint-to-Offline-Exact-SIS-Seq Reduction
Date: 2026-12-25

## 1. New result

We can obtain a genuine reduction from a **uniform all-T endpoint breaker** in the fixed-A preprocessing model to an **offline-preprocessing exact SIS-Sequentiality** breaker.

This closes an important part of the Step-5 endpoint/witness gap, while also exposing exactly what remains unproved.

## 2. Define the offline exact SIS-Seq game

Sample

    A <-$ Z_q^(n x k)

and allow an offline preprocessing algorithm P to receive (A,T) before the challenge x is sampled. P outputs polynomial-size classical advice and/or polynomial-size quantum state.

Then sample

    x <-$ Z_q^n.

The online solver B receives (A,T,x,s) and must output an exact binary staircase witness u together with its endpoint y such that

    B_T(A) u = (-x,0,...,0,y)^T mod q,
    u in {0,1}^{kT}.

The sequentiality condition concerns only the online phase. Offline preprocessing is not counted, exactly as in the fixed-A Model A security game.

Call this assumption **OE-SIS-Seq-Exact**.

## 3. Reduction theorem

### Theorem (uniform endpoint breaker -> OE-SIS-Seq-Exact breaker)

Suppose there exists a uniform family of quantum fixed-A endpoint adversaries

    Q_t(A,t,x,s_t)

for every depth parameter t <= T, where:

1. preprocessing P_t(A,t) is polynomial-resource and performed before x is sampled;
2. online depth d(t,lambda) is sublinear in t in the chosen round-equivalent model;
3. success probability is at least 1/poly(lambda,T), uniformly enough over t <= T.

Then there is a quantum offline-preprocessing solver for the exact staircase relation of length T with:

- polynomial total preprocessing size/time;
- polynomial online circuit size;
- online depth

    max_{1 <= t <= T} d(t,lambda) + polylog(T,k,ell),

which is sublinear in T under the uniform sublinear-depth condition.

Hence, by contrapositive, **OE-SIS-Seq-Exact implies endpoint sequentiality** against such uniform Model-A endpoint families.

## 4. Proof construction

### Step 1 — Preprocess all prefix lengths in parallel

For every t = 1,...,T, run P_t(A,t) offline in parallel.

The number of prefix lengths is T, and each preprocessing computation is polynomial-resource, so the total advice/state size remains polynomial whenever T is polynomial in the security parameter.

Store the resulting states s_t.

### Step 2 — Run all endpoint algorithms in parallel

After x is sampled, for every t run Q_t(A,t,x,s_t) in parallel.

For each t, run R independent copies, where R is polynomially large enough that the probability of obtaining at least one correct candidate endpoint at level t is 1-negl(lambda)/T.

No candidate output needs to be independently verified against the unknown correct endpoint.

### Step 3 — Build the candidate graph

At level t, collect the R candidate values

    C_t = {z_{t,1},...,z_{t,R}}.

Add the root x_0=x as level 0.

For every candidate z in C_t, compute

    F_A(z) = -A G^{-1}(z) mod q

in parallel.

If the result equals a candidate at level t+1, create a pointer to that candidate. Otherwise use a null pointer.

Each node has out-degree at most one because F_A is deterministic.

The true endpoint candidates, when present at every level, form the unique path generated from x.

### Step 4 — Find the whole path with pointer jumping

The candidate graph has polynomially many nodes and edges. Standard pointer doubling can find the successor 2^j levels ahead using O(log N) depth per doubling stage for N candidate nodes, and O(log T) doubling stages.

Therefore the path from the root to level T can be recovered in polylogarithmic depth, rather than sequentially walking T edges.

This is possible because all candidate edges have already been evaluated in parallel and the graph is layered with deterministic out-degree one.

### Step 5 — Recover the witness

Once the states x_0,...,x_{T-1} are identified,

    u_t = G^{-1}(x_t)

is computed coordinate-wise.

The stacked u is binary and satisfies the exact staircase relation. Therefore it is a valid OE-SIS-Seq-Exact witness.

## 5. Success probability

The endpoint breaker is assumed only to succeed with non-negligible probability, not necessarily overwhelming probability.

For each prefix length t, repeating R = poly(lambda,T) times makes the probability that C_t contains at least one correct endpoint overwhelming, provided the per-run success is at least inverse-polynomial.

A union bound across the T levels then makes the probability that every true state appears negligible-close to one.

The reduction does not need to know the correct endpoint in advance: the deterministic transition F_A itself supplies all candidate edges, so the correct path can be recognized structurally.

## 6. Important scope restriction

This theorem requires a **uniform family for all prefix lengths t**.

It does NOT show that a hypothetical attack that works only for one isolated T automatically yields a witness solver for that same T.

Thus the remaining gap is now sharply defined:

    fixed-T endpoint breaker
        -> exact witness solver

is unresolved;

but

    uniform all-T endpoint breaker
        -> offline exact SIS-Seq breaker

is reducible.

## 7. Why standard SIS-Seq is still not enough

The reduction targets an offline-preprocessing version because Model A explicitly allows A-dependent preprocessing whose cost is excluded from online sequential depth.

A standard SIS-Seq formulation that counts all computation depth does not automatically absorb arbitrary offline preprocessing.

Therefore the appropriate foundation for our strongest Model-A claim is:

    OE-SIS-Seq-Exact

rather than ordinary LWE/SIS.

## 8. Relation to prior art

Lai–Malavolta explicitly discuss an "Offline Preprocessing Attack" for the fixed-A setting. Their attack precomputes witnesses for basis inputs and achieves logarithmic online depth, but it targets the **relaxed norm-bounded** sequential relation. They also explicitly note that the exact binary variant is unaffected by the known Attema–Ducas / Peikert–Tang attacks.

This is highly relevant: the offline preprocessing model is not artificial, and exact binary is precisely the boundary where the known preprocessing attack does not apply.

## 9. Evidence labels

- PROVEN: exact staircase relation for binary trajectory.
- PROVEN: reduction above at the asymptotic/circuit-construction level, subject to the stated uniform-success condition and offline preprocessing model.
- PLAUSIBLE / EXPERIMENTALLY SUPPORTED: OE-SIS-Seq-Exact hardness, based on prior exact-binary conjecture plus our Step-4 attack search.
- UNRESOLVED: fixed-T endpoint -> exact witness reduction.
- UNRESOLVED: reduction of OE-SIS-Seq-Exact to ordinary LWE/SIS.
- NOT PROVEN: unconditional quantum sequentiality.

## 10. Consequence for Step 5

Step 5 no longer needs to claim that endpoint-only security is completely disconnected from SIS-Seq.

The correct statement is narrower and stronger:

> For uniform all-T endpoint attacks in the fixed-A preprocessing model, a depth-preserving reduction exists to an offline exact-binary SIS-Sequentiality assumption. The assumption itself remains new/fine-grained and is not reduced to ordinary LWE/SIS.

This is the strongest formal foundation obtained so far.
