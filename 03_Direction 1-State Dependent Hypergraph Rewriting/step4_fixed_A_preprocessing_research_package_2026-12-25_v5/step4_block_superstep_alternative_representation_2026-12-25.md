# Step 4 Research Report: Block-Level Supersteps and Alternative Representations

**Date:** 2026-12-25  
**Scope:** Governing roadmap Step 4 only — attack the complete history-preserving computation of `F_A^T`, with particular focus on arithmetic supersteps and alternative state representations.  
**Status:** Targeted sub-audit completed; Step 4 remains open.

## Executive result

We tested three plausible ways to turn the repeated arithmetic layer into a compact block-level superstep:

1. **Coordinate/row block decomposition:** exploit that the `n` output coordinates of one `F_A` evaluation are computed independently and in parallel.
2. **Low-bit linearization:** exploit the fact that the least-significant output bit of one iteration is linear over `GF(2)`.
3. **Local/sparse block composition:** partition the state into small blocks and hope that the dependency graph remains local enough for small summaries or bounded-width composition.

The experiments show that these structures do not persist through composition. For tested instances with `k=10,12,16,18`, after two iterations almost every output bit depends on every input bit; at `k=18` all tested two-step dependency graphs were complete. The least-significant output bits, which are linear after one iteration, became high-degree Boolean functions after two iterations.

This **rejects simple local/blockwise and low-bit-linear supersteps**. It does not reject every global compact representation and does not establish a quantum depth lower bound.

We also checked the natural Koopman/transition-matrix route. The exact finite-state transition operator is non-unitary whenever `F_A` is non-injective, so standard phase estimation cannot be applied to it directly. A full state-space representation has dimension `2^k`, which is exponential in the security parameter.

## 1. Exact form of the arithmetic layer

Write

\[
C=-A\pmod{2^\ell},\qquad b=G^{-1}(x)\in\{0,1\}^k.
\]

The state update is

\[
x'_r=\sum_{j=0}^{k-1} C_{rj}b_j\pmod{2^\ell},
\qquad r=0,\ldots,n-1,
\]

and the next binary state is

\[
b'=G^{-1}(x').
\]

The `n` row sums are independent within one iteration and can be calculated in parallel using balanced modular-addition trees. This was already part of the one-step circuit architecture. The issue is whether the *next iteration* can be merged into a compact superstep.

For two iterations, each output coordinate has the exact nested form

\[
(F_A^2(x))_r
=\sum_{h=0}^{k-1}C_{rh}\,
\operatorname{bit}_h\!\left(
\left(\sum_{j=0}^{k-1}C_{hj}b_j\right)\bmod 2^\ell
\right)
\pmod{2^\ell},
\]

where `h` is understood as the flattened `(coordinate, bit-position)` index for the intermediate state. This is a compact *description* of two layers, but it is still a nested sum/carry computation: the outer layer needs the actual bit outputs of the inner modular sums.

## 2. Exact Boolean dependency audit

### 2.1 Method

For each small instance, we exhaustively built the complete truth table of `F_A` on all `2^k` input states. For each iterate `F_A^t`, output bit `u` was declared dependent on input bit `v` exactly when there exists at least one input `x` such that flipping bit `v` changes output bit `u`:

\[
\exists x:\quad \operatorname{bit}_u(F_A^t(x))\ne
\operatorname{bit}_u(F_A^t(x\oplus 2^v)).
\]

Every input state and every single-bit flip was checked, so the dependency matrix is exact for each tested map. We also generated a random-map control on the same domain, with `0` fixed to `0`, to retain the already-known fixed point when comparing global dependencies.

This measures Boolean influence/support, not circuit size or circuit depth.

### 2.2 Results

| `k` | `(n, ell)` | Candidate matrices | Mean dependency density at `T=1` | At `T=2` | Fully dependent output bits at `T=2` |
|---:|---:|---:|---:|---:|---:|
| 10 | (2,5) | 12 | 0.8117 | 0.9983 | 9.83 / 10 |
| 12 | (2,6) | 8 | 0.8212 | 0.9939 | 11.75 / 12 |
| 16 | (2,8) | 12 | 0.8594 | 0.9997 | 15.92 / 16 |
| 18 | (3,6) | 6 | 0.8231 | 1.0000 | 18 / 18 |
| 18 | (2,9) | 6 | 0.8570 | 1.0000 | 18 / 18 |

At `T=3`, all tested candidate maps had a complete dependency matrix in these parameter sets. The matched random-map controls were already complete at `T=1` in these finite tests.

### 2.3 Interpretation

The original map has a little less immediate bit influence than a random mapping because the output bits are produced by modular sums. However, this structure is rapidly destroyed by composition. By two iterations, each output bit is influenced by essentially the entire starting state; for both `k=18` parameter shapes, every output bit depended on every input bit in every tested instance.

Consequences:

- A decomposition into independent coordinate/bit blocks does not remain independent after composition.
- A sparse/local dependency graph is not a plausible explanation for a short superstep after two iterations.
- A bounded-width layout relying on small separators between input blocks and output blocks has no support in these tests.

Limitations:

- Dense dependency does not imply a large circuit. Parity depends on every input bit but has a shallow circuit.
- A global arithmetic, spectral, or other structured representation could still exist.
- Small exact domains do not establish an asymptotic theorem about random `A`.

Status: **EXPERIMENTALLY SUPPORTED obstruction to sparse/local block supersteps; not a circuit lower bound.**

## 3. Low-bit linearization audit

### 3.1 Exact one-step fact

For output coordinate `r`, the least-significant bit after one iteration is

\[
\operatorname{LSB}(F_A(x)_r)
=\bigoplus_{j=0}^{k-1}
(A_{rj}\bmod 2)\,b_j.
\]

Thus the one-step LSB projection is exactly linear over `GF(2)`. This suggests a tempting route: perhaps the low-bit plane evolves through a small binary matrix whose powers can be computed quickly.

But at the next step,

\[
\operatorname{LSB}(F_A^2(x)_r)
=\bigoplus_{h=0}^{k-1}
(A_{rh}\bmod 2)\,\operatorname{bit}_h(F_A(x)),
\]

and the `bit_h(F_A(x))` terms include higher bits of modular sums. Those higher bits depend on carries, hence are nonlinear functions of the original `b`.

### 3.2 Exact ANF experiment

We computed the algebraic normal form (ANF) of each output-coordinate LSB by a full Boolean Möbius transform. Unlike the earlier whole-output ANF audit, this test specifically asks whether the apparently linear LSB layer remains linear under iteration.

| `k` | `(n, ell)` | Matrices | Mean LSB ANF degree at `T=1` | At `T=2` | Mean nonzero ANF terms at `T=2` |
|---:|---:|---:|---:|---:|---:|
| 10 | (2,5) | 12 | 1.00 | 7.29 / 10 | 262 / 1,024 |
| 12 | (2,6) | 10 | 1.00 | 10.20 / 12 | 1,485 / 4,096 |
| 16 | (2,8) | 8 | 1.00 | 15.44 / 16 | 30,519 / 65,536 |

At `T=3`, mean LSB degrees were respectively `9.42/10`, `11.70/12`, and `15.56/16`. ANF term density approached one half, which is the typical scale for a random Boolean function's ANF support.

### 3.3 Interpretation

The LSB linear projection is not a closed subsystem. High-bit carries feed into the next iteration's low-bit calculation. Therefore, simply raising `A mod 2` to a power does not compute the LSBs of `F_A^T`.

Status: **PROVEN one-step LSB linearity; EXPERIMENTALLY SUPPORTED rapid loss of LSB linearity after composition; matrix-powering shortcut REJECTED.**

## 4. Koopman / transition-matrix superstep check

Let the full state space be `X={0,1}^k`, with `N=2^k`. Define the deterministic transition matrix

\[
P_A[x,y]=\mathbf 1[y=F_A(x)].
\]

For a row-vector point mass, multiplication by `P_A` advances the state, so `P_A^T` encodes `F_A^T`.

However, if `F_A` is non-injective, two distinct rows of `P_A` are equal. Therefore `P_A` is not unitary. More explicitly, if

\[
d_y=|F_A^{-1}(y)|,
\]

then

\[
P_A^\dagger P_A=\operatorname{diag}(d_y),
\]

while `P_A P_A^dagger` has nonzero off-diagonal entries for pairs of inputs that collide. Thus the transition operator is generally non-normal and non-unitary.

Consequences:

- Standard quantum phase estimation cannot be applied directly to `P_A` as if it were a unitary.
- A unitary dilation must retain enough information to distinguish colliding inputs; that returns us to history/garbage storage.
- A full transition operator has dimension `N=2^k`; explicit full-space diagonalization or table storage is exponential in `k`.

This rejects the *naive* Koopman/phase-estimation route. It does not rule out every possible block-encoding, dilation, or structured operator method; those would need a separate success-probability and workspace analysis.

Status: **PROVEN obstruction to direct unitary phase estimation on the transition matrix; full-state representation is exponential.**

## 5. Literature boundary: pointer chasing is not our security proof

Carolan, Gilani and Vempati, *Quantum Advantage and Lower Bounds in Parallel Query Complexity*, ITCS 2025, study pointer chasing where the input is an **oracle for an otherwise unknown function** `X`. Their Theorem 16 includes a sequential quantum query lower bound

\[
Q(\mathrm{POINTER}_{N,T})=\Omega(T)
\]

for the pointer-chasing problem (their task outputs the last bit of `X^T(0)`). They also analyze deterministic and randomized parallel-query complexity.

This is a useful black-box benchmark: when the function is hidden behind an oracle, learning the next pointer creates a genuine adaptive query chain.

It does **not** prove our construction secure. In our fixed-`A` model, `A` is public and `F_A` has a succinct arithmetic circuit. The adversary can compute function values locally instead of being charged an oracle query for every one-step evaluation. Their theorem is therefore not transferable without a new reduction that embeds our public arithmetic family into the pointer-chasing oracle model while preserving the attack resources.

The same paper also shows that some unrelated total Boolean functions can have very large parallel quantum advantages. It is another reason not to infer a general quantum depth lower bound merely from an apparently serial dependency graph.

Reference: [Carolan, Gilani and Vempati, arXiv:2410.02665](https://arxiv.org/abs/2410.02665); [ITCS 2025 proceedings](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ITCS.2025.31). See Theorem 16 and Appendix C, especially the pointer-chasing bounds.

## 6. Verdict for the block-superstep subtask

| Candidate shortcut | Finding | Status |
|---|---|---|
| Parallelize independent rows within one iteration | Works; already captured by balanced addition trees | **KNOWN ONE-STEP PARALLELISM** |
| Compose coordinate blocks independently across iterations | Dependencies become essentially complete by `T=2` in tested instances | **REJECTED as sparse/local decomposition** |
| Evolve only the LSB plane using `(A mod 2)^T` | LSB plane is not closed; ANF degree rapidly approaches `k` | **REJECTED** |
| Direct Koopman matrix phase estimation | Transition operator is non-unitary for non-injective maps | **REJECTED as direct route** |
| Full transition matrix / exact global table | Works in principle with `2^k`-scale state-space resources | **EXPONENTIAL BASELINE** |
| Arbitrary global compact representation of `F_A^T` | Not covered by these tests | **UNRESOLVED** |

### Overall result

\[
\boxed{\text{No compact block-level superstep was found.}}
\]

This is a scoped negative result. It narrows the plausible shortcuts to genuinely global representations or preprocessing, but it is not a lower bound against all polynomial-size quantum circuits.

## 7. Step 4 ledger update

Newly completed sub-audits:

- Exact bit-dependency graph of `F_A^t` for small exhaustive domains.
- Low-bit linearization / matrix-powering audit.
- Direct Koopman transition-matrix unitarity check.
- Literature comparison with quantum pointer chasing, with applicability limitation recorded.

Step 4 remains **IN PROGRESS**. No `o(T)` quantum endpoint algorithm has been found, and no arbitrary-circuit `Omega(T)` lower bound has been proved.

## 8. Immediate next Step 4 task

The sparse/local routes have now been tested. The next task should be a **global structured-representation audit**:

1. Study bounded-width algebraic branching programs / decision diagrams beyond the previously tested ROBDD variable orders.
2. Check whether the transition operator admits a useful low-rank or low-displacement representation that avoids the full `2^k` state space.
3. Analyze block-encodings or unitary dilations of the non-normal Koopman operator, including normalization and success probability over `T` steps.
4. Check whether fixed-`A` preprocessing can build a reusable global representation with polynomial size, not merely target-specific data.

Do not repeat ANF density, ordinary block tables, or path pebbling without a new representation or theorem.

## 9. Reproducibility files

- `step4_block_dependency_audit.py` — exact full-domain bit-dependency audit for `k<=20`.
- `step4_block_dependency_audit_fast.py` — NumPy-vectorized dependency audit.
- `step4_low_bit_linearization_audit.py` — exact ANF audit of output LSBs.
- `step4_block_dependency_summary.csv` — combined dependency measurements.
- `step4_low_bit_linearization_summary.csv` — combined LSB ANF measurements.

The CSVs retain per-matrix data. All random seeds are fixed in the scripts for reproducibility.
