# Partial-Sum / Carry-State Lift Audit

**Date:** 2026-12-24  
**Target:** exact-binary lattice map

\[
F_A(x)=-A G^{-1}(x)\pmod{q},\qquad q=2^\ell,
\]
with \(x\in\mathbb Z_q^n\), \(A\in\mathbb Z_q^{n\times k}\), and \(k=n\ell\).

## Executive result

An exact polynomial-size redundant arithmetic encoding was constructed and exhaustively checked on small instances. It stores:

1. the current state \(x\);
2. every partial sum used to compute each output coordinate of \(F_A(x)\);
3. the carry-in bits for every conditional-constant addition in those partial sums.

The lift has \(O(k^2)\) bits and is exactly closed on valid encoded states. Each partial-sum update has a local bit-level recurrence with three inputs: the current partial-sum bit, the current input bit, and the incoming carry. It produces two outputs: the next partial-sum bit and the next carry.

This creates a promising **local systolic-array representation** of the arithmetic. It is not yet a quantum-cascade embedding. In particular, the two-output tile, the broadcast of each input bit to many arithmetic tiles, and the boundary wiring between iterations have not been mapped to the exact single-target predecessor structure of the 2026 cascade result.

**Verdict:** exact lift and local arithmetic recurrence established; fixed-dimensional cascade embedding and any \(o(T)\)-depth endpoint algorithm remain unresolved.

---

## 1. Exact partial-sum lift

Write the exact binary decomposition as

\[
b(x)=G^{-1}(x)=(b_0,\ldots,b_{k-1})\in\{0,1\}^k.
\]

For each output row \(r\), define partial sums

\[
S_{r,0}(x)=0,
\]

\[
S_{r,j+1}(x)=S_{r,j}(x)-A_{r,j}b_j(x)\pmod q,
\qquad j=0,\ldots,k-1.
\]

Then, exactly,

\[
S_{r,k}(x)=-\sum_{j=0}^{k-1}A_{r,j}b_j(x)
=F_A(x)_r\pmod q.
\]

Define the partial-sum lift

\[
\Lambda_A(x)=\left(x,\{S_{r,j}(x)\}_{r,j}\right).
\]

Because \(x\) is retained, \(\Lambda_A\) is injective.

The endpoint vector is directly recoverable from the last partial sums:

\[
F_A(x)=\big(S_{0,k}(x),\ldots,S_{n-1,k}(x)\big).
\]

Given a valid lifted state, the next canonical lifted state is obtained by reading those endpoints as \(x'=F_A(x)\), extracting \(b(x')\), and recomputing the same prefix recurrence. Thus the lift is exactly closed on its valid image:

\[
\Lambda_A(x)\longmapsto\Lambda_A(F_A(x)).
\]

This is an exact representation identity, not a claim that the lift makes the map invertible or hard.

### 1.1 State size

There are \(k\) bits for \(x\) and \(n(k+1)\) partial-sum words of \(\ell\) bits each:

\[
L_{\rm sum}=k+n(k+1)\ell=k^2+2k.
\]

This is quadratic in the original state width \(k\), not exponential.

---

## 2. Add explicit carry state

For each row \(r\) and term \(j\), let

\[
c_{r,j}= -A_{r,j}\pmod{2^\ell}.
\]

Then the partial-sum transition is a conditional constant addition:

\[
S_{r,j+1}=S_{r,j}+b_j c_{r,j}\pmod{2^\ell}.
\]

For bit position \(i\), write the current partial-sum bit as \(s_i\), the coefficient bit as \(a_i=\operatorname{bit}_i(c_{r,j})\), and the input bit as \(b_j\). Define

\[
t_i=b_j a_i,
\qquad p_i=s_i\oplus t_i,
\qquad g_i=s_i t_i.
\]

With carry-in \(u_0=0\), the exact ripple recurrence is

\[
u_{i+1}=g_i\oplus(p_i u_i),
\]

\[
s'_i=p_i\oplus u_i.
\]

The output word \(s'\) is \(S_{r,j+1}\). The carry-in bits \(u_1,\ldots,u_{\ell-1}\) are determined uniquely by the same recurrence.

Define the carry-augmented lift by storing these carry-in bits for every row and term in addition to \(x\) and all partial sums.

The stored carry count is

\[
L_{\rm carry}=nk(\ell-1)=k^2-nk.
\]

Therefore the total lift size is

\[
\begin{aligned}
L_{\rm full}
&=k+n(k+1)\ell+nk(\ell-1)\\
&=2k^2+2k-nk\\
&=O(k^2).
\end{aligned}
\]

The carry lift is injective because it still contains \(x\), and it is exactly closed because all stored sums and carry bits are deterministic functions of \(x\) and \(A\).

---

## 3. Local systolic-array interpretation

Each arithmetic tile is indexed by \((r,j,i)\): output row, summand index, and bit position.

Its local inputs are:

- \(S_{r,j,i}\): partial-sum bit before adding term \(j\);
- \(b_j\): the current input bit for term \(j\);
- \(u_{r,j,i}\): carry entering bit position \(i\).

Its two outputs are:

- \(S_{r,j+1,i}\): the updated partial-sum bit, flowing along the term axis \(j\);
- \(u_{r,j,i+1}\): the next carry, flowing along the bit axis \(i\).

Thus the arithmetic dependencies have a local two-direction structure:

\[
\text{partial sum flows in }j,
\qquad
\text{carry flows in }i.
\]

The input bit \(b_j\) is a shared side input for all bit positions \(i\) and all output rows \(r\).

This is the key new observation: after augmenting the state with partial sums and carries, the dense word-level dot product can be described as a regular local recurrence, rather than as an opaque \(k\)-to-\(k\) state transition.

### 3.1 Exact reversible gate gadget for one tile

Let `a` be the public coefficient bit, `b` the current input bit,
`s` the partial-sum bit, and `c` the incoming carry. The term bit is
`t = a AND b`, and the outputs are:

\[
s' = s\oplus t\oplus c,
\qquad
c' = (s t)\oplus(s c)\oplus(t c).
\]

The carry identity is the algebraic-normal-form expression for the
majority function. Since `a` is public:

- If `a=0`, then `s'=s XOR c` and `c'=s AND c`.
- If `a=1`, then `s'=s XOR b XOR c` and
  `c'=(s AND b) XOR (s AND c) XOR (b AND c)`.

A clean reversible basis-oracle gadget writes these two outputs into
fresh zero targets while preserving all three input bits:

- `a=0`: two CNOTs into the sum target and one Toffoli into the carry target;
- `a=1`: three CNOTs into the sum target and three Toffolis into the carry target.

An exhaustive test of all 16 combinations `(a,s,b,c)` passed with zero
failures. The script is `local_tile_gate_test.py`; raw rows are in
`local_tile_gate_results.json`.

**Important cascade limitation:** this gadget applies multiple gates to
the same sum target, and (when `a=1`) multiple Toffolis to the same carry
target. The 2026 theorem's cascade is a sequence of single-target
multicontrolled gates in which each stage target becomes the next stage's
main control. Our tile's parity and majority outputs are not one literal
minterm-controlled gate. They can be written as a constant number of
minterm/Toffoli operations, but those operations share an output target;
we have not transformed that micro-gadget into the theorem's cascade
form with distinct targets and the required predecessor wiring.

The paper defines an `s-MultiC1` gate as a single-qubit unitary with
`s` open/closed controls, and separately discusses general multiplexers.
Its conversion of closed-open multiplexers applies to the main/topmost
cascade control, not arbitrary side-control bundles. Therefore the local
sum/carry recurrence is not yet a valid single cascade cell. See the
paper's Sections 1.1–1.2.1 and 5. This is a precise applicability gap,
not a proof that no larger constant-size gadget or alternative encoding
can work.


### 3.2 Why the 2025 one-control / multi-qubit-target theorem is not an immediate fit

At the word level, one partial-sum step is

\[
S_{j+1}=S_j+b_j c_j\pmod{2^\ell}.
\]

It is tempting to call this a one-bit-controlled translation on an
\(\ell\)-qubit accumulator and apply the 2025 quantum-precomputation
theorem. But the full sequence has the form

\[
\prod_{j=0}^{k-1} C_{b_j}(T_{c_j})
\]

acting repeatedly on the **same evolving accumulator register**. The
control bits \(b_j\) are independent bits of the input; they are not the
single control wire passed from one target block to the next in the
2025 control-cascade architecture. In that paper's Definition 1.1, the
cascade has a chain of distinct \(k\)-qubit target blocks and one control
wire between successive blocks (the circuit acts on \(km+1\) qubits).

If we unroll the accumulator into fresh registers \(S_j\), then the next
stage must receive the whole \(\ell\)-bit accumulator value as input to
its update, not merely one control bit. That leaves the one-control
assumption. Conversely, the 2026 theorem handles multicontrolled
**single-qubit** target gates, not an \(\ell\)-qubit accumulator block.

Thus the accumulator chain lies in the cross-case between the two
published results. Neither theorem, as stated, directly supplies a
sublinear-depth parallelization of this partial-sum sequence.

### 3.3 The term updates commute: the j-chain is not an inherent sequential path

For a fixed output row `r`, let

\[
T_{r,j}^{(b_j)}(S)=S+b_jc_{r,j}\pmod q,
\qquad c_{r,j}=-A_{r,j}\pmod q.
\]

For any two terms `i` and `j`,

\[
T_{r,i}^{(b_i)}(T_{r,j}^{(b_j)}(S))
=S+b_jc_{r,j}+b_ic_{r,i}
=T_{r,j}^{(b_j)}(T_{r,i}^{(b_i)}(S)).
\]

Thus all conditional translations commute. The prefix chain is an
exact, local representation, but the summand order is not a source of
sequential hardness. The endpoint can already be computed by forming
all terms `b_j*c_{r,j}` in parallel and reducing them with a balanced
tree of modular additions. For `k` terms this gives `O(log k)` addition
levels (times the depth of one modular adder), rather than a forced
`k`-stage accumulation.

This changes how the lift should be used: it is potentially useful as a
local space-time encoding across repeated **iterations**, but the term
axis `j` must not be mistaken for an inherently serial computation. The
unresolved attack is whether the entire sequence of state transitions
across `T` iterations can be reorganized, not whether one dot product's
partial sums can be parallelized.

### Important mismatch with the published 2D cascade

The 2026 cascade paper defines a 2D cascade whose gate at \((i,j)\) is a **single-qubit unitary** controlled by the outputs at its immediate predecessor cells \((i-1,j)\) and \((i,j-1)\). Its Proposition 5.1.1 gives depth \(O(n\log c)\) for an \(n\times c\) grid.

Our arithmetic tile is not yet one such cell:

1. It has two outputs (sum and carry), while a cascade cell has one target qubit.
2. Its sum rule is parity and its carry rule is majority. Each is a constant-size reversible Boolean function, but the tested CNOT/Toffoli gadget applies multiple gates to the same output target. It is not one literal-control MultiC1 cell, and we have not converted it to a cascade-compatible distinct-target gadget.
3. It has a shared input-bit control \(b_j\), which must be made available to many tiles.
4. Each output row uses the same vector of input bits, so fan-out and routing must be counted.
5. The endpoint bits of one iteration must be wired as the input-bit controls for the next iteration.

These are finite, structured problems, but they are not solved merely by observing local arithmetic dependencies.

The paper states the fixed-dimensional extension as an **Exercise**. Section 4 above supplies a derivation for the explicit predecessor-control grid definition used here. This derived lemma is available for use, but it still requires an exact embedding of our arithmetic circuit into that grid.

---

## 4. A fixed-dimensional cascade lemma (derived from the 2026 theorem)

The 2026 paper states a higher-dimensional extension as an exercise. Under the natural grid definition below, the extension follows directly from its Theorem 1.2.1.

### Definition

Fix constant dimension \(d\). Let the grid be

\[
[n_1]\times[n_2]\times\cdots\times[n_{d-1}]\times[c].
\]

Each grid site \(\mathbf i=(i_1,\ldots,i_d)\) contains a distinct one-qubit target wire and a single-qubit unitary controlled by the \(d\) predecessor wires at

\[
\mathbf i-e_s,\qquad s=1,\ldots,d,
\]

whenever that predecessor lies inside the grid. Each control is a literal open/closed control as in the 2026 paper; this is **not** an arbitrary Boolean predicate on the whole predecessor tuple. Boundary controls are external input wires (or fixed controls).

### Proposition

Such a fixed-\(d\) cascade can be implemented with depth

\[
O\left(\left(\prod_{s=1}^{d-1}n_s\right)\log c\right)
\]

and \(O(c)\) ancillas.

### Proof

Fix a cross-section coordinate

\[
\mathbf a=(i_1,\ldots,i_{d-1}).
\]

The \(c\) target gates along the final coordinate,

\[
U_{(\mathbf a,1)},\ldots,U_{(\mathbf a,c)},
\]

form a one-dimensional cascade. For stage \(j>1\), the previous target in this line is one control, while the other \(d-1\) controls are the side-control wires at \((\mathbf a-e_s,j)\). For a fixed line, these side-control wires are distinct across different values of \(j\), because their final coordinate differs. Thus the line is a cascade of multicontrolled single-qubit gates with at most \(d-1\) side controls per stage.

By Theorem 1.2.1 of Bene Watts, Chen and Helton (2026), each line can be parallelized to depth

\[
O(\log(d)+\log c)=O(\log c)
\]

for fixed \(d\), using \(O(c)\) ancillas. Process the cross-sections in lexicographic order of \(\mathbf a\). Every side-control cross-section \(\mathbf a-e_s\) is earlier in this order, so its outputs are already available. There are \(\prod_{s=1}^{d-1}n_s\) cross-sections. The line ancillas can be uncomputed and reused after each cross-section. Multiplying the number of cross-sections by the depth per line gives the claimed bound. \(\square\)

This supplies a proof for the paper's proposed fixed-dimensional grid extension under the stated predecessor-control definition. It does **not** prove that our partial-sum/carry circuit has such a grid embedding.

---

## 4. Exact exhaustive experiment

The script `partial_sum_carry_lift_test.py` was run with independent uniformly sampled matrices per setting. Every possible state in each tested state space was enumerated.

| \(n\) | \(\ell\) | \(q\) | \(k=n\ell\) | Instances | States checked | Local add stages checked | Lift bits |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 | 2 | 4 | 4 | 10 | 160 | 1,280 | 32 |
| 3 | 2 | 4 | 6 | 10 | 640 | 11,520 | 66 |
| 2 | 3 | 8 | 6 | 10 | 640 | 7,680 | 72 |
| 4 | 2 | 4 | 8 | 10 | 2,560 | 81,920 | 112 |
| 3 | 3 | 8 | 9 | 10 | 5,120 | 138,240 | 153 |
| 4 | 3 | 8 | 12 | 2 | 8,192 | 393,216 | 264 |

Across the six settings (52 matrix instances and 17,312 exhaustive state evaluations):

- Every partial-sum endpoint equalled the direct \(F_A(x)\) output.
- Every local conditional-add recurrence produced the exact next partial sum and carry bits.
- Reconstructing the next canonical lift from the current lift's endpoint matched \(\Lambda_A(F_A(x))\) exactly.
- The lift was injective in every tested instance (as guaranteed by retaining \(x\)).
- No failures occurred.

The separate local-tile gate verifier checked all 16 coefficient/input
bit combinations and found zero failures. It confirms a constant-size
CNOT/Toffoli implementation of one tile, but also makes the repeated-target
issue explicit.

These are exact finite-domain correctness checks for the stated toy parameters. They do not measure quantum depth and do not prove that the recurrence can be embedded in a cascade.

---

## 5. Resource shape of the candidate attack

For one complete map iteration:

- There are \(n\cdot k\cdot\ell=k^2\) arithmetic tiles.
- Each tile computes a constant-size Boolean rule for its sum/carry outputs.
- Each input bit \(b_j\) is used across \(n\ell=k\) row/bit positions.
- The total number of such input-bit uses is \(k^2\).
- The carry-augmented state contains \(O(k^2)\) bits.

Therefore a straightforward gate-level implementation of the local arithmetic recurrence has polynomial cross-section size, on the order of \(k^2\) cells before routing and relay overhead.

If (and only if) the repeated computation can be embedded in a fixed-dimensional cascade with the iteration count \(T\) on the wide axis, a candidate cascade bound would look like

\[
D=O(\operatorname{poly}(k)\log T),
\]

with a grid containing \(O(T\operatorname{poly}(k))\) cells.

This would be a meaningful sequentiality attack in parameter regimes where:

\[
\operatorname{poly}(k)\log T=o(T),
\]

and where the circuit size, ancilla count, preprocessing, and uniform circuit description fit the adversary model.

**This bound is conditional, not an achieved result.** No valid embedding has been supplied.

---

## 6. Why this has not yet broken the lattice function

The lift and local recurrence solve only the state-representation problem. The following obligations remain:

1. Split each two-output arithmetic tile into single-target reversible gates with unique target wires.
2. Give an explicit routing/fan-out construction for each shared \(b_j\) input.
3. Show that the resulting gates occupy a fixed-dimensional product grid with every control coming from the required immediate predecessor cell(s).
4. Wire the end of iteration \(t\) to the input-control boundary of iteration \(t+1\) without a nonlocal connection or a growing-dimensional layout.
5. Prove the required fixed-dimensional cascade parallelization rather than treating the 2026 paper's exercise as a theorem.
6. Count all relay cells, fan-out copies, ancillas, gate count, depth, and circuit-description cost.
7. Verify the resulting coherent circuit exactly on basis states with all scratch registers cleaned; equality on every basis state then establishes equality of the corresponding classical reversible oracle.
8. Check the asymptotic adversary-size condition, not only the depth expression.

A generic statement that a circuit can be drawn on a high-dimensional grid is not enough. The exact predecessor-control condition is the central restriction.

---

## 7. Current verdict

| Claim | Status |
|---|---|
| Partial-sum endpoint identity | **PROVEN** |
| Carry recurrence for conditional constant addition | **PROVEN** |
| Lift injectivity and exact closure | **PROVEN by definition/identity** |
| Toy exhaustive arithmetic checks | **EXPERIMENTALLY SUPPORTED** |
| Local sum/carry systolic dependency pattern | **PROVEN at the recurrence level** |
| Fixed-dimensional cascade embedding | **UNRESOLVED** |
| Sublinear-depth computation of \(F_A^T(x)\) | **UNRESOLVED; no attack yet** |
| Quantum sequentiality of the exact-binary candidate | **CONJECTURAL / UNPROVEN** |

**Decision: KEEP the candidate. Do not claim quantum security.**

This is the most promising structural direction found in the current quantum-preprocessing phase, but it has not yet crossed the line from a local arithmetic representation to an attack on the sequential iteration count.

---

## 8. Next experiment — explicit fixed-dimensional gate embedding

Build a gate-level DAG for the carry-augmented recurrence.

For every \((t,r,j,i)\), explicitly identify:

- the source partial-sum bit;
- the source carry bit;
- the source input bit \(b_{t,j}\);
- the target sum bit;
- the target carry bit;
- the constant-size CNOT/Toffoli gadget;
- all copied control wires and their destinations.

Then attempt a fixed-dimensional layout with:

- iteration \(t\) as the wide dimension;
- output row \(r\), term \(j\), bit position \(i\), and a constant-size gate/port index as the cross-section;
- explicit relay cells for shared input-bit fan-out.

The result must provide a coordinate map and a proof that every controlled gate uses only the permitted predecessor cells. If the layout requires dimension growing with \(k\), nonlocal wires, or superpolynomial resources, reject it as a route to the cascade theorem.

If a valid fixed-dimensional embedding is found, prove the needed d-dimensional cascade parallelization independently and calculate the resulting \(o(T)\) online-depth regime.

---

## References

- Lai and Malavolta, *Lattice-Based Timed Cryptography* (2024): https://eprint.iacr.org/2024/540
- Bene Watts, Chen, Helton and Slote, *Quantum precomputation* (2025): https://arxiv.org/abs/2510.04411
- Bene Watts, Chen and Helton, *Parallelizing cascades of multicontrolled single qubit unitaries; implications for 2D cascades* (2026): https://arxiv.org/abs/2612.27007

The 2026 paper proves its 2D result in Proposition 5.1.1 and states the higher-dimensional extension as an exercise. Section 4 above supplies a proof under the explicit predecessor-control definition used here; this is our derived lemma, not a theorem stated in the paper.
