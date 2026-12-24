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

This creates a **local systolic-array representation** of the arithmetic. A further propagate/generate re-encoding now maps the carry recurrence of each individual modular addition exactly to a 1D cascade of 2-MultiC1 gates with distinct targets. The older two-output tile is not itself one cascade cell, but its carry path has an exact cascade form after this re-encoding.

The full repeated lattice iteration is still not a cascade. Shared input-bit fan-out, the complete addition tree, and especially the boundary wiring from iteration \(t\) to \(t+1\) remain to be embedded and costed.

**Verdict:** exact lift and an exact single-add carry-cascade embedding established; fixed-dimensional embedding across repeated iterations and any \(o(T)\)-depth endpoint algorithm remain unresolved.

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

**Limitation of this particular tile decomposition:** it applies multiple
gates to the same sum target and (when `a=1`) multiple Toffolis to the
same carry target. That exact two-output micro-gadget is not itself one
`MultiC1` stage with a distinct target per stage. This is a limitation of
that representation, not of the arithmetic recurrence. Section 3.4
resolves the carry-path issue after changing to propagate/generate
variables: each carry target is distinct and each stage is a Toffoli
controlled by the previous carry target plus one distinct side-control
wire. Do not read the original tile decomposition as ruling out the
re-encoded cascade.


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

Combining this with Section 3.4 gives an explicit one-iteration upper
bound: form the `k` conditional coefficient words for each output row,
then reduce them with a balanced tree of `k-1` modular additions. Each
`ell`-bit addition has an exact QNC implementation of depth
`O(log ell)` by the carry-cascade theorem. The tree therefore has depth
`O(log k log ell)`, plus input-bit fan-out depth `O(log k)` to distribute
each `b_j` to at most `n*ell=k` coefficient-bit positions. The obvious
workspace is polynomial, `O(k^2)` bits across all row trees and fan-out
copies. This is an upper bound for **one** `F_A` evaluation, not a speedup
for the `T`-fold iteration; applying this circuit independently still
costs `O(T log k log ell)` depth.

### 3.4 Propagate/generate re-encoding: the carry chain is an exact cascade

The previous two-output tile was the wrong unit to match directly to the
2026 theorem. Re-encode each conditional addition using the standard
propagate/generate variables. Let `s_i` be the current accumulator bit,
`t_i=a_i b` the corresponding bit of the addend, and `c_i` the carry into
bit `i`. Define

\[
p_i=s_i\oplus t_i,\qquad g_i=s_i t_i.
\]

The exact binary-adder identities are

\[
c_0=0,\qquad c_{i+1}=g_i\oplus(p_i c_i),\qquad
s'_i=p_i\oplus c_i.
\]

The carry recurrence follows by cases: if `(s_i,t_i)=(0,0)`, both
`p_i,g_i` are zero and the carry-out is zero; if exactly one input bit is
one, `p_i=1,g_i=0` and the carry propagates; if both are one, `p_i=0,g_i=1`
and the carry is generated. Hence the XOR formula is exactly the usual
majority carry, not an approximation.

Prepare a fresh target wire `z_i` in state `g_i`. Then, for each
`i=1,...,ell-1`, apply

\[
\operatorname{Toffoli}(p_i,z_{i-1};z_i),
\]

which means `z_i ^= p_i AND z_(i-1)`. Inductively, after stage `i`,
`z_i=c_(i+1)`. The first wire `z_0=g_0=c_1` is the initial carry wire.
The stages have:

- one distinct target `z_i` per stage;
- the previous target `z_(i-1)` as the main carry control;
- one independent side-control wire `p_i`;
- exactly two positive controls, i.e. a 2-MultiC1 / Toffoli gate.

This is exactly the 2026 paper's 1D cascade form. In its notation,
`m=ell-1` and every `tau_i=1`: the base carry `z_0` is the first
chain-control wire, each `p_i` is a distinct side-control wire, and
`z_1,...,z_(ell-1)` are the distinct target wires. Thus
`tau_max=1` and `m_{>1}=0`.
For `ell>=3`, Theorem 1.2.1 gives an exact QNC implementation of the
carry cascade with depth

\[
O(\log(\tau_{\max}+1)+\log m)=O(\log ell)
\]

and at most `ell-2` additional ancillas. The theorem also gives
MultiC1-depth `O(log ell)` with no added ancillas in the MultiC1 gate
model; that model must not be confused with ordinary one-/two-qubit depth.
For `ell=2`, the carry chain is one Toffoli and needs no parallelization.

The sum bits can be extracted with one parallel CNOT layer by reusing the
carry wires. After the carry cascade, `z_(i-1)=c_i`; for each `i>=1`,
apply `CNOT(p_i -> z_(i-1))`, so the target becomes
`z_(i-1)=c_i XOR p_i=s'_i`. The low bit is `s'_0=p_0`. These target/control
pairs are disjoint. Copy the result word to a clean output register, then
reverse this CNOT layer, reverse the carry cascade, and uncompute `p_i`
and `g_i`. This yields a clean reversible adder oracle while preserving
both input words. The preparation and extraction/uncomputation layers
add only constant depth around the forward and reverse carry cascades,
so the complete clean adder has exact QNC depth `O(log ell)` and
`O(ell)` work/compilation ancillas.

The new verifier `propagate_generate_cascade_test.py` explicitly simulates
two clean circuits: (1) conditional addition of a public word selected by
a control bit, and (2) generic addition of two fully variable `ell`-bit
input words. It checked 254,760 conditional-add inputs and 167,380
generic-add inputs (all pairs for `ell=1,...,8`, plus seeded random
cases at widths 9, 16, 32 and 64 for each test family). There were zero
formula failures, zero incorrect outputs, and zero dirty-work-register
failures. Raw results are in `propagate_generate_cascade_results.json`.

**Status:** the arithmetic identity, the local carry cascade, and the
clean `O(log ell)` QNC adder construction are **PROVEN**, conditional on
the cited cascade theorem. The basis-state circuit checks are
**EXPERIMENTALLY SUPPORTED**. This is a local addition result. It does
not prove that the whole map `F_A`, much less `F_A^T`, is a cascade or
admits sublinear-in-`T` depth.


### 3.5 The original tile also fits a four-qubit block cascade — but not a useful depth bound

There is a second exact way to package one full-adder bit. Let the target
block be four qubits `(s_i,t_i,u_i,v_i)`: the two data bits `s_i,t_i` are
preserved, while `u_i,v_i` are clean sum/carry output targets. With the
previous carry `c_i` as the one-bit control, define

\[
p_i=s_i\oplus t_i,\qquad g_i=s_it_i,
\]
\[
u_i' = u_i\oplus p_i\oplus c_i,\qquad
v_i'=v_i\oplus g_i\oplus(p_ic_i).
\]

For each fixed value of `c_i`, this is a reversible permutation on the
four-qubit target block: it leaves `s_i,t_i` unchanged and XORs functions
of them into `u_i,v_i`. The block is self-inverse. The base bit uses
`c_0=0`; then the carry output `v_0` controls the block at bit 1, `v_1`
controls the block at bit 2, and so on. Thus bits `1,...,ell-1` form a
one-control cascade of `m=ell-1` target blocks, each of width `k=4`, in
the sense of the 2025 paper's Definition 1.1.

The new `block_target_cascade_test.py` checks all 32 basis cases of the
controlled four-qubit block (both control values) for bijectivity and
self-inversion, then checks a clean reversible adder built from this
cascade on 167,380 input pairs. There were zero collisions, inverse
failures, arithmetic failures, or dirty-work-register failures. This is
**EXPERIMENTALLY SUPPORTED** for the finite tests; the block-cascade
identity itself is **PROVEN** by the XOR equations.

However, the 2025 paper's available exact bounds do not give a sublinear
carry chain for this fixed-width block form. With target width `k=4` and
`m=ell-1`, Theorem 1.2 gives exact no-ancilla depth
`O(4^4 + m^2 2^4)=O(ell^2)`. Theorem 1.4(a) gives exact depth
`O(4^4 + 4m)=O(ell)` with `16m=O(ell)` ancillas. Neither is `o(ell)`.
This does not prove that no stronger block-cascade theorem exists; it
means this particular published route does not beat a sequential
constant-width block chain. The propagate/generate encoding in Section
3.4 is strictly more useful here: it exposes each carry stage as a
single-qubit-target 2-MultiC1 gate, to which the 2026 logarithmic-depth
theorem applies.

**Decision:** retain the four-qubit block form as an exact structural
representation, but **REJECT** it as the current asymptotic speedup route
for a single adder. Prefer the propagate/generate single-target cascade.

### Important mismatch with the published 2D cascade

The 2026 cascade paper defines a 2D cascade whose gate at \((i,j)\) is a **single-qubit unitary** controlled by the outputs at its immediate predecessor cells \((i-1,j)\) and \((i,j-1)\). Its Proposition 5.1.1 gives depth \(O(n\log c)\) for an \(n\times c\) grid.

The propagate/generate representation in Section 3.4 resolves the **local carry-path** issue: within one addition, the carry update is a chain of single-target 2-MultiC1 gates. It does not resolve the full 2D embedding:

1. The complete adder still has preparation and sum-extraction layers around the carry cascade; those layers must be placed and costed in the global dependency graph.
2. It has shared input-bit controls `b_j`, which must be copied or routed to many arithmetic uses.
3. Each output row uses the same vector of input bits, so fan-out and routing must be counted.
4. The full dot product has a tree of additions; the complete tree must be represented without silently assuming that a block-target cascade theorem applies.
5. The endpoint bits of one iteration must be wired as input-bit controls for the next iteration.

These are finite, structured problems, but they are not solved merely by identifying the carry chain as a cascade.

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

The lift and local recurrence solve the state-representation problem. The local carry path of each modular addition is now a proven 1D cascade, but the following obligations remain:

1. Build the complete one-iteration gate DAG from addend preparation, carry cascades, sum extraction, and balanced reduction.
2. Give an explicit coherent routing/fan-out construction for each shared `b_j` input.
3. Show that the full gate DAG for one map occupies a fixed-dimensional product grid with every controlled gate using only the permitted predecessor wires.
4. Wire the end of iteration `t` to the input-control boundary of iteration `t+1` without a nonlocal connection or a growing-dimensional layout.
5. Prove and apply the required fixed-dimensional cascade parallelization rather than treating the 2026 paper's exercise as a theorem.
6. Count all relay cells, fan-out copies, ancillas, gate count, depth, and circuit-description cost.
7. Verify the complete coherent circuit exactly on basis states with all scratch registers cleaned; equality on every basis state then establishes equality of the corresponding classical reversible oracle.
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
| One-adder carry chain as a 1D 2-MultiC1 cascade | **PROVEN** |
| Clean propagate/generate adder circuit tests | **EXPERIMENTALLY SUPPORTED** |
| Original tile as a four-qubit block cascade | **PROVEN / EXPERIMENTALLY SUPPORTED** |
| 2025 fixed-block theorem as an `o(ell)` speedup (k=4) | **REJECTED** |
| Fixed-dimensional embedding of the full map/iteration circuit | **UNRESOLVED** |
| Sublinear-depth computation of \(F_A^T(x)\) | **UNRESOLVED; no attack yet** |
| Quantum sequentiality of the exact-binary candidate | **CONJECTURAL / UNPROVEN** |

**Decision: KEEP the candidate. Do not claim quantum security.**

This is the most promising structural direction found in the current quantum-preprocessing phase, but it has not yet crossed the line from a local arithmetic representation to an attack on the sequential iteration count.

---

## 8. Next experiment — full repeated-iteration embedding

Build the complete one-iteration gate DAG using the propagate/generate adder from Section 3.4 and a balanced tree for each output dot product.

For every adder node, explicitly identify:

- the two operand words and how their bits are fanned out;
- the `p_i` and `g_i` preparation wires;
- the carry-cascade target `z_i`, main control `z_(i-1)`, and side control `p_i`;
- the sum-extraction CNOTs and output word;
- the uncomputation of every temporary register.

Then attempt a fixed-dimensional layout for the **whole repeated iteration**, not just one adder, with iteration `t` as the candidate wide dimension and all row, reduction-tree, bit, and relay coordinates in a fixed-size cross-section. The result must provide a coordinate map and prove that every controlled gate uses only the permitted predecessor cells. If the layout requires dimension growing with `k`, nonlocal wires, or superpolynomial resources, reject it as a route to the cascade theorem.

If a valid fixed-dimensional embedding is found, prove the needed d-dimensional cascade parallelization independently and calculate the resulting `o(T)` online-depth regime.

---

## References

- Lai and Malavolta, *Lattice-Based Timed Cryptography* (2024): https://eprint.iacr.org/2024/540
- Bene Watts, Chen, Helton and Slote, *Quantum precomputation* (2025): https://arxiv.org/abs/2510.04411
- Bene Watts, Chen and Helton, *Parallelizing cascades of multicontrolled single qubit unitaries; implications for 2D cascades* (2026): https://arxiv.org/abs/2612.27007

The 2026 paper proves its 2D result in Proposition 5.1.1 and states the higher-dimensional extension as an exercise. Section 4 above supplies a proof under the explicit predecessor-control definition used here; this is our derived lemma, not a theorem stated in the paper.
