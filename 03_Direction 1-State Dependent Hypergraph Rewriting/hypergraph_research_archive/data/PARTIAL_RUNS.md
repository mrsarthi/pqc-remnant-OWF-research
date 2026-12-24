# Partial, externally interrupted, and incomplete runs

An outer execution interruption is different from a solver's own time limit. Only rows actually written to a CSV/JSON are considered completed results.

| Artifact / experiment | Recorded result | Interpretation / limitation |
|---|---|---|
| `planted_5in10_rewrite_results.csv` | 11 completed rows | Earlier batch stopped by outer timeout; partial dataset. |
| `locked_predicate_comparison.csv` | n=40 and n=60 rows for K=10 | Planned further sizes/K=12 comparisons did not complete. |
| `milp_attack_n256_external_timeout.json` | Metadata only | Outer process ended before solver result; not a solver timeout. |
| `milp_6in12_n84_60s_external_timeout.json` | Metadata only | Outer process ended before solver result; not a solver timeout. |
| `5in10_uniqueness_audit.csv` | n=40 and n=60 alternatives found; n=80/n=100 hit 10s solver limits | No uniqueness or hardness conclusion. |
| `6in12_uniqueness_audit.csv` | Small partial audit | n=72 attempt hit a 10s solver limit; no uniqueness conclusion. |
| `uniform_regular_6in12_L5_milp_larger.csv` | n=96 (two seeds) and n=120 (one seed) rows from earlier stricter conditioning | No incumbent within 8s for recorded n=96 and n=120; one separate n=96 run is handled in `...milp_30s.csv`. The generator additionally rejected repeated scopes, so this is not the final canonical sampler. |
| `uniform_regular_6in12_L5_milp_30s.csv` | n=96 solved; batch then externally interrupted during n=108 | n=96 result is valid; n=108 has no recorded solver outcome from this batch. Earlier stricter sampler. |
| `uniform_regular_6in12_L5_simple_sampler_larger_milp.csv` | n=108 and n=120 each hit their own 10s HiGHS limit; n=132 batch externally interrupted before output | n=108/n=120 are solver timeouts with no incumbent; n=132 is not a result. This is the final simple-incidence sampler. |
| `uniform_regular_6in12_L5_saved_milp_retries.csv` | n=108 saved instance, 30s limit, no incumbent | Completed solver timeout. A combined retry command was externally interrupted during n=120. |
| `uniform_regular_6in12_L5_saved_milp_retry_n120.csv` | n=120 saved instance, 20s limit, no incumbent | Completed solver timeout. |

Do not treat missing rows as failed instances, solver timeouts, or evidence of hardness. Use `RESEARCH_LOG.md` and each summary JSON for the exact interpretation.
