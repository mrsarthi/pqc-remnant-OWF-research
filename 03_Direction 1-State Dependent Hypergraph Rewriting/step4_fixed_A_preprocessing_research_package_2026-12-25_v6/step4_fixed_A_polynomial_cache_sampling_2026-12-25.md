# Step 4 Research Report 2: Polynomial-Sample Fixed-A Cache Preprocessing

**Date:** 2026-12-25  
**Governing roadmap:** Step 4 — fixed-A preprocessing and time-space trade-offs  
**Status:** Exploratory experiment; no security conclusion.

## 1. Question

Can an attacker choose useful cache states for a fixed public matrix `A` using only polynomially many evaluations of `F_A`, without constructing the full `2^k` functional graph?

A cache uses a set `S` of states. For a cutoff `d`, preprocessing stores

\[
R[s,t]=F_A^{T-t}(s),\qquad s\in S,\quad 0\le t\le d.
\]

Online, given fresh `x`, the attacker evaluates the orbit for at most `d` iterations. If it reaches `s in S` at time `t`, it returns `R[s,t]` immediately. The attack succeeds on the set

\[
C_d(S)=\{x:\exists t\le d, F_A^t(x)\in S\}.
\]

If the coverage probability stays non-negligible as `k` grows and `d=o(T)`, this is an endpoint fast-forwarding attack for that fraction of challenges.

## 2. Polynomial-time cache selector tested

For each fixed `A`:

1. Sample `B=k^3` independent uniform starting states.
2. From each start, follow `F_A` for `d_max` steps.
3. Count how often each visited state appears, separately for each cutoff `d`.
4. Choose the `M` most frequently visited states as the cache set `S`.
5. Precompute the residual endpoints `R[s,t]` for each selected `s` and `0<=t<=d`.

For fixed maximum cutoff `d_max`, sampling costs

\[
B(d_{\max}+1)=k^3(d_{\max}+1)
\]

one-step evaluations. The frequency dictionary has at most this many observed entries. The endpoint table contains

\[
M(d+1)k
\]

bits, excluding indexing and metadata. Computing its values requires at most `M T` further one-step evaluations if each cached orbit is generated once through length `T`.

Thus, for polynomial `T,d_max,M`, this is a polynomial-resource preprocessing strategy. It is not a proof that the selected states are optimal; it is a practical, explicit selector.

## 3. Experiment

We tested the actual matrix family against random mappings conditioned on the same public fixed point `f(0)=0`.

Candidate parameters:

\[
n=2,\quad \ell=8,\quad k=16,\quad N=2^{16}=65,536.
\]

For each of 24 independently sampled candidate matrices `A`, we built the small-domain truth table **only inside the experiment evaluator** to measure coverage accurately. The cache selector itself received only `B=k^3=4,096` sampled starting trajectories, each followed for at most 32 steps. It did not use the full table to choose `S`.

We measured coverage using 20,000 fresh uniform challenge starts per map. The random-map control used a random mapping with `f(0)=0`.

### Results

Each cell is the mean coverage across 24 sampled maps; standard deviations are across maps.

| Cutoff `d` | Cache size `M` | Candidate mean | Random-map mean | Candidate SD | Random-map SD |
|---:|---:|---:|---:|---:|---:|
| 4 | 1 | 0.0485% | 0.0463% | 0.0207% | 0.0224% |
| 4 | 4 | 0.1652% | 0.1667% | 0.0391% | 0.0402% |
| 4 | 16 | 0.5788% | 0.5704% | 0.1258% | 0.0938% |
| 8 | 1 | 0.1998% | 0.1996% | 0.0766% | 0.0817% |
| 8 | 4 | 0.5998% | 0.5792% | 0.2157% | 0.1482% |
| 8 | 16 | 1.7706% | 1.7025% | 0.5083% | 0.2830% |
| 16 | 1 | 0.7200% | 0.7073% | 0.3457% | 0.2350% |
| 16 | 4 | 1.7171% | 1.9577% | 0.6192% | 0.4355% |
| 16 | 16 | 4.5119% | 4.6950% | 1.1882% | 1.1101% |
| 32 | 1 | 2.3323% | 2.0294% | 1.3187% | 1.0810% |
| 32 | 4 | 4.6731% | 4.2679% | 1.3348% | 1.4890% |
| 32 | 16 | 9.3779% | 9.2004% | 2.0177% | 2.1630% |

## 4. Interpretation

1. The polynomial-sample selector finds cache centres that give a measurable hit rate in finite instances.
2. Candidate coverage is close to the random-map control. The candidate family is not showing a clear systematic cache weakness in this experiment.
3. At `k=16`, `d=32`, and `M=16`, the measured coverage is about 9.4%. If that probability remained non-negligible asymptotically, it would matter: the online work would be at most 32 iterations on that fraction of challenges.
4. This result is **not** yet an asymptotic attack. `k=16` is small, and the total sample-walk count is `4,096*33 = 135,168`, which is greater than the domain size `65,536`. The preprocessor has sampled more trajectory-steps than there are states. As `k` grows, `k^3(d+1)/2^k` falls rapidly.
5. The next meaningful test must increase `k` until the preprocessing samples are a small fraction of the domain.

The experiment evaluator materialized the complete small mapping to calculate ground-truth coverage. This is **not** charged to the cache selector because it was only the measurement apparatus. The selector itself uses the polynomial sample walks and a sparse frequency dictionary.

## 5. What this rules out — and what it does not

- It does not rule out the cache strategy; it is a real candidate partial-success algorithm.
- It does not show that the candidate function is easier to cache than a random mapping.
- It does not prove that the coverage tends to zero for polynomial sampling.
- It does not prove an `o(T)` lower bound.
- It does not address more sophisticated quantum advice or quantum search for high-coverage cache states.

The appropriate status is:

**EXPERIMENTALLY SUPPORTED:** a polynomial-sample cache selector has been implemented and measured on `k=16` instances. Candidate hit rates were close to the random-map baseline.

**UNRESOLVED:** asymptotic cache coverage for polynomial preprocessing when `k` grows and `T` is polynomially large.

## 6. Immediate next experiment

Repeat the same selector with larger `k`, where the preprocessor samples only a small fraction of the `2^k` domain. In particular:

- `n=2, ell=10`, so `k=20`, `N=1,048,576`, `B=k^3=8,000`;
- then `n=2, ell=12`, so `k=24`, `N=16,777,216`, `B=k^3=13,824`.

Use the same `d_max` and cache sizes, compare with random mappings conditioned on `f(0)=0`, and report mean/variance across independently sampled matrices. The critical quantity is whether cache-hit coverage falls toward negligible probability as `k` increases while all preprocessing remains polynomial.

After this, extend the experiment to multiple fresh challenges sharing the same `A` to measure amortized benefit. Keep this inside Step 4.

## 7. Reproduction

The companion script `step4_polynomial_cache_preprocessor_k16.py` reproduces the `k=16` sample selector and the table above using only the Python standard library.
