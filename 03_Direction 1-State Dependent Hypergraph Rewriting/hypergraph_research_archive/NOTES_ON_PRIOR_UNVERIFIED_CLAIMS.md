# Audit notes on earlier conversational statements

This file preserves the distinction between what was said in earlier discussion and what the current archive has validated.

- Earlier discussion said a toy A/B/C experiment had been run and gave collision-entropy values and approximate slopes. No persistent source code, parameters file, or raw log accompanied that conversational report.
- The current archive independently reimplements the exact equations recorded in that report and exhaustively reproduces the reported collision-entropy numbers and slopes for `n=10..20`.
- One earlier statistic was incorrect: it described the maximum A preimage multiplicity at `n=20` as 274. Exhaustive replication gives 331. The value 274 occurs at `n=18`.
- The earlier reports did not constitute an inversion attack benchmark. In this archive we do not describe collision entropy as inversion hardness.
- Several earlier replies used phrases such as “hidden topology history” or “global feedback” as possible directions. Those were hypotheses, not tested results. They are recorded as such in `RESEARCH_LOG.md`.
- The initial introductory rewrite example was illustrative only; it was not a specified formal DPO rule and was not executed as an experiment.
- The causal graph papers were checked against their arXiv records during preparation of this archive; their claims are limited to the results described in `LITERATURE.md`.


## Additional correction (2026-12-21)
The previously stated comparison `5.586 < L=6 < 11.00` is withdrawn. The lower-case thresholds are for the truncated-Poisson degree ensemble, while the fixed regular ensemble has separate thresholds `L_s=6`, `L_l=12` for balanced 6-in-12. Our sampler has fixed variable degree 6. Refer to `PLANTED_LOCKED_CSP_FINDINGS.md` and `LITERATURE.md` for the corrected interpretation.
