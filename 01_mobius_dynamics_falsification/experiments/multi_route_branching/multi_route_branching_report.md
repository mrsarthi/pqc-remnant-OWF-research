# Independent Experiment: Variable Offspring and Initial Particle Count

**Purpose:** Test whether (a) the number of children can depend on a particle's current state and (b) the system behaves differently when started from one, two, or four particles.

**Scope warning:** This is an independent toy reconstruction from the design discussed in chat. It is **not** a direct execution of, or verification against, the user's Windows Stage 9H/9I implementation. The project LLM should compare the model below against the actual project rules before merging any conclusions.

## Executive result

- State-dependent reproduction works: a particle can create 0 through `BMAX` children depending on its current fixed-point logistic state.
- The number of starting particles (1, 2, 4) changes the size of the population and its survival statistics.
- Selective decay pruning occurs in the tested ranges.
- Exact state aggregation matched explicit simulation in **360** seeded checks.
- A small exact any-preimage audit found valid alternative starting populations in **30/30 two-particle** and **20/20 four-particle** trials.
- The key structural caveat is that particles evolve independently. The final population is the multiset union of independent single-particle lineages, so meet-in-the-middle reconstruction applies.
- This attack is decisive for the tiny enumerated input space, but its complexity is still exponential in the encoded single-particle input length for a growing domain. These experiments do **not** establish a general polynomial-time inversion algorithm or post-quantum security.

## Model definition

A particle state is:

`P = (u, side, z, decay)`

where:

- `u` is the graph position in `{0,...,N-1}`;
- `side` is `-1` or `+1` (the orientation bit);
- `z` is an integer logistic state in `{0,...,Q}`;
- `decay` is a nonnegative accumulated integer cost.

### State-dependent number of children

The number of children is determined by the current logistic state:

`b(P) = floor((BMAX + 1) * z / (Q + 1))`

This gives an integer in `{0,...,BMAX}`. The particle creates the first `b(P)` routes in its public route list. This is a deterministic, state-dependent reproduction rule, not a random choice.

### Graph movement

For the main model, route offsets are `[1, 3, 5, 7]`. A child moves by its route's offset modulo `N`. On the discrete Möbius graph, an odd number of boundary wraps flips `side`. The control graph is a simple cycle, where orientation is normalized to `+1`.

### Fixed-point logistic state

For `r=4`, the implementation uses the explicit integer map:

`z_next = floor(4 * z * (Q-z) / Q)`

This is a finite-precision integer map inspired by the real logistic map. It is **not** exact real-valued logistic dynamics.

Before advancing the logistic map, each route applies a public salt based on the parent's current state and route index:

`z_pre = (z + 29*(j+1) + 7*(u+1) + side_salt) mod (Q+1)`

where `side_salt=13` only for the negative side in the Möbius model and is zero in the cycle control. The child logistic state is `logistic4_fixed(z_pre, Q)`.

### Decay and pruning

For route `j`:

`decay_child = decay_parent + edge_cost[j] + floor(2*z_child/Q)`

The child survives exactly when:

`decay_child <= DMAX`

Population multiplicity is preserved. No ancestry ID is stored. Importantly, there is **no cross-particle interaction** in this prototype: each particle's descendants depend only on that particle's state and public rules.

## Experiment configurations

### Population-size comparison

- `N=12`, `Q=255`, `BMAX=4`, `T=6`, `DMAX=12`
- Route offsets `[1,3,5,7]`, edge costs `[1,2,3,4]`
- 100 seeded trials for each initial count `K=1,2,4`
- Both Möbius and simple-cycle geometries

### Threshold sweep

- `N=8`, `Q=63`, `BMAX=4`, `T=5`
- 80 seeded one-particle trials per threshold
- `DMAX` values: `4,6,8,10,12,16,20,28`

### Exact any-preimage audit

- `N=4`, `Q=15`, `BMAX=3`, `T=4`, `DMAX=9`
- Route offsets `[1,2,3]`, edge costs `[1,2,3]`
- One-particle input space: `4 * 2 * 16 = 128` states
- Two-particle inputs: unordered multisets with repetition, `C(128+2-1,2)=8,256`
- Four-particle inputs: unordered multisets with repetition, `C(128+4-1,4)=11,716,640`

## Results

### 1. One, two, or four starting particles

100 trials per cell, same per-particle dynamics:

| Geometry | Initial particles | Mean peak children in one generation | Mean final survivors | Mean total pruned | Mean distinct final states | Empty final populations |
|---|---:|---:|---:|---:|---:|---:|
| Möbius | 1 | 61.16 | 5.31 | 97.60 | 5.20 | 18/100 |
| Möbius | 2 | 105.04 | 10.72 | 174.83 | 10.44 | 4/100 |
| Möbius | 4 | 209.54 | 22.81 | 364.25 | 22.04 | 0/100 |
| Cycle | 1 | 53.38 | 5.46 | 86.16 | 5.29 | 26/100 |
| Cycle | 2 | 110.17 | 12.20 | 184.32 | 12.01 | 6/100 |
| Cycle | 4 | 207.82 | 25.05 | 354.48 | 24.39 | 1/100 |

More starting particles produce proportionally larger populations and more survivors. In this model, that is expected because the initial lineages do not interact. The Möbius and simple-cycle results are broadly similar; no clear Möbius advantage appears in these small trials.

### 2. Threshold sweep

| `DMAX` | Mean total pruned | Mean final survivors | Trials with both pruning and survivors | Empty final population trials |
|---:|---:|---:|---:|---:|
| 4 | 5.79 | 0.00 | 0/80 | 80/80 |
| 6 | 12.59 | 0.00 | 0/80 | 80/80 |
| 8 | 24.64 | 0.33 | 23/80 | 57/80 |
| 10 | 40.85 | 3.16 | 57/80 | 23/80 |
| 12 | 53.64 | 17.69 | 67/80 | 13/80 |
| 16 | 30.20 | 77.68 | 62/80 | 18/80 |
| 20 | 3.00 | 97.49 | 57/80 | 17/80 |
| 28 | 0.00 | 93.63 | 0/80 | 22/80 |

`DMAX=12` gave selective pruning in 67/80 trials: some particles were eliminated while some remained by the end. Thresholds 4 and 6 eliminated every final population; threshold 28 caused no pruning. These are toy-scale statistics, not an optimal parameter choice.

### 3. Logistic-map finite-state cycles

For the integer fixed-point map at `Q=255` (256 possible `z` values), exhaustive cycle detection found:

- Maximum transient length: 16
- Maximum cycle length: 9
- Observed cycle lengths: 1, 3, 4, 8, 9

This confirms that this **digital implementation** eventually cycles, as any deterministic map on a finite state set must. It does not characterize exact real-valued logistic dynamics.

### 4. Exact aggregation check

Explicit particle-list execution and exact `state -> multiplicity` execution produced identical final populations in **360** deterministic seeded checks across:

- Möbius and simple-cycle controls;
- `N=4,8,12`;
- `T=2,3,4`;
- initial population sizes 1, 2 and 4.

This validates the aggregation implementation for this independent-particle model. It does not prove that a particle-by-particle aggregate remains valid if future rules introduce collisions or other cross-particle interactions.

### 5. Any-preimage reconstruction and multiple starting particles

For the small exact audit, the 128 single-particle states produced 57 distinct complete final-population signatures. The largest single-particle output class had 55 starting states; the mean class size was about 2.25.

For two starting particles:

- 30/30 sampled target populations had a verified alternative or valid reconstructed input pair;
- precomputation stored each of the 128 single-particle lineage outputs;
- each target needed at most a scan over 128 candidate first particles, followed by a multiset-complement lookup.

For four starting particles:

- 20/20 sampled target populations had verified four-particle preimages;
- 8,256 unordered pair combinations were examined during pair-output precomputation;
- these collapsed to 1,647 distinct pair signatures;
- a pair-versus-pair complement lookup found a valid four-particle input for every sampled target.

This is a meet-in-the-middle decomposition made possible by independent lineages. It is an effective attack on the small domain. It is not, by itself, a proof that the general problem has polynomial-time inversion as the input domain grows: the one-particle universe has 128 elements here, and pair precomputation scales quadratically in that universe.

## Main mathematical conclusion

If each seed particle evolves independently and the public output is the multiset union of their descendant populations, then:

`F_K(s1,...,sK) = F_1(s1) ⊎ ... ⊎ F_1(sK)`

This factorization enables meet-in-the-middle preimage construction for multi-particle inputs. Increasing the number of initial particles does **not** eliminate the decomposition when there are no cross-particle interactions.

The state-dependent offspring count does create variable reproduction, and logistic-dependent decay creates selective survival. Those are real behavioural properties of this model. They do not establish one-wayness.

## What this experiment did NOT test

- It did not execute the user's actual Stage 9I/9H source files.
- It did not include collisions that change another particle's state or future rules.
- It did not include cryptographic hashing or noisy outputs.
- It did not establish polynomial-time forward computation at cryptographic security parameters.
- It did not establish a general polynomial-time attack for arbitrary larger parameters.
- It did not establish classical or quantum hardness.

## Recommended interpretation

The two proposed changes work as dynamical mechanisms:

1. The number of children can depend on the current logistic state.
2. Starting with one, two or four particles changes population growth and the probability of total extinction.

But multiple initial particles remain separable in this prototype. Before treating multi-particle starts as a way around the earlier meet-in-the-middle weakness, the project must add and precisely analyze genuine cross-particle interactions—or test a single-seed construction. Even then, interaction alone is not evidence of hardness.
