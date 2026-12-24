# Fixed-Grid Quantum Cascade Boundary Audit

**Date:** 2026-12-24  
**Target:** exact-binary lattice sequential map

\[
F_A(x)=-A G^{-1}(x)\pmod q,\qquad q=2^\ell,\qquad k=n\ell.
\]

## Executive result

The full-cascade audit found a **structural obstruction to a direct stationary one-to-one state-port embedding**: if the bit-dependency graph contains any directed cycle involving distinct state bits, the same physical grid positions cannot serve as both input and output ports in a monotone cascade.

For moving ports, a stronger condition is needed. Strong connectivity of the one-step dependency graph alone does **not** imply that every output port lies beyond every input port in that same transition. However, when a composed block \(F_A^L\) has a complete dependency matrix, every output port of that block must lie beyond every input port. This forces cross-section growth once per such block. In our toy campaigns, complete dependency appeared by \(L=3\) for the tested widths 12, 14 and 16; for width 8, it was not universal even at \(L=4\).

These findings obstruct the direct monotone-cascade route in the tested representations. They do **not** establish a lower bound against arbitrary quantum circuits or all efficiently computable encodings. The exact-binary sequentiality assumption remains conjectural.

The user's independent orientation proof is accepted and closed:

\[
g^T=G^{-1}\circ h^{T-1}\circ A,
\qquad g=G^{-1}\circ A,\quad h=A\circ G^{-1},
\]
with the sign absorbed by replacing uniform `A` with `-A`. No further work should treat the two map orientations as competing candidates.

---

## 1. Cascade geometry being tested

The 2026 paper defines a 2D cascade on an `n × c` grid. The single-qubit gate at cell `(i,j)` is controlled by outputs of the cells immediately above and to its left:

\[
(i-1,j),\qquad (i,j-1).
\]

Therefore every causal path moves monotonically forward in each grid coordinate.

The paper proves Proposition 5.1.1: the 2D cascade can be implemented in depth

\[
O(n\log c)
\]

with `c` ancillas, or the corresponding MultiC1-depth without ancillas.

The same paper states a `d`-dimensional extension as an **Exercise**, not as a separately proved theorem. The proposed bound is

\[
O\!\left(\left(\prod_{j=1}^{d-1}n_j\right)\log c\right)
\]

for a grid `n_1 × ... × n_{d-1} × c` with `O(c)` ancillas. Any use of this higher-dimensional bound is conditional on that exercise being valid in the required model.

Source: https://arxiv.org/abs/2612.27007, Section 5, especially Proposition 5.1.1 and the following exercise.

## 2. Necessary condition for a stationary state interface

Let the state have `k>1` bits. Suppose the input and output bits of one transition are represented by the same `k` distinct physical wire positions in a monotone cascade.

Write the position of state bit `i` as `p_i`. If output bit `j` depends on input bit `i`, there must be a causal path from `p_i` to the position `p_j` holding the corresponding output bit. Monotonicity therefore requires

\[
p_i\le p_j
\]

coordinatewise.

If the dependency digraph contains a directed cycle involving distinct bits,

\[
i_1\to i_2\to\cdots\to i_r\to i_1,
\]

then

\[
p_{i_1}\le p_{i_2}\le\cdots\le p_{i_r}\le p_{i_1}.
\]

Antisymmetry forces all positions on the cycle to be identical, contradicting the requirement that distinct state bits occupy distinct wires.

**Lemma:** A direct stationary one-to-one port embedding into a monotone cascade requires the bit-dependency digraph to be acyclic.

Thus, any nontrivial strongly connected component rules out this particular stationary interface. This argument assumes the same state encoding and the same physical port assignment at input and output; changing the encoding changes the dependency graph and must be analyzed separately.

## 3. Moving ports: the correct block-level condition

A correction is important here: a path of edges in the **one-step dependency graph** does not necessarily represent a dependency inside one transition. Such a path can concatenate dependencies across successive transitions. Therefore one-step strong connectivity alone does not prove that every output port must dominate every input port in a single step.

The valid movement argument uses the dependency graph of a composed block.

Let

\[
P_t=\{p_1(t),\ldots,p_k(t)\}
\]

be the distinct state-port positions at the start of an `L`-step block, and let `Q_t=P_(t+L)` be the output positions after the block.

If the exact dependency matrix of \(F_A^L\) is complete—every output bit depends on every input bit—then each input port has a causal path to each output port. Hence

\[
\forall p\in P_t,\;\forall q\in P_{t+L}:\quad p\le q.
\]

Define the coordinatewise maximum vector

\[
M_t=\left(\max_{p\in P_t}p_1,\ldots,
\max_{p\in P_t}p_{d-1}\right).
\]

Every `q` in `P_(t+L)` must satisfy `q ≥ M_t`. Since the output set contains `k>1` distinct positions, its coordinatewise maximum cannot equal `M_t`: otherwise every output position would equal `M_t`.

Therefore, over each such `L`-step block, at least one cross-section coordinate maximum increases by at least one:

\[
\sum_{r=1}^{d-1}\big(M_{t+L,r}-M_{t,r}\big)\ge1.
\]

If the same fixed `L`-step block is repeated, after `T` iterations the cross-section must have total coordinate extent

\[
\Omega(T/L).
\]

For the proved 2D case, this forces grid height `n=Ω(T/L)`. Proposition 5.1.1 then gives no `o(T)`-depth algorithm through this direct embedding when `L` is a constant independent of `T`. For the proposed `d`-dimensional extension, the corresponding conclusion is conditional because the paper states that extension as an exercise.

This is a geometric obstruction for the specified cascade representation, not a general circuit-depth lower bound.

## 4. Exact dependency experiments

For each sampled matrix, the script enumerates the complete `2^k`-state domain and computes the exact bit-dependency digraph. An edge `i -> j` exists when flipping input bit `i` changes output bit `j` for at least one input state.

### One-step cycles and complete composed maps

| `n` | `ell` | `q` | `k` | Matrices | One-step nontrivial SCC | First tested complete block | Complete instances at that block |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 2 | 4 | 8 | 20 | 20/20 | `L=4` | 18/20 |
| 4 | 3 | 8 | 12 | 20 | 20/20 | `L=3` | 20/20 |
| 7 | 2 | 4 | 14 | 10 | 10/10 | `L=3` | 10/10 |
| 8 | 2 | 4 | 16 | 6 | 6/6 | `L=3` | 6/6 |

One-step mean dependency densities were approximately 0.638, 0.706, 0.636 and 0.626 respectively. The one-step matrices are not complete, but all sampled instances contain a nontrivial strongly connected component. At the listed block lengths, the composed dependency matrix is complete in all tested `k=12,14,16` instances; the `k=8` campaign had two exceptions at `L=4`.

**Interpretation:** the stationary-port lemma is supported by one-step cycles. The moving-port bound uses only the separately tested complete `F_A^L` blocks. The block length `L=3` or `4` is a toy-instance observation, not an asymptotic bound in `k`.

## 5. State-encoding experiments

The stationary-port obstruction could be evaded if an efficient state encoding changed the dependency graph into a DAG. We tested two one-to-one reversible encoding families on small instances.

### 5.1 Linear reversible encodings

For `T=4`, we sampled invertible matrices `P` over `GF(2)` and tested

\[
\widetilde F=P\circ F_A^T\circ P^{-1}.
\]

| State width | Encodings | Mean dependency density | Minimum density | Strongly connected | Complete dependency matrices |
|---:|---:|---:|---:|---:|---:|
| 8 bits | 48 | 0.99967 | 0.98438 | 48/48 | 47/48 |
| 10 bits | 24 | 1.00000 | 1.00000 | 24/24 | 24/24 |

These include general invertible linear basis changes generated by elementary row operations, not merely bit permutations. Gray-code transforms are linear over `GF(2)` and are covered by this family.

### 5.2 Nonlinear reversible encodings

We also sampled efficiently computable reversible state encodings built from random 100-gate circuits using NOT, CNOT, Toffoli and Fredkin gates. For each encoding, we computed

\[
\widetilde F=E\circ F_A^T\circ E^{-1}.
\]

For `n=4`, `ell=2`, `k=8`, with four independently sampled matrices and twenty random nonlinear encodings per matrix and iteration count:

| `T` | Samples including identity | Mean dependency density | Minimum density | Strongly connected | Complete dependency matrices |
|---:|---:|---:|---:|---:|---:|
| 1 | 84 | 0.98084 | 0.51563 | 84/84 | 80/84 |
| 2 | 84 | 0.99479 | 0.78125 | 84/84 | 80/84 |
| 3 | 84 | 0.99833 | 0.93750 | 84/84 | 81/84 |

**Interpretation:** these sampled efficient encodings did not produce an acyclic dependency graph. This is exploratory evidence only. The encodings were random, not optimized, and the test is not exhaustive over all polynomial-size reversible circuits.

## 6. Redundant-state escape attempt: ANF monomial lifting

The next escape route was to encode a state by all square-free monomials up to degree `D`:

\[
\Phi_D(x)=\left(\prod_{i\in S}x_i\right)_{S\subseteq[k],\,|S|\le D}.
\]

This is an injective redundant encoding for `D ≥ 1`, because it includes all degree-one coordinates. Its length is

\[
m_D=\sum_{r=0}^{D}\binom{k}{r}.
\]

An exact linear update on these features exists if and only if every coordinate of `\Phi_D(F_A(x))` has ANF degree at most `D`. If a coordinate has degree greater than `D`, it cannot be expressed as a linear combination of the existing degree-`≤D` monomial features.

For `n=4`, `ell=2`, `q=4`, `k=8`, we exhaustively checked all 256 input states for 12 independently sampled matrices:

| Feature degree `D` | Encoding length `m_D` | Instances with exact one-step closure |
|---:|---:|---:|
| 1 | 9 | 0/12 |
| 2 | 37 | 0/12 |
| 4 | 163 | 0/12 |
| 8 | 256 = `2^k` | 12/12 |

The maximum ANF degree among lifted output features after one transition was 2 for `D=1`, 4 for `D=2`, and 7 or 8 for `D=4`. Full degree `D=8` is closed because it contains the complete Boolean monomial basis.

The maximum ANF degree among output bits of the iterates rose quickly:

| Iterations `T` | Minimum maximum degree | Mean maximum degree | Maximum |
|---:|---:|---:|---:|
| 1 | 2 | 2.00 | 2 |
| 2 | 3 | 3.92 | 4 |
| 3 | 5 | 6.67 | 8 |
| 4 | 7 | 7.92 | 8 |

**Interpretation:** the standard low-degree Carleman/ANF feature lift did not close at degrees 1, 2 or 4 in these samples. The exact closed lift tested here required all `2^k` monomials. This rejects the tested low-degree monomial-lift strategy, not every possible polynomial-size redundant encoding.

## 7. Current assessment

| Route | Result | Classification |
|---|---|---|
| Direct stationary one-to-one cascade ports | Any nontrivial dependency cycle is incompatible with reusing the same distinct ports | Proven structural lemma under stated model |
| Moving ports over a block with complete dependency | The output interface must move forward in the cross-section once per block | Proven structural lemma under stated model |
| Full 2D embedding at constant complete-block length | Cross-section height is `Ω(T/L)`; the published theorem does not supply `o(T)` depth through this embedding | Structural obstruction for this layout |
| Proposed fixed-`d` cascade extension | Same geometry applies, but the depth conclusion is conditional because the paper states the extension as an exercise | Conditional |
| Random linear and nonlinear one-to-one encodings | Nontrivial SCC persisted in all tested samples | Experimentally supported, not exhaustive |
| Low-degree ANF monomial lift | Degrees 1, 2 and 4 failed exact closure; full degree required `2^k` features | Experimentally supported rejection of this restricted lift |
| Other redundant polynomial encodings | Not tested comprehensively | Unresolved |
| Other quantum circuit families / arbitrary preprocessing | Not ruled out | Unresolved |

### Decision

**The direct monotone-cascade embedding is obstructed in the tested representations.** The 2026 1D carry-cascade optimization remains valid for the carry subroutine, but it does not parallelize the complete repeated map. The candidate remains alive but conjectural.

## 8. Important limitations

This audit does not rule out:

- polynomially redundant state encodings beyond the standard monomial lift;
- a non-cascade reversible arithmetic representation;
- an encoding/re-encoding layer that changes the state-port geometry between iterations;
- a new parallelization theorem for dense multi-control/multi-target cascades;
- quantum preprocessing attacks unrelated to the reviewed cascade families.

The random matrix experiments are small finite-domain diagnostics. They do not establish strong connectivity or complete dependency with overwhelming probability for cryptographic parameters.

## 9. Next attack

The next target is a search for **structured polynomial-size redundant encodings** other than monomial lifts. A useful candidate must have:

1. an exact, efficiently computable encoder and decoder;
2. polynomially many physical state wires;
3. a transition representation with sparse/local dependencies;
4. an exact update rule that remains closed under repeated application;
5. a monotone-cascade embedding with full resource accounting.

A lookup-table encoding of size `2^k` is not a polynomial-resource escape.

## 10. Reproduction

```bash
python fixed_grid_cascade_boundary_audit.py --out fixed_grid_cascade_boundary_results.json
python monomial_lift_attack.py --out monomial_lift_results.json
```

The JSON files record sampled matrices and raw measurements.

## 11. References

- Bene Watts, Chen and Helton, *Parallelizing cascades of multicontrolled single qubit unitaries; implications for 2D cascades* (2026): https://arxiv.org/abs/2612.27007
- Lai and Malavolta, *Lattice-Based Timed Cryptography* (2024): https://eprint.iacr.org/2024/540
- Agrawal, Malavolta and Zhang, *Time-Lock Puzzles from Lattices* (2025): https://eprint.iacr.org/2025/047
