# Step 4 Research Addendum — Reversible Pebbling and History/Workspace Trade-offs

**Date:** 2026-12-25  
**Roadmap:** Governing Pastebin roadmap, Step 4 only — attack the complete history-preserving endpoint computation.  
**Construction:**

\[
F_A(x)=-A G^{-1}(x)\pmod q,\qquad q=2^\ell,\quad k=n\ell.
\]

## 1. Question investigated

Can reversible pebbling or checkpointing reduce the online depth of the complete endpoint oracle

\[
O_{F_A^T}:|x\rangle|z\rangle\mapsto|x\rangle|z\oplus F_A^T(x)\rangle
\]

by trading workspace against recomputation?

This addendum studies the **fixed atomic-iteration dependency path**. A one-step reversible bridge is

\[
U_F:\ |X\rangle|Y\rangle\longmapsto |X\rangle|Y\oplus F_A(X)\rangle.
\]

It is unitary because it preserves X and XORs a deterministic function of X into Y. It does not require F_A itself to be injective.

A pebble is a stored k-bit intermediate state. A bridge places/updates the next state from its predecessor; applying the same bridge again clears an initially-zero target. The path has vertices X_0,...,X_T and edges X_i -> X_{i+1}.

## 2. Corrected full-history endpoint oracle

The earlier baseline allocated X_0,...,X_T, computed all T transitions, copied X_T to the external output, then uncomputed all T transitions. That is valid but uses one more state register and one more bridge than necessary.

Use the external output register Z as the target of the final bridge:

1. Keep X_0=x.
2. Compute X_1,...,X_{T-1} using T-1 bridges.
3. Apply U_F(X_{T-1},Z), giving Z <- Z XOR F_A^T(x).
4. Uncompute X_{T-1},...,X_1 in reverse, using T-1 bridges.

Total:

\[
\boxed{2T-1\text{ one-step bridge calls}}
\]

and peak path-state storage:

\[
\boxed{T-1\text{ intermediate k-bit registers}= (T-1)k\text{ bits}.}
\]

The external Z register is not counted among these intermediate states. The construction is correct for arbitrary initial Z and arbitrary superpositions because every bridge is reversible and all intermediate registers return to zero.

This improves the earlier 2T-call/T-intermediate-register baseline by a small constant only. It remains linear in T.

## 3. Bennett recursive checkpointing construction

For T=2^r, define a clean subroutine H_r(S,D):

\[
|S\rangle|D\rangle|0^r\rangle
\longmapsto
|S\rangle|D\oplus F_A^{2^r}(S)\rangle|0^r\rangle.
\]

Here S and D are k-bit registers; the r additional k-bit registers are clean checkpoints. The recurrence is:

- H_0(S,D): apply the one-step bridge U_F(S,D).
- H_r(S,D), r>0: choose one clean temporary register R and perform

\[
H_{r-1}(S,R),\quad H_{r-1}(R,D),\quad H_{r-1}(S,R).
\]

The first call computes the midpoint state R=F_A^{2^{r-1}}(S). The second writes F_A^{2^r}(S) into D. The third call clears R, because the same XOR bridge operation is self-inverse when its source is preserved.

Let C_r be the number of one-step bridge calls. Then

\[
C_0=1,\qquad C_r=3C_{r-1},
\]

so

\[
\boxed{C_r=3^r=T^{\log_2 3}.}
\]

The recursion uses r clean checkpoint registers, i.e. O(k log T) checkpoint bits, plus the input and output registers and the one-step arithmetic workspace.

### 3.1 Exact local verification

A simulator was written for arbitrary finite maps f, using the bridge

\[
(X,Y)\mapsto(X,Y\oplus f(X)).
\]

It exhaustively checked all input states for full-history schedules for T=1,2,4,8,16,32 on independently sampled finite maps, and checked recursive schedules on 20 random-map/input trials at each recursion level r=0,...,5.

Results:

- 216 full-history/recursive test cases passed.
- Every recursive schedule used exactly 3^r bridge calls.
- The output equalled f^T(x).
- All scratch registers returned to zero.
- The input register remained unchanged.

This verifies the schedule algebraically at the black-box bridge level. It does not instantiate the full gate-level arithmetic circuit for large k.

## 4. Quantified storage/time trade-off

The standard Bennett path-pebbling family gives, for a path length T=m l^r, an upper-bound schedule using

\[
p=m+r(l-1)
\]

destination pebbles and

\[
C=m(2l-1)^r
\]

one-step transitions. For the simple m=1 family, T=l^r, hence

\[
p=1+r(l-1),\qquad C=(2l-1)^r.
\]

The table below uses T=2^20 and exact integer-power decompositions. It treats p as the number of destination/checkpoint pebbles including the final output destination; the input/source register and per-step arithmetic workspace are additional. These are schedule upper bounds from the published path-pebbling trade-off, not empirical quantum benchmarks.

| r | l | Destination pebbles p | Intermediate checkpoints p-1 | One-step calls C | C/T |
|---:|---:|---:|---:|---:|---:|
| 1 | 1,048,576 | 1,048,576 | 1,048,575 | 2,097,151 | 2.00 |
| 2 | 1,024 | 2,047 | 2,046 | 4,190,209 | 4.00 |
| 4 | 32 | 125 | 124 | 15,752,961 | 15.02 |
| 5 | 16 | 76 | 75 | 28,629,151 | 27.30 |
| 10 | 4 | 31 | 30 | 282,475,249 | 269.39 |
| 20 | 2 | 21 | 20 | 3,486,784,401 | 3,325.26 |

Interpretation:

- Full-history storage (r=1) gives approximately 2T calls and O(Tk) state storage.
- The binary Bennett schedule (r=20) reduces state storage to 20 k-bit checkpoints (plus input/output) but increases work to 3^20 calls.
- Intermediate decompositions offer intermediate memory/time points.
- At every point in this family, the number of sequential one-step bridge calls is at least linear in T; less memory costs more recomputation.

## 5. What this proves — and what it does not

### Established for the path-pebbling model

1. A clean endpoint oracle can be computed with full history in 2T-1 bridge calls and T-1 intermediate states.
2. A clean endpoint oracle can also be computed using Bennett checkpointing with O(log T) checkpoint registers and T^{log_2 3} one-step bridge calls for T a power of two.
3. The recursive circuit is valid for non-injective F_A because it uses XOR bridges and never attempts to reverse F_A itself.
4. Reversible pebbling gives a concrete workspace/recomputation trade-off for the fixed path dependency graph.

### Not established

This does **not** prove that every quantum circuit for F_A^T needs Omega(T) depth.

The pebble game assumes that the computation proceeds through the fixed chain of atomic one-step dependencies. An attacker may instead construct a different circuit, exploit the arithmetic of F_A, use an alternative representation of F_A^T, or preprocess A to build a shortcut. Those possibilities are outside the path-pebbling lower-bound model and remain part of Step 4.

The result should therefore be recorded as:

\[
\boxed{\text{Path-pebbling checkpointing does not fast-forward the fixed }F_A\text{ iteration chain.}}
\]

but not as:

\[
\boxed{\text{All quantum circuits require }\Omega(T)\text{ depth.}}
\]

## 6. Step 4 ledger update

| Attack route | Result | Status |
|---|---|---|
| Full-history reversible endpoint oracle | 2T-1 bridges, T-1 intermediate states | **CONSTRUCTED / VERIFIED at bridge level** |
| Bennett binary checkpointing | 3^r bridges, r checkpoints for T=2^r | **CONSTRUCTED / VERIFIED at bridge level** |
| General path-pebbling time/space trade-off | Published upper-bound family quantified | **APPLICABILITY CONFIRMED** |
| Pebbling as sublinear-depth attack | Does not yield one | **REJECTED as direct fast-forwarding route** |
| Lower bound against arbitrary quantum circuits | Not addressed by path pebbling | **UNRESOLVED** |

Step 4 remains in progress. The next attack must move beyond the fixed path-DAG model: inspect whether the complete arithmetic layer has alternative block/state representations or whether preprocessing can create shortcuts that are not expressible as path pebbles. Do not advance to Step 5 yet.

## 7. References

1. C. H. Bennett, *Time/Space Trade-Offs for Reversible Computation*, SIAM J. Comput. 18(4), 1989. Bennett's recursive checkpointing construction is the basis for the path strategy.
2. R. Královič, *Time and Space Complexity of Reversible Pebbling*, Theoretical Computer Science 332 (2005), 245–262. See Corollary 3.5 and Section 3.3 for chain time/space trade-offs. PDF: https://scispace.com/pdf/time-and-space-complexity-of-reversible-pebbling-4mf6j7mhpc.pdf
3. H. Buhrman, J. Tromp, P. M. B. Vitányi, *Time and Space Bounds for Reversible Simulation*, 2001. See the recursive pebbling discussion for the 3^r bridge-call recurrence. PDF: https://joeslote.com/documents/precomputation.pdf

## 8. Reproducibility files

- `step4_reversible_pebbling_audit.py` — schedule generator and finite-map simulator.
- `step4_reversible_pebbling_tradeoff.csv` — m=1 Bennett trade-off table for T=2^20.
