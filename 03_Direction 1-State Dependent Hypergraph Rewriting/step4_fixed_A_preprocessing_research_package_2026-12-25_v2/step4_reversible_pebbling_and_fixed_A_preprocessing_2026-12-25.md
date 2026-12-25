# Step 4 Research Report: Reversible Pebbling and Fixed-A Preprocessing

**Date:** 2026-12-25  
**Governing roadmap:** Step 4 — Complete the quantum-preprocessing attack  
**Scope of this report:** reversible pebbling/history compression; quantum/classical time-space trade-offs; first fixed-A cache-precomputation experiment.  
**Not covered:** later SIS-Seq assumption work, final parameter selection, TLP proof, or signature design.

## Executive result

No polynomial-resource sublinear-depth attack was found.

The strongest new result is an applicability result: the explicit iteration circuit has a **path-shaped macro dependency graph**. Published parallel reversible-pebbling theory applies to that graph and shows how to reduce memory/space-time costs, but a legal pebbling of that unchanged path still needs at least **T macro-rounds**. This rules out reversible pebbling as a way to fast-forward the existing chain. It does **not** rule out a different circuit representation of `F_A^T` that avoids the path graph entirely.

A first fixed-A cache attack was also formulated and tested on small instances. The public fixed point `0` gives almost exactly the same cache-hit behaviour as a random mapping conditioned to have the same fixed point. An idealized cache whose entries were chosen with full knowledge of the entire small functional graph also did not outperform random mappings in the sampled instances. The idealized cache selection is not a polynomial-time preprocessor, so this is diagnostic evidence only.

**Current Step 4 status: IN PROGRESS.**

---

## 1. Exact target and scope

The current function is

\[
F_A(x)=-A G^{-1}(x)\pmod{2^\ell},\qquad q=2^\ell,\qquad k=n\ell,
\]

with `x` represented by `k` bits and the matrix `A` fixed throughout one challenge.

The fixed-A attacker receives `A` before the fresh uniform challenge `x`. It may preprocess `A`, retain classical data and quantum advice, and then compute

\[
F_A^T(x).
\]

The target remains an online-depth shortcut

\[
D_{\rm online}(T)=o(T)
\]

with polynomial preprocessing, total storage, circuit size and meaningful success probability.

The governing roadmap specifically requires reversible pebbling/history management and quantum time-space trade-offs as parts of Step 4. It also says that a complete applicability audit is acceptable, but absence of an attack is not a lower-bound proof.

## 2. Reversible pebbling: exact graph match

At the macro-iteration level, the explicit computation is the path

\[
X_0\rightarrow X_1\rightarrow X_2\rightarrow\cdots\rightarrow X_T,
\qquad X_i=F_A^i(x).
\]

Each node holds a `k`-bit state. A transition from `X_i` to `X_{i+1}` is the clean reversible oracle

\[
U_{F_A}:|X_i\rangle|0\rangle\mapsto |X_i\rangle|F_A(X_i)\rangle.
\]

The predecessor is retained. Erasing a computed state is allowed only when the predecessor needed to recompute it is available, which is the essential reversible-pebbling constraint.

### 2.1 Parallel reversible pebbling result

Blocki, Holman and Lee define a **parallel reversible pebbling game** for quantum circuits. Their rules explicitly model the no-deletion constraint: a node can only be removed when its parents are available, and nodes used to create/remove other nodes must remain available in the appropriate round. Their line-graph application is directly relevant to repeated-function iteration.

For a line graph of `N` nodes, they give a parallel reversible space-time upper bound

\[
\Pi^{\leftrightarrow,\parallel}_{st}(L_N)
=O\!\left(N^{1+\frac{2}{\sqrt{\log N}}}\right),
\]

which is `N^(1+o(1))`. This improves on the naive store-all strategy's quadratic space-time cost in their pebble model. The paper also explains that PBKDF2/BCRYPT-style repeated hashing are naturally modeled by a line graph.

**Relevance to our construction:** our macro state-dependency graph is also a line. The result gives a more sophisticated way to schedule reversible computation and reduce the width-times-rounds resource cost. It does not remove the serial dependency between successive states.

### 2.2 Path-depth lower bound inside the pebbling model

Let `tau(i)` be the earliest round in which node `X_i` is pebbled. Under the line-graph rule, `X_i` can be added only if its parent `X_(i-1)` was pebbled at the end of the previous round. Therefore

\[
\tau(i)\ge \tau(i-1)+1.
\]

By induction,

\[
\boxed{\tau(T)\ge T.}
\]

This remains true even when a round can add/remove many independent pebbles in parallel. Parallelism can improve how memory is scheduled, but it cannot create `X_(i+1)` before `X_i` exists in this fixed path-DAG model.

**Important limitation:** this is a lower bound for schedules that compute the chain through the explicit path of intermediate values. It is **not** a lower bound for every possible quantum circuit computing the endpoint. A different algebraic, quantum, or representation-level circuit might not correspond to this path DAG. That is exactly the open fast-forwarding question.

### 2.3 Bennett checkpointing

Bennett's reversible-simulation theorem gives general time-space trade-offs. In particular, a computation using ordinary time `T` and space `S` can be reversibly simulated with time `O(T^(1+epsilon))` and space `O(S log T)`, or with linear time and space `O(S T^epsilon)`, for any fixed `epsilon > 0`.

For our iteration, this means history need not always be stored as all `T` states (`O(Tk)` state bits). Checkpoint/recomputation schedules can reduce stored state registers at the cost of extra transition evaluations.

This is a **memory optimisation**, not a fast-forward attack. The straightforward full-history implementation remains the simpler linear-depth construction; a checkpoint schedule does not make the dependency chain shorter.

## 3. Measurement-assisted pebbling: spooky pebble game

Kornerup, Sadun and Soloveichik's 2025 paper formalizes the spooky pebble game, which uses intermediate Hadamard-basis measurements and adaptive phase corrections.

Their results include, for `epsilon` in `(0,1]`, a simulation of a classical computation of time `T` and space `S` using

\[
O(T/\epsilon)\text{ gates},\qquad
O(T^\epsilon S^{1-\epsilon})\text{ qubits}.
\]

The important distinction is that this reduces **quantum** storage, not total storage: classical bits plus qubits are not reduced by the spooky-pebbling transformation. The paper also gives tighter trade-offs for smaller qubit bounds.

For our attacker model:

- Intermediate measurements and classical feed-forward must be allowed; excluding them would weaken the attacker.
- Spooky pebbling is therefore relevant to the memory accounting.
- Its stated benefit is qubit recycling / quantum-space reduction, not sublinear sequential depth.
- It does not evade the path dependency when the computation still follows `X_0 -> X_1 -> ... -> X_T`.

We therefore do **not** count spooky pebbling as an `o(T)` attack. We do count it as a relevant memory/time-space technique that must be included in the attacker model.

## 4. Fixed-A full-table preprocessing: exact exponential baseline

For a fixed `A`, define binary-lifting tables

\[
J_0(u)=F_A(u),\qquad
J_{i+1}(u)=J_i(J_i(u)).
\]

Then `J_i(u)=F_A^(2^i)(u)`. If tables are available for all `u` and all `i <= floor(log_2 T)`, the attacker writes `T` in binary and evaluates `F_A^T(x)` with at most `O(log T)` table lookups.

The table contains approximately

\[
2^k\cdot k\cdot\lceil\log_2(T+1)\rceil
\]

bits, plus indexing overhead. Building it takes `O(2^k log T)` table-composition work after the one-step table is built.

This is an exact generic fast-forward for any finite function. Its cost is exponential in `k`, so it is outside the intended polynomial-preprocessing model. It gives a concrete resource boundary, not a security proof.

## 5. Partial fixed-A cache attack

We studied a partial cache that can be built for a set of states `S`.

Choose an online cutoff `d`. During preprocessing, store

\[
R[s,t]=F_A^{T-t}(s),\qquad s\in S,\quad 0\le t\le d.
\]

After receiving `x`, iterate `F_A` and check whether the current state enters `S` within `d` steps. If

\[
F_A^t(x)=s\in S,
\]

then output `R[s,t]` instead of performing the remaining `T-t` iterations.

The table has `|S|(d+1)` endpoint records, each `k` bits, apart from membership/indexing overhead. The cache succeeds on the coverage set

\[
C_d(S)=\{x:\exists t\le d,\ F_A^t(x)\in S\}.
\]

This is a genuine fixed-A preprocessing strategy. A useful cache requires both high coverage and small `d`.

### 5.1 Known fixed-point cache: `S={0}`

The construction has the publicly known fixed point

\[
F_A(0)=0.
\]

If the challenge orbit reaches zero, the remaining endpoint is known to be zero. This is a particularly cheap, implementable cache: no matrix-specific graph search is needed.

We tested uniform starting states for sampled matrices and compared them against random mappings conditioned to have the same fixed point (`f(0)=0`).

| Parameters | Samples | Cutoff `d` | Candidate hit fraction | Random map with `f(0)=0` |
|---|---:|---:|---:|---:|
| `n=2, ell=3, k=6, N=64` | 5,000 | 1 | 3.102% | 3.105% |
| | | 2 | 4.568% | 4.586% |
| | | 4 | 7.235% | 7.278% |
| | | 8 | 11.033% | 11.491% |
| | | 16 | 13.802% | 14.572% |
| | | 32 | 14.338% | 14.925% |
| `n=2, ell=4, k=8, N=256` | 1,000 | 1 | 0.775% | 0.777% |
| | | 2 | 1.161% | 1.160% |
| | | 4 | 1.885% | 1.886% |
| | | 8 | 3.153% | 3.212% |
| | | 16 | 5.370% | 5.447% |
| | | 32 | 7.125% | 7.081% |
| | | 64 | 7.398% | 7.208% |

**Observation:** no material cache advantage is visible in these samples compared with random mappings that have the same known fixed point.

### 5.2 Best-centre cache diagnostic

We also considered an idealized cache where `S` is selected to maximize `|C_d(S)|` after seeing the entire small functional graph. This is stronger than a feasible polynomial preprocessor because finding the best centres may itself require examining the full graph.

For `n=2, ell=3, N=64`, 1,000 sampled candidate maps were compared with 1,000 random mappings. Results:

| Cutoff `d` | Cache centres `M=|S|` | Candidate coverage | Random-map coverage |
|---:|---:|---:|---:|
| 1 | 1 | 6.409% | 7.695% |
| 2 | 1 | 13.769% | 15.438% |
| 4 | 1 | 29.880% | 32.984% |
| 8 | 1 | 53.905% | 60.594% |
| 16 | 1 | 68.030% | 76.633% |
| 1 | 2 | 12.631% | 14.377% |
| 2 | 2 | 25.694% | 27.767% |
| 4 | 2 | 51.200% | 54.772% |
| 8 | 2 | 78.803% | 85.717% |
| 16 | 2 | 88.494% | 94.047% |

The candidate maps were not easier to cover than random mappings in these tests. This does **not** establish a large-parameter bound: the state spaces are only 64 states, and centre selection was omniscient rather than polynomial-time.

## 6. Quantum-state precomputation caveat

A fixed-A attacker could prepare a state such as

\[
|\Phi_A\rangle=2^{-k/2}\sum_{u\in\{0,1\}^k}|u\rangle|F_A(u)\rangle.
\]

But this is not automatically a reusable random-access lookup table. Projecting the first register onto a particular challenge `x` succeeds with probability `2^-k` for one uniformly weighted copy. Amplitude amplification or more elaborate programmable-processor techniques require additional state-preparation resources/copies and must be charged to preprocessing and online work. No polynomial-resource method was identified that turns this one state into deterministic evaluation for arbitrary fresh `x`.

This is a warning against treating a compact quantum state as if it were free QRAM. It is not a lower bound against all quantum advice strategies.

## 7. Offline-precomputation lesson from iterated hashing

Unruh's analysis of iterated hashing explicitly observes that a time-capsule based on the fixed public value `H^(T+1)(0)` is not secure against precomputation: the attacker can compute that value before receiving the capsule. The paper then studies a security notion excluding offline oracle queries and a transformation to handle precomputation.

The lesson for our fixed-A model is precise: the challenge `x` must be freshly sampled and unavailable until after A-dependent preprocessing. If `x` (or the exact puzzle instance) is predictable or revealed early, the attacker can precompute its endpoint directly. This is not an attack on the fresh-x model; it is a requirement on the challenge-timing specification.

## 8. New 2026 quantum-TLP literature: important but not an L1 attack

Ananth and Lin (arXiv:2609.38894, submitted 2026-09-30) construct quantum time-lock puzzles in the quantum random-oracle model. Their puzzle is a **quantum state** built using BB84 states and random-oracle tags. They claim generation in one oracle round, solving in at most `T` oracle rounds, and security against polynomial-width quantum adversaries using `o(T)` rounds.

This is an important current benchmark for the broader TLP goal. It is **not** a fast-forwarding attack on our function and does not establish security of `F_A`: the security lever is a single-copy unclonable quantum puzzle, whereas our current L1 endpoint game is a classical deterministic function of `(A,x)`. Per the governing roadmap, this paper belongs to later TLP architecture comparison, not a reason to change the current Step 4 target.

## 9. Findings and status

| Item | Status | Reason |
|---|---|---|
| Reversible pebbling of the explicit iteration path | **APPLICABILITY AUDIT COMPLETE; NO FAST-FORWARD** | It trades space/time; path requires at least `T` macro-rounds. |
| Bennett checkpointing/history compression | **MEMORY TRADE-OFF, NOT ATTACK** | Reduces stored history by recomputation; does not shorten the path. |
| Parallel reversible pebbling | **NO `o(T)` PATH-DAG ATTACK** | Parallel pebble moves do not break the serial predecessor chain. |
| Spooky pebbling/intermediate measurements | **MEMORY OPTIMIZATION, NOT ATTACK** | Reduces qubits but not total storage; no depth shortcut shown. |
| Full binary-lifting table | **GENERIC FAST-FORWARD, EXPONENTIAL PREPROCESSING** | Requires `Theta(2^k k log T)` table bits. |
| Known fixed-point cache at zero | **NO ADVANTAGE OBSERVED** | Matches random mappings conditioned on the same fixed point in tested cases. |
| Omniscient best-centre partial cache | **NO ADVANTAGE OBSERVED IN SMALL TESTS** | Candidate coverage was below random-map baseline; not polynomially constructible by assumption. |
| Arbitrary quantum advice/precomputed state | **UNRESOLVED** | No compact reusable evaluation method found; no general lower bound. |

### What this report does NOT prove

It does not prove

\[
D_{\rm online}(T)=\Omega(T)
\]

for every polynomial-resource quantum algorithm computing `F_A^T(x)`. It only rules out fast-forwarding through the unchanged path-DAG pebbling representation and reports the cache experiments above.

## 10. Next research task — stay within Step 4

The next task is to make the partial-cache attack **polynomially constructible** and scale the experiment:

1. Use `n=2, ell=5` (`k=10`, `N=1024`) and larger sampled matrices.
2. Test a polynomial-time preprocessor that samples candidate states, measures their one-step in-degree, explores bounded reverse neighborhoods, and greedily selects `S`.
3. Account for the preprocessing evaluations, table size `M(d+1)k`, and online depth `d` separately.
4. Compare against random mappings conditioned on `f(0)=0`.
5. Extend to multiple fresh challenges sharing the same `A` and determine whether a single cache amortizes across them.
6. Treat quantum advice/QRAM separately; do not assume an exponentially large table or uncharged random access.

The success criterion is an actual polynomial-resource algorithm with non-negligible coverage and `d=o(T)`. If no such cache appears, record the result as an attack-family audit, not a sequentiality proof.

---

## References

1. C. H. Bennett, “Time/Space Trade-Offs for Reversible Computation,” *SIAM Journal on Computing* 18 (1989), 766–776. https://doi.org/10.1137/0218053
2. J. Blocki, B. Holman, S. Lee, “The Parallel Reversible Pebbling Game: Analyzing the Post-Quantum Security of iMHFs,” TCC 2022 / arXiv:2110.04191. https://arxiv.org/abs/2110.04191
3. N. Kornerup, J. Sadun, D. Soloveichik, “Tight Bounds on the Spooky Pebble Game: Recycling Qubits with Measurements,” *Quantum* 9, 1636 (2025). https://quantum-journal.org/papers/q-2025-02-18-1636/
4. A.-J. Quist, A. Laarman, “Trade-offs between classical and quantum space using spooky pebbling,” arXiv:2401.10579 (2024). https://arxiv.org/abs/2401.10579
5. D. Unruh, “Revocable quantum time-capsules,” 2013, Appendix G / iterated hashing. https://kodu.ut.ee/~unruh/publications/qtc.pdf
6. P. Ananth, Y.-T. Lin, “Quantum Time-Lock Puzzles in the Quantum Random Oracle Model,” arXiv:2609.38894 (2026-09-30). https://arxiv.org/abs/2609.38894
7. Governing research roadmap, Pastebin, Section 0 and Step 4. https://pastebin.com/enUXxM1U
