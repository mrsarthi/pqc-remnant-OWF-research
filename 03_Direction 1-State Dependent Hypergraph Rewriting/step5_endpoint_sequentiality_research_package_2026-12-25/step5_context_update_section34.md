## 34. Step 5 — Endpoint Sequentiality Foundation

Step 4 was substantially exhausted without finding a concrete polynomial-resource o(T) endpoint shortcut, including fixed-A preprocessing attacks. Step 5 now formalizes what that evidence means and attempts to connect the exact endpoint problem to established lattice sequentiality assumptions.

### Prior-art identity

The exact core function

\[
F_A(x)=-AG^{-1}(x)\pmod q
\]

is the same exact-binary sequential-function core studied by Lai–Malavolta in *Lattice-Based Timed Cryptography*. They define the same T-fold iteration and conjecture sequential hardness against potentially quantum circuits. They explicitly state that their sequentiality claim is heuristic and cannot be reduced to a standard assumption such as LWE/SIS because ordinary assumptions do not give fine-grained depth guarantees.

### Exact staircase relation

For x_0=x, let

\[
u_i=G^{-1}(x_i),
\qquad
x_{i+1}=-A\nu_i\pmod q.
\]

The complete chain is equivalent to a staircase linear relation whose witness is the binary trajectory

\[
u=(\nu_0,\ldots,\nu_{T-1}).
\]

Because q is a power of two and G^{-1} is exact binary decomposition, the honest trajectory witness is unique for a fixed valid path.

This establishes exact relation correctness and witness uniqueness.

### Main Step-5 reduction gap

Our required security game is endpoint-only:

\[
\text{given }x,\text{ output }F_A^T(x).
\]

Existing exact SIS-Seq formulations are witness/relation based. A fast endpoint algorithm does not automatically provide the full trajectory witness. Therefore the implication

\[
\text{fast endpoint}\Rightarrow\text{fast SIS-Seq witness}
\]

is NOT currently proven with depth-preserving overhead.

Witness uniqueness does not by itself solve this extraction problem.

### Fixed-A preprocessing strengthening

Our frozen Model A additionally grants the adversary arbitrary polynomial preprocessing on public fixed A before a fresh x is sampled, including quantum advice/state.

This is stronger and more explicit than simply sampling a fresh (A,x) and running one adversary. It therefore requires its own formal assumption unless an advice-preserving reduction is established.

### Proposed assumption: Q-FAS-Endpoint

**Quantum Fixed-A Endpoint Sequentiality:**

For A uniform, fresh x uniform, polynomial-resource preprocessing P(A,T) producing classical or quantum advice s, and polynomial-resource online quantum Q(A,T,x,s), the probability of outputting the exact endpoint F_A^T(x) is negligible whenever the online depth is o(T) in round-equivalent depth.

The gate-depth version must normalize by the actual per-round implementation depth. Our current reversible construction gives an upper bound of approximately

\[
d_{step}=O(\log k\log\ell)
\]

under a balanced arithmetic implementation.

### Evidence status

- PROVEN: exact staircase relation and path correctness.
- PROVEN: honest trajectory witness uniqueness under exact binary decomposition.
- PROVEN in wrapper setting: SALSAA provides a depth-preserving knowledge-extraction route from an insufficient-depth VDF prover to SIS-Seq.
- EXPERIMENTALLY SUPPORTED: broad Step-4 attack search found no o(T) fixed-A endpoint shortcut.
- PLAUSIBLE: exact-binary endpoint sequentiality.
- UNRESOLVED: direct endpoint-to-SIS-Seq depth-preserving reduction.
- UNRESOLVED: whether random-(A,x) SIS-Seq security extends to fixed-A polynomial preprocessing.
- NOT PROVEN: quantum endpoint sequentiality.

### Critical cryptanalytic lesson

Peikert–Tang broke the relaxed bounded-norm sequentiality assumption underlying the earlier lattice PoSW line. The exact binary version was explicitly distinguished from those attacks. Therefore exact binary decomposition is a central security requirement, not an implementation detail.

### Step-5 remaining work

1. Formalize the preprocessing/advice game completely.
2. Make the endpoint/staircase equivalence theorem precise.
3. Attempt a depth-preserving endpoint-to-witness extractor.
4. Analyze fixed-A preprocessing versus random-(A,x) SIS-Seq formally.
5. Choose a precise sequentiality threshold and depth normalization.
6. State exactly what later TLP/signature claims become conditional on Q-FAS-Endpoint.
7. Determine whether a SALSAA/Papercraft-style proof wrapper can obtain a formal conditional reduction while leaving bare endpoint security as a separate assumption.

Step 5 is **IN PROGRESS**.
