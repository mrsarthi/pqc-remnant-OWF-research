# Experiment design: lattice-based particle movement

## Research question

Does replacing the earlier Möbius geometry with lattice-generator movement, then adding LWE noise, multiple shared-secret branches, intermediate noise, deterministic pruning, and collective constraints, create anything beyond an ordinary LWE/q-ary-lattice instance?

## Mathematical model

For public `A in Z_q^(m x n)`, small secret `s`, and small error `e`, use the actual small-secret LWE relation

`b = A s + e (mod q)`.

The associated q-ary lattice is

`Lambda_q(A) = { A z + q k : z in Z^n, k in Z^m }`.

For an integer lift of `b`, an LWE sample gives a lattice point `ell = A s + q k` with `b - ell = e` (up to the chosen integer lift). Thus finding the secret/noise is a bounded-distance decoding/search-LWE task in this toy setting.

## Four controlled constructions

1. **Lattice movement, no noise:** move by public generator columns `A[:,j] * s_j`. The endpoint is `A s`; solve over the field by Gaussian elimination.
2. **Lattice movement + LWE noise:** use `b=A s+e mod q`. Build an exact basis for `A Z^n + q Z^m`, reduce it with SymPy LLL, and try Babai nearest-plane decoding. Also use exhaustive small-secret search and meet-in-the-middle.
3. **Lattice branches + shared-secret coupling:** each branch has its own public matrix `A_r`, but all branches use the same `s`; outputs are `b_r=A_r s+e_r`. Stacking branches gives one larger LWE matrix/output. Compare fixed total sample budget (only repartitioned) with extra samples.
4. **Branch pruning:** publish deterministic survival bits computed from public branch matrices and candidate trajectory prefixes. Test how many small-secret solutions remain before and after those flags. The flags are treated as additional public constraints, not as hidden randomness.

## Intermediate-noise control

In the additive model, each stage adds a noise contribution `e_t`. The final state contains only `sum_t e_t`. The code includes an exact decomposition test in which a final small error vector is allocated across intermediate stages and then summed back. Independent per-stage noise similarly induces a final convolutional noise distribution.

## Parameters

Main sweep: q=127, secret coordinates from {-2,-1,0,1,2}, error coordinates from {-1,0,1}, n=2..8, m=2n. These are intentionally tiny, insecure test parameters, not NIST or production parameters.

Additional pruning leakage test: q=31, n=6, m=2, same secret/error alphabets, with 2/4/8/12 branch flags.

## Attacks

- Noiseless modular Gaussian elimination.
- Exact enumeration over the bounded secret alphabet.
- Meet-in-the-middle over split secret coordinates, using a hash on selected equations and exhaustive verification of candidate joins.
- q-ary lattice basis construction using Hermite normal form, exact LLL reduction, and Babai nearest-plane decoding.
- Direct algebraic collapse of branch outputs into a stacked LWE instance.

## Reproducibility

All seeds are fixed in the source. `results/results.json` contains full structured outputs, including the matrices, secrets and errors for the tiny toy runs. `main_sweep.csv` and `branch_budget.csv` provide compact tabular summaries.
