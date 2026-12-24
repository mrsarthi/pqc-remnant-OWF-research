# Quantum Dense-Block Precomputation Audit

This package contains exact toy diagnostics for the lattice iterate
`F_A(x) = -A G^{-1}(x) mod q`.

Start with `QUANTUM_DENSE_BLOCK_PRECOMPUTATION_REPORT.md`.

Scripts:
- `dense_precomputation_attack.py`: exhaustive ANF and ROBDD representation diagnostics for F_A^T.
- `block_interaction_test.py`: exhaustive mixed finite-difference graph; tests additive separability across input blocks.
- `four_russians_block_table.py`: builds and exhaustively verifies an exact block-sum table for one application of F_A.

All outputs are JSON files. These are finite toy structural experiments, not a quantum simulator or proof of quantum security.
