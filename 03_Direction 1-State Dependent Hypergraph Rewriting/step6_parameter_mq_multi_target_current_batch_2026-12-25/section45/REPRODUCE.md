# Reproduction notes

Python: Python 3.10+; the included scripts use only the standard library plus the shared `multi_target_mq_audit.py` helper in this folder.

Run from this directory so generated output CSVs land beside the scripts:

```bash
python residual_degree_profile.py
python strong_semireg_exhaustive_small.py
python strong_semireg_near_optimal_sample.py
python endpoint_lowbit_distribution_audit_extended.py
```

The replicate scripts are included for further runs, but their constants / seeds are intentionally fixed to preserve the recorded experiments. Edit the constants only when making new runs, and store the new seed and run output.

C++ tools (C++17):

```bash
g++ -O3 -std=c++17 endpoint_lowbit_exact_cpp.cpp -o endpoint_lowbit_exact_cpp
./endpoint_lowbit_exact_cpp 12 20261239 64 > run_n12_seed39_T64.csv

g++ -O3 -std=c++17 random_mapping_lowbit_control.cpp -o random_mapping_lowbit_control
./random_mapping_lowbit_control 12 20261240 32 > random_mapping_lowbit_control_results.csv
```

The C++ state enumerator uses `n<=15` because it stores `4^n` states in a 32-bit index and requires substantial RAM. The listed `n=13` run enumerates 67,108,864 states; the n=12 T=64 run enumerates 16,777,216 states for every iteration.
