# Quantum-preprocessing applicability audit for the exact-binary lattice iteration

**Date:** 2026-12-24  
**Target:** `F_A(x) = -A G^{-1}(x) mod q`, with `q = 2^ell` and state width `k = n*ell` bits.  
**Status:** Structural applicability audit completed; generalized dense-cascade attack remains open.

## Executive result

**No direct application of the three reviewed quantum-parallelization techniques has been established. This is not a quantum-security proof and not a completed attack against every possible quantum-preprocessing method.**

The central structural mismatch is that one iteration of the lattice function is naturally a **k-bit-control / k-bit-target** reversible oracle. The relevant published cascade results cover (a) one-bit control with a k-qubit target, or (b) multiple controls with a one-qubit target in a special cascade layout. They do not directly cover a repeated dense transition in which the entire k-bit state controls all k output bits at every step.

A separate exact exhaustive toy experiment found that the Boolean dependency graph becomes dense quickly for the tested small instances. This makes the sparse 2D-cascade model a poor direct fit in those instances. It does not establish a circuit-depth lower bound.

**Current classification:** literature applicability gap identified; no attack constructed; endpoint sequentiality remains conjectural and unresolved.

---

## 1. Exact reversible circuit model

Let `k = n*ell` and encode `x in Z_q^n` as `k` bits. For a possibly non-injective `F_A`, an in-place map `|x> -> |F_A(x)>` is not generally a unitary. A correct clean reversible oracle is

\[
O_{F_A}: |x\rangle|z\rangle \longmapsto
|x\rangle|z\oplus \operatorname{bits}(F_A(x))\rangle.
\]

It preserves the input and XORs the computed output into a fresh `k`-bit register. `O_F` is its own inverse. To evaluate `F_A^T(x_0)`, use `T+1` state registers:

\[
|x_0\rangle|0^k\rangle\cdots|0^k\rangle
\xrightarrow{O_F^{(0,1)}}
|x_0\rangle|x_1\rangle|0^k\rangle\cdots
\xrightarrow{O_F^{(1,2)}}\cdots
\xrightarrow{}
|x_0,x_1,\ldots,x_T\rangle.
\]

The straightforward circuit uses `k(T+1)` state qubits, plus the arithmetic work qubits required by one oracle. Its naive depth is `T * D_F`, where `D_F` is the reversible depth of one exact map evaluation. Its size is `T * S_F`, where `S_F` is the one-step reversible gate count.

Each oracle block is a multiplexed operation with:

- **control/input register:** `k` qubits containing `x_t`;
- **target/output register:** `k` qubits receiving `F_A(x_t)`;
- **control dependence:** in general, every output bit may depend on many or all bits of the previous state.

This is a repeated `k`-control / `k`-target cascade, not a chain with a single control bit.

The model matches the exact function family introduced by Lai–Malavolta. Their paper explicitly treats post-quantum sequentiality as a conjectural assumption, not a theorem: https://opencryptology.org/2024/540.pdf

## 2. Quantum-precomputation result from 2025

Bene Watts, Chen, Helton and Slote, *Quantum precomputation: parallelizing cascade circuits and the Moore–Nilsson conjecture is false* (arXiv:2510.04411; later published in 2026):

- The Moore–Nilsson staircase of singly-controlled one-qubit gates can be exactly compressed to logarithmic depth.
- Their broader control-cascade theorem treats `m` controlled `k`-qubit unitaries, but each stage is controlled by **one control qubit**. The exact no-ancilla depth bound stated in Theorem 1.2 is `O(4^k + m*2^(2k))`; the paper gives additional width/depth trade-offs when ancillas and approximation are allowed.
- Its blockwise precomputation uses a small control register to select among the target unitaries.

Source: https://arxiv.org/abs/2510.04411

**Applicability to our function:** not direct. Our stage selection is not determined by one control bit. It is determined by all `k` bits of `x_t`, and the target is also a `k`-bit state register. Substituting our full state width for the paper's target width while silently keeping a one-bit control would be an invalid application of the theorem.

A brute-force extension that branches over all possible `k`-bit controls has `2^k` possible control values. That gives an exponential-size lookup/precomputation route, not a polynomial-resource shortcut. This observation only rules out the naive full truth-table strategy; it is **not** a lower bound against structured or more clever preprocessing.

## 3. Quantum-precomputation result from 16 December 2026

Bene Watts, Chen and Helton, *Parallelizing cascades of multicontrolled single qubit unitaries; implications for 2D cascades* (arXiv:2612.27007, v1 dated 16 Dec 2026):

- The 1D theorem treats a cascade of multicontrolled **single-qubit-target** gates. Its gates follow a staircase layout: the target wire of one gate becomes a control for the next, supplemented by the control wires in that gate's bundle.
- The paper gives QNC depth `O(log(tau_max+1) + log m)` with at most `m + m_{>1} - 1` ancillas, plus an alternate depth/ancilla trade-off. It also gives `O(log m)` depth when counting multicontrolled single-qubit gates as basic gates.
- Its 2D result concerns a grid where each gate is controlled by outputs of its neighbours in the preceding row and column. The stated depth is `O(n log c)` with `c` ancillas (or the corresponding multicontrolled-gate depth without ancillas).

Source: https://arxiv.org/abs/2612.27007

**Applicability to our function:** not direct in the published form.

A bit-level implementation of one `F_A` step gives `k` target bits whose values are Boolean functions of the previous `k`-bit state. As a quantum operation, this is a **general k-bit-controlled multiplexer** on each target, not generally one AND-type multi-controlled gate: a generic Boolean output predicate may require many control patterns/minterms (up to `2^k`). All `k` target functions also reuse the same `k`-bit input register. Repeating that block creates dense all-to-all dependencies from one state layer to the next.

The 2026 1D theorem's staircase control layout is not the same as a repeated dense `k`-to-`k` dependency layer. Its gates are multicontrolled one-qubit unitaries in a special wire arrangement; it does not automatically compile an arbitrary Boolean multiplexer with up to `2^k` control patterns. The 2D theorem has local two-parent dependencies, whereas our tested map rapidly exhibits dependence on the full previous state. Copying the shared control state into distinct bundles would itself require a fan-out/copy network and additional qubits; the published theorem does not automatically absorb that network or establish a sublinear-depth implementation for this structure.

This is an **applicability gap**, not a proof that no reduction exists.

## 4. Quantum Dynamic Programming (QDP)

Son, Gluza, Takagi and Ng, *Quantum Dynamic Programming*, arXiv:2403.09187 (published in Physical Review Letters 134, 180602, 2025):

- The paper defines a quantum recursion of the form `|psi_(t+1)> = Uhat[psi_t] |psi_t>`, where the recursion-step unitary depends on the previous quantum state.
- Its exponential depth reduction uses memorized intermediate quantum states and relies on conditions including fast spectral convergence toward a fixed point.
- The improvement comes with a substantial circuit-width/memory trade-off.

Sources: https://arxiv.org/abs/2403.09187 and https://journals.aps.org/prl/abstract/10.1103/PhysRevLett.134.180602

**Applicability to our function:** not direct under the current formulation. `F_A` is a fixed classical function applied to a classical state; its next-step rule is not a unitary that changes as a function of the whole previous quantum state. If `F_A` is non-injective, it must be lifted to a reversible oracle that retains the previous state and writes the next state to a fresh register. We have not established the QDP fixed-point/spectral-convergence hypotheses for this computation. QDP therefore does not currently give a shortcut for `F_A^T(x)`.

This does not rule out a different reformulation that satisfies QDP's hypotheses; none has been constructed.

## 5. Exact exhaustive Boolean-structure experiment

### Design

- `q = 4`, `ell = 2`, `n = 4`, so `k = n*ell = 8` input bits.
- `A` has shape `4 x 8`, with entries sampled independently and uniformly from `Z_4`.
- 20 independently seeded matrices: seeds `2600` through `2619`.
- For each matrix, exhaustively enumerate all `2^8 = 256` inputs.
- Compute the exact Boolean truth table for `F_A^T` at `T = 1,...,5`.
- For every output bit, count each input bit as a dependency if toggling that input bit changes the output somewhere in the exhaustive truth table.
- Compute each output bit's exact algebraic normal form (ANF) degree over `GF(2)` by a Möbius transform.

The reproducible script is `quantum_preprocessing_structure_test.py`; raw measurements are in `quantum_preprocessing_structure_results.json`.

### Results

| T | Mean dependency density | Output bits depending on all 8 inputs (mean of 8) | Mean maximum ANF degree |
|---:|---:|---:|---:|
| 1 | 0.6305 | 0.45 | 2 |
| 2 | 0.9094 | 4.95 | 4 |
| 3 | 0.9883 | 7.50 | 7 |
| 4 | 1.0000 | 8.00 | 8 |
| 5 | 1.0000 | 8.00 | 8 |

At `T=4` and `T=5`, every output bit in every one of the 20 tested instances depended on every one of the 8 input bits. The full dependency density was exactly 1.0 in all 20 instances at both depths.

### Interpretation

The tiny instances rapidly lose sparse/local Boolean dependency structure. This is evidence against a direct representation as the paper's sparse 2D cascade in these tested cases.

**It is not** evidence of a quantum circuit-depth lower bound. Dense Boolean dependency does not prove that no quantum identity, arithmetic representation, or other circuit transformation can parallelize the iteration. The experiment is only an exact small-instance structural diagnostic.

## 6. Resource accounting and limits

| Route | Resource implication | What can be concluded |
|---|---|---|
| Straight reversible evaluation | `k(T+1)` state qubits, plus one-step arithmetic ancillas; depth `T*D_F`; size `T*S_F` | Gives a correct upper-bound construction, not a lower bound |
| 2025 one-bit-control cascade theorem | Applies when each k-qubit target operation is selected by one control qubit | Our k-bit control register is outside the stated model |
| 2026 multicontrolled one-qubit cascade theorem | Applies to the paper's staircase control layout | Our repeated state transition has shared dense k-bit controls and k output targets per layer |
| 2026 2D cascade theorem | Each grid gate has local predecessor controls from the prior row/column | Our tested dependency graph is dense, not this local two-parent grid |
| Full truth-table precomputation | At least `2^k` input cases, each with a k-bit output, or `k*2^k` output bits before metadata | Exponential brute-force route; not a general lower bound |
| QDP | Requires a suitable state-dependent quantum recursion and fast spectral convergence | Those hypotheses have not been established for this fixed classical map |

A low-depth attack is only a cryptanalytic break if it has a meaningful depth advantage **and** its total circuit size, qubit count, preprocessing time/memory, uniformity, and success probability fit the declared adversary model. A theoretical depth bound with exponential ancillas is not automatically a practical or cryptographic break; conversely, an impractically large circuit does not prove a lower bound.

## 7. Verdict

**What this audit established:**

1. The exact iteration has a natural reversible representation as a cascade of `k`-bit-control / `k`-bit-target oracle blocks.
2. The reviewed 2025 theorem is for one-bit control with a `k`-qubit target; it does not directly cover the full-state control register.
3. The reviewed 2026 theorem covers multicontrolled one-qubit targets in a staircase layout and a sparse 2D grid; it does not directly cover repeated dense `k`-to-`k` dependencies.
4. QDP's stated state-dependent-recursion and fast-spectral-convergence conditions are not presently met by the construction.
5. The exact toy experiment shows rapid densification of Boolean dependencies at `k=8`.

**What this audit did not establish:**

- No quantum lower bound for `F_A^T(x)`.
- No proof that all quantum preprocessing attacks require exponential resources.
- No proof of post-quantum sequentiality.
- No realistic-parameter quantum circuit synthesis or quantum hardware benchmark.

**Decision:** Keep the candidate alive, but leave quantum preprocessing unresolved. Do not write “quantum attacks cleared” or “quantum secure.”

## 8. Next attack to run

The next precise target is a **dense multi-control / multi-target cascade attack**:

1. Start with the exact clean oracle `O_F` and its k-bit input and target registers.
2. Attempt to generalize the 2025 quantum precomputation identity from a one-bit control to a `k`-bit control for the special translation multiplexor `z -> z XOR F_A(x)`.
3. Determine whether the resulting decomposition has unavoidable `2^k` dependence, or whether the algebraic structure of `F_A` permits a compact representation.
4. Separately test whether the 2026 multicontrolled-cascade lemma can absorb the shared-control fan-out network without restoring `Omega(T)` depth or requiring exponential width.
5. Count online depth, circuit size, preprocessing time/memory, qubits/ancillas, and success probability. Work with fresh random `(A,x)` after preprocessing.
6. Treat any toy instance as structural evidence only; the decisive question is asymptotic scaling in `k`, `T`, and the allowed resources.

Only after this targeted gap is examined should the planned quantum-attack phase be considered complete. Formal security games and the chained-TLP proof remain separate subsequent tasks.

---

## References

1. Lai and Malavolta, *Lattice-Based Timed Cryptography*, ePrint 2024/540: https://opencryptology.org/2024/540
2. Bene Watts, Chen, Helton and Slote, *Quantum precomputation: parallelizing cascade circuits and the Moore–Nilsson conjecture is false*, arXiv:2510.04411: https://arxiv.org/abs/2510.04411
3. Bene Watts, Chen and Helton, *Parallelizing cascades of multicontrolled single qubit unitaries; implications for 2D cascades*, arXiv:2612.27007: https://arxiv.org/abs/2612.27007
4. Son, Gluza, Takagi and Ng, *Quantum Dynamic Programming*, arXiv:2403.09187: https://arxiv.org/abs/2403.09187
