# Independent Cryptographic Red-Team Audit — Full Population Model

## Executive Verdict

**BROKEN / CATASTROPHIC MANY-TO-ONE COLLAPSE.**

The full population model (`handoff/gpt_experiment/population_audit/model_source.py`) is **completely broken** as a one-way function under any-preimage inversion. Its exact implementation is mathematically consistent (explicit and aggregate simulators match 100%), but the dynamics collapse the vast majority of initial populations to the **empty output** or a tiny set of final multisets. Increasing the branching depth `T` makes inversion **easier**, not harder.

All independent code and raw data are saved under `handoff/gemini_audit/`:
- Script: `handoff/gemini_audit/src/redteam_audit.py`
- Raw JSON: `handoff/gemini_audit/data/redteam_results.json`
- Report: `handoff/gemini_audit/report.md`

---

## 1. Verification of GPT's Implementation

- **Explicit vs. aggregate agreement:** Confirmed exact (`100%`) across all canonical unordered pairs for all three GPT configurations (`528/528` for `N=2, Q=7, T=2`; `528/528` for `N=2, Q=7, T=3`; `1,176/1,176` for `N=3, Q=7, T=2`).
- **Preimage count sum:** Confirmed that the sum of preimage counts equals the exact total number of ordered initial inputs (`1,024`, `1,024`, `2,304`).
- **Structural defect in `single_particle_children`:** The formula `b = min(2, (2 * z) // (Q + 1))` can only output `0` or `1` for `z in [0, Q]`, because `2z <= 2Q < 2(Q+1)`. Single particles can never produce 2 children; growth relies solely on `pair_children`.
- **Canonical ordering symmetry:** `explicit_step` sorts each position group by `(u, s, z, d)`, so `(a, b)` and `(b, a)` produce identical outputs. Any attacker can cut the search space roughly in half immediately (`n^2 -> n(n+1)/2`).

---

## 2. Random-Guess Attack & Output Collapse

For a uniformly random challenge input $x$, the probability of sampling a target output $y$ is $P(y) = |f^{-1}(y)| / |\mathcal{X}|$. The expected number of independent random guesses (with replacement) to hit any valid preimage of $y$ is $1/P(y)$. Averaged over all challenges, the unconditional expected cost is:

$$\mathbb{E}[\text{guesses}] = \sum_{y \in \mathcal{Y}} P(y) \cdot \frac{1}{P(y)} = |\mathcal{Y}|$$

the exact number of distinct outputs.

Measured over 500 random trials (`seed = 20261219`):

| N | Q | T | Ordered inputs | Distinct outputs ($\mathbb{E}$ guesses) | Empty output % | Measured mean | Measured median | p95 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 | 7 | 2 | 1,024 | 19 | 57.8% | 21.752 | 2 | 63 |
| 2 | 7 | 3 | 1,024 | 4 | 81.25% | 4.256 | 1 | 16 |
| 3 | 7 | 2 | 2,304 | 47 | 49.3% | 65.672 | 4 | 128 |

Because 49%–81% of all inputs collapse to the **empty output**, the **median** random-guess attack succeeds in **1 to 4 guesses**.

---

## 3. Scaling Results (Increasing `T` and `N`)

| N | Q | T | Ordered | Canonical | Distinct outputs | Empty output % | Midpoint states | Mean guesses | Median guesses | Avg forward (s) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 | 7 | 4 | 1,024 | 528 | 3 | 87.5% | 19 | 2.982 | 1 | 1.32e-5 |
| 2 | 7 | 6 | 1,024 | 528 | 3 | 87.5% | 4 | 2.982 | 1 | 1.57e-5 |
| 3 | 7 | 3 | 2,304 | 1,176 | 10 | 75.7% | 129 | 5.566 | 1 | 1.41e-5 |
| 4 | 7 | 2 | 4,096 | 2,080 | 71 | 52.5% | 246 | 68.192 | 3 | 1.11e-5 |

Increasing `T` from 2 to 6 at `N=2, Q=7` **reduces** distinct outputs from `19` down to `3` and drives empty-output collapse to `87.5%`. Forward cost grows only linearly in `T` (microseconds), while the initial secret space remains untouched.

---

## 4. Conceptual Questions

1. **Does branching increase the attacker's uncertainty?** No. Uncertainty is strictly bounded by the initial population space (`(2N(Q+1))^2`). Branching is deterministic and adds zero secret entropy.
2. **Does multiplicity preservation help security?** No. Multiplicity is only a state-count bookkeeping property that enables compact aggregate simulation.
3. **Does the many-to-one output give the attacker more valid preimages?** Yes. With 49%–87.5% of inputs mapping to the empty output, random guessing hits a valid preimage almost immediately.
4. **Is there any mathematical reason finding ANY valid preimage must be expensive?** No. There is no hard-problem reduction, no trapdoor, and severe output collapse.
5. **What is the best known attack?** Random-guess forward search (median 1–4 guesses on all tested configs) for typical targets, and canonical symmetry-reduced exhaustive search ($n(n+1)/2$) for worst-case rare targets.

---

## 5. Categorized Findings

- **Confirmed vulnerabilities:** Catastrophic many-to-one collapse (49%–87.5% empty outputs); permutation symmetry cutting input space by 2×; `single_particle_children` branching capped at `<= 1`; bounded decay killing trajectories as `T` grows.
- **Experimentally demonstrated attacks:** Random-guess any-preimage attack (500 trials/config); canonical symmetry-reduced exhaustive search; exact midpoint state aggregation.
- **Tested attacks that failed:** None (the random-guess and canonical exhaustive attacks succeeded in 100% of trials).
- **Plausible but untested attacks:** Exact reverse-pairing search over sparse surviving multisets; algebraic/SAT encoding of the fixed-point logistic transitions for rare non-empty outputs.
- **Unproven security assumptions:** Every cryptographic claim—no hardness assumption, no reduction, and no asymptotic security parameter scaling.

---

## Reproduction

```powershell
python handoff\gemini_audit\src\redteam_audit.py
```

Outputs are written to `handoff/gemini_audit/data/redteam_results.json`.
