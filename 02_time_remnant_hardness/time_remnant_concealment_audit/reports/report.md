# Time-remnant signal-concealment audit

## Scope

This experiment isolates the signal layer for six routes: one genuine original trajectory and five decoy trajectories. It does not modify or reproduce the old compact-population model.

## Results

- **Five signals for six known routes:** attacker success = 1.0000 (baseline 0.1667). The missing route identifies the genuine route.
- **Six-route ideal cover control:** attacker success = 0.1697 (baseline 0.1667). This is consistent with random guessing under identical observable distributions.

### Repeated observations with weak timing leakage

The table reports the success rate of an attacker who knows that genuine signals have a small positive timing shift (`delta_sigma`) relative to decoys. The genuine route remains fixed across observations in the first column; in the second condition the genuine route is independently rerandomized each round, and the attacker is scored on the final execution only.

| Timing shift (sigma) | Rounds | Fixed genuine route | Fresh route each round (last run) |
|---:|---:|---:|---:|
| 0.00 | 1 | 0.173 | 0.159 |
| 0.00 | 4 | 0.170 | 0.164 |
| 0.00 | 16 | 0.172 | 0.169 |
| 0.00 | 64 | 0.164 | 0.157 |
| 0.00 | 256 | 0.174 | 0.166 |
| 0.10 | 1 | 0.187 | 0.191 |
| 0.10 | 4 | 0.205 | 0.180 |
| 0.10 | 16 | 0.275 | 0.184 |
| 0.10 | 64 | 0.399 | 0.189 |
| 0.10 | 256 | 0.654 | 0.187 |
| 0.25 | 1 | 0.231 | 0.224 |
| 0.25 | 4 | 0.285 | 0.218 |
| 0.25 | 16 | 0.446 | 0.224 |
| 0.25 | 64 | 0.762 | 0.220 |
| 0.25 | 256 | 0.991 | 0.232 |
| 0.50 | 1 | 0.296 | 0.292 |
| 0.50 | 4 | 0.466 | 0.290 |
| 0.50 | 16 | 0.749 | 0.278 |
| 0.50 | 64 | 0.992 | 0.289 |
| 0.50 | 256 | 1.000 | 0.302 |
| 1.00 | 1 | 0.442 | 0.440 |
| 1.00 | 4 | 0.760 | 0.452 |
| 1.00 | 16 | 0.991 | 0.447 |
| 1.00 | 64 | 1.000 | 0.455 |
| 1.00 | 256 | 1.000 | 0.458 |

## Interpretation

1. With exactly five route signals and six known routes, concealment fails immediately if the attacker knows one route is the original: the silent route is exposed.
2. If all six routes generate observable signals with exactly identical distributions, the signals themselves do not identify the original in this idealized model. The empirical rate should sit near 1/6.
3. Small stable differences can accumulate across repeated observations when the genuine route remains fixed. Therefore matching only the average signal is not enough; timing, frequency, intensity, packet size, recurrence, and cross-run fingerprints must all be considered.
4. Freshly changing the genuine route prevents pooling evidence across runs for one fixed route, but does not remove leakage within each run.

## Critical limitation: the cover-signal requirement

Five remnants emitting one signal each across six known routes leaves one route silent. To hide which route is genuine, the observable layer needs six apparent route signals (or otherwise conceal route occupancy). This requires an extra cover signal, duplicate/relay signal, or ambient traffic. That is a necessary design requirement revealed by the test, not something this experiment has implemented in the remnant physics.

## Verdict

Signal concealment is possible in the ideal statistical model, but the model only works when all candidate routes are observationally balanced. The simplest five-signal/six-route design leaks the original route through absence. Repeated measurements amplify even weak stable differences. No cryptographic one-wayness or key-recovery hardness was tested.

## Reproduction

Run `python src/run_concealment_audit.py`. Fixed seed: `20261219`.
