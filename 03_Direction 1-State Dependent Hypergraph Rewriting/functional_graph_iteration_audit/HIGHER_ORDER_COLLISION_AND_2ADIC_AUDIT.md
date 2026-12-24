# Higher-Order Collision and 2-Adic Orbit Audit

**Date:** 2026-12-24  
**Target:** exact-binary lattice map

\[
F_A(x)=-A G^{-1}(x)\pmod q,\qquad q=2^\ell,\qquad k=n\ell,
\]
with \(x\in\mathbb Z_q^n\), \(A\) uniform in \(\mathbb Z_q^{n\times k}\), and state-space size \(N=q^n=2^k\).

## Executive result

The random-mapping comparison has now produced a stronger exact explanation for the lattice family’s unusual graph statistics.

1. **The mean pair-collision count matches a uniform random map exactly, but its variance does not.** The exact variance formula gives a standard-deviation ratio of about **57.7×** at \(k=20,n=4,\ell=5\).
2. **The main source of excess variance is the weight attached to each signed relation.** A support-\(w\) relation accounts for \(2^{k-w}\) colliding input pairs. Rare low-support relations therefore have disproportionate impact on \(C_2\). Same-support sign-pattern covariance is exact but secondary (about 0.224% of total variance at \(k=20,n=4,\ell=5\)).
3. **The minimum support of a nonzero signed kernel vector has an asymptotic threshold.** For fixed \(\ell\ge2\), \(d_{\pm}(A)/k\to\alpha_*\) in probability, where \(H_2(\alpha_*)+\alpha_*=1\) and \(\alpha_*\approx0.2270922\).
4. **For a fixed input, alternate preimages are pairwise independent shell events.** Their expected Hamming-distance profile is exactly \(\binom{k}{w}/2^k\). Thus the global low-support relation does not usually align with a fresh fixed input: the probability of an alternate preimage within distance \(\alpha k\), \(\alpha<1/2\), is exponentially small.
5. **The first four factorial moments of the fixed-input alternate-preimage count are random-map-like.** The first two match exactly; the third has a closed formula; the fourth is exactly enumerated over the finite coordinate-pattern classes and approaches the random-map value rapidly. This is evidence about local fiber sizes, not a proof of full distributional convergence.
6. **An exact 2-adic filtration describes the conditional entropy of the next orbit state given previous orbit values.** It is a rigorous structural description, but not an \(o(T)\) iteration algorithm.
7. Across existing full-graph samples, pair-collision count and image size are almost perfectly negatively correlated. This is empirical, not a theorem about image size.

**Classification:** exact algebraic/statistical results for the random-\(A\) ensemble; no quantum sequentiality attack has been constructed.

---

## 1. Pair collisions are weighted signed kernel vectors

Identify each input with its binary vector \(b=G^{-1}(x)\in\{0,1\}^k\). For two distinct binary inputs \(b,c\), their difference is a nonzero signed vector

\[
v=b-c\in\{-1,0,1\}^k.
\]

Identify \(v\) and \(-v\), since they describe the same unordered input pair. For a fixed sign class \([v]\), with Hamming support size \(w=\operatorname{wt}(v)\), there are exactly

\[
2^{k-w}
\]
unordered input pairs whose difference is \(\pm v\): on the support the pair is fixed, while outside the support the two inputs agree and each coordinate has two choices.

The pair collides exactly when \(Av=0\pmod q\). Let

\[
C_2(A)=\sum_{y\in\mathbb Z_q^n}\binom{|F_A^{-1}(y)|}{2}
\]
be the total number of unordered colliding input pairs. Then the following identity is exact:

\[
\boxed{
C_2(A)=\sum_{[v]\in(\{-1,0,1\}^k\setminus\{0\})/\{\pm1\}}
2^{k-\operatorname{wt}(v)}\,\mathbf 1[Av=0\pmod q].
}
\]

For every nonzero signed vector \(v\), at least one coefficient is \(\pm1\), so \(Av\) is uniform in \(\mathbb Z_q^n\) and

\[
\Pr[Av=0]=1/N.
\]
Consequently,

\[
\boxed{\mathbb E[C_2]=(N-1)/2,}
\]
exactly the same mean as a uniform random mapping.

This explains the matching first collision moment.

---

## 2. Exact variance of the pair-collision count

For two distinct signed classes \([v]\ne[w]\), there are two cases.

### 2.1 Different supports: independent kernel events

If \(\operatorname{supp}(v)\ne\operatorname{supp}(w)\), their reductions modulo 2 are distinct nonzero binary vectors. Any two distinct nonzero vectors over \(\mathbb F_2\) are linearly independent. Thus a 2-by-2 minor of the two-column matrix \([v\;w]\) is odd, hence invertible modulo \(q\). For each row of \(A\), the pair of dot products is uniform on \(\mathbb Z_q^2\). Therefore

\[
\Pr[Av=Aw=0]=1/N^2.
\]

### 2.2 Same support, different sign classes: a secondary covariance term

If the supports agree but the sign classes differ, there are coordinates where the signs agree and coordinates where they disagree. Every 2-by-2 minor of \([v\;w]\) is 0 or \(\pm2\), and at least one is \(\pm2\). The integer Smith invariants are therefore \((1,2)\) up to odd units.

For one row, the image of the map \(a\mapsto(a\cdot v,a\cdot w)\) modulo \(q\) has size

\[
q\cdot(q/2)=q^2/2.
\]
Across the \(n\) independent rows,

\[
\boxed{\Pr[Av=Aw=0]=2^n/N^2.}
\]

This is a factor \(2^n\) larger than the independent value. It is an exact covariance and must be retained in the variance formula, but it is **not** the dominant source of the large variance for the tested \(\ell\ge2\) settings.

The dominant contribution is already present in the diagonal term: a single support-\(w\) relation is weighted by \(2^{k-w}\), because it induces that many unordered colliding pairs. The squared weight makes rare low-support relations dominate fluctuations in \(C_2\). At \(k=20,n=4,\ell=5\), the same-support covariance component accounts for only about 0.224% of the total variance.

### 2.3 Closed variance formula

For support size \(w\), there are \(2^{w-1}\) sign classes, each with weight \(2^{k-w}\). Define

\[
S_1=\sum_{w=1}^k\binom kw2^{w-1}2^{2(k-w)}
=\frac{6^k-4^k}{2},
\]

\[
S_2=\sum_{w=1}^k\binom kw\binom{2^{w-1}}2 2^{2(k-w)}
=\frac{8^k+4^k-2\cdot6^k}{8}.
\]

The first sum accounts for the diagonal variance terms. The second sums products of weights for distinct sign classes with the same support. Since only those pairs have nonzero covariance,

\[
\boxed{
\operatorname{Var}(C_2)=
\frac{N-1}{N^2}\,S_1
+\frac{2(2^n-1)}{N^2}\,S_2.
}
\]

Equivalently,

\[
\boxed{
\operatorname{Var}(C_2)=
\frac{N-1}{2}\left(\left(\frac32\right)^k-1\right)
+\frac{2^n-1}{4}\left(N+1-2\left(\frac32\right)^k\right).
}
\]

For a uniform random mapping, distinct pair-collision indicators are pairwise independent, so

\[
\operatorname{Var}_{\rm rand}(C_2)=\binom N2\frac1N\left(1-\frac1N\right)
=\frac{(N-1)^2}{2N}.
\]

For fixed \(\ell\ge2\) and growing \(k\), the leading terms give

\[
\operatorname{Var}(C_2)\sim\frac12 3^k,
\qquad
\operatorname{Var}_{\rm rand}(C_2)\sim\frac12 2^k,
\]

so the standard-deviation ratio grows approximately as

\[
\boxed{\frac{\operatorname{SD}(C_2)}{\operatorname{SD}_{\rm rand}(C_2)}
\sim\left(\frac32\right)^{k/2}.}
\]

This is an exact ensemble-level distinction—not merely a small-sample observation.

### 2.4 Numerical scale

| \(k\) | Example \((n,\ell)\) | Lattice SD of \(C_2\) | Random-map SD | SD ratio |
|---:|---:|---:|---:|---:|
| 16 | (4,4) | 4,661.7 | 181.0 | 25.75× |
| 18 | (3,6) | 13,929.5 | 362.0 | 38.48× |
| 20 | (4,5) | 41,794.4 | 724.1 | 57.72× |
| 22 | (2,11) | 125,266.0 | 1,448.2 | 86.50× |

The mean remains \((N-1)/2\); it is the dispersion around that mean that differs dramatically.

---

## 3. Exact fourth collision moment

Let

\[
C_4(A)=\sum_y\binom{|F_A^{-1}(y)|}{4}.
\]

For a fixed four-element set \(S=\{b_1,b_2,b_3,b_4\}\subseteq\mathbb F_2^k\), choose one base point and form the three integer difference columns

\[
D=[b_2-b_1\;\;b_3-b_1\;\;b_4-b_1].
\]

The event that all four outputs collide is \(A D=0\pmod q\). For one row of \(A\), the probability is the reciprocal of the image size of \(D^T\) over \(\mathbb Z_q\). Its Smith invariants determine that image size.

There are three exhaustive cases.

### 3.1 Affinely independent quadruples over \(\mathbb F_2\)

If the three difference vectors are independent modulo 2, some 3-by-3 minor is odd. All three Smith invariants are units modulo \(q\), so the image size per row is \(q^3\). Thus

\[
\Pr[\text{all four collide}]=q^{-3n}=N^{-3}.
\]

### 3.2 Affine planes with an integer-parallelogram lift

An affine plane has the form

\[
\{b,\ b\oplus u,\ b\oplus v,\ b\oplus u\oplus v\},
\]
where \(u,v\) are independent over \(\mathbb F_2\).

If its direction subspace contains two nonzero directions with disjoint supports, choose those as \(u,v\). XOR then equals ordinary integer addition coordinatewise, and the four vertices satisfy an exact integer parallelogram relation. The difference matrix has Smith rank 2 with two unit invariants. Its image size per row is \(q^2\), giving

\[
\Pr[\text{all four collide}]=q^{-2n}=N^{-2}.
\]

The number of such affine planes is

\[
\boxed{P_1=\frac N8\left(3^k-2^{k+1}+1\right).}
\]

To count them, there are \(3^k-2^{k+1}+1\) ordered pairs of nonzero disjoint-support vectors. Each qualifying direction subspace contains exactly one unordered disjoint pair among its three nonzero vectors, so divide by two; each direction subspace has \(N/4\) affine cosets.

### 3.3 Remaining affine planes

For every other affine plane, no pair of nonzero directions in its direction subspace has disjoint supports. For any basis \(u,v\), the coordinatewise intersection \(u\wedge v\) is then outside \(\operatorname{span}_{\mathbb F_2}\{u,v\}\).

After an integer column operation, the difference matrix has columns

\[
[d_u\;\;d_v\;\;2e],
\]
where \(d_u\equiv u\pmod2\), \(d_v\equiv v\pmod2\), and \(e\equiv u\wedge v\pmod2\). The vectors \(u,v,e\) are independent modulo 2. Consequently the Smith invariant valuations are \((0,0,1)\): the image size per row is \(q^2(q/2)=q^3/2\). Therefore

\[
\Pr[\text{all four collide}]=\frac{2^n}{N^3}.
\]

The total number of affine planes is

\[
P=\frac{N(N-1)(N-2)}{24},
\]

so the number in this remaining class is \(P_2=P-P_1\).

### 3.4 Exact expectation

Summing the three classes gives

\[
\boxed{
\mathbb E[C_4]=
\frac{\binom N4-P}{N^3}
+\frac{P_1}{N^2}
+\frac{2^nP_2}{N^3}.
}
\]

A uniform random mapping has expectation \(\binom N4/N^3\). Thus the exact ratio is

\[
\boxed{
\frac{\mathbb E[C_4]}{\mathbb E[C_4]_{\rm rand}}
=1+\frac{(N-1)P_1+(2^n-1)P_2}{\binom N4}.}
\]

The fourth moment is larger than random mapping because affine-plane input quadruples have enhanced collision probability. The relative excess shrinks with \(k\): it is about 3.02% for \(k=16,n=4\), 0.952% for \(k=20,n=4\), and 0.535% for \(k=22,n=2\).

### 3.5 Exhaustive checks

The exact formulas for \(\mathbb E C_2\), \(\operatorname{Var}(C_2)\), and \(\mathbb E C_4\) were checked by enumerating every matrix \(A\) in two complete small ensembles:

| \((n,\ell)\) | \(k\) | Matrices enumerated | Mean \(C_2\) | Variance \(C_2\) | Mean \(C_4\) |
|---|---:|---:|---:|---:|---:|
| (1,3) | 3 | 512 | 7/2 | 71/8 | 39/128 |
| (2,2) | 4 | 65,536 | 15/2 | 285/8 | 215/256 |

All exhaustive values matched the derived formulas exactly. The second setting also gives the full distribution of \(C_4\) in `fourth_collision_moment_exhaustive.json`.

---

## 4. Connection to the scaled full-graph campaign

For each completed graph, the indegree histogram determines \(C_2\) exactly. Across the lattice-map instances in the earlier campaign, the sample correlation between \(C_2\) and image size was:

| \(k\) | Lattice maps | Correlation of \(C_2\) with image size |
|---:|---:|---:|
| 16 | 6 | -0.9975 |
| 18 | 20 | -0.9949 |
| 20 | 20 | -0.9939 |
| 22 | 4 | -0.9971 |

More pair collisions strongly predict a smaller image. This is empirical correlation over the available matrices, not a universal identity. It is consistent with the signed-kernel formula explaining much of the graph-to-graph image-size variability.

The prior result remains important: mean image-size profiles can resemble a random mapping, while the lattice ensemble has much greater instance-to-instance variation. The exact variance theorem now explains why at least one natural collision statistic has this enlarged dispersion.

---

## 5. Adaptive orbit: exact 2-adic conditional-entropy filtration

The orbit inputs themselves have another exact structure. Let the first \(t\) binary input states be the columns of

\[
B_t=[b_0\;b_1\;\cdots\;b_{t-1}],
\]

and let \(b_t\) be the next query input. Define

\[
R_t=\min\{r\in\{0,\ldots,\ell\}: 2^r b_t\in
\operatorname{col}_{\mathbb Z}(B_t)+q\mathbb Z^k\}.
\]

Conditioned on the full previous orbit transcript and on uniformly random \(A\), each coordinate of the next output is uniform on an affine coset of

\[
2^{\ell-R_t}\mathbb Z_q,
\]

which has exactly \(2^{R_t}\) elements. The \(n\) output coordinates are conditionally independent. Hence

\[
\boxed{H(F_A(b_t)\mid\text{transcript})=nR_t\text{ bits}.}
\]

Equivalently, \(\ell-R_t\) low bits of each output coordinate are already determined by the transcript. This follows by taking the annihilator of the image of \(b_t^T\ker(B_t^T)\); ideals in \(\mathbb Z/2^\ell\mathbb Z\) are exactly the powers of 2.

The exact lattice-membership test uses column Hermite normal form of the integer lattice

\[
\operatorname{col}_{\mathbb Z}(B_t)+q\mathbb Z^k.
\]

It was brute-force checked on 320 randomly generated small \((B_t,b_t)\) cases by enumerating every row vector in the zero-output fiber. The support size, subgroup, and uniformity all matched; any other feasible transcript is a translate of the same fiber and has the same subgroup structure.

### 5.1 Before the first binary dependence

If \(b_t\) is outside the \(\mathbb F_2\)-span of the preceding input vectors, some square minor of \([B_t\;b_t]\) is odd. The corresponding linear map on each row of \(A\) is surjective over \(\mathbb Z_q\). Thus the next output is fully uniform conditioned on the transcript. This proves that the orbit's first \(\mathbb F_2\)-dependence time has exactly the same distribution as the first dependence time of iid uniform binary vectors (starting with a nonzero initial state).

After dependence, the next output can have partially determined low bits. The exact amount is \(\ell-R_t\) per coordinate.

### 5.2 Experiments

The rank-completion comparison used 1,000 independent trials per setting:

| \((n,\ell)\) | \(k\) | First dependence: orbit mean | iid-vector mean | Full rank: orbit mean | iid-vector mean |
|---|---:|---:|---:|---:|---:|
| (4,4) | 16 | 13.837 | 13.727 | 16.590 | 16.615 |
| (2,8) | 16 | 13.731 | 13.691 | 16.616 | 16.615 |
| (4,5) | 20 | 17.805 | 17.705 | 20.552 | 20.636 |

The first-dependence equality is proven; the full-rank timing agreement is experimental only.

Separate exact-HNF orbit runs (15 trials per setting) showed the conditional entropy collapsing around the state width. Examples:

- \((n,\ell)=(4,4), k=16\): mean next-output entropy was 16 bits at query 12, 10.93 bits at query 15, 4.8 bits at query 16, and 0 bits for all 15 sampled traces at query 18.
- \((n,\ell)=(4,5), k=20\): it was 20 bits at query 18, 16 bits at query 19, 2.67 bits at query 20, and 0 bits for all 15 sampled traces at query 24.

These are conditional-entropy properties of the random-matrix ensemble, not a shortcut for an adversary who already knows public \(A\). The map description is public in the intended construction, and evaluating future orbit states still requires computation.

---

## 6. Signed-kernel support spectrum and minimum support

For a nonzero signed vector \(v\in\{-1,0,1\}^k\), identify \(v\) and \(-v\). Let \(Z_w(A)\) count the resulting sign classes of support size \(w\) satisfying \(Av=0\pmod q\). There are

\[
M_w=\binom{k}{w}2^{w-1}
\]

such classes, and each individual class is in the kernel with probability \(1/N\). Therefore

\[
\boxed{\mathbb E Z_w=\binom{k}{w}2^{w-1}/N.}
\]

For distinct supports the kernel events are independent. For two distinct sign classes on the same support, the joint probability is \(2^n/N^2\). This gives the exact moments

\[
\operatorname{Var}(Z_w)=M_w\frac1N\left(1-\frac1N\right)
+M_w(2^{w-1}-1)\frac{2^n-1}{N^2},
\]

and \(\operatorname{Cov}(Z_w,Z_u)=0\) for \(w\ne u\).

Define the minimum signed support

\[
d_{\pm}(A)=\min\{\operatorname{wt}(v):v\in\{-1,0,1\}^k\setminus\{0\},\ Av=0\pmod q\}.
\]

For fixed \(\ell\ge2\), the following threshold follows from first and second moments:

\[
\boxed{\frac{d_{\pm}(A)}k\xrightarrow{\Pr}\alpha_*},
\qquad H_2(\alpha_*)+\alpha_*=1,\qquad
\alpha_*=0.2270921952193482\ldots.}
\]

**Proof sketch.** For \(W=\lfloor\alpha k\rfloor\), let \(Z_{\le W}=\sum_{w\le W}Z_w\). Its exact mean is

\[
\mathbb E Z_{\le W}=\frac1{2N}\sum_{w=1}^W\binom{k}{w}2^w.
\]

For \(\alpha<1/2\), its exponential rate is \(H_2(\alpha)+\alpha-1\). If \(\alpha<\alpha_*\), this is negative and Markov's inequality excludes such relations with high probability. If \(\alpha>\alpha_*\), the mean grows exponentially. Cross-support covariances vanish, while the same-support covariance contribution divided by the squared mean has exponent \(1/\ell-H_2(\alpha)<0\) for \(\alpha\) near and above \(\alpha_*\), since \(H_2(\alpha_*)\approx0.773>1/2\ge1/\ell\). Chebyshev's inequality then shows a relation exists with high probability. The two bounds meet at \(\alpha_*\).

This is a restricted signed-support distance for vectors with coordinates in \(\{0,\pm1\}\), **not** the ordinary Hamming or Lee minimum distance of the full module kernel.

### 6.1 Exact search samples

The exact search enumerated sign classes in increasing support and stopped at the first relation. “Not found” means only that no relation was found within the listed search limit.

| \((n,\ell)\) | \(k\) | Matrices | Observed minimum-support histogram |
|---|---:|---:|---|
| (4,4) | 16 | 60 | 3: 1; 4: 12; 5: 33; >5: 14 |
| (3,6) | 18 | 60 | 3: 1; 4: 3; 5: 30; 6: 24; >6: 2 |
| (4,5) | 20 | 60 | 2: 1; 5: 14; 6: 31; 7: 13; >7: 1 |
| (2,11) | 22 | 40 | 3: 1; 4: 1; 5: 2; 6: 17; 7: 16; 8: 3 |
| (2,10) | 20 | 40 | 4: 2; 5: 10; 6: 22; 7: 6 |

The Poisson CDF shown in the search output is only a first-moment heuristic; it is not part of the threshold proof.

---

## 7. Fixed-input preimages: pairwise independence and higher moments

Fix any binary input \(b\in\{0,1\}^k\). Every other input can be written uniquely as

\[
c=b\oplus 1_S,\qquad \varnothing\ne S\subseteq[k].
\]

Let \(I_S=1[F_A(c)=F_A(b)]\), and let \(K_b=\sum_{S\ne\varnothing}I_S\) be the number of alternate preimages of \(F_A(b)\). The difference \(b-c\) has entries \(\pm1\) on \(S\) and zero elsewhere, so \(\Pr[I_S=1]=1/N\).

For distinct supports \(S\ne T\), the reductions modulo 2 of \(b-c_S\) and \(b-c_T\) are the distinct nonzero vectors \(1_S,1_T\). They are linearly independent over \(\mathbb F_2\), so a 2-by-2 minor is odd. Consequently the two output differences are jointly uniform and \(I_S,I_T\) are independent. Thus the entire family is **pairwise independent** (not necessarily mutually independent).

For the shell count \(X_w=\sum_{|S|=w}I_S\), this gives the exact formulas

\[
\boxed{\mathbb E X_w=\frac{\binom{k}{w}}{N},\qquad
\operatorname{Var}(X_w)=\frac{\binom{k}{w}}N\left(1-\frac1N\right),}
\]

with \(\operatorname{Cov}(X_w,X_u)=0\) for \(w\ne u\). In total,

\[
\mathbb E K_b=\frac{N-1}{N},\qquad
\mathbb E[K_b(K_b-1)]=\frac{(N-1)(N-2)}{N^2},\qquad
\operatorname{Var}(K_b)=\left(1-\frac1N\right)^2.
\]

These first two factorial moments match a uniform random mapping exactly.

### 7.1 Low-support global relations rarely help a fixed input

For every \(W\), Markov's inequality gives

\[
\boxed{\Pr_A[\exists c\ne b:\ F_A(c)=F_A(b),\ d_H(b,c)\le W]
\le \frac1N\sum_{w=1}^{W}\binom{k}{w}.}
\]

For \(W=\lfloor\alpha k\rfloor\), \(\alpha<1/2\), the right side is at most

\[
2^{-k(1-H_2(\alpha))+o(k)}.
\]

At the global signed-kernel threshold \(\alpha=\alpha_*\), \(1-H_2(\alpha_*)=\alpha_*\). Therefore a low-support relation may exist somewhere in the full domain while the probability that it gives a short-distance alternate preimage to a **fixed fresh input** is only about \(2^{-\alpha_*k+o(k)}\).

For example, the exact union bound at \(k=20,W=4\) is 0.005908; at \(k=128,W=29\) it is about \(1.92\times10^{-10}\). More generally, for every fixed \(\varepsilon>0\), the probability that a fixed input has any alternate preimage outside the Hamming band \([(1/2-\varepsilon)k,(1/2+\varepsilon)k]\) is exponentially small, by the same binomial-tail bound. Thus any alternate preimage, when one exists, is overwhelmingly likely to be at distance near \(k/2\), not near the global minimum signed support.

This is an important distinction: **the shortest signed kernel relation is a global property; it is not generally aligned with a fresh target input.**

### 7.2 Exact third factorial moment

The third factorial moment can be written in closed form:

\[
\boxed{\begin{aligned}
\mathbb E[(K_b)_3]
={}&\frac{(N-1)(N-2)(N-3)}{N^3}\\
&+\frac{3(3^k-2^{k+1}+1)(N-1)}{N^3}\\
&+\frac{(4^k-3\cdot3^k+3\cdot2^k-1)(2^n-1)}{N^3}.
\end{aligned}}
\]

Here \((K)_3=K(K-1)(K-2)\). The first term is the uniform-random-mapping value. The two corrections arise from the only exceptional coordinate-pattern classes for three distinct nonempty subsets: (i) one subset is the disjoint union of two others, and (ii) the three nonzero even-weight row patterns \(011,101,110\), whose determinant is 2. The first two factorial moments are exactly random-map-like; for fixed \(\ell\ge2\), the relative third-moment excess is asymptotic to \(3(3/4)^k\).

### 7.3 Fourth factorial moment by exact pattern enumeration

For four distinct nonempty subsets, each coordinate has one of 16 row patterns in \(\{0,1\}^4\). For each exact set \(R\) of nonzero row patterns, let \(H_R\) be the subgroup of \((\mathbb Z_q)^4\) generated by those patterns. The number of coordinate-pattern sequences using every pattern in \(R\) at least once (with the zero pattern allowed) is

\[
T_R(k)=\sum_{j=0}^{|R|}(-1)^{|R|-j}\binom{|R|}{j}(j+1)^k.
\]

Keeping only pattern sets whose four columns are nonzero and pairwise distinct gives the exact finite formula

\[
\boxed{\mathbb E[(K_b)_4]=
\sum_{R\ \mathrm{valid}}\frac{T_R(k)}{|H_R|^n}.}
\]

The subgroup sizes were computed exactly from Smith normal forms. There are 31,692 valid pattern sets. Results compared with the uniform-random-mapping fourth factorial moment:

| \(k\) | \((n,\ell)\) | Ratio \(\mathbb E[(K_b)_4]/\mathbb E_{rand}[(K)_4]\) | Excess |
|---:|---:|---:|---:|
| 20 | (2,10) | 1.0475728569 | 4.7573% |
| 24 | (2,12) | 1.0150511654 | 1.5051% |
| 28 | (2,14) | 1.0047622077 | 0.4762% |
| 32 | (2,16) | 1.0015067875 | 0.1507% |

The excess is numerically extremely close to \(15(3/4)^k\) in these larger cases. This is a pattern in the exact finite expressions; a general asymptotic proof of the fourth-moment leading term is not claimed here.

The third-moment formula was independently checked by exhaustive enumeration of all 512 matrices at \((n,\ell)=(1,3)\) and all 65,536 matrices at \((2,2)\). The fourth-moment pattern sum was also checked against all 65,536 matrices at \((2,2)\); both methods give \(3015/1024\).

### 7.4 Interpretation and limits

For a random map, \(K_b\) is \(\operatorname{Binomial}(N-1,1/N)\), tending to \(\operatorname{Poisson}(1)\). The first four moments gave initial evidence for the limit; Section 7.5 now proves convergence of all fixed factorial moments and hence the full Poisson(1) limit for deterministic inputs independent of A.

These results concern a fixed input independent of \(A\). An orbit input \(b_t\) after one or more iterations depends on \(A\); the fixed-input formulas cannot simply be applied to it without conditioning on the orbit transcript. The separate 2-adic filtration is relevant to that adaptive setting; Section 7.6 establishes an exact first-moment formula for the first adaptive step, but not its full distribution.

### 7.5 New theorem: Poisson limit for a fixed input's alternate-preimage count

The first-four-moment evidence can be strengthened to **all fixed factorial orders**. For clarity, identify a state with its binary word \(b=G^{-1}(x)\) and write \(\widehat F_A(b)=-Ab\pmod q\) for the map on binary words.

**Theorem.** Fix \(\ell\ge2\) and let \(n\to\infty\), with \(k=n\ell\), \(q=2^\ell\), and \(N=q^n=2^k\). Choose \(A\) uniformly from \((\mathbb Z_q)^{n\times k}\). For any deterministic input \(b\in\{0,1\}^k\), let

\[
K_b=\#\{c\ne b:\widehat F_A(c)=\widehat F_A(b)\}.
\]

Then

\[
\boxed{K_b\ \xrightarrow{\ d\ }\ \operatorname{Poisson}(1).}
\]

Equivalently, for every fixed integer \(r\ge1\),

\[
\boxed{\mathbb E[(K_b)_r]\longrightarrow1,}
\]

where \((z)_r=z(z-1)\cdots(z-r+1)\).

**Proof.** Fix an ordered tuple of \(r\) distinct, nonempty subsets \(S_1,\ldots,S_r\subseteq[k]\), representing candidate alternate inputs \(c_i=b\oplus1_{S_i}\). Because multiplying each uniform column of \(A\) by a fixed sign preserves its distribution, the collision conditions are equivalent to

\[
\sum_{j\in S_i}g_j=0\quad(i=1,\ldots,r),
\]

where the \(g_j\) are independent uniform elements of \(G=(\mathbb Z_q)^n\).

At coordinate position \(j\), form the incidence pattern

\[
v_j=(1_{j\in S_1},\ldots,1_{j\in S_r})\in\{0,1\}^r.
\]

Let \(R\) be the set of nonzero patterns that occur, let \(V=\langle R\rangle_{\mathbb F_2}\) have dimension \(s\), and let \(H=\langle R\rangle_{\mathbb Z_q}\le(\mathbb Z_q)^r\). The probability of all \(r\) subset sums being zero is exactly

\[
|H|^{-n},
\]

because for each of the \(n\) independent group coordinates the constraint map has image \(H\).

If \(s=r\), some \(r\) occurring patterns form a matrix with odd determinant, hence generate all of \((\mathbb Z_q)^r\). The probability is \(N^{-r}\). A uniformly chosen ordered \(r\)-tuple of binary rows has full rank over \(\mathbb F_2\) with probability \(1-O_r(2^{-k})\); requiring the rows to be nonempty and distinct changes this by only \(o(1)\). Thus the full-rank tuples contribute \(1+o(1)\) to the factorial moment.

Now suppose \(s<r\). There are only finitely many possible pattern sets \(R\) for fixed \(r\). Since \(R\) spans an \(s\)-dimensional binary space, \(|H|\ge q^s\): choose \(s\) patterns independent modulo 2; an odd minor makes their \(\mathbb Z_q\)-span have size \(q^s\).

There are two cases:

1. **Incomplete pattern set:** If \(|R|+1<2^s\), the number of coordinate-pattern sequences using only \(0\) and \(R\) is at most \((2^s-1)^k\). Their total contribution is at most
   \[
   \frac{(2^s-1)^k}{q^{sn}}=\left(1-2^{-s}\right)^k,
   \]
   which tends to zero.

2. **Complete pattern set:** If \(|R|+1=2^s\), then \(R=V\setminus\{0\}\). The nonempty/distinct condition on \(S_1,\ldots,S_r\) means that the \(r\) coordinate functionals restricted to \(V\) are distinct and nonzero. Choose \(s\) of them as a basis. Since \(r>s\), another coordinate functional is a sum of at least two basis functionals, say those indexed by \(a,b\). Let \(v_a,v_b,v_{a+b}\in V\setminus\{0\}\) be the dual patterns. Then
   \[
   d=v_{a+b}-v_a-v_b\in H
   \]
   has zero entries in all chosen basis coordinates and entry \(-2\) in the additional coordinate. The subgroup \(H_0=\langle v_1,\ldots,v_s\rangle\) has size \(q^s\), and its projection onto the chosen basis coordinates is an isomorphism. Therefore no nonzero multiple of \(d\) lies in \(H_0\) until the multiple reaches \(q/2\); the coset of \(d\) has order exactly \(q/2\). Hence
   \[
   |H|\ge q^s(q/2).
   \]
   The number of coordinate-pattern sequences is at most \((2^s)^k\), so their contribution is at most
   \[
   \frac{2^{sk}}{(q^s(q/2))^n}
   =2^{-k(1-1/\ell)},
   \]
   which tends to zero because \(\ell\ge2\).

Summing over the finitely many deficient-rank pattern sets shows their total contribution is \(o(1)\). Thus every fixed factorial moment tends to 1.

Finally, factorial-moment convergence gives convergence of every ordinary moment to the corresponding Poisson(1) moment. The Poisson(1) distribution is moment-determinate, so \(K_b\Rightarrow\operatorname{Poisson}(1)\). \(\square\)

**Scope and importance.** This is a theorem for a deterministic input fixed independently of \(A\), with fixed \(\ell\ge2\) and \(n\to\infty\). The law is the alternate-preimage count of the particular output \(F_A(b)\), not the fiber size of a uniformly chosen output. It does **not** automatically apply to an orbit input \(b_t\), because \(b_t\) depends on \(A\) through the previous iterations. The adaptive-orbit problem remains open.

**Degenerate exception:** \(\ell=1\) is excluded. In that case the map is linear over \(\mathbb F_2\), and \(K_b=|\ker A|-1\) for nonzero \(b\), so its fiber law is not Poisson(1) in this regime.

**Evidence label:** PROVEN by the pattern-rank argument above; small exhaustive checks corroborate the finite cases but are not needed for the asymptotic proof.

### 7.6 First adaptive-orbit result: exact expected fiber count after one iteration

The fixed-input theorem cannot simply be applied to an orbit input, because the latter depends on \(A\). We can, however, analyze the first adaptive step exactly.

Fix a nonzero initial bit vector \(b_0\), let

\[
b_1=G^{-1}(\widehat F_A(b_0)),
\qquad
K_{b_1}=\#\{c\ne b_1:\widehat F_A(c)=\widehat F_A(b_1)\}.
\]

Let

- \(B_0=\operatorname{supp}(b_0)\),
- \(h=|B_0|\),
- \(L=\{0,\ell,2\ell,\ldots,(n-1)\ell\}\), the bit positions of the low bit of each output coordinate,
- \(h_0=|B_0\cap L|\).

Then the exact average over uniform \(A\) is

\[
\boxed{
\mathbb E_A[K_{b_1}\mid b_0]
=1-\frac{2^{-(h-h_0)}+\mathbf 1_{h_0=0}2^{-h}}{N}.
}
\]

In particular, this expectation is within \(2/N\) of 1 for every nonzero \(b_0\). For a typical dense \(b_0\), the correction is much smaller: \(h-h_0\) counts its one-bits outside the \(n\) low-bit positions.

**Derivation.** Write \(g_j=-A_{:,j}\), so \(F_A(b)=\sum_{j:b_j=1}g_j\), and condition on the observed first output \(F_A(b_0)=y\). For an alternate input \(c=b_1\oplus1_S\), the collision condition is

\[
\sum_{j\in S}\epsilon_j g_j=0,
\qquad \epsilon_j=1-2(b_1)_j.
\]

For every nonempty \(S\ne B_0\), the two coefficient vectors \(b_0\) and \(\epsilon\,1_S\) are linearly independent modulo 2. Their two-output map is therefore surjective over \(\mathbb Z_q\), so conditional on \(F_A(b_0)=y\), this collision has probability exactly \(1/N\). There are \(N-2\) such subsets.

The one exceptional subset is \(S=B_0\). Split \(B_0\) into positions where \((b_1)_j=0\) and \((b_1)_j=1\). If one part is empty, the exceptional collision occurs exactly when \(y=0\). If both parts are nonempty, the two independent partial sums \(X,Y\in G\) satisfy \(X-Y=y\), while the candidate collision asks for \(X+Y=0\). Conditional on the difference, the sum is uniform over a coset of \(2G\); its collision probability is \(2^n/N\) when \(y\in2G\), and zero otherwise.

Because \(b_0\ne0\), \(y=F_A(b_0)\) is uniform in \(G\), so \(b_1\) is uniform in \(\{0,1\}^k\). The condition \(y\in2G\) fixes the \(n\) positions in \(L\) to zero. Averaging the exceptional probability over these patterns gives

\[
\mathbb E[p_{B_0}]
=\frac{2-2^{-(h-h_0)}-\mathbf 1_{h_0=0}2^{-h}}{N}.
\]

Adding the \((N-2)/N\) contribution from all other subsets gives the boxed formula.

**Verification.** The formula was checked by exhaustive enumeration of every \(A\) and every nonzero \(b_0\) for:

- \((n,\ell)=(1,3)\): all 512 matrices and all 7 nonzero starts;
- \((n,\ell)=(2,2)\): all 65,536 matrices and all 15 nonzero starts.

All 22 start-specific averages matched the formula exactly. This verifies the finite cases; the derivation is the proof for general \(n,\ell\).

**Interpretation.** The first adaptive step does not show a large mean increase in the number of alternate preimages. Its mean is essentially 1, with a tiny explicit correction. But this is only a first moment. It does not prove that \(K_{b_1}\) is Poisson, nor that successive orbit-fiber counts are independent. The conditional distribution has exceptional outputs (notably \(b_1=0\)) with a larger fiber mean, balanced by other outputs.

**Evidence label:** PROVEN exact conditional first-moment identity; EXP-SUPPORTED by exhaustive small ensembles. Higher adaptive factorial moments remain unresolved.

## 8. What the results do and do not establish

**Established exactly (for the stated random-\(A\) ensemble):**

- \(\mathbb E C_2=(N-1)/2\) and the exact \(\operatorname{Var}(C_2)\) formula.
- The exact \(\mathbb E C_4\) formula from affine-plane classes and Smith invariants.
- The fixed-\(\ell\ge2\) minimum signed-support threshold \(d_{\pm}(A)/k\to\alpha_*\) in probability.
- For a fixed input independent of \(A\), the alternate-preimage count converges in distribution to \(\operatorname{Poisson}(1)\) for fixed \(\ell\ge2\); proof by all fixed factorial moments.
- Exact shell means/variances and pairwise independence of alternate-preimage events.
- The fixed-input first three factorial moments, including the closed third-moment formula.
- The exact finite fourth-factorial-moment coordinate-pattern/SNF formula.
- Exact adaptive first-dependence distribution and 2-adic conditional-output support/entropy formula.

**Experimentally / computationally supported:**

- Exhaustive small-matrix checks match the exact collision and fixed-input moment formulas.
- The exact fourth-moment ratios approach the random-map value in the computed cases through \(k=32\); the apparent \(15(3/4)^k\) leading excess is not yet proved asymptotically.
- The scaled graph dataset has a near-perfect negative sample correlation between \(C_2\) and image size.
- Sampled fixed-input fiber statistics resemble random-map behavior, with instance-to-instance variation.
- The orbit's full GF(2)-rank completion time is close to the iid-vector baseline in tested settings; HNF-derived conditional entropy falls sharply around \(k\) in sampled orbits.

**Still unresolved:**

- Whether the fixed-input Poisson law extends to adaptive orbit inputs; the first-step mean is known, but higher moments and the conditional law remain open.
- Whether signed-kernel relations or preimage branching yield a useful algorithm for computing \(F_A^T(x)\) faster than sequential iteration.
- Whether any of these features support an online quantum-depth reduction with polynomial total resources.

**No quantum sequentiality break has been found.** Do not label the candidate quantum-secure or proven sequential.

---

## 9. Recommended next mathematical experiment

The fixed-input Poisson limit is now proved. The next target is to determine whether actual orbit inputs obey a related law after adaptive conditioning.

1. Derive the **second and higher conditional factorial moments** of \(K_{b_1}\), keeping the affine transcript constraint \(A b_0=F_A(b_0)\) and the output-dependent sign pattern.
2. Extend from one step to \(b_t\), conditioning on the full observed transcript and using the 2-adic filtration. Do not treat \(b_t\) as independent of \(A\).
3. Determine whether the joint sequence of fiber counts along an orbit has a Poisson/branching-process limit, or whether transcript conditioning creates persistent dependencies.
4. Test whether any resulting inverse-branching law yields an algorithmic shortcut for \(F_A^T(x)\). A Poisson local fiber law is a structural description, not an endpoint attack.

The immediate goal remains a precise structural description of the subset-sum map, not a security claim.

---

## References and artifacts

Related mathematical background includes Li and Wan, “Counting subset sums of finite abelian groups,” *Journal of Combinatorial Theory, Series A* 119(1), 2012, DOI [10.1016/j.jcta.2011.07.003](https://doi.org/10.1016/j.jcta.2011.07.003). That work counts zero-sum subsets for a specified finite set; the present calculation instead studies a random sequence of generators in \(G=(\mathbb Z_{2^\ell})^n\) at the critical length \(k=\log_2|G|\). It is related background, not evidence that the present formulas are novel.

The calculations are reproduced by the scripts and JSON files in the accompanying archive. The original scaled graph report and its full-graph data remain included.
