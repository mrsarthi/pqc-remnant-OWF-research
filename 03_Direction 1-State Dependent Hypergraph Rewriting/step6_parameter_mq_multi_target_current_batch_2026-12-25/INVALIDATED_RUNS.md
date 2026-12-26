# Invalidated runs and correction record

An early low-bit distribution diagnostic in this working directory accidentally evaluated `+A G^{-1}(x)` rather than the defined transition `F_A(x)=-A G^{-1}(x) mod 4`.

That positive-sign run is **invalid** for the construction and has been excluded from this current-batch package. Do not cite its CSV, summary, or script as evidence.

Authoritative low-bit outputs in this package are produced by:
- `section45/endpoint_lowbit_distribution_audit_extended.py`
- `section45/endpoint_lowbit_exact_cpp.cpp`
- `section45/random_mapping_lowbit_control.cpp`

All of these use the negative sign. The exact C++ state-space enumerations are the stronger data source for n=11,12,13. The Python audit is retained as a smaller independent implementation/check.
