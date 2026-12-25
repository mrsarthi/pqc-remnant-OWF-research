# Step 4 Research Addendum — Fixed-A Multi-Target Quantum Subset-Sum Amortization

**Date:** 2026-12-25  
**Roadmap position:** Step 4 — quantum-preprocessing attack against the complete history-preserving endpoint computation  
**Subtask:** determine exactly what the 2026 QRAQM quantum Subset Sum algorithm can reuse across many preimage targets for one fixed matrix A.

## Executive result

The 2026 quantum Subset Sum algorithm has meaningful **input-dependent, target-independent components**, but its expensive vertex-checking operation remains target-dependent. For its optimized 7-SUM reduction, the target-independent setup and the target-specific checking cost both have the same leading exponent.

Consequently, even under an optimistic assumption that all target-independent setup can be shared perfectly across Q targets, the total cost remains

\[
\widetilde O(QN^2)=\widetilde O\!\left(Q\,2^{2M/7}\right),
\]

where M is the number of integer items in our exact product-group-to-Subset-Sum encoding and N is the 7-SUM list length, approximately \(2^{M/7}\).

**Conclusion:** the paper's algorithm does not currently give a meaningful asymptotic multi-target amortization for fixed A. It remains an exponential-time and exponential-QRAQM-space preimage upper bound, not a polynomial-resource fast-forwarding attack against \(F_A^T\).

This is a cost decomposition of that specific algorithm. It is **not** a lower bound against all possible multi-target quantum algorithms.

---

## 1. Fixed-A reduction: only the target changes

Recall the exact product-group predecessor equation. With columns \(a_j\in(\mathbb Z_q)^n\), a preimage of y satisfies

\[
\sum_{j=0}^{k-1} b_j a_j=y\pmod q,
\qquad b_j\in\{0,1\}.
\]

The existing exact base-\(\beta\) reduction maps this to an ordinary integer Subset Sum instance. Write

\[
h=\lceil\log_2(k+1)\rceil,
\qquad M=k+nh.
\]

There are M integer items:

- k encoded items obtained from the columns of A;
- nh slack items determined by q, k and the coordinate/bit positions.

For a fixed A, **all M item weights remain fixed across target vectors**. The requested y changes only the scalar target integer \(Z(y)\).

The exact reduction and its exhaustive small-instance validation were recorded in the preceding report. The present audit therefore studies repeated Subset Sum queries with one fixed item list and different targets.

## 2. What the 2026 algorithm actually does

We examined the full PDF of Chukhin, Kulikov, Levitskii and Mihajlin, *Improved Quantum Algorithms for Subset Sum and k-SUM* (arXiv:2608.07309, 7 August 2026).

The paper explicitly assumes the standard circuit model augmented with coherent read-write quantum random-access memory (QRAQM). It assumes coherent access to entries of a list in polylogarithmic time. Its coherent dictionaries are dynamically maintained as part of the quantum-walk state. This is a substantive memory-model assumption, not ordinary classical preprocessing. See Section 2.3 and Theorem 2.4 of the paper.

The Subset Sum application reduces M integer items to a 7-SUM instance with seven lists of length

\[
N=2^{\lceil M/7\rceil}
\]

up to the usual polynomial/ceiling factors.

For the optimized 7-SUM parameters, the four-block sizes are

\[
(k_1,k_2,k_3,k_4)=(1,2,2,2),
\qquad r=2,
\]

and the quantum walk uses vertices

\[
v=(S_2,S_4),
\]

where each sampled set has size

\[
m=\Theta(N^2).
\]

At each vertex, the walk maintains dictionaries

\[
D_{v,i}[s]=\{(\Sigma_i(x),x):x\in S_i,\ \Sigma_i(x)\equiv s\pmod p\},
\qquad i\in\{2,4\}.
\]

The random prime p is selected for a run and held fixed during that walk.

## 3. Exact target-independent / target-dependent split

### 3.1 Reusable across targets for the same A

The following are determined by the fixed encoded item list and do not directly depend on y:

1. **Encoded item weights.** The k column-derived weights and nh slack weights are fixed.
2. **The seven block lists.** The subset sums used to form the 7-SUM lists are fixed for A.
3. **Block tuple domains and sum functions.** The domains \(\mathcal X_i\) and base sum functions \(\Sigma_i\) are fixed.
4. **The Johnson-product walk graph.** Its vertex set and transition rule do not depend on the target.
5. **For fixed p and fixed vertex v, the dictionaries \(D_{v,2},D_{v,4}\).** These contain sums/residues of sampled tuples from blocks 2 and 4. They depend on A, p and v, but not on y.
6. **The coherent update circuit.** Replacing one sampled tuple by another uses the same target-independent dictionary deletion/insertion procedure.

A classical input-specific table of all block tuple sums could also be cached across targets. However, the larger block domains have size \(N^2\), so materializing all relevant block-2/block-4 sums takes \(\widetilde O(N^2)\) entries. That is already exponential in M and of the same leading order as the algorithm's time and dictionary storage.

### 3.2 Must be target-specific

The paper takes the target to be zero by shifting the first input list. For target \(Z(y)\), this is equivalent to

\[
A_1[i]\longmapsto A_1[i]-Z(y).
\]

In the optimized partition, block 1 contains the first list only. Thus the target shift changes \(\Sigma_1\), and therefore changes the target bucket requests and the checker functions \(F_{v,q}\) and the marked set

\[
\mathcal M_p(y)=\{v:\text{the target-specific checker finds a valid claw at }v\}.
\]

The target affects the coherent phase oracle that marks walk vertices. Two targets generally induce different marked sets and different phase reflections.

Therefore the following work remains per target:

- evaluate the target-shifted block-1 values;
- perform the target-dependent residue search and claw-finding check;
- implement the target-dependent marked-state reflection;
- execute the quantum search/walk and extract a witness for that target.

The random prime p is target-independent as a sampled value, but the paper's good-prime argument is stated for a fixed solution/instance. It does not prove that one p works simultaneously for an arbitrary batch of Q different targets. Using a fresh p per target is safe within the algorithm's stated analysis; reusing one p across all targets needs a separate joint-success argument.

### 3.3 Quantum-state caveat

The walk's vertex dictionaries are prepared as part of the quantum-walk state and updated coherently as the walk moves. They are not one ordinary static dictionary that solves every target.

The underlying A-only tables and QRAQM memory can remain available between runs. But after a target-specific walk and measurement, the quantum walk state has been consumed/entangled with that query. The paper does not give a procedure for reusing one prepared walk state to answer a sequence of independent targets. A fresh target-dependent search needs a fresh valid walk state, unless a new multi-target quantum algorithm proves otherwise.

No-cloning alone is not a proof that all quantum amortization is impossible; it is a warning that a prepared query state cannot simply be treated as a reusable classical cache.

---

## 4. Cost calculation for the 7-SUM Subset Sum algorithm

The paper gives the quantum-walk cost

\[
\widetilde O\!\left(
T_{\rm set}+\frac{1}{\sqrt\mu}
\left(\sqrt m\,T_{\rm upd}+T_{\rm chk}\right)
\right),
\]

where \(T_{\rm set}\) prepares the stationary state and its data, \(T_{\rm upd}\) updates data on one walk step, and \(T_{\rm chk}\) performs the target-dependent vertex check.

For the optimized 7-SUM parameters:

\[
\mu=\Omega(1),\quad m=\Theta(N^2),
\]

\[
T_{\rm set}=\widetilde O(N^2),
\qquad T_{\rm upd}=\widetilde O(1),
\qquad T_{\rm chk}=\widetilde O(N^2).
\]

The check cost follows from the paper's construction:

- quantum search over residues costs a factor \(\widetilde O(\sqrt p)=\widetilde O(N)\), since \(p=\widetilde O(m)=\widetilde O(N^2)\);
- claw finding over blocks 1 and 3 costs \(\widetilde O((|\mathcal X_1||\mathcal X_3|)^{1/3})=\widetilde O(N)\), since their domain sizes are N and N².

Thus

\[
T_{\rm chk}=\widetilde O(N\cdot N)=\widetilde O(N^2).
\]

The walk's update contribution is only \(\widetilde O(N)\), but the target-specific checker is already \(\widetilde O(N^2)\). Consequently one target costs

\[
\boxed{C_{\rm one}(M)=\widetilde O(N^2)=\widetilde O(2^{2M/7}).}
\]

The QRAQM dictionaries contain \(\widetilde O(m)=\widetilde O(N^2)\) entries. So the memory footprint of the walk data is also exponential in M. Coherent access being polylogarithmic does not make those entries free to build or store.

## 5. Batch of Q targets for the same A

Let Q be the number of different target vectors y to invert under the same A.

### 5.1 No sharing beyond the fixed item list

Running the one-target algorithm independently gives

\[
C_{\rm batch}(Q)=\widetilde O(QN^2).
\]

For sequential queries, the same QRAQM hardware/database can be reused, but each target needs its own target-dependent marked-state search. Peak memory can remain \(\widetilde O(N^2)\) if the runs are sequential; total work scales linearly with Q.

For Q queries run in parallel, independent walk/query workspaces are needed. The static A-only item data may be shared read-only, but the per-query walk states and checking workspaces are not free.

### 5.2 Optimistically share all target-independent setup

Give the attacker an optimistic advantage: assume the full \(T_{\rm set}=\widetilde O(N^2)\) setup can be paid only once and shared across all Q targets.

The target-specific checker still costs \(\widetilde O(N^2)\) per target. Therefore

\[
C_{\rm batch}^{\rm ideal}(Q)
=\widetilde O(N^2+QN^2)
=\boxed{\widetilde O(QN^2)}.
\]

The leading exponent remains

\[
\boxed{2M/7}
\]

for every Q. Reusing the setup can at most remove one same-order leading component (a constant-factor improvement in this cost decomposition); it does not improve the asymptotic exponent or turn the attack into polynomial time.

This is the key answer to the present subtask: **for this algorithm, fixed-A reuse does not asymptotically amortize the target-dependent search.**

### 5.3 What remains open

The paper does not prove a lower bound against a new batched-target quantum algorithm. A more sophisticated method might exploit the fact that the target only shifts the first block, or solve a batch of shifted claw-finding problems together. Such an algorithm would need its own complexity proof and explicit QRAQM accounting.

We must not claim that the current paper rules out all multi-target quantum speedups.

---

## 6. Small implementation sanity check

A reproducible toy checker was written for the four-block structure. It fixes A, p and a walk vertex v, constructs \(D_{v,2}\) and \(D_{v,4}\), then varies the target and evaluates target-shifted residue/checker selections.

Result:

\[
\boxed{500/500\text{ target-specific checks passed.}}
\]

The dictionaries remained identical for all tested targets, while the target-dependent checker values changed as expected.

This is only an algebraic dependency-split sanity check. It does **not** simulate a quantum walk, implement QRAQM, validate the paper's full algorithm, or demonstrate a multi-target quantum speedup.

Reproducible files:

- `step4_qss_multi_target_audit.py`
- `step4_qss_multi_target_costs.csv`
- `step4_qss_target_shift_verification.txt`

---

## 7. Result ledger

| Claim | Status |
|---|---|
| For fixed A, the exact integer Subset Sum item list is independent of target y | **PROVEN** from the encoding |
| The QRAQM walk dictionaries for fixed A, p and v are target-independent | **PROVEN** from their definition |
| The 7-SUM checker/marked set depends on target y | **PROVEN** from the target shift in the paper's construction |
| The paper gives a one-target \(\widetilde O(2^{2M/7})\) upper bound under QRAQM | **PAPER THEOREM / model-dependent upper bound** |
| Perfectly sharing the target-independent setup improves the asymptotic batch exponent | **NO**; the checker remains same-order per target |
| The paper gives a batched-target amortized theorem | **NO** |
| No other quantum algorithm can batch targets better | **UNPROVEN** |
| This gives a polynomial-resource \(o(T)\) endpoint attack | **NO** |

**Step 4 remains IN PROGRESS.** This subtask is complete for the audited algorithm; the broader fixed-A quantum-preprocessing question remains open.

---

## 8. Immediate next task within Step 4

Move to the next item already listed in the governing roadmap: **reversible pebbling and history-storage trade-offs for the complete endpoint circuit**.

We should compare:

1. Full history storage: O(Tk) state bits, linear iteration depth.
2. Checkpointing/pebbling: less stored history but recomputation overhead.
3. Recursive/reversible pebbling schedules on a T-step chain.
4. Whether a quantum-specific pebbling strategy changes depth, workspace or query count.
5. Whether any schedule yields depth o(T) with polynomial total space and gates.

Do not jump to Step 5. Fixed-A QRAQM multi-target amortization has no demonstrated asymptotic shortcut, so the next work remains inside Step 4.

## References

1. Nikolai Chukhin, Alexander S. Kulikov, Maksim Levitskii and Ivan Mihajlin, *Improved Quantum Algorithms for Subset Sum and k-SUM*, arXiv:2608.07309v1, 7 August 2026. <https://arxiv.org/abs/2608.07309>. Relevant: QRAQM model and coherent dictionaries (Section 2.3); Johnson-product walk, target-dependent checker and marked set (Sections 3.1–3.3); setup/update/checking cost decomposition (Section 3.4).
2. The exact product-group-to-integer-Subset-Sum reduction and its 72 exhaustive small-instance validations are documented in the preceding Step 4 report, Sections 14 and 18.
