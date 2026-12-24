# Time-Remnant Deceptive-Signal Audit

## Executive summary

This is an isolated experiment of the proposed **fake-needle / deceptive-remnant output layer**. It does not implement or modify the earlier Möbius/logistic particle dynamics. The original model files were not available in this sandbox session, so the tests use an explicitly defined abstract candidate-and-signal model.

The experiments produce a clear conditional result:

1. **Deception can work in principle** if the genuine candidate and decoys are statistically indistinguishable, the genuine slot is hidden, and every execution is independent. In that ideal model, the attacker's best success probability is `1/M` for `M` candidates.
2. **Fresh decoys alone can make things worse** if the genuine destination remains stable across executions. The repeated real destination becomes the one common point across runs. In the 256-bit toy coordinate model, intersecting two batches identified it in all 5,000 trials.
3. **A public efficient test that accepts only the real candidate defeats the deception.** An attacker applies that same test to each visible candidate. With 16 candidates, the measured mean was 8.60 verifier calls, close to the exact expectation of 8.5.
4. **Small signal leaks accumulate.** A modest statistical difference between real and fake signals increased identification success from the 6.25% random baseline to 90.05% after 256 observed signal features in this deliberately simple leakage test.

So the fake-needle idea is mathematically possible as a hiding/indistinguishability goal, but it does not by itself provide cryptographic hardness. It creates a demanding requirement: all public observations, including observations across restarts, must leave the real candidate indistinguishable from decoys, while the legitimate party must still use the correct secret state.

## Exact experiment setup

- Candidates per execution: `M = 16` (one genuine, 15 decoys).
- Coordinate domain: 256-bit integers.
- Signal length: 32 random bits in the base model.
- Seed: `20261219`.
- The code uses Python's ordinary pseudorandom generator for reproducibility. It is **not** a cryptographic random generator.
- No hash, lattice, signature, or other cryptographic primitive is used.

## Results

### A. One execution, exchangeable candidates

The genuine slot is chosen uniformly. All candidates have independently sampled coordinates and signals from the same distributions. Several content-only rules were tested.

| Attacker rule | Measured success | Random baseline |
|---|---:|---:|
| Choose maximum signal | 6.325% | 6.25% |
| Choose minimum signal | 6.400% | 6.25% |
| Choose minimum coordinate | 6.510% | 6.25% |
| Choose maximum coordinate | 6.585% | 6.25% |

20,000 trials. The small deviations are sampling noise. Under the exact exchangeability assumption, no strategy using only the observed candidate contents can do better than `1/16` in expectation. The same applies if every candidate emits the identical public claim, e.g. “I am the real one”: the claim contains no distinguishing information.

### B. Repeated independent executions

Each execution gets a newly sampled genuine destination, newly sampled decoys, a newly sampled genuine position, and no persistent link to prior executions.

| Independent executions observed | Measured per-execution identification rate | Random baseline |
|---:|---:|---:|
| 1 | 6.370% | 6.25% |
| 2 | 6.243% | 6.25% |
| 5 | 6.083% | 6.25% |
| 10 | 6.217% | 6.25% |
| 25 | 6.221% | 6.25% |

20,000 batches per setting. The extra executions do not improve identification in this ideal independent model because there is no stable identity or correlated signal to link across runs.

### C. Stable genuine destination, freshly regenerated decoys

The genuine 256-bit coordinate is held constant across executions. Fifteen new random decoy coordinates are generated each time. The attacker intersects the visible coordinate sets across executions.

| Executions observed | Unique-intersection rate | Attacker success rate |
|---:|---:|---:|
| 1 | 0% | 6.25% |
| 2 | 100% | 100% |
| 3 | 100% | 100% |
| 4 | 100% | 100% |
| 8 | 100% | 100% |

5,000 trials per setting. The first row has no multi-run intersection information, so the attacker guesses. With two or more runs, the true coordinate is the common point. With a 256-bit domain, accidental overlap among independently sampled decoys is negligible at these sizes.

**This directly tests the case “real destination stays the same, fakes change on every restart.” It leaks the real destination rather than protecting it.**

### D. Public validity test

Assume there is an efficient public verifier that accepts the genuine candidate and rejects every fake. The attacker checks the candidates in random order and stops at the first accepted one.

- Candidates: 16.
- Trials: 5,000.
- Measured mean verifier calls: 8.6034.
- Exact expected mean: `(M + 1) / 2 = 8.5`.
- Worst case: 16 calls.

Thus, if the genuine candidate is publicly and efficiently distinguishable by a validity test, fake signals do not conceal it.

### E. Private validity test

In a deliberately idealized model where only a trusted party can distinguish the genuine candidate and the attacker gets no public distinguishing information, the attacker's measured success was 6.385%, close to the 6.25% baseline.

This does not create a public-key signature. It changes the trust model: outsiders cannot independently verify which candidate is genuine. Any practical private test must itself be protected and its security assumptions analyzed.

### F. Small statistical signal leakage

For each candidate, a signal contains `f` binary features. Genuine features are 1 with probability 0.60; fake features are 1 with probability 0.50. The attacker selects the candidate with the highest number of 1s.

| Features | Attacker success | Random baseline |
|---:|---:|---:|
| 8 | 14.94% | 6.25% |
| 32 | 29.15% | 6.25% |
| 64 | 45.14% | 6.25% |
| 128 | 68.66% | 6.25% |
| 256 | 90.40% | 6.25% |

This is an illustrative leakage experiment, not a model of a particular particle signal. It demonstrates why camouflage must cover statistical properties, not merely make the visible messages say the same thing.

## What this means for the proposed design

The proposal has a viable *abstract hiding condition*:

- one genuine candidate and multiple fakes;
- the genuine candidate is chosen from the attacker's perspective without observable bias;
- every fake and genuine signal has the same observable distribution;
- no stable coordinate, identifier, timing, ordering, or other correlation links the real candidate across executions;
- the attacker has no public efficient predicate that accepts only the genuine candidate.

However, this creates a verification dilemma. If the verifier is public, efficient, and accepts only the genuine candidate, the attacker can apply it too. If only a secret verifier can identify the genuine candidate, the scheme is no longer publicly verifiable in that simple form. A public-key signature needs a different carefully designed relationship between the hidden signing secret and public verification.

Also, **“the attacker must choose a fake every time” cannot be guaranteed** in a symmetric candidate game. With 16 indistinguishable candidates, an attacker who must choose one has a 1/16 chance of guessing the genuine one. Cryptographic goals are normally probabilistic bounds, not a guarantee that an attacker never gets lucky.

## Verdict

**The deception concept is possible as an abstract information-hiding mechanism, but not yet demonstrated as a cryptographic mechanism.**

The most important result is the stable-destination test: regenerating fake destinations each time does not help if the genuine destination remains linkable. Either the genuine destination must also be unlinkable across restarts, or the whole system must avoid exposing a reusable real identifier. Achieving that without importing an existing cryptographic mechanism—and while retaining public verification—is the central unresolved problem.

## Limits and next requirements

This experiment does not establish security, quantum resistance, or suitability for signatures. Before integrating it with the time-remnant dynamics, specify:

1. What exactly is public in one execution?
2. Does the genuine destination/key remain constant across executions?
3. What does a legitimate party know that an attacker does not?
4. How does a third party publicly verify a signature without receiving a test that identifies the real particle?
5. Can an attacker query many fresh executions, and can they correlate outputs, timing, ordering, or state distributions?

Only after those are specified should this be connected to the original particle model.
