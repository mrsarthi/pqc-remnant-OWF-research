# Experiment design

## 1. Walk model

A single walker has basis states \(|x,c\rangle\), where \(x\in\mathbb Z_L\) is a cycle position and \(c\in\{0,1\}\) is a two-state coin. One step is

\[
U=S(H\otimes I_L),\qquad H=\frac1{\sqrt2}\begin{pmatrix}1&1\\1&-1\end{pmatrix},
\]

with conditional shift

\[
S|x,0\rangle=|x+1,0\rangle,\qquad S|x,1\rangle=|x-1,1\rangle.
\]

The state dimension is \(d=2L\). The walk is unitary.

## 2. Collective two-walker coupling

For two walkers, the uncoupled step is \(U\otimes U\). A contact interaction applies a controlled phase when the walkers occupy the same cycle position:

\[
D_\chi|x_1,c_1;x_2,c_2\rangle
= e^{i\chi\mathbf 1[x_1=x_2]}|x_1,c_1;x_2,c_2\rangle.
\]

The complete step is \(U_{2}=D_\chi(U\otimes U)\). Since both factors are unitary, this is a valid unitary operation. Reversibility was tested with the exact inverse sequence.

## 3. Public selection labels

At every stage, each computational-basis state receives a public bucket label in \(\{0,1,2,3\}\).

- `chaotic`: initialize a fixed-point logistic-map recurrence from a public deterministic hash of the state index, stage, and seed; iterate it; rank the scores; assign four equal-size buckets.
- `fixed`: assign a static, position-based balanced mask.
- `random`: use a seeded shuffled balanced mask; it is a reproducible pseudorandom control, not a cryptographic random oracle.
- `separable`: compute balanced local labels for each walker and combine them modulo four.

The logistic labels are **public and deterministic**. Equal bucket cardinalities are enforced so comparisons are not confounded by different mask densities. The finite-precision logistic score is not assumed cryptographically unpredictable.

## 4. Valid quantum measurement / pruning

Let \(b_t(i)\) be the public bucket for basis state \(i\) at stage \(t\). For \(K=4\) outcomes and softness \(\epsilon\), define

\[
p(j\mid i)=\begin{cases}
1-\epsilon,&j=b_t(i),\\
\epsilon/3,&j\ne b_t(i).
\end{cases}
\]

The Kraus operators are diagonal:

\[
K_j=\sum_i\sqrt{p(j\mid i)}|i\rangle\langle i|.
\]

They satisfy \(\sum_j K_j^\dagger K_j=I\). At \(\epsilon=0\), this is a projective measurement of the bucket partition. At positive \(\epsilon\), it is an unsharp/weak measurement.

For the selective-survival experiments, outcomes \(j<k_{keep}\) continue; the other outcomes enter a terminal failure sink. A surviving measurement outcome can select a public coin rotation \(R_y(\theta_j)\) before the next walk step. In the two-walker version, the rotations are opposite on the two coins.

This is a valid quantum-instrument/measurement-feedback model. The *complete* instrument accounts for every outcome and preserves total probability. The successful-only map is trace-decreasing (postselected); its success probability and expected repeat cost are measured. We do not delete amplitudes by hand.

## 5. Controls and ablations

The grid covers:

- coherent walk / all measurement outcomes retained;
- classical path-tagged/decohered tree;
- fixed, balanced pseudorandom, and logistic-ranked masks;
- projective versus weak measurements (\(\epsilon=0,0.2,0.4\));
- one, two, or three retained outcomes out of four;
- one-shot final selection versus repeated per-stage selection;
- feed-forward off versus on;
- contact interaction phases \(\chi=0,\pi/8,\pi/4,\pi/2,\pi\);
- joint score versus separable local score;
- cycle sizes \(L=3,4,5,6\) and stage counts 1 through 6.

## 6. Inversion diagnostic

For small systems, every computational-basis initial state is enumerated. For each input \(x\), the simulator computes the final basis-output distribution conditioned on survival.

An initial state is counted as a possible preimage of observed output \(y\) when

\[
P(y\mid x,\text{survived})>10^{-10}.
\]

This is an exploratory support-based any-preimage diagnostic for a stochastic quantum process, not a formal cryptographic security game. The input domain in the main paired run has only 64 basis states, so exact enumeration is intentionally possible.

## 7. Tensor-network diagnostics

Two exact Schmidt-rank diagnostics are reported:

1. For the two-walker state, the Schmidt rank across the walker-A / walker-B cut is the exact two-site MPS bond dimension for that bipartition.
2. For an explicit temporal path-history register, the full tensor is reshaped across each temporal cut and its exact Schmidt rank is computed. These cut ranks determine an exact MPS representation for this chosen ordering.

This is not a general tensor-network complexity proof. No full PEPS simulation or asymptotic contraction result is claimed.
