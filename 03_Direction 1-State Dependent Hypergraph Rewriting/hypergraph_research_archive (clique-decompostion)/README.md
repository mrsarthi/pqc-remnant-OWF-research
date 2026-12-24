# Hypergraph / causal rewriting research archive

**Current status:** no new cryptographic primitive has been found. The first state-dependent-topology toy model failed. The planted locked-CSP benchmarks are useful prior-art diagnostics but do not establish a new foundation. A major literature finding is that string rewriting already supports **conditional complete weak one-way functions** (STAF/PTF/TMSF) if one-way functions exist; these are universal-computation / completeness constructions, not practical independent candidates. Fixed hyperedge-replacement grammars can also have NP-complete worst-case parsing, but average-case hardness on their own generated outputs has not been established. The semantic Hamiltonian-path reduction distribution tested here is easy under independent random binary word-pairs: L=1 is exactly Euler trail, and a simple insertion heuristic succeeded 150/150 for L=2..4 through n=1024. This rejects that diagnostic distribution only. The useful open target remains a natural, fixed, efficiently samplable hypergraph rewrite family with hard any-preimage search on its own output distribution. A narrower possibility is a non-ambiguous HRG: it has a known quadratic-time uniform sampler, but the intersection with difficult parsing and average-case inverse hardness is still unidentified; uniqueness also raises a UP-like witness issue.

This archive records the mathematical exploration from the introduction of hypergraph rewriting through the planted-CSP tests. It preserves failed models and explicitly distinguishes proven statements, literature predictions, finite experiments, and speculation.

## Setup and baseline reproduction

Python 3.10+ and NumPy are needed for the basic model and tests. Install optional SciPy for MILP experiments with `python -m pip install -r requirements-milp.txt`. A C++20 compiler is required for exact GF(2)-filtered finite solution counts.

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python code/run_experiments.py
```

The original A/B/C runner exhaustively enumerates `2^n` inputs for `n=10..20`, with `T=n` rounds, and checks the augmented one-step transition for `n=1..9`.

## Reproduce the planted regular 6-in-12 benchmark

The current best-specified sampler is `code/planted_regular_k_in_2k.py`. It uses the configuration model with rejection on repeated variable/constraint incidences. For each planted colour class it samples a labelled simple `(L,q)`-biregular incidence graph uniformly, pairs the two sides' factor nodes, and relabels all vertices. Repeated scopes on different labelled constraints are allowed. This is a sampler for a known regular planted locked-CSP family, not a new rewrite primitive.

Run a fresh degree-5 regular 6-in-12 MILP benchmark (requires SciPy):

```bash
python code/planted_regular_k_in_2k.py --K 12 --degree 5 --sizes 36,48,60,72,84,96 --trials 1 --seed-base 2026127000 --time-limit 10 --output data/reproduced_L5_6in12.csv
```

The recorded runs are in `data/uniform_regular_6in12_L5_simple_sampler_milp.csv` and `data/uniform_regular_6in12_L5_simple_sampler_larger_milp.csv`. Saved-instance retries are recorded separately. Solver timeouts are not proofs.

Exact finite solution counts for the saved small instances can be reproduced with (requires `g++` or `clang++` with C++20):

```bash
python code/exact_count_uniform_regular.py --n 24 --K 12 --degree 5 --seed 2026127240 --output data/reproduced_exact_n24.json
python code/exact_count_uniform_regular.py --n 36 --K 12 --degree 5 --seed 2026127360 --output data/reproduced_exact_n36.json
python code/exact_count_uniform_regular.py --n 48 --K 12 --degree 5 --seed 2026127480 --output data/reproduced_exact_n48.json
```

The exact counter enumerates the full GF(2) affine solution space and checks every original integer constraint. It produces exact counts for each recorded finite instance only.

## Older experiments

- `code/model.py`, `code/run_experiments.py`: original fixed/dynamic/hidden-topology A/B/C toy model.
- `code/planted_2in4.py`, `code/planted_balanced_k2k.py`, `code/locked_exact_cover.py`: earlier planted-CSP samplers.
- `code/switch_chain_diagnostics.py`: checks the decay of a simple 4-cycle statistic under the earlier cyclic-start switch chain; does not prove mixing.
- `code/milp_attack.py`, `code/milp_balanced_k2k.py`, `code/retry_saved_milp.py`: solver attacks and saved-instance retries.
- `code/gf2_attack.py`, `code/exact_gf2_count_cpp.cpp`: GF(2) reductions and exhaustive finite-instance solution counts.

## Key documents

- `RESEARCH_LOG.md` — chronological record, including corrections.
- `PLANTED_LOCKED_CSP_FINDINGS.md` — planted locked-CSP analysis and status.
- `REWRITING_OWF_PRIOR_ART.md` — decisive prior-art findings on STAF/PTF/TMSF, fixed HRG parsing, generation, the unambiguous-HRG gap, and discarded Hamiltonian planting route.
- `CURRENT_RESEARCH_STATUS.md` — short latest status and next admissible research step.
- `data/HRG_WORD_ADJACENCY_RESULTS.md` — targeted attack of the Hamiltonian-path reduction's word-adjacency problem. Includes the original 160 trials and 30 larger-size trials through n=1024.
- `CURRENT_RESEARCH_STATUS.md` — short latest status and next admissible research step.
- `LEARNING_SYLLABUS.md` — study topics.
- `CLAIMS_AND_EVIDENCE.md` — evidence ledger.
- `RESEARCH_POLICY.md` — experiment selection and stopping rules.
- `EXPERIMENT_SPEC.md` — original A/B/C equations.
- `LITERATURE.md` — references and applicability limitations.
- `data/PARTIAL_RUNS.md` — incomplete and externally interrupted work.
- `data/` — all recorded CSVs, JSON summaries, and stored finite instances, including the HRG word-adjacency attack runs.
- `SHA256SUMS.txt` — regenerated integrity hashes.

## Interpretation rules

- Worst-case NP-/PSPACE-hardness does not establish average-case cryptographic one-wayness.
- STAF/PTF/TMSF are conditional complete weak OWFs if OWFs exist; do not treat them as an independent hardness assumption or practical new primitive.
- A fixed HRG having NP-complete parsing does not establish hardness for graphs sampled by a particular HRG generator. Non-ambiguous HRGs are uniformly samplable in O(n^2), but the known efficient parser applies only to a subclass; the desired hardness/sampling intersection remains open in this audit.
- A solver timeout is not a proof of hardness, uniqueness, or infeasibility.
- Collision entropy and raw solution counts are not inversion-time measurements.
- The attacker may output any satisfying assignment, not necessarily the planted one.
- The 2011 quiet-planting paper explicitly discusses hard planted locked CSPs as possible one-way-function sources. This family is established prior art.
- The paper gives separate regular and truncated-Poisson thresholds. For balanced 6-in-12, the regular thresholds are `L_s=6`, `L_l=12`; the Poisson thresholds `l_s=5.586`, `l_l=11.00` must not be applied to a fixed regular-degree sampler.
- A new claim of rewriting-based hardness requires a demonstrably distinct induced inversion distribution, not simply a new way to sample a known CSP family.

## Reproducibility correction

The earlier conversational A/B/C report gave Model A's maximum preimage multiplicity at `n=20` as 274. The reproduced exhaustive value is **331**; 274 is the value at `n=18`. At `n=20`, B has 302 and C has 1321.

## Latest candidate: hidden hyperedge grouping (R32)

New files:

- `SHADOW_GROUPING_RESEARCH.md` — exact candidate function, inverse problem, evidence and next test.
- `code/shadow_decomposition_experiment.py` — random-greedy linear 3-uniform sampler, shadow builder and exact-cover attacks.
- `code/shadow_milp_attack.py` — independent MILP attack.
- `data/shadow_decomposition_results.csv` — 80-sample pilot.
- `data/shadow_milp_attack_results.csv` — 4-instance MILP cross-check.

Current status: **PROMISING — concrete hardness mechanism, not yet a primitive.**
