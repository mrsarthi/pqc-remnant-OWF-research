# Reversible Arithmetic and 2026 Cascade-Embedding Audit

**Date:** 2026-12-24  
**Target:** exact-binary lattice map

\[
F_A(x)=-A G^{-1}(x)\pmod{q},\qquad q=2^\ell,
\]
with \(x\in\mathbb Z_q^n\), \(A\in\mathbb Z_q^{n\times n\ell}\), and state width \(k=n\ell\).

## Executive result

This test produced one important positive structural finding and one unresolved limitation:

1. **The ripple-carry carry-propagation chain inside each modular addition is exactly a 1D multicontrolled cascade.** The December 2026 cascade theorem therefore applies to this subroutine and gives an exact QNC implementation of carry propagation in \(O(\log\ell)\) depth with \(O(\ell)\) ancillas.
2. **We did not construct a valid 2D-cascade embedding of the full \(F_A^T\) computation.** The theorem's 2D result applies to a specific local grid: each single-qubit target gate is controlled by the outputs of the immediately preceding cell above and the cell to its left. Our full iteration remains a multi-bit state transition with dense dependence between successive states.
3. The carry-chain compression reduces the depth of an arithmetic subroutine. It does **not** by itself reduce the number of dependent map iterations from \(T\) to \(o(T)\).

**Security verdict:** no endpoint-sequentiality break was constructed. Quantum preprocessing remains unresolved. The candidate remains alive but conjectural.

---

## 1. Exact reversible implementation of one map step

Write the \(k=n\ell\) binary coordinates of \(G^{-1}(x)\) as \(b_0,\ldots,b_{k-1}\). For output coordinate \(r\),

\[
F_A(x)_r=\sum_{j=0}^{k-1} b_j(-A_{r,j})\pmod{2^\ell}.
\]

The implementation constructs each controlled constant term and combines the \(k\) terms using a balanced tree of out-of-place modular additions. The clean reversible oracle is

\[
O_F:|x\rangle|z\rangle\longmapsto
|x\rangle|z\oplus\operatorname{bits}(F_A(x))\rangle.
\]

The input is retained. This is important because \(F_A\) is not assumed injective, so an in-place map \(|x\rangle\mapsto|F_A(x)\rangle\) is not generally a unitary.

### Implementation components

- Coherent CNOT fan-out of input bits to the required constant terms.
- Parallel preparation of the coefficient-bit terms.
- Balanced tree of modular additions, independently for each output coordinate.
- Copy of the output into the oracle target register.
- Reverse computation to clean all arithmetic work registers.

The circuit is composed of CNOT and Toffoli gates. The verifier checks the exact computational-basis mapping and that temporary work registers return to zero.

## 2. Ripple-carry versus prefix carry-lookahead

Two clean out-of-place adders were built:

- `ripple`: explicit linear carry recurrence.
- `cla`: an independently written reversible Brent–Kung/Blelloch-style prefix scan. It is **not** a reproduction of the Draper–Kutin–Rains–Svore (DKRS) QCLA circuit.

### Adder verification

For both adders:

- Every pair \((a,b)\) was checked exhaustively for widths \(\ell=2,\ldots,8\).
- 1,000 random pairs were checked at each width \(\ell=9,\ldots,32\).
- All outputs equalled \(a+b\bmod 2^\ell\), and all scratch registers returned to zero.

### Selected adder resource counts

The depth below is a conservative ASAP schedule of the actual CNOT/Toffoli gate list, with no two gates sharing a wire in a layer.

| Width \(\ell\) | Adder | Depth | Gates | Qubits | Toffoli |
|---:|---|---:|---:|---:|---:|
| 8 | Ripple | 22 | 89 | 47 | 28 |
| 8 | Prefix | 25 | 179 | 87 | 60 |
| 16 | Ripple | 38 | 185 | 95 | 60 |
| 16 | Prefix | 33 | 407 | 194 | 136 |
| 32 | Ripple | 70 | 377 | 191 | 124 |
| 32 | Prefix | 39 | 875 | 413 | 292 |

The prefix circuit eventually reduces the depth of an isolated addition, but it uses substantially more gates and qubits.

### Full one-step \(F_A\) oracle

Parameters: \(n=2\), one independently sampled matrix \(A\) per width, with \(\ell\in\{8,16,32\}\). The oracle was tested on 64, 32, and 8 random basis inputs respectively. All tested outputs matched the direct arithmetic definition; all temporary scratch registers returned to zero.

| \(\ell\) | Method | Oracle depth | Gates | Qubits | Toffoli |
|---:|---|---:|---:|---:|---:|
| 8 | Ripple | 92 | 5,832 | 1,329 | 1,680 |
| 8 | Prefix | 138 | 11,232 | 2,529 | 3,600 |
| 16 | Ripple | 144 | 25,028 | 5,492 | 7,440 |
| 16 | Prefix | 206 | 52,556 | 11,630 | 16,864 |
| 32 | Ripple | 224 | 103,188 | 22,224 | 31,248 |
| 32 | Prefix | 284 | 228,684 | 50,196 | 73,584 |

**Interpretation:** in this unoptimized full-oracle implementation, the custom prefix adder loses to ripple on total depth, gate count and qubits. Its isolated-adder depth advantage is outweighed by the much larger fan-out and prefix-network overhead in the balanced sum tree. These numbers are implementation measurements, not lower bounds or optimal circuit costs.

## 3. Important positive result: the carry chain is a 1D cascade

For one addition, define

\[
p_i=a_i\oplus b_i,\qquad g_i=a_i b_i,
\]

and the carry recurrence

\[
c_1=g_0,\qquad
c_{i+1}=g_i\oplus(p_i c_i),
\quad i=1,\ldots,\ell-2.
\]

The carry computation can be staged as follows:

1. Compute all \(p_i\) and \(g_i\) in parallel.
2. Preload each carry target \(c_{i+1}\) with \(g_i\) using parallel CNOTs.
3. Apply the sequence

   \[
   T_i=\operatorname{Toffoli}(p_i,c_i\ ;\ c_{i+1}),
   \qquad i=1,\ldots,\ell-2.
   \]

4. Copy sum bits \(s_i=p_i\oplus c_i\), then reverse the carry computation and clean the scratch.

Each \(T_i\) is a 2-MultiC1 gate (Toffoli). Its target \(c_{i+1}\) is one of the controls of the next gate \(T_{i+1}\). The other control \(p_{i+1}\) is a fresh side input. Therefore the carry chain matches the 1D multicontrolled-cascade definition.

### Exact theorem parameters

For \(\ell\ge4\):

- Cascade length: \(m=\ell-2\).
- Every gate has two controls, so \(\tau_j=1\).
- \(\tau_{\max}=1\), and \(m_{>1}=0\).
- Carry-chain wires: \(m+1\) carry wires plus \(m\) propagate controls, totalling \(2m+1\).

Bene Watts, Chen and Helton (2026), Theorem 1.2.1, item 1, gives an exact QNC implementation with depth

\[
O(\log(\tau_{\max}+1)+\log m)=O(\log\ell)
\]

and at most

\[
m+m_{>1}-1=m-1=\ell-3
\]

ancillas for this chain.

**Classification:** exact structural match to a published theorem. The mapping script exhaustively validates the underlying Boolean carry recurrence at small widths and randomly checks larger widths. The theorem's actual CSD-based parallelized circuit has not been generated or benchmarked in this package.

**Consequence:** a naive linear-depth ripple carry chain is not the best quantum-depth implementation of this subroutine. This is a real internal parallelization opportunity, not an attack on \(F_A^T\) as a whole.

## 4. Why this does not yet break the full iteration

The carry theorem compresses a particular chain *inside an addition*. The complete \(F_A\) oracle also contains:

- multiple output-coordinate dot products;
- a tree of additions combining many controlled terms;
- input-bit fan-out and term preparation;
- multiple output bits that become the complete input state of the next iteration.

No exact mapping has been constructed from the entire multi-output sum tree, or from the full \(T\)-iteration dependency graph, to a 2D cascade grid.

The 2026 paper defines a 2D cascade on an \(n\times c\) grid so that each single-qubit gate at \((i,j)\) is controlled by the outputs of the immediate predecessor cells \((i-1,j)\) and \((i,j-1)\). Its proposition gives QNC depth \(O(n\log c)\) with \(c\) ancillas (and MultiC1-depth \(O(n\log c)\) without ancillas).

Two implications:

1. If the iteration axis is the long grid dimension \(n=T\), the stated bound is \(O(T\log c)\), which is not an \(o(T)\)-depth attack.
2. A potentially dangerous route would be an explicit polynomial-resource embedding with the iteration axis as the wide dimension \(c=T\) and grid height \(n=\operatorname{poly}(k)\). That would yield a candidate depth \(O(\operatorname{poly}(k)\log T)\). **No such embedding has been found for this dense full-state transition.** The local two-predecessor condition is much stronger than merely having a reversible arithmetic circuit.

Thus, we have ruled out neither every possible grid embedding nor every quantum circuit-compilation attack. The full 2D embedding question remains open.

## 5. Serial iteration resource projection

The clean oracle retains each input state and writes the next state to a fresh register. This is a valid straightforward coherent unrolling, not a lower bound. For the measured \(n=2,\ell=32\) circuits, the simple projection to \(T=16\) was:

| Method | One-step depth | Projected depth at \(T=16\) | Projected gates | Total qubits with arithmetic workspace reused |
|---|---:|---:|---:|---:|
| Ripple implementation | 224 | 3,584 | 1,651,008 | 23,184 |
| Prefix implementation | 284 | 4,544 | 3,658,944 | 51,156 |

This remains linear in \(T\) for the straightforward unrolling. The carry-chain theorem may reduce the per-iteration depth factor, but it does not remove the dependency from \(x_t\) to \(x_{t+1}\).

## 6. Verdict

- **Reversible arithmetic implementation:** experimentally validated on the stated basis inputs.
- **Ripple carry as 1D multicontrolled cascade:** exact structural match; theorem gives \(O(\log\ell)\) depth with \(O(\ell)\) ancillas.
- **Custom prefix adder:** isolated addition improves depth at larger \(\ell\), but full-oracle implementation is less efficient in this pilot.
- **Full \(F_A\) embedding in the 2026 2D cascade:** not established.
- **Full \(F_A^T\) sublinear-depth attack:** not found.
- **Quantum preprocessing / endpoint sequentiality:** unresolved; no proof of security.

**Decision: KEEP the candidate. Do not claim quantum security. The next attack should focus on whether the entire repeated full-state map admits a polynomial-overhead embedding into a 2D (or fixed-dimensional) cascade with the iteration count on the wide axis.**

## 7. Reproducibility files

- `reversible_lattice_arithmetic.py`: exact clean CNOT/Toffoli circuits for ripple/prefix adders and one-step lattice oracle.
- `quantum_arithmetic_results_ell8.json`, `quantum_arithmetic_results_ell16.json`, `quantum_arithmetic_results_ell32.json`: raw measurements and sampled matrix/input data.
- `carry_cascade_mapping_test.py`: exact carry-chain structural mapping and recurrence checker.
- `carry_cascade_mapping_results.json`: mapping parameters and verification counts.

## 8. References

- Bene Watts, Chen, Helton, *Parallelizing cascades of multicontrolled single qubit unitaries; implications for 2D cascades* (2026), arXiv:2612.27007: https://arxiv.org/abs/2612.27007
- Bene Watts, Chen, Helton, Slote, *Quantum precomputation: parallelizing cascade circuits and the Moore–Nilsson conjecture is false* (2025), arXiv:2510.04411: https://arxiv.org/abs/2510.04411
- Draper, Kutin, Rains, Svore, *A logarithmic-depth quantum carry-lookahead adder* (2006), quant-ph/0406142: https://arxiv.org/abs/quant-ph/0406142
- Cuccaro, Draper, Kutin, Moulton, *A new quantum ripple-carry addition circuit* (2004), quant-ph/0410184: https://arxiv.org/abs/quant-ph/0410184
