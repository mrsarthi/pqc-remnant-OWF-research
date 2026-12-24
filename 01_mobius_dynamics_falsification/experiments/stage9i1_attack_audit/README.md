# Stage 9I.1 — Independent Attack Audit Package

This package contains a reproducible clean-room reconstruction and cryptanalytic audit of the documented Stage 9I v2 logistic branching model.

**Important scope limitation:** this package does not execute or verify the user's Windows project. It reconstructs the model specified in the prior independent prototype. Its main meet-in-the-middle attack applies only if particles evolve independently and the final population/output is the multiset union or additive combination of per-particle descendant outputs. The project LLM must verify that precondition against the actual Stage 9I source.

## Contents

- `stage9i1_attack_audit.py` — self-contained Python 3.10+ implementation and attack campaign; standard library only.
- `stage9i1_attack_results.json` — full machine-readable results.
- `stage9i1_attack_summary.csv` — summary table of sampled-target attacks.
- `stage9i1_attack_report.md` — mathematical analysis and results.
- `STAGE9I1_HANDOFF.md` — concise context and instructions for the project LLM.
- `STATUS_LEDGER_APPEND.md` — suggested status-ledger entry.

## Run

```bash
python stage9i1_attack_audit.py
```

The script regenerates the JSON, CSV and Markdown report in the same directory.

## Main finding

The reproduced two-particle model is separable:

```text
F({s1,s2}) = F1(s1) multiset-union F1(s2)
```

Therefore a meet-in-the-middle attacker can precompute one-particle outputs and search for a complementary second output. For the tested setting, the per-particle domain contains 6,168 states, while the ordered pair domain contains 38,044,224 inputs. The attack scans at most 6,168 first components per target after precomputation and successfully reconstructed valid preimages for all sampled larger-instance targets and all distinct outputs in the exhaustive small-domain audit.

This is a square-root reduction in the pair-domain size, **not** a polynomial-time inversion algorithm in the input bit length. It does not prove asymptotic breakage or security. It does identify a structural attack that must be accounted for.
