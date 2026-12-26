# Why the punctured instances are correlated: exact witness multiplicity

Let `A0` be full row rank, `C=ker(A0)`, and `H_j` be `A0` with column `j` deleted.

## `d0`: minimum codeword

For each coordinate `j`, define

```math
\mu_{0,j}=\min\{wt(z):H_jz=a_j\}.
```

Every solution `z` lifts uniquely to a codeword `c` by inserting `c_j=1`. Therefore

```math
1+\mu_{0,j}=\min\{wt(c):c\in C,\ c_j=1\}.
```

If `c*` is any minimum codeword with `wt(c*)=d0`, then for every `j` in its support,

```math
\mu_{0,j}=d_0-1.
```

Thus at least `d0` coordinates attain the global minimum. The puncture tasks are not independent: the same `c*` is a solution witness for all of those coordinates.

## `d1`: minimum representative of the all-one coset

For each coordinate `j`, define

```math
\mu_{1,j}=\min\{wt(z):H_jz=A_0\mathbf1\}.
```

Every solution `z` lifts by inserting `e_j=0` to a vector satisfying `A0 e=A0 1`, i.e. `e` lies in `1+C`. Hence

```math
\mu_{1,j}=\min\{wt(e):e\in 1+C,\ e_j=0\}.
```

If `e*` is a minimum coset representative with `wt(e*)=d1`, then every zero coordinate of `e*` attains

```math
\mu_{1,j}=d_1.
```

There are `k-d1` such coordinates. Thus at least `k-d1` punctures share the same minimum witness.

## Random-coordinate coverage

Choosing `j` uniformly from `[k]` hits the support of a selected minimum codeword with probability `d0/k`, and hits a zero coordinate of a selected minimum coset representative with probability `(k-d1)/k`. Averaging over a random matrix and choosing ties in a permutation-symmetric manner gives the same expected coverage fractions.

For a random rate-`R=1-1/ell` code, the GV prediction is `d0/k ≈ d1/k ≈ delta_ell = H_2^{-1}(1/ell)`. Thus the approximate hit probabilities are `delta_ell` for `d0` and `1-delta_ell` for `d1`.

This explains why the `k` punctures do not represent `k` independent decoding challenges. For fixed `ell`, a constant number of randomly selected coordinates suffices in expectation to find a puncture containing a global minimum witness with constant probability. This statement concerns coordinate selection only; the SD solver itself remains exponential under current algorithms.
