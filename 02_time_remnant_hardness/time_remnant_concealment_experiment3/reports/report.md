# Time-Remnant Concealment Experiment 3 — Report

## Executive verdict

The six-signal concealment arrangement can hide the genuine route **in the idealized signal-only model**, but only if all six signals are exchangeable: the genuine-cover signal and the five remnant-route signals must have the same observable distribution, with no stable source linkage.

Several ordinary side channels defeat it:

- Five signals for six known routes exposes the missing route.
- A small persistent statistical difference becomes easy to detect after repeated observations.
- A stable emitter identity or fingerprint reveals which two signals came from the same remnant. Given the design rule that one remnant creates the cover signal, this narrows the genuine route to that pair.
- If route geometry and the destination are directly observable, the unique route to the destination identifies the original regardless of signal concealment.

This is an audit of the signal layer, not a cryptographic-security result.

## Model

There are six candidate routes. The original speedster follows one hidden genuine route and emits no signal visible to the attacker. Five remnants emit signals on their five decoy routes. One of those remnants additionally emits a cover signal on the genuine route. Thus the attacker should observe six signals for six routes.

For repeated-observation tests, the genuine route stays fixed within a trial while fresh signals are generated on every observation. The hidden route is randomized between trials.

## Results

### A. Five signals for six routes

- Trials: 10,000.
- Attacker: identify the only route without a signal.
- Success: **100%**.

Conclusion: A missing signal is a direct leak. The cover signal is necessary if the attacker knows the six-route structure and expects exactly five remnants.

### B. Six exchangeable signals

- Trials: 10,000.
- Six signals: independent samples from the same `Normal(0,1)` distribution for all six observable features.
- Attacker: signal-only randomized selection.
- Measured success: **16.30%**.
- Random baseline: **16.67%**.
- 95% Wilson interval: **15.59%–17.04%**.

Conclusion: The result is consistent with random guessing. This is expected from exact exchangeability: if the six hypotheses have identical observable distributions, signals carry no information about the genuine index. This is an ideal control, not evidence the remnant system can realize that property.

### C. Repeated observations with a subtle persistent signal difference

The genuine-route signal has a known one-feature distribution `Normal(delta,1)`; the five decoy signals have `Normal(0,1)`. Every observation is fresh, but the same genuine route remains fixed during a trial. The attacker knows the model and accumulates likelihood scores. Each `delta` uses 400 trials.

Measured identification accuracy:

| Mean shift `delta` | 1 observation | 10 | 100 | 1,000 | 10,000 |
|---:|---:|---:|---:|---:|---:|
| 0.00 | 18.75% | 18.75% | 16.0% | 17.25% | 15.75% |
| 0.05 | 18.0% | 19.0% | 27.75% | 62.75% | 100% |
| 0.10 | 18.5% | 26.0% | 48.75% | 96.5% | 100% |
| 0.25 | 19.75% | 38.75% | 88.25% | 100% | 100% |
| 0.50 | 27.0% | 64.0% | 100% | 100% | 100% |

For `delta=0`, the results remain around the 1-in-6 baseline. Even a small persistent difference is amplified by repeated observations. For example, a shift of only 0.05 standard deviations reached 100% in this finite 400-trial model after 10,000 observations.

Conclusion: Fresh noise alone does not fix a persistent distributional mismatch. The distributions themselves must match, not merely the individual signal samples.

### D. Stable source identity

One remnant produces both its ordinary decoy-route signal and the cover signal on the genuine route. If the same persistent source ID is visible on both, the attacker identifies the duplicated pair and guesses which member is the cover.

| Information visible | Measured success | Expected baseline |
|---|---:|---:|
| Persistent source IDs visible | 50.18% | 50% (within duplicated pair) |
| IDs anonymized, no stable fingerprint | 16.86% | 16.67% (all six routes) |

Conclusion: Explicit source IDs expose a linkage. Removing the ID helps only when the signals also lack a stable fingerprint that reveals the same source.

### E. Stable source fingerprints without explicit IDs

Each of five remnant emitters has a persistent 8-dimensional fingerprint. One emitter produces two route signals (its own route plus the cover route). The attacker uses nearest-pair clustering and guesses which member of the pair is the cover. Each noise level uses 5,000 trials.

| Per-signal fingerprint noise SD | Measured identification accuracy |
|---:|---:|
| 0.05 | 50.78% |
| 0.20 | 49.42% |
| 0.50 | 43.58% |
| 1.00 | 25.98% |
| 2.00 | 17.98% |

Conclusion: Anonymizing an explicit identifier is insufficient if source-specific signal characteristics remain stable enough to link emissions.

### F. Public route geometry

- Trials: 10,000.
- Attacker: sees the route geometry and knows the destination; exactly one route reaches it.
- Success: **100%**.

Conclusion: Signal concealment alone cannot hide the original if the attacker can directly observe the trajectories and determine which reaches the destination. For concealment to help, the attacker's view must genuinely be limited to the signal channel or the route geometry itself must not reveal the answer.

## What this demonstrates

1. The cover signal solves the simple missing-route leak in this model.
2. Ideal statistical concealment is possible when all six observable signal distributions are exactly exchangeable.
3. Repeated observations expose small persistent statistical differences.
4. Stable source identity and source fingerprints can reveal the cover relationship.
5. Publicly visible route geometry can defeat signal concealment independently of signal quality.

## What this does not demonstrate

- It does not show that the actual time-remnant particle dynamics can emit statistically identical signals.
- It does not prove computational indistinguishability.
- It does not show that a real attacker would be limited to these tested classifiers.
- It does not establish one-wayness, signature security, or post-quantum security.
- It does not model active adversarial interference, signal injection, replay, or physical tracking beyond the explicit geometry control.

## Recommended next step

Do not change particle dynamics yet. Instrument the intended remnant implementation's actual observable outputs and compare the genuine-route cover signal against the five decoy-route signals across fresh executions. Test timing, intensity, frequency, duration, source linkage, metadata and any route/coordinate information available to the attacker. The key question is whether the real mechanism can produce exchangeable observations without artificial assumptions.
