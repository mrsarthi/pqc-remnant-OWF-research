# Exact shortening identities for the binary kernel and complement coset

Let \(A_0\in\mathbb F_2^{n\times k}\), with \(k>n\), and let

\[
C=\ker A_0,\qquad
d_0=\min_{0\ne s\in C}\operatorname{wt}(s),\qquad
d_1=\min_{s\in C}\operatorname{wt}(\mathbf1+s).
\]

For coordinate \(j\), write \(a_j\) for column \(j\) and \(H_j\) for \(A_0\) with that column deleted. Define

\[
\mu(H,t)=\min\{\operatorname{wt}(z):Hz=t\},
\]

with \(\mu(H,t)=+\infty\) if the system has no solution.

## Theorem 1 — exact identities

Whenever the punctured systems are solvable for at least one relevant coordinate,

\[
\boxed{d_0=1+\min_{j\in[k]}\mu(H_j,a_j)}
\]

and

\[
\boxed{d_1=\min_{j\in[k]}\mu(H_j,A_0\mathbf1)}.
\]

### Proof for \(d_0\)

If \(c\in\ker A_0\) is nonzero, choose any \(j\) with \(c_j=1\). Then

\[
A_0c=H_jc_{-j}+a_j=0,
\]

so \(H_jc_{-j}=a_j\) and

\[
\operatorname{wt}(c)=1+\operatorname{wt}(c_{-j}).
\]

This gives \(1+\min_j\mu(H_j,a_j)\le d_0\).

Conversely, any solution \(z\) of \(H_jz=a_j\) gives a nonzero kernel vector by inserting a one at coordinate \(j\). Its weight is \(1+\operatorname{wt}(z)\), so \(d_0\le1+\min_j\mu(H_j,a_j)\). Equality follows.

### Proof for \(d_1\)

The affine coset \(\mathbf1+C\) is exactly the solution set of

\[
A_0e=A_0\mathbf1.
\]

Since \(k>n\), the kernel contains a nonzero vector \(s\). Thus \(\mathbf1+s\ne\mathbf1\), and at least one coordinate of \(\mathbf1+s\) is zero. For a minimum-weight \(e\in\mathbf1+C\), choose \(j\) with \(e_j=0\). Then

\[
H_je_{-j}=A_0\mathbf1,
\]

so \(d_1\ge\min_j\mu(H_j,A_0\mathbf1)\). Conversely, every solution to \(H_jz=A_0\mathbf1\), extended with a zero in coordinate \(j\), belongs to \(\mathbf1+C\), so the reverse inequality holds.

## Theorem 2 — random syndrome distribution

Assume the entries of \(A_0\) are independent uniform bits. For any fixed coordinate \(j\), the matrix \(H_j\) is independent of \(a_j\), and \(a_j\) is uniform in \(\mathbb F_2^n\). Therefore

\[
(H_j,a_j)
\]

is exactly a uniformly random parity-check matrix together with an independent uniform syndrome.

For \(d_1\), condition on \(H_j\). Since

\[
A_0\mathbf1=H_j\mathbf1+a_j,
\]

and \(a_j\) is still uniform, the syndrome \(A_0\mathbf1\) is uniform and independent of \(H_j\). Hence

\[
(H_j,A_0\mathbf1)
\]

also has the ordinary random-syndrome distribution.

This resolves the previous concern that the target \(A_0\mathbf1\) was too structured for an ordinary random-SD estimate. The dependence exists across different coordinates \(j\), but each individual punctured instance has the exact random-SD marginal distribution.

## Rank conditioning

The original construction typically samples \(A_0\) uniformly and may require full row rank. The unconditioned distribution gives the exact independence above. For a uniformly random \(n\times k\) binary matrix,

\[
\Pr[\operatorname{rank}(A_0)<n]
\le \sum_{i=0}^{n-1}2^{i-k}
<2^{n-k}.
\]

Similarly, for any punctured \(H_j\in\mathbb F_2^{n\times(k-1)}\),

\[
\Pr[\operatorname{rank}(H_j)<n]<2^{n-k+1}.
\]

At the proposed dimensions these are negligible. Conditioning on full row rank therefore changes the distribution by at most a negligible statistical distance. A union bound over \(k\) coordinates remains negligible for the candidate dimensions because \(k\) is polynomial.

## Consequence for ISD estimates

Both low-weight direction problems can be attacked by solving at most \(k\) shortened random-syndrome instances of length \(N=k-1\), redundancy \(n\), and rate

\[
R'=\frac{k-1-n}{k-1}
\longrightarrow 1-\frac1\ell.
\]

For \(d_0\), the shortened target weight is \(d_0-1\); for \(d_1\), it is \(d_1\). Both are expected to be near the GV relative weight

\[
\omega_{\mathrm{GV}}=H_2^{-1}(1-R')
\approx H_2^{-1}(1/\ell).
\]

Trying all \(k\) coordinates and a polynomial number of candidate weights changes the single-instance exponential work factor only by polynomial factors. This statement does **not** rule out a stronger joint algorithm exploiting correlations among the \(k\) punctured instances; that is a separate multi-instance question.

## Exhaustive implementation check

The included `shortening_audit.py` enumerates every full-row-rank matrix for:

- \(n=1,k=3\): 7 matrices;
- \(n=2,k=4\): 210 matrices.

For every matrix, it computes \(d_0,d_1\) directly and by the puncturing identities. All 217 checks pass with zero mismatches. The exhaustive check validates the implementation; the proof is the algebra above.
