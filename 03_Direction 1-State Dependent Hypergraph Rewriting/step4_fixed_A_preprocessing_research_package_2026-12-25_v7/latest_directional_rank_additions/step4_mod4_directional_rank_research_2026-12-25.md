# Step 4 Research: Directional Rank of the Mod-4 Preimage MQ System

**Date:** 2026-12-25  
**Track:** Step 4 — quantum-preprocessing / endpoint fast-forwarding attacks  
**Scope:** Structural analysis of the quadratic system obtained when solving one predecessor equation for the mod-4 map.  
**Status:** New exact identity + exhaustive finite verification; no forward fast-forwarding attack established.

## 1. Why this was investigated

For a fixed public matrix

\[
A=A_0+2A_1\pmod 4,
\]

where \(A_0,A_1\in\mathbb F_2^{n\times k}\), the predecessor equation

\[
A b=y\pmod 4,\qquad b\in\{0,1\}^k
\]

can first be reduced modulo 2:

\[
A_0b=y_0\pmod 2.
\]

If \(A_0\) has full row rank and \(k=2n\), choose a public particular solution \(b_0\) and a kernel basis \(V\in\mathbb F_2^{k\times n}\). Every mod-2 candidate is

\[
b=b_0+Vz\pmod2,\qquad z\in\mathbb F_2^n.
\]

Substitution into the high-bit congruences produces a planted system of \(n\) quadratic Boolean equations

\[
f_1(z)=\cdots=f_n(z)=0.
\]

The question was whether the quadratic forms have special low-rank directions that could make this inversion system easier than a generic MQ system.

## 2. Quadratic polar matrices

Let \(P_i\in\mathbb F_2^{n\times n}\) be the alternating polar matrix of the quadratic part of equation \(f_i\). For an equation combination \(c\in\mathbb F_2^n\), write

\[
P_c=\sum_{i=1}^n c_iP_i.
\]

The quadratic structure inherited from \(A_0\) gives

\[
P_c=V^T\operatorname{Diag}(A_0^Tc)V.
\]

This matrix is alternating: its diagonal is zero because \(A_0V=0\).

For a direction \(v\in\mathbb F_2^n\setminus\{0\}\), define the **basis-invariant directional rank**

\[
r(v)=\operatorname{rank}_{\mathbb F_2}
\begin{bmatrix}
P_1v & P_2v & \cdots & P_nv
\end{bmatrix}.
\]

It is basis-invariant in the equation space: changing the basis of the \(n\) equations does not change the span of the vectors \(P_iv\), and hence does not change \(r(v)\).

If \(r(v)=r\), an invertible equation-basis change can make exactly \(n-r\) independent combinations have zero directional polar derivative along \(v\). Those combinations are invariant under translating \(z\) by \(v\); the remaining \(r\) combinations retain nonzero directional derivative.

## 3. Exact connection to the binary kernel code and a matroid cut

Let

\[
s=Vv\in\ker(A_0),\qquad S=\operatorname{supp}(s),
\]

and let \(A_{0,S}\) and \(A_{0,\bar S}\) denote the submatrices formed from columns in \(S\) and its complement.

For an equation combination \(c\),

\[
P_cv
=V^T\operatorname{Diag}(A_0^Tc)Vv
=V^T\operatorname{Diag}(s)A_0^Tc.
\]

Since \(s\) is the indicator of \(S\), the matrix of the linear map \(c\mapsto P_cv\) is the transpose of

\[
A_{0,S}V_S.
\]

Its image is exactly

\[
\operatorname{col}(A_{0,S})\cap
\operatorname{col}(A_{0,\bar S}).
\]

Proof of the image statement:

- If \(u=A_{0,S}V_Sw\), then \(A_0Vw=0\) implies \(u=A_{0,\bar S}V_{\bar S}w\), so \(u\) lies in both column spaces.
- Conversely, if \(u=A_{0,S}x_S=A_{0,\bar S}x_{\bar S}\), then \((x_S,x_{\bar S})\in\ker A_0\), so it equals \(Vw\) for some \(w\). Therefore \(u=A_{0,S}V_Sw\).

Thus the following identity is exact:

\[
\boxed{
r(v)=\operatorname{rank}(A_{0,S})+
\operatorname{rank}(A_{0,\bar S})-n.
}
\]

The right-hand side is the connectivity value of the column matroid of \(A_0\) across the cut \(S,\bar S\).

### 3.1 Codeword-weight upper bounds

Because \(A_0s=0\), the columns in \(A_{0,S}\) sum to zero. For nonempty \(S\),

\[
\operatorname{rank}(A_{0,S})\le |S|-1.
\]

Also \(\operatorname{rank}(A_{0,\bar S})\le |\bar S|\). Since \(A_0\) has row rank \(n\),

\[
\boxed{r(v)\le \min\bigl(\operatorname{wt}(s)-1,
 k-\operatorname{wt}(s)\bigr).}
\]

Define

\[
d_0=\min_{0\ne s\in\ker A_0}\operatorname{wt}(s),
\qquad
d_1=\min_{s\in\ker A_0}\operatorname{wt}(\mathbf1+s).
\]

Then

\[
\boxed{\min_{v\ne0}r(v)\le\min(d_0-1,d_1).}
\]

**Important:** equality is not proved in general. It held in all finite random instances in the current profile, but special matrices can have matroid separations that make the exact cut-connectivity value smaller than these distance bounds. The exact identity is the rank/cut formula above; the equality with the distance expression is an experimental observation for the sampled instances only.

## 4. Experimental results

### 4.1 Exhaustive directional-rank enumeration

For each sampled full-row-rank \(A_0\in\mathbb F_2^{n\times 2n}\), all \(2^n-1\) nonzero directions were enumerated. The rank identity was checked against the corresponding column-cut rank formula.

The code-distance profile used:

| \(n\) | \(k=2n\) | Matrices | Mean minimum kernel-code weight \(d_0\) | Mean minimum all-one-coset weight \(d_1\) | Mean minimum directional rank | Distance-bound equality observed |
|---:|---:|---:|---:|---:|---:|---|
| 8 | 16 | 30 | 2.60 | 2.67 | 1.57 | All 30 |
| 10 | 20 | 20 | 2.95 | 3.05 | 1.90 | All 20 |
| 12 | 24 | 12 | 3.50 | 3.50 | 2.42 | All 12 |
| 14 | 28 | 8 | 4.25 | 3.75 | 3.13 | All 8 |
| 16 | 32 | 8 | 4.50 | 4.00 | 3.13 | All 8 |
| 18 | 36 | 8 | 5.13 | 5.38 | 4.13 | All 8 |
| 20 | 40 | 4 | 5.00 | 5.00 | 4.00 | All 4 |

There were zero identity mismatches between the directly computed directional rank and the exact cut-connectivity expression. The sampled instances also all satisfied

\[
\min_{v\ne0}r(v)=\min(d_0-1,d_1),
\]

but this equality is **not claimed as a theorem**.

### 4.2 Candidate versus generic random quadratic controls

A separate exhaustive directional-rank comparison measured all nonzero directions for each candidate and a control family of independent random alternating quadratic forms.

Mean minimum directional rank:

| \(n\) | Candidate | Random MQ control | Candidate matrices |
|---:|---:|---:|---:|
| 8 | 1.43 | 4.83 | 30 |
| 10 | 1.95 | 6.50 | 20 |
| 12 | 2.33 | 8.00 | 12 |
| 14 | 3.00 | 10.00 | 8 |
| 16 | 3.50 | 11.75 | 4 |
| 18 | 4.00 | 14.00 | 2 |
| 20 | 5.00 | 15.00 | 1 |

The candidate's MQ quadratic forms have unusually low-directional-rank directions compared with generic random alternating-form controls. This is a **real algebraic structure**, not evidence of a forward fast-forwarding algorithm.

### 4.3 Low-weight equation bases and common radicals

A separate audit selected low-weight codewords as equation combinations, then measured the common radical of the corresponding quadratic forms.

For small and medium instances, a few low-weight combinations can share a relatively large common radical. However, as more independent equations are added, the common radical shrinks and is generally zero after enough equations. Thus the simplest strategy—find one variable direction that simultaneously removes quadratic dependence from a large portion of all equations—does not appear to scale by simply accumulating a basis of low-weight equations.

### 4.4 Directional branch-elimination verification

For public-target mod-4 MQ instances with \(n=5\) through \(10\), the audit selected a minimum-directional-rank vector \(v\) and explicitly checked the decomposition into pairs \(\{z,z+v\}\).

Observed properties:

- The derivative map \(\Delta_v f(z)=f(z+v)+f(z)\) had exactly \(2^{r(v)}\) output branches.
- Each derivative value had the expected equal-size fibre.
- The procedure that uses a nonzero derivative component to determine the bit along \(v\) recovered exactly the original root set in every tested instance.
- There were no roots in the zero-derivative branch in these planted test instances.

The script still enumerates all \(2^{n-1}\) lines in order to verify the root set. Therefore this is a correctness/structure check, **not yet a faster solver**. Eliminating one coordinate leaves a quadratic system in \(n-1\) variables; no polynomial-time or subexponential complexity improvement has been demonstrated.

## 5. What this means for Step 4

### Established

1. The mod-4 preimage MQ system has a basis-invariant directional-rank function.
2. The directional rank has the exact matroid-cut formula
   \[
   r(v)=r(A_{0,S})+r(A_{0,\bar S})-n.
   \]
3. Low-weight words of \(\ker A_0\) give low-directional-rank upper bounds.
4. The computed identity had zero mismatches in all tested exhaustive finite instances.
5. The selected direction supports an exact one-coordinate elimination identity for the tested quadratic systems.

### Not established

1. A general equality between minimum directional rank and the two code-distance quantities.
2. An efficient way to find the minimum-directional-rank direction at cryptographic dimensions.
3. A multi-direction elimination strategy that reduces the MQ solution cost asymptotically.
4. A useful quantum algorithm for the resulting MQ system.
5. Any \(o(T)\) forward algorithm for \(F_A^T(x)\).
6. Any quantum sequentiality lower bound.

This branch studies **preimage inversion** of one iteration. A successful inverter could help explore reverse edges in the functional graph, but it is not automatically an endpoint fast-forwarding algorithm.

## 6. Next Step 4 task

The next focused task is to determine whether low-directional-rank directions can be found and exploited efficiently:

1. Analyze the distribution/asymptotics of the minimum distance of the public binary kernel code \(\ker A_0\) and the coset \(\mathbf1+\ker A_0\) for \(k=2n\).
2. Compare classical and quantum decoding algorithms for finding low-weight kernel/coset vectors, counting full preprocessing and memory costs.
3. Determine whether multiple directions can be combined to eliminate a growing-dimensional subspace, rather than only one coordinate.
4. Quantify the resulting solver cost for the actual public-target mod-4 MQ system, including the cost of finding the directions.
5. Only if this yields a meaningful inversion improvement, assess whether it can be embedded into a reverse-graph strategy relevant to the fixed-\(A\) endpoint attack.

**Current Step 4 verdict:** an exact new algebraic structure has been identified; it gives a route to study the inversion subproblem. No polynomial-resource \(o(T)\) endpoint attack has been found, and Step 4 remains in progress.
