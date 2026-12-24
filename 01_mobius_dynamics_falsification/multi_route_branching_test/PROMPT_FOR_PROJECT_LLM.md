# Prompt: Reproduce and audit the independent variable-offspring experiment

An independent sandbox prototype has been created to test two ideas:

1. Make the number of children depend on each particle's current state.
2. Compare starting with 1, 2, and 4 initial particles.

Read `multi_route_branching_report.md` and inspect `multiroute_branching_experiment.py`.

## Important scope

This prototype is an independent reconstruction from the documented design, not a direct run of this project's Stage 9H/9I source. Do not assume it matches the project's implementation. First compare the exact state variables, route function, logistic update, decay update, pruning condition, and operation order.

## Tasks

1. Reproduce the prototype's outputs exactly using its fixed seeds.
2. Compare its mathematical rules with the project's actual graph/branching/logistic implementation.
3. Record every discrepancy; do not silently change either model.
4. Verify explicit and multiplicity-preserving aggregated execution agree.
5. Verify variable offspring count is genuinely state-dependent.
6. Verify selective pruning occurs (not all particles survive and not all die).
7. Verify the starting-population experiments for K=1,2,4.
8. Reproduce the exact small-domain any-preimage tests.
9. Confirm the meet-in-the-middle attack is valid only because the prototype has independent particle lineages and a multiset-union output.
10. Do not claim the MITM result is a polynomial-time attack in a growing security parameter: the single-particle state universe is 128 in the exact audit, and pair precomputation is quadratic in that universe.

## Mathematical point to investigate

For independent lineages, the output factorizes:

`F_K(s1,...,sK) = F_1(s1) ⊎ ... ⊎ F_1(sK)`.

Determine whether the actual project rules contain genuine cross-particle interactions that invalidate this decomposition. Examples would include one particle changing another particle's velocity, route availability, decay state, reproduction, or survival. Merely sharing a graph does not count as interaction.

## Deliverables

- Reproduction log.
- Project-vs-sandbox rule comparison.
- Verified any-preimage results.
- Clarification of whether lineages are independent.
- Updated project status entry, clearly labeling these results as an independent prototype until reproduced in the project.

Do not introduce new mechanisms, noise, hashing, encryption, or further stages. Wait for the researcher to decide what to do next.
