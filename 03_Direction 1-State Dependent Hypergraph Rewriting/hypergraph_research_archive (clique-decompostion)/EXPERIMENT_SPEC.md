# Experiment specification: A/B/C state-dependent-topology toy model

## 1. State and boundary conditions

For each `n >= 1`, the visible state and topology-control state are bit-vectors:

\[
x_t,g_t\in\{0,1\}^n.
\]

Indices are cyclic modulo `n`. For vertex `i`, define

\[
L_i(x_t)=x_{t,i-1},\qquad R_i(x_t)=x_{t,i+1}.
\]

The topology bit `g_{t,i}` selects which neighbour is called `a_i`:

\[
a_i=\begin{cases}L_i,&g_{t,i}=0\\R_i,&g_{t,i}=1\end{cases}
\qquad
b_i=\begin{cases}R_i,&g_{t,i}=0\\L_i,&g_{t,i}=1.\end{cases}
\]

The rule is synchronous: every next-state bit is computed from the old `x_t,g_t`.

## 2. Dynamic update rule

\[
x_{t+1,i}=x_{t,i}\oplus(L_i\land R_i)\oplus(g_{t,i}\land a_i)
\]

\[
g_{t+1,i}=g_{t,i}\oplus x_{t,i}\oplus(L_i\land R_i)\oplus(g_{t,i}\land b_i).
\]

Initial topology state:

\[
g_0=0^n.
\]

For each input `x_0`, iterate exactly `T=n` rounds unless an alternate `T` is explicitly supplied.

## 3. Three compared maps

**A — fixed topology:** hold `g=0` at every round. Then

\[
x_{t+1,i}=x_{t,i}\oplus(L_i\land R_i),
\qquad f_A(x_0)=x_T.
\]

**B — dynamic topology, retained:** use both dynamic equations and publish both final components:

\[
f_B(x_0)=(x_T,g_T).
\]

**C — dynamic topology, erased:** run the same dynamic system as B but publish only

\[
f_C(x_0)=x_T.
\]

Thus B and C differ only in whether the final topology-control vector is retained in the output. Neither intermediate topology history nor any hidden randomness is used.

## 4. Exhaustive domain

For each `n=10,...,20`, every input is enumerated:

\[
X_n=\{0,1\}^n,\qquad |X_n|=2^n.
\]

This is exhaustive, not random sampling. Small-state one-step injectivity is checked separately over all augmented states `(x,g) in {0,1}^{2n}` for `n=1,...,9`.

## 5. Measurements

Let `c_y` be the number of inputs mapping to output `y`.

Distinct-output count:

\[
N_{\rm out}=|\{f(x):x\in X_n\}|.
\]

Maximum preimage multiplicity:

\[
M_{\max}=\max_y c_y.
\]

Collision sum:

\[
S_2=\sum_y c_y^2.
\]

Collision entropy under uniformly sampled inputs:

\[
H_2(Y)=-\log_2\sum_y P(Y=y)^2
=2n-\log_2 S_2.
\]

Effective collision support is `2^{H_2}`. This is a distributional statistic only; it is **not** an inversion-work estimate.

## 6. Known limitations

- This is a one-dimensional ring with nearest-neighbour interaction and bit-valued state.
- The update rule was selected as a toy test rule, not derived from a theorem or a known cryptographic assumption.
- The tested sizes are small (`n<=20`) and do not establish asymptotic behaviour.
- The output is a compact bit-vector; information loss can create many valid preimages.
- No optimized classical or quantum inversion campaign has been run.
