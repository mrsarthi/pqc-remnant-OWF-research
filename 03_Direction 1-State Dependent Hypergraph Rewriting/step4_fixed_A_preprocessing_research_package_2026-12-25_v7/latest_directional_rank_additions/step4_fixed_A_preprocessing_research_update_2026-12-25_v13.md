# Research Update — Step 4: Fixed-A Preprocessing, Orbit Caches, and Reversible-Pebbling Applicability

**Date:** 2026-12-25  
**Roadmap position:** Step 4 only — attack the complete history-preserving computation under the frozen quantum attacker model.  
**Construction:**

\[
F_A(x)=-A G^{-1}(x)\pmod q,\qquad q=2^\ell,\quad k=n\ell.
\]

**Current verdict:** No polynomial-resource \(o(T)\) endpoint attack has been found. A valid generic fixed-\(A\) classical partial-fast-forwarding attack has been constructed and tested. Its per-challenge success follows the random-map baseline and becomes negligible as \(k\) grows in the tested polynomial parameterization. This is an attack baseline, not a break and not a sequentiality proof.

---

## 1. Research scope and attacker model

This work remains within the original roadmap's Step 4. It does not advance to Step 5 (the sequentiality assumption), parameter selection, TLP proof, or signature design.

The fixed-\(A\) attacker (Model A) receives the public matrix \(A\) before a fresh uniform challenge input \(x\). It may perform classical/quantum preprocessing depending on \(A\), retain advice, and reuse that preprocessing for many challenges. The online task is to return the exact endpoint

\[
F_A^T(x)
\]

with success probability that is non-negligible and online depth substantially below \(T\).

The fresh-\((A,x)\) Model B is not attacked by the matrix-specific cache in this report: its matrix arrives together with the challenge, so this particular A-dependent preprocessing cannot be performed beforehand.

## 2. New exact attack: sampled-orbit full-offset cache

### 2.1 Construction

Fix a matrix \(A\), domain size \(N=2^k\), and positive integer horizons:

- \(a\): precomputed prefix length;
- \(b\): maximum online iteration depth;
- \(T\): target iteration count;
- \(B\): number of sampled starting points.

For each independent uniform starting state \(s_i\), compute the trajectory

\[
s_i,F_A(s_i),\ldots,F_A^{T+a}(s_i).
\]

Store the prefix states

\[
u_{i,j}=F_A^j(s_i),\qquad 0\le j\le a.
\]

Also store the shared tail

\[
V_{i,r}=F_A^{T-b+r}(s_i),\qquad 0\le r\le a+b.
\]

A dictionary maps each distinct prefix state \(u_{i,j}\) to one origin pointer \((i,j)\). Duplicate prefix keys may be discarded: any retained origin is valid because the map is deterministic.

For a fresh challenge \(x\), walk

\[
x_t=F_A^t(x),\qquad t=0,1,\ldots,b,
\]

checking each \(x_t\) against the prefix dictionary. On a hit

\[
x_t=F_A^j(s_i),
\]

return

\[
V_{i,b-t+j}.
\]

### 2.2 Correctness

The returned tail element is exactly

\[
\begin{aligned}
V_{i,b-t+j}
&=F_A^{T-b+(b-t+j)}(s_i)\\
&=F_A^{T-t+j}(s_i)\\
&=F_A^{T-t}(F_A^j(s_i))\\
&=F_A^{T-t}(x_t)\\
&=F_A^T(x).
\end{aligned}
\]

Thus every cache hit returns the exact endpoint. This is not a heuristic answer or an approximation.

### 2.3 Resource accounting

Preprocessing evaluations:

\[
B(T+a)
\]

applications of \(F_A\), up to the convention for counting the initial state.

The origin dictionary contains at most \(B(a+1)\) unique keys. The shared tail table contains \(B(a+b+1)\) states.

With packed \(k\)-bit states and an origin pointer of about \(\log_2 B+\log_2(a+1)\) bits, packed payload is approximately

\[
U\bigl(k+\log_2 B+\log_2(a+1)\bigr)+B(a+b+1)k
\]

bits, where \(U\) is the number of unique prefix states.

This is the compressed representation. An earlier version stored all \(b+1\) residual endpoint states beside each prefix key, using roughly \(O(UBk)\) style row payload (more precisely \(O(U(b+1)k)\)); storing one origin pointer plus a shared per-start tail reduces the observed packed payload by about 9.5–9.8 times in the tested large instances.

**Memory caveat:** the byte counts below are packed raw-payload estimates. The C++ `unordered_map` implementation has allocator, bucket, node, and alignment overhead. Exact process RSS is not claimed to equal the packed estimate.

---

## 3. Symmetric-horizon scaling experiment

Parameters for the primary scaling sweep:

\[
n=2,\quad \ell=k/2,\quad B=k^3,\quad T=k^2,\quad a=b=32.
\]

For each fixed \(A\), a sampled-orbit cache was built. Challenge coverage was measured against a matched control. For \(k=20,24\), controls were true uniform random mappings conditioned on \(f(0)=0\), matching the candidate's public fixed point. For \(k\ge 28\), the controls were SplitMix64-style pseudorandom mappings also conditioned on \(f(0)=0\); these are not mathematically uniform random mappings.

| \(k\) | Matrix/control pairs | Queries per pair | Candidate coverage | Control coverage | Candidate/control ratio |
|---:|---:|---:|---:|---:|---:|
| 20 | 32 | exact/full small-domain evaluation | 98.19808% | 98.20789% | 0.9999 |
| 24 | 12 | exact/full small-domain evaluation | 54.10552% | 54.50728% | 0.9926 |
| 28 | 8 | 500,000 | 8.48210% | 8.41718% | 1.0077 |
| 32 | 6 | 500,000 | 0.82343% | 0.82890% | 0.9934 |
| 36 | 11 | 500,000 | 0.07611% | 0.07385% | 1.0306 |
| 40 | 4 | 500,000 | 0.00645% | 0.00545% | 1.1835 |
| 44 | 3 | 5,000,000 total | 0.00060% | 0.00058% | 1.0345 |

The k=40 and k=44 relative ratios have high sampling uncertainty because the absolute number of hits is small. At k=44 the corrected aggregate counts are 30 candidate hits and 29 control hits across five million queries (0.00060% versus 0.00058%).

### 3.1 Random-set coverage estimate

For a cache containing \(U\) distinct prefix states and an online walk of \(b+1\) states, a useful random-set heuristic is

\[
p_{\rm hit}\approx 1-\exp\left(-\frac{U(b+1)}{2^k}\right).
\]

The measured cache coverage follows this heuristic closely in the tested range. This is an empirical baseline for random-like maps, not a theorem about \(F_A\).

With \(B=k^3\) and constant \(a,b\), the heuristic scales as

\[
O\!\left(\frac{\operatorname{poly}(k)}{2^k}\right),
\]

which is negligible in the asymptotic security parameter. If \(a,b\) are also polynomial in \(k\), the numerator remains polynomial and the same asymptotic conclusion holds under the random-set heuristic.

### 3.2 k=36 anomaly and correction

An initial unverified one-run k=36 smoke test reported a much larger candidate hit rate than the control. This anomaly did not survive independent validation. The validated rerun used direct comparison of the optimized candidate evaluator against the naive definition on 10,000 random inputs per matrix, matched sample/query seeds, and additional independent matrices. The verified candidate and control means were close (about 0.0761% versus 0.0739%).

The original one-run anomaly is excluded from every aggregate. Its exact cause was not isolated; it is retained as an invalid/unverified harness result, not as evidence of a cryptanalytic weakness.

---

## 4. Compressed cache verification

A separate C++ implementation explicitly materializes:

1. a dictionary from state to origin pointer \((i,j)\);
2. one shared tail array per sampled trajectory;
3. online orbit lookup and exact tail indexing.

It checks the optimized candidate evaluator against the naive definition on 10,000 random inputs per matrix, then directly recomputes up to 256 successful cached endpoints per map and compares them with the cache output. All performed endpoint spot checks passed.

Observed packed payload:

| \(k\) | Compressed packed payload | Earlier all-offset row payload | Approximate reduction |
|---:|---:|---:|---:|
| 36 | 27.479 MB | 261.7 MB | 9.52× |
| 40 | 37.696 MB | 359.0 MB | 9.53× |
| 44 | 58.521 MB | 573.5 MB | 9.80× |

The compressed implementation's small validation sample is not used as the main coverage estimator; the larger symmetric-horizon datasets above are preferred for coverage conclusions.

---

## 5. New asymmetric-horizon experiment

The previous scaling sweep fixed \(a=b=32\). We generalized the implementation to separate the prefix horizon \(a\) from the online horizon \(b\), then tested equal total horizon

\[
a+b=40
\]

at \(k=32\), with \(B=32^3=32,768\), \(T=32^2=1,024\), and 500,000 online challenges per candidate/control run.

All configurations use matched matrices, sampled starts, and query inputs. Counts below combine 12 independent matched runs for the first two configurations and 10 for the remaining three.

| Prefix \(a\) | Online \(b\) | Paired runs | Candidate coverage at max \(b\) | PRF-control coverage | Ratio | Mean packed payload |
|---:|---:|---:|---:|---:|---:|---:|
| 8 | 32 | 12 | 0.22662% | 0.22717% | 0.9976 | 7.438 MB |
| 16 | 24 | 12 | 0.32332% | 0.32503% | 0.9947 | 9.272 MB |
| 20 | 20 | 10 | 0.33502% | 0.33938% | 0.9872 | 10.188 MB |
| 24 | 16 | 10 | 0.32354% | 0.32694% | 0.9896 | 11.104 MB |
| 32 | 8 | 10 | 0.22680% | 0.22918% | 0.9896 | 12.933 MB |

Exploratory paired t-test p-values for candidate/control differences were 0.835, 0.616, 0.301, 0.313, and 0.504 respectively. All paired 95% confidence intervals included zero. The samples are not large enough to claim formal equivalence; the evidence only says no candidate-specific cache advantage was detected.

### 5.1 Interpretation

For a fixed total horizon, the random-set heuristic predicts coverage roughly proportional to

\[
(a+1)(b+1).
\]

This product is largest near a balanced split. The observed peak at \((a,b)=(20,20)\) is consistent with that generic trade-off. Shifting more work into the prefix increases the number of stored keys, while shifting work into the online phase increases the number of states tested. The result does not reveal L1-specific structure.

The candidate coverage tracks the matched random-control coverage across all tested splits. Thus the sampled-orbit cache is a valid generic partial fast-forwarding attack, but no candidate-specific advantage is established.

---

## 6. Exact structure: when can F_A look like a random oracle?

The function family has an exact limited-independence property that also explains why random-oracle chain lower bounds cannot simply be imported.

Write each input as its binary vector

\[
b=G^{-1}(x)\in\{0,1\}^k.
\]

Let \(b_1,\ldots,b_r\) be fixed binary vectors that are linearly independent over \(\mathbb F_2\). Form the matrix

\[
B=[b_1\;b_2\;\cdots\;b_r].
\]

Full column rank modulo 2 means that some \(r\times r\) minor has odd determinant. An odd determinant is a unit modulo \(q=2^\ell\). Hence the map from a uniform row vector \(a\in\mathbb Z_q^k\) to \(aB\in\mathbb Z_q^r\) is surjective. Since the rows of \(A\) are independent and uniform,

\[
\boxed{(A b_1,\ldots,A b_r)\text{ are independent uniform outputs over }\mathbb Z_q^n.}
\]

The minus sign in \(F_A\) does not change this conclusion.

The same argument gives an adaptive conditional statement: as long as the next binary query vector is outside the \(\mathbb F_2\)-span of the previously queried vectors, its output remains uniform conditioned on the earlier linear observations. Once the input vectors become linearly dependent over \(\mathbb F_2\), their least-significant output bits obey the corresponding linear relation. Higher output bits are not thereby shown to be determined.

Consequences:

- This generalizes the previously proven pair-collision result to any fixed collection of linearly independent binary input vectors.
- It explains the exact LSB algebraic correlation already observed in earlier work.
- It is **not** a random-oracle model: all inputs are drawn from a k-dimensional linear domain, the same matrix \(A\) is reused, and the family has a compact algebraic description.
- A QROM/compressed-oracle lower bound for a truly random hash chain therefore does not directly prove sequentiality of \(F_A\) for \(T\gg k\).
- The matrix is public in our actual attacker model, so oracle-query reconstruction of \(A\) is not itself an attack; this is an applicability limitation on black-box proofs, not a fast-forwarding algorithm.

---

## 7. Reversible pebbling audit

The standard history-preserving circuit has a path-shaped dependency graph:

\[
X_0\rightarrow X_1\rightarrow\cdots\rightarrow X_T.
\]

For this **fixed atomic-iteration graph**, the critical path contains T successive applications of \(F_A\). Reversible pebbling can trade retained intermediate states against recomputation and space-time cost, but it does not shorten the critical path of this unchanged path graph.

This observation is deliberately model-limited:

- It says no pebbling schedule for the same path can remove the dependency chain.
- It does not rule out an alternative circuit that computes \(F_A^T\) using a different representation or different intermediate gates.
- Pebbling bounds on a fixed DAG are not general lower bounds for every circuit implementing the same function.

Blocki, Holman, and Lee explicitly introduce reversible pebbling because a classical legal pebbling strategy does not automatically produce a comparably efficient quantum circuit under no-deletion constraints. Their work is useful for analyzing a fixed DAG's reversible space-time behavior, but it does not supply a lower bound against arbitrary algebraic fast-forwarding of our map.

---

## 8. Quantum sequential-work literature: applicability audit

### 8.1 Quantum hash-chain / PoSW lower bounds

Blocki, Lee, and Zhou prove post-quantum sequential-query bounds for hash chains in the parallel quantum random-oracle model, using the compressed-oracle technique. The result allows many parallel quantum queries in each round and still shows that a long random-oracle chain cannot be produced in fewer sequential rounds.

This is an important proof template, but it does not directly apply to \(F_A\):

1. The theorem assumes a random oracle with independently sampled values on fresh inputs.
2. Our map is an explicit public circuit parameterized by a public matrix.
3. Values at linearly independent binary inputs are independent under random A, but linear dependencies among query vectors create exact output correlations.
4. The same A is reused at every iteration.
5. A random-oracle compressed-query argument would need to be rebuilt for this structured distribution; simply replacing H by F_A is invalid.

### 8.2 Quantum TLP in the QROM (2026)

Ananth and Lin's 2026 paper constructs a quantum time-lock puzzle whose puzzle is itself a quantum state. It proves security against polynomial-width quantum adversaries with \(o(T)\) oracle rounds in the QROM. This is a different model and construction: it uses unclonable BB84-state tokens and random-oracle checks. It is not an attack on \(F_A\), nor a proof of our candidate's sequentiality.

The paper is relevant as a current post-quantum TLP benchmark, and it explicitly lists lattice TLP approaches based on circular LWE plus an iteratively sequential function. It reinforces that the sequential-function assumption is a distinct obligation in the lattice route.

---

## 9. Evidence ledger

| Claim | Status | Reason |
|---|---|---|
| The compressed sampled-orbit cache returns the exact endpoint on every hit | **PROVEN** | Algebraic index identity in Section 2.2; direct endpoint spot checks passed. |
| The cache can be built with polynomial preprocessing/storage for polynomial B,T,a,b | **PROVEN** | Explicit resource formulas. |
| The cache has non-negligible success for small k=20,24 toy instances | **EXPERIMENTALLY SUPPORTED** | Exact/full-domain coverage evaluation. |
| At k=28..44 the cache coverage follows a random-map-like sparse-hit trend | **EXPERIMENTALLY SUPPORTED** | Matched controls and random-set heuristic; k44 has low hit counts. |
| L1 has a specific advantage against this cache over the matched controls | **NOT OBSERVED** | All tested paired intervals include zero; estimates are exploratory. |
| Polynomial sampled-orbit caching gives negligible success asymptotically | **PLAUSIBLE under random-map heuristic** | Scaling estimate is polynomial over \(2^k\); no theorem for all F_A instances. |
| The candidate is resistant to all polynomial classical/quantum preprocessing | **UNRESOLVED** | Many stronger structured/quantum preprocessing strategies remain open. |
| Reversible pebbling proves an \(\Omega(T)\) lower bound for arbitrary circuits for \(F_A^T\) | **FALSE / REJECTED** | Pebbling applies to the fixed dependency DAG, not all circuits for the function. |
| Random-oracle chain lower bounds directly apply to \(F_A\) | **REJECTED** | The map family has exact algebraic correlations and public explicit structure. |

---

## 10. Step 4 status and next action

### Completed in this update

1. Constructed and proved the exact compressed sampled-orbit cache lookup.
2. Measured symmetric-horizon scaling from k=20 through k=44.
3. Validated and excluded the initial k=36 anomaly.
4. Reduced packed cache payload by approximately 9.5–9.8× through origin-pointer/shared-tail storage.
5. Tested asymmetric prefix/online horizons at k=32 using matched candidate/control matrices and queries.
6. Established the independent-query lemma for linearly independent binary input vectors.
7. Audited random-oracle quantum chain lower bounds and reversible-pebbling results for applicability.

### Still open in Step 4

- A stronger structured cache exploiting cycles, basins, reverse-preimage structure, or other L1-specific graph regularities.
- Quantum advice/preprocessing strategies beyond classical sampled-orbit tables.
- A rigorous polynomial time-space trade-off for the explicit F_A family.
- Any circuit representation of \(F_A^T\) that avoids the path dependency graph with polynomial resources.

### Immediate next research task

Continue Step 4 with a **structured fixed-A graph attack audit**:

1. Determine whether reverse-preimage expansion or basin/cycle sampling can cover more than the random-map baseline for comparable polynomial resources.
2. Establish the cost of generating and storing preimages under \(F_A\), rather than assuming inversion is free.
3. Compare candidate and matched random-map controls with paired experiments.
4. Only after these classical structured strategies are bounded, proceed to quantum-advice/preprocessing strategies that do not reduce to an ordinary cache.

Do not mark Step 4 complete. No \(o(T)\) endpoint attack has been found, but no general lower bound has been proved.

---

## 11. References

1. Jeremiah Blocki, Seunghoon Lee, Samson Zhou, *On the Security of Proofs of Sequential Work in a Post-Quantum World*, ITC 2021. https://arxiv.org/abs/2006.10972
2. Kai-Min Chung, Serge Fehr, Yu-Hsuan Huang, Tai-Ning Liao, *On the Compressed-Oracle Technique, and Post-Quantum Security of Proofs of Sequential Work*, EUROCRYPT 2021. https://arxiv.org/abs/2010.11658
3. Jeremiah Blocki, Blake Holman, Seunghoon Lee, *The Parallel Reversible Pebbling Game: Analyzing the Post-Quantum Security of iMHFs*, 2021. https://arxiv.org/abs/2110.04191
4. Jeremiah Blocki, Blake Holman, Seunghoon Lee, *The Impact of Reversibility on Parallel Pebbling*, EUROCRYPT 2025. https://link.springer.com/chapter/10.1007/978-3-031-91107-1_5
5. Prabhanjan Ananth, Yao-Ting Lin, *Quantum Time-Lock Puzzles in the Quantum Random Oracle Model*, 2026. https://arxiv.org/abs/2609.38894

## 12. Reverse-preimage expansion is a modular group-subset-sum problem

This is the next structured-graph route, so its cost must be made explicit before assuming reverse expansion is available to a preprocessor.

### 12.1 Exact reduction

Write the columns of A as

\[
a_0,\ldots,a_{k-1}\in G,\qquad G=(\mathbb Z_q)^n,
\]
where \(|G|=q^n=2^k\). For \(b=G^{-1}(x)\in\{0,1\}^k\),

\[
F_A(x)=-\sum_{j=0}^{k-1} b_j a_j.
\]

Consequently, finding a preimage of a target y is exactly the group-subset-sum problem

\[
\boxed{\text{find }b\in\{0,1\}^k\text{ such that }\sum_j b_j a_j=-y\text{ in }G.}
\]

For a target y that is itself an output F_A(x), the input's binary vector is a planted solution. The fixed-input preimage-count result from earlier sections describes the number of additional solutions in its stated asymptotic model.

### 12.2 Baseline algorithms

**Classical meet-in-the-middle.** Split the k columns into two groups of roughly k/2. Enumerate the subset sums of each half, then match complementary sums. This gives a generic

\[
O^*(2^{k/2})
\]

time and memory upper bound for a single target, with standard time-space variants possible. The subset-sum equation is vector-valued over G, but the group operation is efficiently computable.

**Generic quantum search.** Search over all \(2^k\) binary vectors and test the equation using the explicit F_A circuit. With O(1) expected preimages, Grover gives an

\[
O^*(2^{k/2})
\]

evaluation upper bound for a single target. This is not a lower bound and does not exclude specialized subset-sum algorithms.

**Random subset-sum algorithms.** Helm and May give a heuristic quantum algorithm with time and memory about \(2^{0.226m}\) for almost all random scalar modular subset-sum instances over \(\mathbb Z_{2^{\ell(m)}}\), where m is the number of items. This is relevant because our preimage equation is a random-looking planted subset-sum instance, but their theorem is for a scalar cyclic group, whereas our group is

\[
(\mathbb Z_{2^\ell})^n,
\]

which is generally non-cyclic when n>1. We have not established that their algorithm or exponent transfers to this product group.

A 2026 result gives a worst-case quantum \(O^*(2^{2m/7})\) algorithm for ordinary integer Subset Sum via a reduction to k-SUM. This is also a scalar/integer result; it is not automatically an algorithm for our product group. The exact applicability must be checked rather than assumed.

### 12.3 Reusing preprocessing across many target nodes

The fixed-A attacker may want preimages for many target states to construct reverse trees/basins. The column lists and half-subset-sum tables depend only on A and can be built once, but a standard meet-in-the-middle lookup still scans one half-list per target. For M targets, the immediate baseline is therefore roughly

\[
O^*(2^{k/2}+M\,2^{k/2})
\]

work with a reusable half-list, not polynomial work. There may be improved multi-target algorithms, but none has yet been demonstrated for this particular product-group distribution.

The important point is that reverse expansion is **not free** just because the average number of preimages is near one. It requires solving a planted modular subset-sum instance for each target (or finding a genuinely better multi-target method).

### 12.4 Current status

- Exact identification of preimage search with subset sum in \((\mathbb Z_{2^\ell})^n\): **PROVEN**.
- Classical meet-in-the-middle upper bound \(O^*(2^{k/2})\): **PROVEN as a generic algorithmic upper bound**.
- Generic Grover upper bound \(O^*(2^{k/2})\) for a single target with O(1) expected solutions: **PROVEN as an algorithmic upper bound**.
- Transfer of scalar random-modular subset-sum exponents to the product group: **UNRESOLVED**.
- Efficient polynomial multi-target reverse-preimage generation: **NO METHOD FOUND**.
- A lower bound ruling out better classical or quantum inversion: **UNRESOLVED**.

### 12.5 Updated immediate next task within Step 4

1. Implement a reusable half-subset-sum table for the product group \((\mathbb Z_q)^n\) and benchmark multiple target queries against one fixed A.
2. Check whether random-subset-sum representation techniques generalize from scalar \(\mathbb Z_{2^m}\) to the product group used by F_A.
3. Compare candidate and matched random-group controls, including the cost of building reverse trees for the sampled-orbit cache.
4. Investigate quantum multi-target/preprocessing approaches only after the classical product-group baseline is measured.

This remains part of the fixed-A preprocessing attack in Step 4. It is not a move to the sequentiality-assumption step.

### Additional references

6. Alexander Helm and Alexander May, *Subset Sum Quantumly in 1.17^n*, TQC 2018. https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.TQC.2018.5
7. Nikolai Chukhin, Alexander S. Kulikov, Maksim Levitskii, Ivan Mihajlin, *Improved Quantum Algorithms for Subset Sum and k-SUM*, 2026. https://arxiv.org/abs/2608.07309


---

## 13. Exact reduction of product-group preimage search to integer Subset Sum

This section strengthens the reverse-preimage analysis. It does not claim that preimage search is polynomial-time; it gives an exact reduction to a standard problem with known quantum upper bounds.

### 13.1 Group subset-sum formulation

Let the columns of A be

\[
a_0,\ldots,a_{k-1}\in G=(\mathbb Z_q)^n,
\qquad q=2^\ell,
\qquad |G|=q^n=2^k.
\]

For a target y, finding x such that F_A(x)=y is equivalent to finding b\in\{0,1\}^k such that

\[
\sum_{j=0}^{k-1} b_j a_j=t\quad\text{in }G,
\qquad t=-y\pmod q.
\]

This is a planted subset-sum instance over a product of cyclic 2-groups. When y is an actual output of F_A, at least one witness b is guaranteed to exist.

### 13.2 Exact base-\beta encoding

Write a_j=(a_{j,0},\ldots,a_{j,n-1}) and t=(t_0,\ldots,t_{n-1}), with all coordinates in \{0,\ldots,q-1\}.

Set

\[
h=\lceil\log_2(k+1)\rceil,
\qquad
\beta=k(q-1)+q(2^h-1)+1.
\]

Create k original integer items

\[
W_j=\sum_{r=0}^{n-1} a_{j,r}\beta^r,
\qquad 0\le j<k,
\]

and n h slack items

\[
S_{r,u}=q\,2^u\beta^r,
\qquad 0\le r<n,\quad 0\le u<h.
\]

Set the integer target

\[
Z=\sum_{r=0}^{n-1}(t_r+kq)\beta^r.
\]

The resulting ordinary integer Subset Sum instance has

\[
\boxed{K_{SS}=k+n\lceil\log_2(k+1)\rceil}
\]
items.

### 13.3 Correctness proof

For any selected subset of all encoded items, the coefficient in base-\beta digit r is at most

\[
\sum_{j=0}^{k-1}a_{j,r}+q\sum_{u=0}^{h-1}2^u
\le k(q-1)+q(2^h-1)=\beta-1.
\]

Thus no base-\beta carry can occur in any digit, for any subset. Equality of the encoded integers is therefore equivalent to equality of every coordinate coefficient.

If b solves the group equation, define

\[
S_r=\sum_j b_j a_{j,r}=t_r+q m_r.
\]

Since 0\le S_r\le k(q-1) and 0\le t_r<q, any such congruence has 0\le m_r\le k-1. Let the slack integer be

\[
s_r=k-m_r\in\{1,\ldots,k\}.
\]

It has a unique h-bit binary representation. Selecting the corresponding slack items gives

\[
S_r+q s_r=t_r+kq,
\]

so the encoded integer subset sums to Z.

Conversely, any integer subset summing to Z must match every base-\beta digit, because no carry is possible. Hence

\[
\sum_j b_j a_{j,r}+q s_r=t_r+kq,
\]

which implies

\[
\sum_j b_j a_{j,r}\equiv t_r\pmod q
\]

for every coordinate r. Therefore b is a valid preimage witness.

The slack bits are uniquely fixed by b, so this is a bijection between group-subset-sum witnesses b and integer-subset-sum witnesses (b,slack).

The integer bit length is polynomial:

\[
\log_2 Z,\log_2 W_j=O(n(\ell+\log k))=O(k+n\log k).
\]

Therefore this is a deterministic polynomial-time exact reduction, not a heuristic encoding.

### 13.4 Exhaustive validation

The reduction was implemented independently and checked by exhaustive enumeration.

- n=2.
- ell=2,3,4, so k=4,6,8.
- 12 random matrices per ell.
- For each matrix, one planted target and one independent random target.
- Every binary subset of the original k items was enumerated.
- Every binary subset of the K_SS encoded integer items was also enumerated.
- The exact sets of original b-vectors represented by solutions were compared.

Result:

\[
\boxed{72/72\text{ instances passed; the two solution sets were identical.}}
\]

This is experimental verification of the implementation. The no-carry argument above is the mathematical proof for all parameter sizes.

Raw results: `step4_group_subset_sum_reduction_validation.csv`.
Reproducible verifier: `step4_validate_group_to_integer_subset_sum.py`.

---

## 14. Quantum subset-sum upper bounds for one reverse-preimage query

The exact reduction makes existing integer Subset Sum algorithms applicable. The models and instance distributions must still be distinguished.

### 14.1 2026 worst-case quantum algorithm with QRAQM

Chukhin, Kulikov, Levitskii, and Mihajlin (2026) give a worst-case quantum algorithm for integer Subset Sum with time

\[
O^*(2^{2m/7}),
\]

where m is the number of integer items. Their stated computational model augments the circuit model with **coherent read/write quantum random-access memory (QRAQM)**; coherent access to list entries is assumed polylogarithmic in list size.

Applying their worst-case upper bound to the exact encoding gives

\[
\boxed{
Q_{\rm preimage}^{\rm QRAQM}
=O^*\left(2^{\frac{2}{7}(k+n\lceil\log_2(k+1)\rceil)}\right).}
\]

For fixed n, the item count is k+O(log k), so the exponent is 2k/7+O(log k). For n=2, examples are:

| k | ell | K_SS | exponent 2 K_SS / 7 | Grover exponent k/2 |
|---:|---:|---:|---:|---:|
| 24 | 12 | 34 | 9.714 | 12 |
| 28 | 14 | 38 | 10.857 | 14 |
| 32 | 16 | 44 | 12.571 | 16 |
| 36 | 18 | 48 | 13.714 | 18 |
| 40 | 20 | 52 | 14.857 | 20 |
| 44 | 22 | 56 | 16.000 | 22 |

The exponent is lower than the generic Grover exponent k/2 when

\[
n\lceil\log_2(k+1)\rceil<\frac{3k}{4},
\]

or approximately when log_2(k)<0.75 ell.

**Model caveat:** the 2/7 result is an upper bound in the paper's QRAQM model. Our frozen attacker model allows powerful quantum preprocessing and memory, but the exact QRAM cost/architecture was not separately frozen. Treat this as a stronger-model attack benchmark; do not silently count QRAQM as free or as an ordinary no-QRAM circuit.

It remains exponential in k. It is not a polynomial-time preimage method, and it is not itself an endpoint fast-forwarding algorithm.

### 14.2 Why scalar random-instance exponents do not automatically transfer

Helm and May's 2018 quantum subset-sum algorithm obtains heuristic time and memory about 2^{0.226m} for almost all random **scalar** subset-sum instances over Z_{2^{\ell(m)}} with a planted solution of specified weight. The 2020 few-qubit/collision work also studies random scalar subset-sum instances and gives time/memory trade-offs below Grover's bound without QRAM.

Our original group instance has random columns in

\[
G=(\mathbb Z_{2^\ell})^n,
\]

not one cyclic group. The exact base-\beta encoding creates highly structured large integers with slack items; it is not a uniformly random scalar instance. Therefore the 0.226m or 0.43m scalar random-instance exponents are **not transferred** to our construction by this reduction.

A direct generalization of those representation/collision techniques to the product group may be possible, but requires a separate proof.

A useful distribution fact is the following. For independent uniform a_j\in G and integer coefficients c_j, the sum

\[
\sum_j c_j a_j
\]

is uniform on the subgroup dG, where d=gcd(q,c_1,\ldots,c_k) (taking d as a power of two dividing q). The subgroup index is

\[
[G:dG]=d^n.
\]

In the scalar cyclic group the corresponding index is d, not d^n. Thus coefficient patterns that are all even can have a different collision probability in the product group. This is one concrete reason the scalar proof cannot simply be quoted unchanged when n grows.

### 14.3 What this does and does not say

- Exact product-group preimage search reduces to integer Subset Sum: **PROVEN**.
- The 2026 QRAQM worst-case upper bound transfers through the exact reduction: **PROVEN as a complexity upper bound in that model**.
- The random scalar subset-sum exponents transfer to the encoded instance: **NOT ESTABLISHED**.
- The 2/7 algorithm is polynomial-time: **FALSE**; it remains exponential in k.
- This preimage algorithm computes F_A^{-1}(y) for a target y. It does not directly compute F_A^T(x) faster.

---

## 15. Reusable classical meet-in-the-middle benchmark for multiple preimage targets

A C++ implementation was built for n=2, k=2ell.

For fixed A:

1. Enumerate and hash every subset sum of the first k/2 columns.
2. Enumerate every subset sum of the remaining k/2 columns into a reusable array.
3. For each target t, scan the right-half array and look up t-right_sum in the left hash table.
4. Recompute the returned subset's group sum and verify it exactly.

The same two precomputed half-sum structures are reused across all target queries for a fixed A. Each target was generated as A b for a fresh random b, so every query had a guaranteed preimage, matching the reverse-orbit use case.

| k | ell | Left entries | Right entries | Queries | Mean right scans/query | Mean query time | List setup time | Max RSS |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 24 | 12 | 4,096 | 4,096 | 100 | 1,620 | 39.9 us | 0.274 ms | 2.0 MiB |
| 28 | 14 | 16,384 | 16,384 | 100 | 5,824 | 146.5 us | 1.221 ms | 2.9 MiB |
| 32 | 16 | 65,536 | 65,536 | 100 | 26,560 | 955 us | 7.990 ms | 6.4 MiB |
| 36 | 18 | 262,144 | 262,144 | 100 | 102,797 | 4.43 ms | 30.97 ms | 20.8 MiB |
| 40 | 20 | 1,048,576 | 1,048,576 | 50 | 385,686 | 31.8 ms | 360 ms | 78.6 MiB |
| 44 | 22 | 4,194,304 | 4,194,304 | 10 | 1,646,610 | 207 ms | 1.400 s | 306.9 MiB |

All queries found a valid preimage and all returned witnesses passed direct verification. These timings are machine/container-specific diagnostics, not cryptographic benchmarks. The per-query worst-case work remains O(2^{k/2}); the average scan count is smaller because the test targets are guaranteed to have witnesses and the solver stops at the first hit.

Files:

- `step4_group_subset_sum_mitm.cpp`
- `step4_group_subset_sum_mitm_k24.csv`
- `step4_group_subset_sum_mitm_k28.csv`
- `step4_group_subset_sum_mitm_k32.csv`
- `step4_group_subset_sum_mitm_k36.csv`
- `step4_group_subset_sum_mitm_k40.csv`
- `step4_group_subset_sum_mitm_k44.csv`

The experiment confirms that fixed-A half-sum lists can be reused across targets. It does not show polynomial multi-target inversion. The baseline remains O(2^{k/2}) preprocessing/storage and O(2^{k/2}) worst-case work per target.

---

## 16. Updated Step 4 conclusion and next action

The reverse-preimage route is now characterized more precisely:

1. A preimage is a planted subset-sum witness in the product group G.
2. This group problem has an exact polynomial-size reduction to ordinary integer Subset Sum using n log k slack items.
3. Existing quantum Subset Sum algorithms therefore provide exponential-time preimage upper bounds. The strongest reviewed worst-case result is O^*(2^{2K_SS/7}) under QRAQM.
4. A classical reusable meet-in-the-middle implementation confirms the direct O(2^{k/2}) baseline and its fixed-A list reuse.
5. None of these is polynomial in k. None directly computes F_A^T(x) in o(T).

### Remaining question within Step 4

Can reverse-preimage structure be used to grow reverse trees/basins around a polynomial collection of cached states with better coverage than the random-mapping baseline, after accounting for the cost of every preimage search?

The next experiment should:

- On small domains, construct the exact candidate and matched random-map functional graphs.
- Grow reverse trees from matched sampled target sets and record tree-size/depth distributions, collisions, and total unique ancestors.
- Compare against the critical Poisson(1) Galton-Watson/random-mapping baseline.
- Charge the candidate's reverse-search cost using the group-subset-sum MITM upper bound (and separately record the QRAQM literature upper bound without treating it as free).
- Test whether any candidate-specific basin/cycle effect improves cache hit probability for the same preprocessing budget.

Only if an advantage survives the matched random-map comparison should we investigate a larger structured preprocessor. Step 4 remains **IN PROGRESS**. No polynomial-resource o(T) endpoint shortcut has been found, and no general lower bound has been proved.

### Additional references

8. Nikolai Chukhin, Alexander S. Kulikov, Maksim Levitskii, Ivan Mihajlin, *Improved Quantum Algorithms for Subset Sum and k-SUM*, 2026. https://arxiv.org/abs/2608.07309. Worst-case quantum Subset Sum upper bound O^*(2^{2m/7}) in a model using QRAQM.
9. Alexander Helm and Alexander May, *The Power of Few Qubits and Collisions — Subset Sum below Grover's Bound*, PQCrypto 2020. https://casa.rub.de/en/research/publications/detail/the-power-of-few-qubits-and-collisions-subset-sum-below-grovers-bound. Random scalar subset-sum setting; quantum time/memory trade-offs without QRAM.
10. Alexander Helm and Alexander May, *Subset Sum Quantumly in 1.17^n*, TQC 2018. https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.TQC.2018.5. Heuristic random scalar modular subset-sum result.

---

## 17. Exact reverse-tree and orbit-target audit

The previous small-sample reverse-tree experiment showed a borderline candidate-specific difference in one parameterization. That signal was retested with larger matched samples and independent matrix/control pairs.

### 17.1 Method

For each candidate matrix A, construct the complete functional graph of F_A on the small finite domain. Construct a control graph from a uniformly random mapping on the same domain, conditioned to have f(0)=0 so that the known public fixed point is matched.

Test configurations:

- n=2, ell=9, k=18.
- n=3, ell=6, k=18.
- 20 independent candidate/control pairs per configuration.
- 4,096 sampled starting states per pair, with matched sampled indices.
- Target sets taken from orbit ages j in {0, 1, 2, 4, 8, 16, 32}.
- Reverse-ball depths d in {1, 2, 4, 8}.

For each target set, measure the number of distinct states that reach that set within the specified reverse depth. Report paired candidate/control means and paired confidence intervals.

### 17.2 Results

Representative depth-1 and depth-8 results for n=2, ell=9:

| Orbit age j | Depth-1 candidate/control | Depth-8 candidate/control | Candidate/control ratio at depth 8 |
|---:|---:|---:|---:|
| 0 | 8,075 / 8,082 | 34,492 / 34,610 | 0.9966 |
| 1 | 11,792 / 11,924 | 60,135 / 60,978 | 0.9862 |
| 2 | 11,647 / 11,780 | 79,704 / 80,837 | 0.9860 |
| 4 | 11,386 / 11,489 | 104,602 / 106,265 | 0.9844 |
| 8 | 10,871 / 10,952 | 115,355 / 117,086 | 0.9852 |
| 16 | 9,980 / 10,046 | 93,580 / 94,582 | 0.9894 |
| 32 | 8,581 / 8,625 | 68,565 / 69,392 | 0.9881 |

For n=3, ell=6, k=18, the corresponding depth-8 candidate/control ratios ranged from approximately 0.992 to 0.997 across these orbit ages.

Across all 56 orbit-age/depth/configuration comparisons, paired 95% confidence intervals included zero. Most candidate means were slightly below the matched random-map means. The earlier borderline difference from the smaller-sample experiment did not reproduce.

### 17.3 Public fixed-point basin audit

Because F_A(0)=0, an attacker can always cache the endpoint 0. We therefore measured the full reverse basin of 0, its direct indegree, maximum reverse depth and width, as well as broader functional-graph statistics.

We ran 100 independent matched candidate/control pairs for each k=18 configuration.

| Configuration | Metric | Candidate median | Control median | Paired Wilcoxon p |
|---|---|---:|---:|---:|
| n=2, ell=9 | Basin size of 0 | 3 | 3 | 0.799 |
| n=2, ell=9 | Direct indegree of 0 | 2 | 2 | 0.378 |
| n=2, ell=9 | Maximum reverse width at 0 | 1 | 1 | 0.703 |
| n=3, ell=6 | Basin size of 0 | 2 | 2 | 0.578 |
| n=3, ell=6 | Direct indegree of 0 | 2 | 2 | 0.454 |
| n=3, ell=6 | Maximum reverse width at 0 | 1 | 1 | 0.464 |

The basin distribution is heavy-tailed for both candidate and random mappings. Some large individual basins occur in both families; their presence does not establish a systematic candidate advantage. The paired tests showed no supported difference in basin size, direct indegree, reverse depth/width, fixed-point count, cycle count, maximum cycle length, or maximum component basin.

### 17.4 Interpretation

Status: **EXPERIMENTALLY SUPPORTED random-mapping-like reverse expansion at k=18.**

The current reverse-tree and fixed-point-basin diagnostics have not identified a candidate-specific cache advantage over matched random mappings. These are finite-domain experiments, not a proof of random-map equivalence or an asymptotic statement.

Raw data and reproducible code:

- `step4_orbit_target_reverse_audit.cpp`
- `step4_orbit_target_reverse_n2_ell9.csv`
- `step4_orbit_target_reverse_n3_ell6.csv`
- `step4_orbit_target_reverse_summary.csv`
- `step4_fixedpoint_basin_audit.cpp`
- `step4_fixedpoint_basin_n2_ell9_100.csv`
- `step4_fixedpoint_basin_n3_ell6_100.csv`
- `step4_fixedpoint_basin_summary.csv`
- `step4_analyze_reverse_graph_results.py`

---

## 18. Multi-target quantum preimage search and fixed-A amortization audit

A fixed-A attacker may solve preimage problems for many targets while reusing work that depends only on A. This section separates what is provably target-independent from what still requires target-specific quantum search.

### 18.1 Multi-target reverse-ancestor predicate

Let S be a set of cached target states, with |S|=U. For a maximum reverse depth d, define

\[
P_{S,d}(x)=1\left[\exists t\in\{0,\ldots,d\}:F_A^t(x)\in S\right].
\]

Let

\[
R_d(S)=\left|\bigcup_{t=0}^{d}F_A^{-t}(S)\right|
\]

be the number of states marked by this predicate.

A coherent implementation evaluates at most d forward iterations, checks membership in S, and uncomputes its workspace. Standard quantum search/enumeration gives a generic cost of approximately

\[
\widetilde O\!\left(\sqrt{2^k R_d(S)}\right)
\]

predicate evaluations to enumerate all marked starting points, with additional polynomial factors for the membership checker and output handling. This is a general multi-target reverse-search upper bound, not a sublinear-in-T endpoint algorithm.

If reverse expansion follows the matched random-mapping heuristic, then for polynomial U and d one expects R_d(S)=O(Ud) before saturation. The resulting cost is still

\[
2^{k/2}\operatorname{poly}(k)
\]

for polynomial U,d, hence exponential in k. This last estimate is a heuristic consequence of random-map-like reverse growth, not a theorem about all F_A instances.

### 18.2 What the 2026 quantum Subset Sum algorithm can reuse

The exact product-group-to-integer-Subset-Sum reduction from Section 14 produces an item list determined by A and a target integer Z(y) determined by the desired output y. For fixed A, the encoded item list is fixed across targets; only the target changes.

The 2026 algorithm of Chukhin, Kulikov, Levitskii and Mihajlin gives a worst-case quantum Subset Sum upper bound O*(2^(2m/7)) in a circuit model augmented with coherent read-write quantum random-access memory (QRAQM). It is not a polynomial-time algorithm, and QRAQM is an explicit model assumption. The authors describe QRAQM coherent dictionaries and quantum-walk state data. See https://arxiv.org/abs/2608.07309.

Inspection of its construction yields the following separation:

- The four block domains and their item-sum functions are determined by the encoded item list, hence by A and the fixed reduction. These are independent of the target.
- At a quantum-walk vertex v=(S_2,S_4), the dictionaries D_(v,2) and D_(v,4) contain subset-sum values and residues for the selected sampled tuples. Their contents depend on A, the chosen vertex, and the sampled prime, but not directly on the target.
- The vertex-checking functions and marked set do depend on the target. The target is absorbed into one block (equivalently, by shifting the first block's values), and the quantum walk must find vertices whose stored tuples expose the required witness components.
- The walk updates its dictionaries as it moves between vertices. The state/vertex search is not replaced by a single static A-only lookup table.

This gives a **partial reuse opportunity**: fixed-A item data, arithmetic circuits, and dictionaries for a particular walk vertex can in principle be reused for different targets. It does not establish that the entire walk, its marked-state search, or its success amplitude can be amortized across many targets at polynomial cost.

The 2026 paper's theorem is for one Subset Sum target. It does not provide a multi-target amortized complexity bound for the same item list with many targets. Nor does its QRAQM model mean that an exponential-size list/dictionary can be treated as free polynomial preprocessing. The memory, setup, coherent lookup, walk-state and target-dependent checking costs must all be charged.

### 18.3 Classical reusable-list benchmark

The reusable classical meet-in-the-middle implementation from Section 15 gives a concrete baseline: for a fixed A, half-sum lists are built once and reused across target queries. The measured setup and per-target costs increase exponentially with k; the observed query times were machine-specific and should not be treated as cryptographic benchmarks.

This confirms that fixed-A reuse is real, but the currently tested reuse remains exponential in k. The same caution applies to the QRAQM quantum algorithm: identifying target-independent structures is not equivalent to proving a polynomial-resource amortized attack.

### 18.4 Status

- Exact reduction of one predecessor query to integer Subset Sum: **PROVEN**.
- 2026 QRAQM Subset Sum upper bound transfers to one predecessor query: **PROVEN as an exponential upper bound in that model**.
- Fixed-A item data and some walk dictionaries are target-independent: **PROVEN from the algorithm's construction**.
- A polynomial-resource multi-target amortization of the quantum walk: **UNRESOLVED**.
- A quantum multi-target cache that gives a polynomial-resource o(T) endpoint attack: **NOT FOUND**.

---

## 19. Updated Step 4 result ledger

The following fixed-A preprocessing and reverse-graph avenues have now been examined:

1. Small popular-state caches.
2. Sampled-orbit caches with full residual-tail tables.
3. Compressed origin-pointer/shared-tail cache representation.
4. Symmetric prefix/online horizons and asymmetric preprocessing/online splits.
5. Scaling of cache coverage across k=20, 24, 28, 32, 36, 40 and 44.
6. Matched random-map controls conditioned on f(0)=0.
7. Exact reverse-tree expansion from targets taken at multiple orbit ages.
8. Full reverse-basin analysis of the public fixed point 0.
9. Group-valued predecessor search as a planted subset-sum problem.
10. Exact reduction from product-group subset sum to ordinary integer Subset Sum.
11. Classical fixed-A meet-in-the-middle list reuse over multiple targets.
12. The 2026 QRAQM quantum Subset Sum upper bound for a single target.
13. Generic quantum enumeration of multi-target reverse ancestors.
14. Target-independent versus target-dependent components of the QRAQM Subset Sum walk.

Current result: no systematic candidate-specific reverse-cache advantage was found against matched random mappings in the tested small domains. The known single-preimage algorithms remain exponential in k. Some fixed-A data can be reused across targets, but no polynomial-resource amortization of the quantum search has been established.

No demonstrated polynomial-resource quantum algorithm computing F_A^T(x) in o(T) has been found. No lower bound ruling out such an algorithm has been proved.

---

## 20. Next research task within Step 4

Do not advance to Step 5 yet.

The immediate remaining question is to **quantify multi-target amortization of fixed-A quantum preimage search**:

1. Formalize a batch of Q targets y_1,...,y_Q for the same A, including whether each target is arbitrary or sampled as F_A(b_i) for a fresh random b_i.
2. Split the 2026 QRAQM Subset Sum algorithm into A-only preprocessing, target-dependent checking, quantum-walk state preparation, walk updates, and final witness extraction.
3. Determine which components can be stored classically and reused across Q targets, and which must be rebuilt or rerun for each target.
4. Count QRAQM storage and operations explicitly; do not treat coherent memory as free.
5. Compare the resulting total cost against (a) independent per-target quantum Subset Sum, (b) the generic multi-target Grover enumeration bound, and (c) the measured reusable classical MITM baseline.
6. Only call this an attack if the total preprocessing plus all target work yields a genuine improvement under the frozen polynomial-resource attacker model. It is not enough to reduce a constant or polynomial factor while retaining exponential dependence on k.

After this amortization audit, continue the remaining Step 4 items from the governing roadmap: reversible pebbling/history-storage trade-offs on the complete endpoint circuit, higher-dimensional dependency structures, and any remaining fixed-A/Model-B interaction. Step 4 remains **IN PROGRESS**.

### Additional literature reference

11. Nikolai Chukhin, Alexander S. Kulikov, Maksim Levitskii and Ivan Mihajlin, *Improved Quantum Algorithms for Subset Sum and k-SUM*, 7 August 2026. https://arxiv.org/abs/2608.07309. The paper states the O*(2^(2m/7)) worst-case Subset Sum upper bound and explicitly assumes a circuit model augmented with coherent read-write QRAQM; its dictionaries are maintained as quantum-walk vertex data. This is an exponential upper bound for our encoded preimage problem, not a polynomial-resource attack or a fast-forwarding result.


---

## 21. Fixed-A multi-target QRAQM Subset Sum amortization audit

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

## 22. 2022 target-independent DP table for fixed-A multi-target Subset Sum

### 22.1 New literature route

A second fixed-A precomputation route was audited using Allcock, Hamoudi, Joux, Klingelhöfer and Santha (2022), *Classical and Quantum Algorithms for Variants of Subset-Sum via Dynamic Programming*.

Their paper constructs a residue-count table

\[
t_p[i,r]=\#\{S\subseteq[i]:\sum_{j\in S}w_j\equiv r\pmod p\}
\]

in \(O(M^2p)\) time. Given random access to this table, its rank-to-subset procedure returns the I-th subset in a specified residue bin in \(O(M^2)\) time. The authors explicitly state that the table for their Subset Sum algorithm does not depend on the target. Their worst-case quantum Subset Sum algorithm has time \(\widetilde O(2^{M/3})\), using a random modulus \(p\asymp2^{M/3}\) and quantum search inside the target's residue bin.

### 22.2 Applicability to our exact fixed-A encoding

For fixed A, our exact product-group-to-integer reduction has a fixed item list of

\[
M=k+n\lceil\log_2(k+1)\rceil
\]

items. Only the scalar target \(Z(y)\) changes with the requested output y.

The total encoded item sum is exactly

\[
\sum_i w_i=\beta^n-1,
\]

where

\[
\beta=k(q-1)+q(2^h-1)+1,\qquad h=\lceil\log_2(k+1)\rceil.
\]

For the intended non-degenerate range \(\ell\ge2\), the magnitude is below \(2^{4M}\), satisfying the input-magnitude condition used in the 2022 paper. If a column-derived item is zero (all entries of that matrix column are zero), it can be removed and its corresponding bit fixed to zero for the preimage-existence search.

Therefore the 2022 target-independent DP table can be built after A is fixed and reused for later targets y.

### 22.3 Cost and batch analysis

Choose \(p\asymp2^{M/3}\). Then:

\[
T_{\rm DP}=\widetilde O(M^2p)=\widetilde O(2^{M/3}).
\]

For a fixed target, the 2022 paper bounds the expected size of the target residue bin by \(\widetilde O(2^{2M/3})\); quantum search over that bin costs \(\widetilde O(2^{M/3})\), using the DP rank-to-subset routine.

Thus one target costs

\[
T_{\rm one}=\widetilde O(2^{M/3}).
\]

The same DP table can serve multiple target residues. Each target still needs a fresh target-specific quantum search and exact-sum predicate. For Q polynomially many challenge-independent targets, simultaneous good-bin bounds can be obtained by increasing the bin threshold by polynomial factors and applying a union bound. Alternatively, O(log Q + λ) independent modulus tables can be prepared so that every target in a batch has a suitably sized bin with high probability. These adjustments change only polynomial/logarithmic factors, not the exponential exponent.

The independence condition matters: the targets must be fixed independently of the pre-sampled primes (as is the case for challenge-derived targets when the primes are chosen during preprocessing and the fresh challenge x arrives later). No uniform all-target guarantee is claimed for an adversary who chooses targets after seeing the primes.

For a polynomial Q batch, the reusable-table cost is therefore of the form

\[
T_{\rm batch}=\widetilde O((Q+1)2^{M/3})
\]

up to polynomial factors used to make the simultaneous success guarantee hold.

The DP table has \((M+1)p\) counters, each requiring at most M+1 bits, so straightforward storage is \(O(M^2p)=\widetilde O(2^{M/3})\) classical bits. The quantum search still requires coherent access to this table; the table's cells can be classical, but addressing must work in superposition.

### 22.4 Comparison with the 2026 QRAQM route

| Method | One-target time | Main data memory | Target reuse |
|---|---:|---:|---|
| 2022 DP + quantum search | \(\widetilde O(2^{M/3})\) | Classical DP table with coherent addressing, \(\widetilde O(2^{M/3})\) bits | Full residue-count table is target-independent; search is per target |
| 2026 QRAQM 7-SUM | \(\widetilde O(2^{2M/7})\) | Dynamic QRAQM dictionaries, \(\widetilde O(2^{2M/7})\) entries | Some fixed-A and per-vertex data reusable; target checker/search remains per target |

Since \(2/7<1/3\), the 2026 paper gives the better asymptotic one-target upper bound. The 2022 method is nevertheless a useful explicit example of target-independent preprocessing, and offers a different classical-table/coherent-addressing trade-off.

Neither method reduces the per-target work to polynomial time, and neither proves a lower bound against a new batched-target algorithm.

### 22.5 Exact small-instance verification

A reproducible implementation built one DP table for a fixed encoded A instance at

\[
n=2,\quad\ell=3,\quad k=6,\quad q=8,\quad M=12,\quad p=19.
\]

It exhaustively verified all 19 residue-bin counts, every subset rank in every bin, and all 64 target vectors. All targets used the identical encoded item list and unchanged DP table.

Result:

\[
\boxed{64/64\text{ target vectors passed; all residue-bin counts and ranks matched.}}
\]

This validates the classical DP/rank-query dependency split on a small instance. It does not implement coherent RAM, Grover search, or a quantum batch algorithm.

### 22.6 Result ledger

| Claim | Status |
|---|---|
| Encoded weights depend on A, not y | **PROVEN** from the exact reduction |
| 2022 DP table is target-independent | **PROVEN** from its definition |
| 2022 one-target \(\widetilde O(2^{M/3})\) quantum Subset Sum bound | **PUBLISHED THEOREM**, under coherent quantum memory assumptions |
| One precomputed table can serve polynomially many challenge-independent targets with polynomial overhead | **PROVEN from the per-target analysis plus union bound**, under the stated independence condition |
| DP table removes per-target quantum search | **FALSE** |
| 2022 method beats the 2026 \(2^{2M/7}\) exponent | **FALSE** |
| No new batched quantum algorithm can do better | **UNPROVEN** |
| This yields a polynomial-resource \(o(T)\) endpoint attack | **NO** |

### 22.7 Updated Step 4 next task

The fixed-A multi-target subset-sum preprocessing audit now covers:

1. The 2026 QRAQM 7-SUM algorithm: some setup is reusable, but the target-dependent checker remains same-order per target.
2. The 2022 DP Subset Sum algorithm: a full target-independent classical residue table is reusable, but each target still requires exponential quantum search.

The next task remains **reversible pebbling and history-storage trade-offs for the complete endpoint circuit**: full history, checkpointing, recursive pebbling, quantum workspace, total recomputation and online depth. Do not advance to Step 5 yet.

### 22.8 References and reproducibility

- Allcock et al. (2022), *Classical and Quantum Algorithms for Variants of Subset-Sum via Dynamic Programming*, especially Lemma 3.2, Theorem 3.5, Corollary 3.6, Algorithm 2 and Theorem 4.1: https://yassine-hamoudi.github.io/files/publications/SubsetSum.pdf
- Chukhin et al. (2026), *Improved Quantum Algorithms for Subset Sum and k-SUM*, arXiv:2608.07309: https://arxiv.org/abs/2608.07309
- `step4_dp_fixed_A_multi_target_audit.py`
- `step4_dp_fixed_A_multi_target_audit.csv`
- `step4_dp_fixed_A_multi_target_audit.txt`
- `step4_dp_fixed_A_multi_target_amortization_2026-12-25.md`

---

# 23. Reversible Pebbling and History/Workspace Trade-offs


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


# 24. Block-Level Supersteps and Alternative Representations Audit

This section is the consolidated record of the report `step4_block_superstep_alternative_representation_2026-12-25.md`. It completes a scoped audit of local/block supersteps, low-bit linearization, and the direct Koopman transition-matrix route.

### 24.1 Main result

No compact block-level superstep was found. Exact exhaustive dependency tests for `k=10,12,16,18` show that the bit-dependency graph of `F_A^2` is essentially complete: mean dependency densities were 0.9983 (`k=10`), 0.9939 (`k=12`), 0.9997 (`k=16`), and 1.0000 for both tested `k=18` parameter shapes. At `T=3`, all tested candidate maps had complete dependency matrices. These are finite-instance experimental observations, not an asymptotic theorem or circuit lower bound.

### 24.2 Low-bit matrix-power shortcut rejected

For one iteration, each output coordinate LSB is exactly the GF(2)-linear form

\[\operatorname{LSB}(F_A(x)_r)=\bigoplus_j(A_{rj}\bmod2)b_j.\]

But the LSB plane is not closed. After two iterations, carry-dependent high bits from the first iteration feed into the next LSB computation. Exact ANF tests gave mean LSB degrees 7.29/10 (`k=10`), 10.20/12 (`k=12`), and 15.44/16 (`k=16`) at `T=2`; at `T=1` all tested LSBs had degree 1. This rejects simply powering `A mod 2` as a superstep.

### 24.3 Koopman route

The finite-state transition matrix `P_A[x,y]=1[y=F_A(x)]` is non-unitary whenever `F_A` is non-injective: `P_A^dagger P_A=diag(d_y)` where `d_y` are preimage counts. Standard phase estimation therefore cannot be applied directly. A full `2^k` state-space representation is exponential. More sophisticated block-encodings/dilations remain untested.

### 24.4 Pointer-chasing literature boundary

Carolan, Gilani and Vempati (ITCS 2025, arXiv:2410.02665) prove a sequential quantum query lower bound `Q(POINTER_{N,T})=Omega(T)` for an oracle-hidden pointer function. This is only a black-box benchmark: our `A` is public and `F_A` is an explicit arithmetic circuit, so the theorem does not apply to our fixed-`A` computational attacker without a new reduction.

### 24.5 Status

Completed: exact small-domain bit-dependency audit; output-LSB linearization audit; direct Koopman non-unitarity check; pointer-chasing applicability analysis.

Not proved: no lower bound against arbitrary global quantum circuits; no proof that all polynomial-size representations of `F_A^T` must grow exponentially. Step 4 remains **IN PROGRESS**.

Immediate next task: global structured-representation audit (bounded-width algebraic branching programs, low-rank/displacement structure of the transition operator, and block-encoding/unitary-dilation success costs).


# 25. Global Structured Representations, Transition-Operator Rank, and Quantum Block Encodings Audit

This section consolidates the standalone report `step4_global_structured_representation_audit_2026-12-25.md` and records the next phase of Step 4.

### 25.1 Bounded-width OBDD / ROABP rank audit

For selected output bits of `F_A^T`, the audit computed (i) truth-table communication-matrix ranks over GF(2), and (ii) canonical ANF coefficient-matrix ranks across balanced variable partitions. These ranks are equal because Boolean evaluation on each side is an invertible zeta/Mobius transform of the coefficient matrix.

For `k=12`, all 924 balanced partitions were exhaustively checked. Across six candidate matrices, the mean minimum rank over all balanced partitions for selected output bits 0, 6 and 11 was:

| T | bit 0 | bit 6 | bit 11 | max of the three selected bits |
|---:|---:|---:|---:|---:|
| 1 | 1.3/64 | 1.8/64 | 13.3/64 | 13.3/64 |
| 2 | 19.2/64 | 22.5/64 | 56.2/64 | 56.2/64 |
| 3 | 55.8/64 | 56.2/64 | 56.2/64 | 56.2/64 |

The matched random-fixed-zero controls were about 61/64 across these cases. Thus at `T=3` all three selected candidate bits have high min-partition rank at this finite size; at `T=2` the high bit is already high-rank, while the two lower selected bits remain less so.

For `k=16,18,20`, 8 or 4 balanced partitions were sampled, not exhaustively enumerated. Their ranks approached the maximum at `T=2` or `T=3` for the tested bits, but this is **not** a universal min-over-all-variable-orders lower bound.

**Status:** EXPERIMENTALLY SUPPORTED restricted-model complexity growth. The result applies to OBDDs/fixed-order read-once branching programs and ROABPs through their rank characterizations; it does not establish a lower bound for general ABPs, unrestricted circuits, or quantum circuits.

### 25.2 Exact transition-operator structure

For `P_t[y,x]=1[y=F_A^t(x)]` and fiber size `d_y(t)=|(F_A^t)^{-1}(y)|`:

\[
P_tP_t^\dagger=\operatorname{diag}(d_y(t)),\qquad
\operatorname{rank}(P_t)=|\operatorname{Im}(F_A^t)|,
\]

and the nonzero singular values are `sqrt(d_y(t))`. Therefore `||P_t||_2=sqrt(max_y d_y(t))` and the smallest nonzero singular value is 1. For non-injective maps, `P_t` is non-normal.

The Eckart-Young theorem implies every lower-rank approximation has spectral-norm error at least 1 (or `1/alpha` after normalization by a block-encoding factor alpha), as long as the approximating rank is below the exact rank.

For k=18 and T=1..5, exact candidate image-rank fractions were approximately 0.633, 0.470, 0.375, 0.313 and 0.269 for `n=2,ell=9`, and 0.636, 0.473, 0.379, 0.316 and 0.272 for `n=3,ell=6`. Matched random-fixed-zero controls were very close. These are finite experiments, not asymptotic bounds.

### 25.3 Walsh/Fourier and bit-flip displacement audit

For the Walsh transform `H P_t H`, the matrix was nearly dense at k=12: density about 0.987 after T=2 and T=3, close to random-map controls. A k=10 sample contained a zero matrix column (one input bit did not affect the map), producing an anomalously sparse Walsh case; the anomaly is retained in the raw CSV and disclosed in the standalone report.

The selected hypercube bit-flip commutators `P_t S_i + S_i P_t` over GF(2) retained ranks about 0.63--0.71 N for candidate k=12 maps. This did not reveal low-rank displacement structure. This tests only the chosen bit-flip shifts, not every possible displacement basis.

### 25.4 Block encoding and QSVT applicability

A simple block encoding can be derived from the reversible evaluator by projecting the retained input register onto the uniform state:

\[
(\langle+|\otimes I)U_f(|\psi\rangle|0\rangle)=P_f|\psi\rangle/\sqrt{N}.
\]

Its normalization is `alpha=sqrt(N)=2^(k/2)`, and basis-state success is `1/N=2^-k` per application; without amplification, T successive applications have basis-input success `N^-T`. This is exponentially poor.

A sparse-access block encoding could use `alpha=sqrt(Delta_t)` because P_t is column-1-sparse and row-Delta_t-sparse. But it requires row and column index oracles. The row oracle enumerates preimages of y; for one step this is the already-studied subset-sum inversion problem, and for T steps it is the inverse-iterate problem. Hence the apparent normalization improvement is circular unless an efficient preimage oracle is supplied.

QSVT transforms singular values through the SVD (`W f(Sigma) V†`), not arbitrary powers of a non-normal matrix. Since P_t is non-normal for non-injective maps, applying a polynomial corresponding to z^T does not directly implement P_t^T. Unitary dilations retain history/environment and return to the already-audited storage issue.

### 25.5 Step 4 status

No polynomial-resource o(T) endpoint attack was found. The following routes have been scoped:

- OBDD/ROABP bounded-width representation: high rank for selected output bits in tested cases; general ABP remains open.
- Exact transition-operator low rank: exact rank/singular theorem established; no low-rank spectral approximation at error below the singular gap.
- Walsh/Fourier sparsity: no sparse representation after two iterations in tested k=12 instances.
- Selected bit-flip displacement rank: remains extensive.
- Direct block encoding: exponentially poor normalization/success.
- Sparse block encoding: circular preimage-oracle requirement.
- QSVT: singular-value transformations do not directly give the non-normal forward matrix power.

### 25.6 Immediate next Step 4 task

Investigate operator-Schmidt ranks / matrix-product-operator bond dimensions of the vectorized transition operator across different input/output qubit bipartitions, and test whether the fixed-A preimage preprocessing can make the sparse row oracle amortizable across multiple targets.

Step 4 remains **IN PROGRESS**. No result in this section proves quantum sequentiality or an arbitrary-circuit lower bound.


# 26. MPO / Operator-Schmidt Audit and Sparse Row-Oracle Bottleneck

This section consolidates `step4_mpo_sparse_oracle_audit_2026-12-25.md` and records completion of the current MPO and sparse-access subtask within Step 4.

### 26.1 Exact MPO lower-bound method

The transition matrix is

\[
P_T[y,x]=\mathbf 1[y=F_A^T(x)].
\]

We group each input bit \(x_j\) with a selected output bit \(y_{\pi(j)}\) as a local dimension-4 MPO site. For a set of sites \(S\), flatten the vectorized transition tensor into a matrix across \(S\) versus its complement. The complex rank of this unfolding is its operator-Schmidt rank and lower-bounds the exact MPO bond dimension across that cut.

We computed the unfolding rank over \(\mathbb F_2\). Because the unfolding has integer entries, any nonzero minor modulo 2 is an odd integer determinant, so

\[
\operatorname{rank}_{\mathbb F_2}(M_S)\leq \operatorname{rank}_{\mathbb C}(M_S).
\]

Thus these are rigorous finite-instance lower bounds for the exact complex MPO rank.

For even \(k\), any ordering of the paired sites has a central cut of size \(k/2\). Exhausting every balanced subset therefore lower-bounds the maximum bond dimension for every site ordering, for that fixed input/output pairing.

### 26.2 Exact-rank results

- `k=8`, `n=2,ell=4`: two candidate matrices, two matched random maps, four bit pairings, all 70 balanced cuts. At \(T=3\), the minimum candidate rank across all tested cases/pairings/cuts was 74/256; random controls were 123/256.
- `k=10`, `n=2,ell=5`: two candidate matrices, two matched random maps, four bit pairings, all 252 balanced cuts. At \(T=3\), the minimum candidate rank over all tested cases/pairings/cuts was 514/1024; random controls were 521/1024. For each tested pairing, exact MPO bond dimension is therefore at least 514 for each tested candidate map, independent of site ordering.
- `k=12`, `n=2,ell=6`: one candidate matrix, identity pairing, all 924 balanced cuts. Minimum rank at \(T=3\) was 1956/4096; the matched random control was 2175/4096. This yields an exact-MPO lower bound of 1956 for this candidate instance and pairing, for every site ordering of those paired sites.
- A broader `k=12` sample used three matrices, eight pairings and 48 sampled cuts per pairing. It showed high ranks but is descriptive only because cuts were not exhaustive.

These results are finite-instance statements. They do not establish an asymptotic lower bound or a lower bound for all possible pairings, larger local blocks, arbitrary tensor networks, Boolean circuits or quantum circuits.

### 26.3 Approximate MPO truncation

Full dense SVD was performed for the central unfolding at `k=10`, identity pairing, two candidate maps and matched random controls. At \(T=3\), mean captured Frobenius energy / relative residual error was:

| Bond dimension | Candidate | Random control |
|---:|---:|---:|
| 64 | 34.8% / 80.7% | 32.1% / 82.4% |
| 128 | 55.6% / 66.4% | 52.5% / 68.9% |
| 256 | 80.9% / 43.0% | 77.9% / 47.0% |
| 512 | 99.1% / 6.8% | 99.5% / 7.2% |

At the tested sizes, small-bond MPO truncations do not give high-accuracy representations. Some candidate samples are slightly more compressible than random controls, so the data should not be described as a proof of maximal tensor complexity.

### 26.4 Sparse-access block encoding

For \(P_1[y,x]=\mathbf1[y=F_A(x)]\):

- Each column has exactly one nonzero: column sparsity \(s_c=1\).
- Row \(y\) has \(d_y=|F_A^{-1}(y)|\) nonzeros; maximum row sparsity is \(s_r=\Delta_1\).
- Standard sparse-access block encoding requires both row- and column-location oracles and an entry oracle, with normalization \(\sqrt{s_rs_c}=\sqrt{\Delta_1}\).

The forward column oracle is easy: it evaluates \(F_A(x)\). The required row oracle coherently enumerates the preimages of \(y\), which is the modular subset-sum inversion problem already studied. For \(P_T\), it is an inverse-iterate oracle.

At `k=12`, across eight candidate matrices and eight matched random maps, mean maximum indegree was 5.25 versus 6.25 at `T=1`, and 20.88 versus 23.25 at `T=5`. The candidate's row sparsity was not unusually large in these samples. However, small indegree does not mean that the preimage positions can be found efficiently.

Fixed-\(A\) subset-sum preprocessing can reuse target-independent structures, but prior multi-target analysis found no removal of the exponential per-target search. No polynomial-time coherent row oracle has been constructed.

### 26.5 Status

- **PROVEN (finite instances):** the GF(2) unfolding ranks are lower bounds on exact complex MPO bond dimensions; exhaustive-cut results apply to every ordering of the fixed tested paired sites.
- **EXPERIMENTALLY SUPPORTED:** after three iterations, operator-Schmidt ranks are extensive and close to random-map controls at tested `k=10,12`.
- **EXPERIMENTALLY SUPPORTED:** approximate MPO truncation at bond dimensions 64--256 leaves large Frobenius error for tested `k=10` cuts.
- **PROVEN from the sparse-access theorem:** an efficient sparse block encoding needs both row and column location oracles.
- **UNRESOLVED:** whether a new compact pairing/encoding or target-independent quantum data structure can make the row oracle efficient.
- **UNRESOLVED:** polynomial-resource \(o(T)\) endpoint fast-forwarding.

This completes the current scoped MPO and sparse-row-oracle audit, but does not complete Step 4 or prove quantum sequentiality.

### 26.6 Immediate next Step 4 task

Investigate fixed-\(A\) quantum graph-state / reusable inverse-information attacks. In particular, analyze whether polynomially many copies of

\[
|\Gamma_A\rangle=2^{-k/2}\sum_x |F_A(x)\rangle|x\rangle
\]

can support a useful coherent row-preimage oracle for chosen targets. The naive target projection succeeds with probability \(d_y/2^k\), which is exponentially small for typical small indegree. Any improvement must account for advice copies, quantum memory, number of targets, preprocessing and online depth.


# 27. Fixed-A Graph-State Advice and Quantum Inversion Trade-offs

This section records the graph-state / Choi-state preprocessing audit. The complete derivation, experimental methodology, raw data and literature comparison are in `step4_graph_state_quantum_advice_audit_2026-12-25.md`.

### 27.1 Graph state and one-copy projection

For `f=F_A^t`, prepare

\[
|\Gamma_{A,t}\rangle=\frac1{\sqrt N}\sum_x|f(x)\rangle_Y|x\rangle_X,\qquad N=2^k.
\]

Let `d_y(t)=|f^{-1}(y)|`. Coherently comparing a known/query target y against the Y register gives the unnormalised preimage state

\[
\frac1{\sqrt N}|y\rangle_Q|y\rangle_Y\sum_{x:f(x)=y}|x\rangle_X,
\]

with exact success probability

\[
\boxed{d_y(t)/N}.
\]

Conditioned on success, X is the uniform superposition over the preimages of y. For p independent copies, accepting if any copy matches gives

\[
p_p(y)=1-(1-d_y(t)/N)^p\le p d_y(t)/N.
\]

For a random-image challenge `y=F_A^t(x)` with uniform x,

\[
p_{p,\mathrm{image}}=\frac1N\sum_y d_y(t)\left[1-(1-d_y(t)/N)^p\right].
\]

This is a postselected inverse-preimage procedure, not a deterministic normalized row-location oracle. It does not compute the forward endpoint from a supplied x. Preparing each graph-state copy already costs t sequential evaluations of `F_A`; p copies use p t evaluations total (or t depth with p parallel lanes).

### 27.2 Exact verification

The direct formula was verified on 8,832 target/depth/copy-count cases over small candidate maps: four parameter shapes, eight matrices per shape, t=1,2,3, and p=1,2,5,10. Every projected row norm matched `d_y/N`, and every normalized row equalled the uniform preimage superposition. Status: **PROVEN algebraically / EXPERIMENTALLY VERIFIED in finite checks**.

### 27.3 Fixed-T scaling test

For T=32 and p=k^3 independent copies, exact challenge-averaged success over all x for each sampled map was:

| k | p=k^3 | Stored graph-state qubits 2kp | Preprocessing F evaluations pT | Candidate success | Random-map control |
|---:|---:|---:|---:|---:|---:|
| 16 | 4,096 | 131,072 | 131,072 | 73.26% | 76.20% |
| 18 | 5,832 | 209,952 | 186,624 | 46.24% | 47.15% |
| 20 | 8,000 | 320,000 | 256,000 | 21.81% | 21.30% |
| 22 | 10,648 | 468,512 | 340,736 | 8.10% | 7.85% |

The candidate tracks the matched random-map controls. Four to eight independent maps per row means these are descriptive finite-size measurements, not an asymptotic theorem. At larger k the success drops substantially even with p=k^3 copies.

For k=18 and p=k^3=5,832, mean success increased with t: 4.29% (t=1), 10.21% (t=4), 17.29% (t=8), 29.17% (t=16), 46.24% (t=32). This is expected because iterating a non-injective map grows preimage multiplicities; it is not a forward fast-forward.

### 27.4 Quantum advice theorem benchmark

Chung, Guo, Liu and Qian (2020), Theorem 1.1, prove for a uniformly random function `f:[N]->[N]` that an arbitrary S-qubit function-dependent quantum advice state and R online quantum queries have inversion success at most

\[
\widetilde O\left(\left(\frac{SR+R^2}{N}\right)^{1/3}\right),
\]

so constant success requires `SR+R^2=~Omega(N)`. Their advice can be any function-dependent quantum state, so the theorem includes arbitrary collections of graph-state copies for random functions. With polynomial S,R and N=2^k, this is negligible.

**Critical limitation:** the theorem is for a uniformly random function. `F_A^t` is a structured random-matrix/subset-sum family with only k^2 random A-bits and algebraic correlations. Random-mapping-like graph statistics do not justify transferring the theorem. No such reduction has been established.

### 27.5 Step 4 result and next task

- **PROVEN:** one-copy and p-copy direct projection probabilities.
- **EXPERIMENTALLY SUPPORTED:** the candidate does not outperform matched random-map controls in the tested graph-state inversion experiment.
- **NOT ESTABLISHED:** arbitrary collective advice-processing lower bound for the structured `F_A` family.
- **NO ATTACK FOUND:** this method does not give an `o(T)` forward endpoint algorithm.

The next Step 4 subtask is to characterize the joint distribution of `(F_A(b_1),...,F_A(b_r))` for adaptively chosen binary vectors and determine whether an advice-aware compressed-oracle/time-space argument can be adapted to the random-matrix subset-sum family.

**Step 4 remains IN PROGRESS.**


# 28. Joint-Output Distribution of the Random-Matrix Family

The next fixed-A audit establishes an exact distributional theorem for non-adaptive fixed input sets. The complete proof and exhaustive verification are in `step4_random_matrix_joint_distribution_2026-12-25.md`.

For fixed binary inputs `b_1,...,b_r`, let B be the r-by-k matrix whose rows are those inputs. For one row `a` of A, their outputs are `-B a^T mod q`, which is uniform over the image subgroup of the corresponding linear map. Consequently,

\[
\boxed{\operatorname{rank}_{\mathbb F_2}(B)=r\quad\Longrightarrow\quad F_A(b_1),...,F_A(b_r)\text{ are jointly independent and uniform.}}
\]

The reason is that full row rank modulo 2 guarantees an odd r-by-r minor, which is invertible modulo `2^ell`; the linear map is therefore surjective. If B is rank-deficient modulo 2, the output tuple is uniform on a proper subgroup and is correlated.

This strengthens the pairwise-independence result: every pair of distinct nonzero binary inputs is independent, while dependent triples can already exhibit parity relations. For example, if `b_3=b_1 XOR b_2`, then

\[
F_A(b_3)\equiv F_A(b_1)+F_A(b_2)\pmod 2.
\]

### 28.1 Exhaustive verification

For `n=2, ell=2, k=4`, every one of the 65,536 possible A matrices was enumerated for five input-set patterns. Full-rank input sets of r=2,3,4 gave exactly 256, 4,096 and 65,536 output tuples respectively, each with equal frequency. Two rank-2 dependent triples gave proper support sizes 1,024 and 256, again with equal frequencies.

Status: **PROVEN algebraically; EXPERIMENTALLY VERIFIED by exhaustive enumeration.**

### 28.2 Limitation

This is for fixed, non-adaptive input sets independent of A. It does not automatically extend to adaptive or superposition queries, and it is not a random-function oracle theorem. A is public and the function is an explicit random-matrix subset-sum family with only `k^2` random bits. Therefore this result cannot yet justify importing a random-function quantum-advice lower bound.

### 28.3 Next Step 4 subtask

Derive the full 2-adic / Smith-invariant description of the image subgroup for rank-deficient B, then investigate whether a linear-span-aware compressed-oracle argument can accommodate adaptive/superposition queries and public A. No such lower bound is established.

**Step 4 remains IN PROGRESS.**


# 29. Adaptive Joint Outputs and 2-adic Smith Structure

The full proof, applicability audit, finite verification, and next subtask are recorded in `step4_adaptive_joint_output_smith_2026-12-25.md`.

For any fixed history of classical adaptive binary queries with row matrix `B`, the next query `b` has a conditional output that is uniform on a coset of a subgroup

\[
H_b=\{b v\bmod 2^\ell:Bv=0\bmod 2^\ell\}\subseteq\mathbb Z_{2^\ell}.
\]

As every subgroup of `Z_(2^ell)` is `2^nu Z_(2^ell)`, its exact size is computed by Smith invariants. If `C=[B;b]`, then

\[
|H_b|=2^{\sigma_\ell(C)-\sigma_\ell(B)},
\quad
\sigma_\ell(M)=\sum_i\left(\ell-\min\{\ell,v_2(d_i(M))\}\right),
\]

where `d_i(M)` are the Smith diagonal invariant factors and `v_2(0)=ell` for the truncated formula.

Hence

\[
\boxed{\nu=\ell-(\sigma_\ell(C)-\sigma_\ell(B)).}
\]

The n output coordinates are conditionally independent and uniform on their corresponding cosets. This gives an exact classical-adaptive transcript theorem for uniform A.

A key example has

\[
B=\begin{pmatrix}1&1&0\\1&0&1\\0&1&1\end{pmatrix},
\]

with Smith diagonal `(1,1,2)`. At `q=8`, new row `b=(1,0,0)` is outside the F2 row span, yet the conditional output subgroup is `{0,4}` rather than all of `Z_8`. Thus F2 rank alone does not capture the full conditional leakage; 2-adic Smith valuations are necessary.

The implementation checked 612 cases, including exhaustive enumeration of all 2-by-3 binary history matrices with all next query rows at `q=4`; every conditional support and frequency matched the Smith prediction.

**Critical model limitation:** A is public in both frozen attacker models. Therefore this adaptive random-matrix distribution result cannot be used as a compressed-oracle security proof: the adversary already knows A and can calculate the map without queries. It also does not cover coherent superposition queries. A hidden-A oracle model would be a different game, not our current security model.

Status: **PROVEN algebraically; EXPERIMENTALLY VERIFIED in 612 finite cases; NO quantum lower bound established.**

The next Step 4 subtask is to quantify the **mod-2 affine-subspace preimage-search attack** and compare its complexity against the previous group-Subset-Sum/QRAQM upper bound using the actual scaling `k=n ell`. This is a reverse-edge/inversion improvement, not a forward endpoint fast-forwarding result.

**Step 4 remains IN PROGRESS.**


# 30. Mod-2 Affine Filtering for Quantum Preimage Search

The full derivation, exponent comparison, finite audit and limitations are in `step4_mod2_affine_preimage_search_2026-12-25.md`.

For a target `y` known to be in the image, every preimage `b` satisfies

\[
(A\bmod2)b=y\bmod2.
\]

Let `rho=rank_F2(A mod 2)`. This is an affine subspace of dimension `k-rho`, containing every exact preimage. Grover/BBHT search over this restricted set costs

\[
\boxed{O^*(2^{(k-\rho)/2}/\sqrt{M_y})}
\]

predicate evaluations, where `M_y` is the exact number of preimages.

For uniform A, the probability that `A mod 2` has full row rank n is

\[
\prod_{i=0}^{n-1}(1-2^{i-k}).
\]

Since `k=n ell`, this is close to one for typical nondegenerate dimensions. At full row rank, the search exponent is `(k-n)/2`, improving generic Grover over `2^k` candidates by a factor `2^(n/2)`.

We exhaustively enumerated 688 small fixed matrices across 12 parameter configurations (`k<=16`). The mod-2 affine candidate counts and image preimage multiplicities were verified exactly. Mean random-image preimage counts were close to 2, consistent with the previously proven pair-collision expectation.

Comparison with the earlier 2026 QRAQM Subset-Sum bound uses `M_SS=k+n ceil(log2(k+1))` items. The QRAQM time exponent `2M_SS/7` beats filtered Grover only when

\[
\ell>\frac{4\lceil\log_2(k+1)\rceil+7}{3}
\]

at full row rank. Thus for fixed ell, mod-2 filtered Grover is asymptotically better than that particular QRAQM reduction; for fixed n and growing ell, the QRAQM algorithm can have the lower time exponent, but uses large coherent memory.

**Critical limitation:** this is a preimage/reverse-edge algorithm, not a forward endpoint fast-forward. No `o(T)` algorithm for `F_A^T(x)` has been obtained.

Status: **PROVEN search-space restriction and Grover upper bound; EXPERIMENTALLY VERIFIED in 688 finite matrix instances.**

The next Step 4 subtask is to derive the mod-4 equations after the mod-2 affine restriction and test whether the resulting quadratic system can be solved or compressed more efficiently than Grover over the affine space.

**Step 4 remains IN PROGRESS.**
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
