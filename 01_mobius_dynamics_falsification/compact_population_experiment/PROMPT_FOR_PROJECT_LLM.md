# Prompt for the project LLM

I just ran an independent sandbox experiment on the idea of starting with an
astronomically large particle population but representing it compactly as
state -> multiplicity.

Please review these files and reproduce the same idea inside the project:

- compact_population_report.md
- compact_population_results.json
- scaling_results.csv
- state_space_growth.csv

Your task:
1. Implement a compact population representation for the current branching/pruning model.
2. First prove exact equivalence against explicit particles on small cases.
3. Measure:
   - number of distinct states,
   - total population,
   - memory usage,
   - evolution time,
   - whether compact simulation stays exact.
4. Do NOT claim cryptographic security.
5. Then identify where the representation becomes non-compact.
6. Do not add particle-particle interaction yet; that is the next separate experiment.

The important research question is:
Can an enormous particle population remain compact while the dynamics themselves
avoid becoming trivially reversible?
