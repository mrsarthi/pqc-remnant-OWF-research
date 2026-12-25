## 31. Directional Rank of the Mod-4 Preimage MQ System and Coding-Theory Connection

The full derivation, code, CSVs, and experimental methodology are in `step4_mod4_directional_rank_research_2026-12-25.md`.

### 31.1 Setting

For a fixed matrix

\[
A=A_0+2A_1\pmod4,
\qquad A_0,A_1\in\mathbb F_2^{n\times k},
\]

preimage search for one target first solves

\[
A_0b=y_0\pmod2.
\]

When \(A_0\) has full row rank and \(k=2n\), choose a public particular solution \(b_0\) and a basis \(V\in\mathbb F_2^{k\times n}\) for \(\ker A_0\). Every mod-2 candidate is

\[
b=b_0+Vz\pmod2,
\qquad z\in\mathbb F_2^n.
\]

The remaining mod-4 constraints become a planted system of n quadratic Boolean equations \(f_i(z)=0\).

### 31.2 Basis-invariant directional rank

Let \(P_i\) be the alternating polar matrix of the quadratic part of equation \(f_i\). For nonzero \(v\in\mathbb F_2^n\), define

\[
r(v)=\operatorname{rank}_{\mathbb F_2}
\begin{bmatrix}P_1v&P_2v&\cdots&P_nv\end{bmatrix}.
\]

This rank is invariant under invertible changes of equation basis. If \(r(v)=r\), an equation-basis change makes \(n-r\) independent combinations invariant under translation \(z\mapsto z+v\); only r combinations have a nonzero directional polar derivative.

### 31.3 Exact identity with a matroid cut

The quadratic structure satisfies

\[
P_c=V^T\operatorname{Diag}(A_0^Tc)V
\]

for equation combination \(c\). Put \(s=Vv\in\ker A_0\) and \(S=\operatorname{supp}(s)\). The image of the map \(c\mapsto P_cv\) is exactly

\[
\operatorname{col}(A_{0,S})\cap\operatorname{col}(A_{0,\bar S}).
\]

Therefore the exact identity is

\[
\boxed{r(v)=\operatorname{rank}(A_{0,S})+
\operatorname{rank}(A_{0,\bar S})-n.}
\]

This is the column-matroid connectivity value across the cut \(S,\bar S\).

Since \(A_0s=0\), the columns in \(A_{0,S}\) sum to zero. Thus

\[
r(v)\le\min(\operatorname{wt}(s)-1,
 k-\operatorname{wt}(s)).
\]

If

\[
d_0=\min_{0\ne s\in\ker A_0}\operatorname{wt}(s),
\qquad d_1=\min_{s\in\ker A_0}\operatorname{wt}(\mathbf1+s),
\]

then

\[
\min_{v\ne0}r(v)\le\min(d_0-1,d_1).
\]

**Do not promote this upper bound to equality:** equality held in all sampled finite matrices, but it is not proved for arbitrary full-rank \(A_0\). The exact theorem is the matroid-cut rank identity.

### 31.4 Finite exhaustive results

All nonzero directions were enumerated for each sampled matrix. Across the code-distance profile, 90 matrices were tested for n=8,10,12,14,16,18,20 (with k=2n). The direct directional rank agreed with the matroid-cut formula with zero mismatches. The sampled minimum directional rank also equalled \(\min(d_0-1,d_1)\) in all 90 cases; this is experimental only.

Mean minimum directional rank by n:

| n | k | matrices | mean minimum directional rank |
|---:|---:|---:|---:|
| 8 | 16 | 30 | 1.57 |
| 10 | 20 | 20 | 1.90 |
| 12 | 24 | 12 | 2.42 |
| 14 | 28 | 8 | 3.13 |
| 16 | 32 | 8 | 3.13 |
| 18 | 36 | 8 | 4.13 |
| 20 | 40 | 4 | 4.00 |

A separate comparison against random alternating MQ controls found lower minimum directional ranks for the candidate family. At n=8,10,12,14,16,18,20 the candidate means were approximately 1.43,1.95,2.33,3,3.5,4,5; random-control means were 4.83,6.5,8,10,11.75,14,15. Replicate counts were 30,20,12,8,4,2,1 respectively. Small n and low replicate counts at larger n mean this is structural finite evidence, not an asymptotic claim.

### 31.5 Elimination check and limitation

For 45 small public-target MQ instances with n=5 through 10, the derivative map had exactly \(2^{r(v)}\) branches, fibres had the predicted equal sizes, and the one-coordinate elimination procedure recovered exactly the original root set.

This is a correctness check, not a faster solver: the validator still enumerated all \(2^{n-1}\) lines. Eliminating one coordinate leaves a quadratic system in n-1 variables; no asymptotic solving improvement has been shown. Low-rank equation bases also had common radicals that shrank to zero after enough independent equations.

### 31.6 Status

- **PROVEN:** basis-invariant directional-rank definition and exact matroid-cut formula.
- **PROVEN:** codeword-weight upper bound \(r(v)\le\min(wt(s)-1,k-wt(s))\).
- **EXPERIMENTALLY VERIFIED:** zero identity mismatches in the exhaustive finite datasets; sampled equality with \(\min(d_0-1,d_1)\) in all 90 matrices.
- **EXPERIMENTALLY SUPPORTED:** candidate MQ forms have lower directional ranks than generic random alternating-form controls in the tested dimensions.
- **NOT PROVEN:** general equality with code distances; an efficient method to find/use these directions at cryptographic dimensions; any asymptotic inversion improvement.
- **NOT FOUND:** any \(o(T)\) forward endpoint algorithm for \(F_A^T(x)\).

This is an inversion/preimage result, not a forward fast-forwarding result.

### 31.7 Next Step 4 task

Investigate (i) asymptotic minimum distances of \(\ker A_0\) and \(\mathbf1+\ker A_0\) for the public random binary matrix, (ii) classical/quantum decoding costs to find low-rank directions, and (iii) whether multiple directions can eliminate a growing-dimensional subspace. Account for direction-finding cost as part of the attacker budget. Only then assess whether the inversion improvement could help reverse-graph preprocessing.

**Step 4 remains IN PROGRESS.**
