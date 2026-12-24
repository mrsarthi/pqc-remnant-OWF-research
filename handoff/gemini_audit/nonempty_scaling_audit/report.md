# Non-Empty Scaling & History-Uniqueness Red-Team Audit

## Executive Verdict

**Severe many-to-one collapse persists even after removing all empty outputs.**

When restricted strictly to surviving (non-empty) populations and scaled up to `9,216` ordered inputs (`4,656` canonical unordered pairs at `N=3, Q=15, T=2`), only `131` distinct non-empty outputs exist. The average canonical non-empty output still has `12.4` to `34.0` valid preimages, and random guessing finds a valid preimage in a **median of 11–41 forward evaluations**—far below exhaustive search.

---

## Experiments 1, 2 & 4: Non-Empty Output Analysis, Scaling & Attack Comparison

Random-guess attack samples uniformly from all canonical unordered inputs (`n(n+1)/2`) against non-empty challenge targets (`500` trials, `seed = 20261219`). Theoretical expected cost: $\frac{|\mathcal{X}_{\text{canon}}|}{|\mathcal{X}_{\text{ne}}|} \cdot |\mathcal{Y}_{\text{ne}}|$.

| N | Q | T | Ordered | Canonical | Non-empty canon | Distinct NE outputs | Mean NE preimages (canon) | RG predicted mean | RG measured mean | RG median | RG p90 | RG p99 | Exhaustive mean checks |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 | 7 | 2 | 1,024 | 528 | 224 (42.4%) | 18 | 12.44 | 42.43 | 40.04 | 17 | 75 | 455 | 205.1 |
| 2 | 7 | 3 | 1,024 | 528 | 102 (19.3%) | 3 | 34.00 | 15.53 | 15.43 | 11 | 35 | 66 | 264.3 |
| 3 | 7 | 2 | 2,304 | 1,176 | 596 (50.7%) | 46 | 12.96 | 90.77 | 100.37 | 19 | 115 | 1,458 | 269.5 |
| 4 | 7 | 2 | 4,096 | 2,080 | 990 (47.6%) | 70 | 14.14 | 147.07 | 145.45 | 25 | 172 | 2,347 | 473.6 |
| 2 | 15 | 2 | 4,096 | 2,080 | 970 (46.6%) | 52 | 18.65 | 111.51 | 105.24 | 26 | 158 | 1,652 | 726.0 |
| 3 | 15 | 2 | 9,216 | 4,656 | 2,440 (52.4%) | 131 | 18.63 | 249.97 | 221.03 | 41 | 266 | 3,283 | 1,306.7 |

### Key findings
- **Increasing `N` and `Q` does not stop collapse:** Going from `(N=2, Q=7)` to `(N=3, Q=15)` grows the canonical input space **8.8×** (`528 → 4,656`), while mean non-empty preimage multiplicity **increases** (`12.44 → 18.63`).
- **Increasing `T` accelerates collapse:** At `(N=2, Q=7)`, moving `T=2 → 3` shrinks distinct non-empty outputs from `18 → 3` (all 3 with exactly `34` canonical preimages each).
- **Random guessing beats canonical exhaustive search on every config:** Mean random-guess cost is `4.1×–17.1×` lower than exhaustive search; median cost is `11–41` evaluations.

---

## Experiment 3: Genuine History Uniqueness (Ancestry Instrumentation)

Using an external read-only wrapper around `model.pair_children` and `model.single_particle_children` (`500` random initial pairs per config, `seed = 20261219`):

| N | Q | T | Final particles | Unique final states | Colliding state instances | Distinct histories collapsed | Collision rate |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 | 7 | 2 | 285 | 285 | 0 | 0 | 0.0% |
| 3 | 7 | 2 | 293 | 293 | 0 | 0 | 0.0% |
| 4 | 15 | 3 | 247 | 247 | 0 | 0 | 0.0% |

**Why zero intra-run collisions occurred:** Across these small, decaying 2-particle runs, at most ~0.5–0.6 particles survive per trial on average, so particles almost never share the exact same final `(u, s, z, d)` within a single run. Multiplicity aggregation only preserves **count**, not identity—so if two histories *did* collide in a larger run, their identities would be erased. And across *different* initial pairs, massive output collapse (12–34 canonical preimages per non-empty output) means the final population does **not** identify the original initial state or history.

---

## Central Question Answer

**No.** Even when restricted strictly to genuinely surviving (non-empty) populations and scaled up in `N` and `Q`, the original time-remnant construction **does not retain meaningful cryptographic uncertainty**. Its any-preimage cost scales with the tiny number of distinct surviving outputs (`|\mathcal{Y}_{\text{ne}}|`), not with the initial population space.

## Reproduction

```powershell
python handoff\gemini_audit\nonempty_scaling_audit\src\run_nonempty_audit.py
```

Raw output: `handoff/gemini_audit/nonempty_scaling_audit/data/results.json`.
