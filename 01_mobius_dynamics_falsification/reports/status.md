# Experiment Status Ledger

| Date | Experiment | Result | Classification | Data/report |
|---|---|---|---|---|
| 2026-12-14 | Version 0 Möbius dynamics | Period 24; affine relative motion | DEAD/BROKEN | `data/baseline.json`, `version0.md` |
| 2026-12-14 | Version 1 observations | Full reversible; partial observations ambiguous | INFORMATIONALLY AMBIGUOUS | `data/version1.json`, `version1.md` |
| 2026-12-14 | Version 1.1 collision inversion | Analytical preimage succeeded for N=2..100 | BROKEN | `data/version1_attack.json`, `version1_1.md` |
| 2026-12-14 | Version 1.2 generalized velocities | All tested cases passed; cumulative modular structure | ANALYTICALLY INVERTIBLE / AMBIGUOUS | `data/generalized.json`, `version1_2.md` |
| 2026-12-14 | Framework benchmarks | Any-preimage baseline success 20/20 | BROKEN | `framework.md` |
| 2026-12-14 | Stage 3 velocity campaign | Scheduled families cumulative; state-dependent maps finite | BROKEN/AMBIGUOUS | `data/velocity_campaign.json`, `stage3_velocity.md` |
| 2026-12-14 | Stage 4 decay campaign | Public monotone decay invertible | BROKEN/AMBIGUOUS | `data/decay_campaign.json`, `stage4_decay.md` |
| 2026-12-14 | Stage 5 combined campaign | No hard inverse evidence | AMBIGUOUS/UNRESOLVED | `data/combined_campaign.json`, `stage5_combined.md` |
| 2026-12-14 | Stage 6 interactions | Reversible transforms or information loss | NO HARDNESS EVIDENCE | `data/interaction_campaign.json`, `stage6_interactions.md` |
| 2026-12-14 | Stage 6.1 scaling audit | Merge metadata separates reversibility from loss | BROKEN/INFORMATION LOSS | `data/interaction_audit.json`, `stage6_1_audit.md` |
| 2026-12-14 | Stage 7 alternative spaces | Torus, graph, skew, coupled maps finite/reducible | BROKEN/AMBIGUOUS | `data/alternative_spaces.json`, `stage7_spaces.md` |
| 2026-12-14 | Stage 8A specification | Coupled F5 polynomial example reduces to a univariate quadratic | SPECIFICATION ONLY; NOT IMPLEMENTED | `stage8a_specification.md` |
| 2026-12-14 | Stage 8A initial implementation | Exact Fq controls and coupled/generic maps; any-preimage search succeeds on small instances | NO HARDNESS EVIDENCE | `data/stage8a.json`, `stage8a_specification.md` |
| 2026-12-14 | Stage 8A MQ branch | Paused by researcher before larger solver suite | PAUSED | `stage8a_specification.md` |
| 2026-12-14 | Stage 9 branching baseline | Minimal explicit tree implemented; compact representation deferred | IN PROGRESS | `stage9_branching_baseline.md` |
| 2026-12-14 | Stage 9 explicit-tree run | k=2,T=8 generated 512 leaves/1,020 nodes; >99.6% duplicate physical states; high-k runs budget-skipped | BASELINE MEASURED | `data/branching_baseline.json`, `stage9_branching_baseline.md` |
| 2026-12-14 | Stage 9B state-diverse branching | Child-index-free physical transformations plus metadata control and pruning controls | IN PROGRESS | `data/branching_diverse.json`, `stage9b_state_diverse.md` |
| 2026-12-14 | Stage 9B initial run | Position/velocity rule reached 248 states from 512 histories; other rules merged more heavily | MEASURED; NO HARDNESS CLAIM | `data/branching_diverse.json`, `stage9b_state_diverse.md` |
| 2026-12-14 | Stage 9C aggregation | Exact state-to-history-count aggregation implemented for position/velocity rule | IN PROGRESS | `data/branching_aggregate.json`, `stage9c_aggregation.md` |
| 2026-12-14 | Stage 9C initial scaling | T=12: 8,192 histories compressed to 2,010 Möbius states and 1,908 cycle-control states | MEASURED; NO HARDNESS CLAIM | `data/branching_aggregate.json`, `stage9c_aggregation.md` |
| 2026-12-14 | Stage 9D compact output | Lambda-scaled sampled inputs, exact aggregation, compact arithmetic outputs, and small output distributions | IN PROGRESS | `data/branching_compact.json`, `stage9d_compact_output.md` |
| 2026-12-14 | Stage 9D initial run | lambda=2..6 sampled runs had raw histories equal to unique final states; compact outputs remain lossy summaries | MEASURED; NO HARDNESS CLAIM | `data/branching_compact.json`, `stage9d_compact_output.md` |
| 2026-12-14 | Stage 9E compression | Count and velocity sums close under exact recurrences; position/orientation statistics require growing distributions | MEASURED; NO HARDNESS CLAIM | `data/branching_compression.json`, `stage9e_compression.md` |
| 2026-12-14 | Stage 9F controlled noise | Public bounded-noise layer and approximate-preimage verification implemented over unchanged outputs | IN PROGRESS | `data/branching_noise.json`, `stage9f_noise.md` |
| 2026-12-14 | Stage 9F initial run | N=4,T=4, 50 trials/output/bound; any-approximate-preimage success 1.0; original recovery 0.0 | INFORMATIONALLY AMBIGUOUS; NO HARDNESS CLAIM | `data/branching_noise.json`, `stage9f_noise.md` |
| 2026-12-14 | Stage 9F.1 audit | Pruning inactive; all 64 inputs share each tested noiseless output; original-state metric representation bug identified | AUDIT CORRECTION REQUIRED | `data/branching_noise_audit.json`, `stage9f1_noise_audit.md` |
| 2026-12-14 | Stage 9F.2 corrected branch-and-prune | Canonical encoding, active decay threshold, multiplicity-preserving aggregation, exhaustive noiseless sweep | MEASURED; NO NOISE YET | `data/branch_prune_corrected.json`, `stage9f2_corrected.md` |
| 2026-12-14 | Stage 9H route branching | Möbius/cycle all-route graphs, edge-cost decay, active pruning, explicit and aggregate execution | IN PROGRESS | `data/route_branching.json`, `stage9h_route_branching.md` |
| 2026-12-15 | Project context and source organization | Authoritative v2 source, independent prototypes, and clean-room audit mapped into `experiments/`; originals preserved | ORGANIZED; NEXT TASK READY | `current_context.md`, `experiments/README.md` |

## Standing conclusion

No experiment has produced supporting evidence for computational hardness, one-wayness, or post-quantum security. This is not a proof that all future variations are weak.
