## 35. Endpoint-to-Offline-Exact-SIS-Seq Reduction

A new Step-5 reduction was established.

### Offline exact SIS-Seq assumption

Define **OE-SIS-Seq-Exact** as the exact-binary staircase relation with the following security game:

1. Sample public A.
2. Allow polynomial-resource preprocessing on (A,T) before x is sampled; polynomial-size quantum advice/state is allowed.
3. Sample fresh x.
4. The online solver must output the exact binary staircase witness u and endpoint y.
5. Only online depth is counted toward sequentiality.

This model matches the frozen fixed-A preprocessing philosophy of Model A.

### Reduction theorem

Suppose a uniform family of endpoint algorithms Q_t exists for every prefix length t <= T, with polynomial preprocessing and non-negligible success, and online depth d(t)=o(t) in the round-equivalent model.

Then an offline exact SIS-Seq solver can:

- preprocess all prefix lengths t=1,...,T in parallel;
- run polynomially many copies of every Q_t in parallel;
- collect candidate endpoints at every level;
- evaluate one transition F_A on every candidate in parallel;
- construct a polynomial-size layered deterministic candidate graph;
- recover the true path using pointer doubling in polylogarithmic depth;
- recover the exact binary witness as u_t=G^{-1}(x_t).

The resulting online depth is

\[
\max_{t\le T} d(t)+\operatorname{polylog}(T,k,\ell),
\]

which remains sublinear in T under a uniform sublinear-depth bound.

Therefore, by contrapositive:

> **OE-SIS-Seq-Exact implies fixed-A endpoint sequentiality for uniform all-T endpoint attack families.**

### Important limitation

The reduction requires a uniform attack family across all t. It does not prove that a breaker existing only for one isolated T can be converted into a witness solver at that same T.

Thus the remaining gap is now precisely:

\[
\text{fixed-T endpoint break}\;\not\Rightarrow\;\text{known witness break}.
\]

But

\[
\text{uniform all-T endpoint break}
\Rightarrow
\text{offline exact SIS-Seq break}
\]

is now supported by a depth-preserving construction.

### Relation to prior art

Lai–Malavolta explicitly analyzed fixed-A offline preprocessing attacks. Their attack breaks a relaxed norm-bounded sequential relation, while their exact binary variant was not affected by the known attacks. This confirms that our preprocessing model is meaningful and that exact binary is the critical security boundary.

### Step-5 status

**SUBSTANTIALLY ADVANCED — not finished.**

The strongest remaining Step-5 work is to formalize the asymptotic success/depth conditions precisely and decide whether OE-SIS-Seq-Exact should be the final foundational assumption, or whether a stronger reduction to an existing standard problem can still be obtained.
