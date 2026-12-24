# Handoff manifest

| File | Purpose |
|---|---|
| `README.md` | Package scope and reproduction command |
| `EXPERIMENT_CONFIG.md` | Exact tested parameters and randomness semantics |
| `model/frozen_logistic_branching_v2.py` | Unmodified copied frozen transition/model source |
| `model/exact_model.md` | Mathematical state, transition, pruning, and validity definition |
| `model/history_attack_readme.md` | Original audit branch scope |
| `src/run_history_audit.py` | Self-contained forward/backward attack runner |
| `data/path_audit_results.json` | Raw reproducible output from the recorded run |
| `reports/attack_methodology.md` | Attack scope and success definition |
| `reports/initial_audit.md` | Initial audit limitations and results |
| `reports/findings_summary.md` | Detailed handoff findings and untested work |
| `population_audit/model_source.py` | Copied complete interacting population model |
| `population_audit/src/run_population_audit.py` | Population attack and validation harness |
| `population_audit/data/population_audit_summary.json` | Population-level raw summary |
| `population_audit/data/N2_Q7_T2.json` | Raw N=2,T=2 grouped output data |
| `population_audit/data/N2_Q7_T3.json` | Raw N=2,T=3 grouped output data |
| `population_audit/data/N3_Q7_T2.json` | Raw N=3,T=2 grouped output data |
| `population_audit/reports/population_audit.md` | Population-level model and findings |
| `MANIFEST.md` | This file list |
