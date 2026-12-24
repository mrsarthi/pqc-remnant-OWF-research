# Independent Audit: Time Remnant Deception Experiment 2

GPT's files in `handoff/deception_experiment_2/` were not modified. All independent code and raw results are saved under `handoff/gemini_audit/deception_experiment_2/`:
- Script: `handoff/gemini_audit/deception_experiment_2/src/audit_deception_2.py`
- Raw results: `handoff/gemini_audit/deception_experiment_2/data/results.json`

---

## 1. Signal Indistinguishability (`delta=0`)

- **Verified:** In `regenerated` mode with `delta=0`, genuine and fake candidates share the exact same conditional distribution (`dest ~ Unif(0..63)`, `noise ~ Unif({-1, 0, 1})`, `signal = (dest + noise) mod 64`).
- Reproduced accuracy over 10,000 executions (`seed = 20261219`): **`0.0617`** vs. random baseline **`0.0625` (`1/16`)**.
- **Caveat:** In `fixed_genuine` mode, `dest` is fixed at `7` in all 10,000 executions, which trivially distinguishes the genuine candidate across repeated runs even when `delta=0`—GPT's `signal_attack` and `leakage_attack` simply ignore destination recurrence.

---

## 2. Signal Leakage & Classifier Generalization

All reported numbers reproduced exactly:
- `delta=2` (regenerated): **`0.4511`** (`fixed_genuine`: `0.4607`)
- `delta=4` and `delta=8`: **`1.0`** (noise `{-1,0,1}` gives disjoint residual sets from `delta=4,8`)
- GPT classifier (`seed = 20261220`, 5k train / 5k test): threshold **`0.067`**, accuracy **`0.64`**.

**Independent generalization test (`seed = 99991`, 5k train / 5k test):**
- GPT's raw `visible_score(row) = signal - destination` (missing `mod 64` wrap-around): threshold `0.1346`, test accuracy **`0.6448`** (reproducible).
- Wrap-around-corrected `mod 64` residual: threshold `2.0034`, test accuracy **`0.3698`** (worse only because the naive mean threshold `2.0034` discards genuine `signal - dest == 2` cases; an optimal threshold of `0.5` would recover the `~64%` rate).

---

## 3. Public-Key Attack Audit

1. **Can the attacker construct each candidate `private_repr`?** Yes—in `run_experiment.py`, `private_repr = (dest*131 + signal*17 + i) % 65537` is computed **entirely from public fields** `(dest, signal, i)`.
2. **Is `public_key` realistic?** No—`public_key(x) = (37 * x + 11) % 65537` is an **affine bijection** over $\mathbb{Z}_{65537}$, trivially invertible in `O(1)` via $x = 37^{-1}(pk - 11) \bmod 65537$.
3. **Does it use only public info?** Yes.
4. **Is it simply enumerating 16 candidates?** Yes, in GPT's `verification_attack` (`O(K)`). Because `private_repr` is public-derived and `public_key` is affine, it also falls to `O(1)` algebraic inversion.
5. **What happens as `K` grows?**

| K (candidates) | Trials | Enum accuracy | Enum mean checks | Enum time (s) | O(1) algebraic inverse match | Inverse time (s) |
|---:|---:|---:|---:|---:|---:|---:|
| 16 | 200 | 1.000 | 8.185 | 0.00056 | 1.000 | 0.000084 |
| 64 | 200 | 1.000 | 32.105 | 0.00127 | 1.000 | 0.000051 |
| 256 | 200 | 0.980 | 120.51 | 0.00447 | 1.000 | 0.000116 |
| 1024 | 200 | 0.955 | 474.40 | 0.01646 | 1.000 | 0.000168 |
| 4096 | 200 | 0.850 | 1786.74 | 0.06903 | 1.000 | 0.000220 |

(Note: Enum accuracy drops below `1.0` at `K >= 256` due to accidental collisions of `private_repr` mod `65537`—returning the *first* matching fake candidate.)

---

## 4. Final Assessment

- **What genuinely works:** At `delta=0` in `regenerated` mode, fake and genuine observations are statistically indistinguishable (`6.17%` vs. `6.25%` baseline).
- **What fails:**
  - Any nonzero shift (`delta >= 2`) leaks immediately (`45%–100%`).
  - `fixed_genuine` leaks via destination recurrence across executions.
  - GPT's `public_key` control is an artificial `O(1)`-invertible affine map over public inputs, not a realistic cryptographic key-check.
- **Does public-key matching undermine fake particles?** Yes, if a public key is bound to candidate-specific data: any attacker with a registered public key simply turns the deception layer into an ordinary candidate-checking / preimage-search problem over the `K` candidates.
- **Is anything left to investigate without importing an existing crypto primitive?** No cryptographic hardness mechanism—only statistical hiding of a label among `K` independent decoy samples, which is already completely solved by choosing identical conditional distributions (`delta=0`, regenerated) and provides zero computational hardness by itself.
