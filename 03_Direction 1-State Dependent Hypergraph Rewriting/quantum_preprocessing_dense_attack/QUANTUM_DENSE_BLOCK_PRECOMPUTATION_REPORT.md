# Quantum Dense-Block Precomputation Attack — Results

**Date:** 2026-12-24  
**Target:** exact-binary lattice iteration

\[
F_A(x)=-A G^{-1}(x)\pmod q,\qquad q=2^\ell,
\]
with state width \(k=n\ell\) bits.

## Executive verdict

**No sublinear-depth quantum attack was constructed. The ordinary blockwise-precomputation routes tested here do not provide a shortcut for repeated iterations. The general multi-control / multi-target quantum-cascade case remains unresolved.**

The key structural distinction is:

- One application of \(F_A\) is additive in the binary-decomposition bits and admits an exact Four-Russians-style block table.
- The map \(F_A^T\) rapidly develops cross-block interactions in the tested instances. Its ANF and tested ROBDD representations become much less compact.
- The relevant 2025/2026 quantum-precomputation theorems cover special cascade topologies. Our natural reversible computation is a repeated **\(k\)-control / \(k\)-target block cascade**. We found no theorem in the reviewed papers that directly covers that cross-case.

This is a structural attack audit, not a quantum circuit synthesis result, not a quantum lower bound, and not evidence that all quantum preprocessing attacks fail.

---

## 1. Exact circuit model and the missing case

Let \(k=n\ell\). A safe reversible realization of one classical iteration is

\[
O_F:|x\rangle|z\rangle\longmapsto |x\rangle|z\oplus F_A(x)\rangle.
\]

Equivalently,

\[
O_F=\sum_{x\in\{0,1\}^k}|x\rangle\langle x|\otimes X^{F_A(x)}.
\]

Thus one step is naturally controlled by a \(k\)-bit state and acts on a \(k\)-bit target register. To compute an iterate without assuming \(F_A\) is a permutation, use fresh registers:

\[
|x_0,0,\ldots,0\rangle\xrightarrow{O_F^{(0,1)}}
|x_0,x_1,0,\ldots\rangle\xrightarrow{O_F^{(1,2)}}\cdots.
\]

The whole computation is therefore a cascade of block gates with **k control bits and k target bits per stage**.

### Why the reviewed cascade results do not immediately settle it

1. **Bene Watts–Chen–Helton–Slote (2025),** [Quantum precomputation](https://arxiv.org/abs/2510.04411), Theorem 1.2 handles cascades of controlled \(k'\)-qubit unitaries with a single control qubit per stage. Its exact no-ancilla depth bound is \(O(4^{k'}+m^2 2^{k'})\). This is a multi-target result, but not a \(k\)-bit-control / \(k\)-bit-target result.
2. **Bene Watts–Chen–Helton (2026),** [Parallelizing cascades of multicontrolled single qubit unitaries](https://arxiv.org/abs/2612.27007), Theorem 1.2.1 handles cascades of multicontrolled **single-target** gates. It gives an exact \(O(\log m)\) MultiC1-depth construction with no ancilla, and alternatives compiled to one-/two-qubit gates with stated ancilla/depth trade-offs. Its 2D construction assumes a grid where \(U_{i,j}\) is controlled by its two immediate predecessors \((i-1,j)\) and \((i,j-1)\), yielding \(O(n\log c)\) depth for an \(n\times c\) grid.

Our transition block lies at the intersection: many control bits and many target bits. Expanding it into \(k\) one-target gates does not automatically create the 2026 one-dimensional staircase: the \(k\) outputs within one iteration are computed from the previous state and do not depend on one another. Treating the whole step as a block-controlled unitary instead returns us to the multi-control / multi-target case, not covered directly by either theorem.

A conversion using extra work wires or a different gate decomposition might still exist. No resource-preserving conversion has been established here.

---

## 2. Exact one-step block-table precomputation

Write \(u=G^{-1}(x)\in\{0,1\}^k\), and partition its bits into blocks of width \(b\):

\[
u=(u^{(1)},u^{(2)},\ldots,u^{(r)}),\qquad r=\lceil k/b\rceil.
\]

Because the base map is linear in \(u\), precompute

\[
T_j[s]=-A_j s\pmod q
\]

for every \(b\)-bit block value \(s\). Then

\[
F_A(x)=\sum_{j=1}^{r}T_j[u^{(j)}]\pmod q.
\]

This identity is exact. Its raw table storage is

\[
S_{\rm block}=\lceil k/b\rceil 2^b k\quad\text{bits},
\]
versus \(S_{\rm full}=k2^k\) bits for the full truth table.

### Reproducible one-step verification

All inputs were enumerated and the partial vectors recombined exactly:

| Parameters | Block width | Block table | Full truth table | Ratio |
|---|---:|---:|---:|---:|
| \(n=4, q=4, k=8\) | 3 | 160 bits | 2,048 bits | 7.81% |
| \(n=5, q=4, k=10\) | 3 | 260 bits | 10,240 bits | 2.54% |
| \(n=4, q=8, k=12\) | 3 | 384 bits | 49,152 bits | 0.78% |

**Interpretation:** this is a compact way to evaluate one application. It does not evaluate \(F_A^2\) or \(F_A^T\) in one lookup. The next iteration consumes the newly computed state, so a one-step table still leaves the \(T\) dependent rounds.

---

## 3. Does the additive block decomposition survive iteration?

For a function \(g:\{0,1\}^k\to\mathbb Z_q^n\), a representation as a sum of independent block functions

\[
g(x)=\sum_j h_j(x_{B_j})\pmod q
\]

requires every mixed finite difference across variables in different blocks to vanish:

\[
\Delta_i\Delta_jg(x)=g(x\oplus e_i\oplus e_j)-g(x\oplus e_i)-g(x\oplus e_j)+g(x)=0\pmod q.
\]

For every pair \((i,j)\), we exhaustively tested all assignments to the other \(k-2\) input bits. We draw an interaction edge when the mixed difference is nonzero for at least one assignment and output coordinate. A complete graph means no nontrivial partition of input bits into independent additive blocks can work.

### Results

| State width | Instances | \(T=1\) density | \(T=2\) density | \(T=3\) density | \(T=3\) complete graphs |
|---:|---:|---:|---:|---:|---:|
| \(k=8\) | 20 | 0% | 94.82% | 100% | 20/20 |
| \(k=10\) | 10 | 0% | 98.89% | 100% | 10/10 |
| \(k=12\) | 6 | 0% | 100% | 100% | 6/6 |

For all tested instances, the interaction graph remained complete at \(T=4,5\). The base map has zero mixed interactions, as expected from linearity in its binary input. Repeated composition quickly creates pairwise cross-block interactions.

**Interpretation:** the exact Four-Russians additive split for \(F_A\) does not carry over to the tested iterates. This only rejects that particular additive block-sum strategy. General non-additive precomputation and circuit rewrites remain possible.

---

## 4. Compact truth-table representation diagnostics

We computed exact algebraic normal forms (ANFs) and reduced ordered binary decision diagrams (ROBDDs) for each output bit of \(F_A^T\).

- ANF count = number of nonzero monomials across all output bits.
- ANF degree = largest monomial degree.
- ROBDD count = total nonterminal nodes over all output bits. We tested natural/reverse variable orders and a small set of random permutations; the “best” count below is only the best among those tested, not a globally optimal BDD ordering.

### At \(T=5\)

| State width | Instances | Mean ANF support / dense maximum | Mean max degree | Mean best-tested ROBDD nodes |
|---:|---:|---:|---:|---:|
| \(k=8\) | 20 | 951.85 / 2,048 (46.5%) | 7.8 / 8 | 513 |
| \(k=10\) | 10 | 5,118.6 / 10,240 (50.0%) | 10 / 10 | 2,177 |
| \(k=12\) | 6 | 24,580.7 / 49,152 (50.0%) | 12 / 12 | 8,249 |

The best-tested ROBDD node counts at \(T=5\) are approximately \(2\cdot 2^k\) across these three toy widths. The ANF support approaches half of all possible output-bit/monomial pairs, and the maximum degree saturates at \(k\).

**Interpretation:** these exact toy functions look increasingly random-like under these two representations after a few iterations. Neither ANF density nor ROBDD size is a lower bound on general arithmetic-circuit or quantum-circuit size. A compact circuit may exist in a different representation.

---

## 5. Quantum Dynamic Programming applicability

[Quantum Dynamic Programming](https://arxiv.org/abs/2403.09187) studies recursions of quantum states whose next unitary depends on the previous quantum state, and its efficient result requires a suitable fast spectral-convergence condition. Our problem is a deterministic classical function iteration. Its safe quantum circuit encoding uses a fixed oracle on a preserved input register and a fresh target register; it is not directly the state-dependent unitary recursion in that paper. No fast spectral convergence property for this lattice map has been formulated or established.

**Decision:** QDP is not a direct attack in its published form. A new reduction would be needed to connect its assumptions to endpoint computation for \(F_A^T(x)\).

---

## 6. Overall attack assessment

| Route | Result | Classification |
|---|---|---|
| One-step Four-Russians block table | Exact compact decomposition verified exhaustively | Proven identity; toy verification |
| Reuse that additive table for later iterates | Pairwise mixed interactions rapidly become complete | Experimentally supported rejection of this restricted strategy |
| ANF compression of \(F_A^T\) | Support becomes dense and degree saturates in small tests | Experimental structural diagnostic |
| ROBDD compression | Tested ordering sizes grow on the order of \(2^k\) in these small tests | Experimental structural diagnostic |
| 2025 single-control / multi-target cascade theorem | Does not directly cover \(k\)-bit controls | Literature model mismatch |
| 2026 multicontrol / single-target cascade theorem | Does not directly cover \(k\)-bit targets with block-to-block fan-out | Literature model mismatch |
| 2026 2D local cascade theorem | Its local two-predecessor grid is not the direct dense transition block | Literature model mismatch |
| General \(k\)-control / \(k\)-target quantum precomputation | No construction or lower bound established | **Unresolved** |

### What this does and does not show

- We found no polynomial-resource, sublinear-depth endpoint algorithm through the additive block-table, ANF, ROBDD, or directly applicable published cascade routes tested here.
- This does not prove that such an algorithm does not exist.
- We did not synthesize or optimize a fault-tolerant quantum circuit for real parameters.
- We did not establish a quantum lower bound.
- The exact-binary sequentiality assumption remains conjectural.

**Decision: KEEP the candidate; do not claim quantum security. Do not close the quantum attack phase yet.**

---

## 7. Next experiment

Build an explicit reversible arithmetic-circuit DAG for one iteration, with at least two implementations:

1. Ripple-carry conditional-add network.
2. Carry-lookahead / prefix-add network.

Then build the repeated \(T\)-step circuit and test whether its dependency graph can be embedded into the 2026 2D cascade model or a controlled generalization without an exponential increase in ancillas, gate count, or circuit description size. Measure:

- quantum circuit depth;
- total one-/two-qubit gate count;
- ancilla count and peak live qubits;
- control fan-out and routing/swap overhead;
- preprocessing time and description size;
- whether the optimized circuit still computes the endpoint for arbitrary fresh \((A,x)\).

A speedup that only makes one iteration cheaper is not a sequentiality break. The decisive target remains a meaningful \(o(T)\) online depth with polynomial preprocessing, gate count, and memory.

---

## 8. Reproduction

Run from this directory:

```bash
python dense_precomputation_attack.py --n 4 --ell 2 --instances 20 --max-t 5 --random-orders 6 --out results_n4_q4.json
python dense_precomputation_attack.py --n 5 --ell 2 --instances 10 --max-t 5 --random-orders 4 --out results_n5_q4.json
python dense_precomputation_attack.py --n 4 --ell 3 --instances 6 --max-t 5 --random-orders 4 --out results_n4_q8.json

python block_interaction_test.py --n 4 --ell 2 --instances 20 --max-t 5 --out block_interaction_n4_q4.json
python block_interaction_test.py --n 5 --ell 2 --instances 10 --max-t 5 --out block_interaction_n5_q4.json
python block_interaction_test.py --n 4 --ell 3 --instances 6 --max-t 5 --out block_interaction_n4_q8.json

python four_russians_block_table.py --n 4 --ell 2 --block-bits 3 --out four_russians_n4_q4.json
python four_russians_block_table.py --n 5 --ell 2 --block-bits 3 --out four_russians_n5_q4.json
python four_russians_block_table.py --n 4 --ell 3 --block-bits 3 --out four_russians_n4_q8.json
```

All random seeds are fixed in the package outputs or command defaults. All experiments are exact exhaustive finite-domain checks for the stated toy dimensions.

## References

- Lai and Malavolta, *Lattice-Based Timed Cryptography* (2024): https://eprint.iacr.org/2024/540
- Bene Watts, Chen, Helton and Slote, *Quantum precomputation* (2025): https://arxiv.org/abs/2510.04411
- Bene Watts, Chen and Helton, *Parallelizing cascades of multicontrolled single qubit unitaries; implications for 2D cascades* (2026): https://arxiv.org/abs/2612.27007
- Son, Gluza, Takagi and Ng, *Quantum Dynamic Programming* (2025): https://arxiv.org/abs/2403.09187
