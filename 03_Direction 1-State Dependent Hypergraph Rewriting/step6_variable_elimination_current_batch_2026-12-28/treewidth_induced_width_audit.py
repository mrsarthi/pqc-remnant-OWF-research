"""Treewidth / induced-width and stronger algebraic attack audit.

This script reconstructs the first-stage polar pencil directly from a random
full-rank H=A0. If V is a basis of ker(H), then the row-indexed quadratic
polar matrices are P_i = V^T diag(H_i) V. Their union quadratic-support graph
has edge (a,b) iff some row of V contains both coordinates a,b, equivalently
iff (V^T V)[a,b] != 0 over the integers.

The graph is therefore enough to test variable elimination without building
the full ANF truth tables.

The script also contains a small-degree XL/Macaulay rank screen for toy
instances.
"""
# Experimental implementation used to generate the report.
# Toy dimensions and heuristic induced-width only; not a security estimator.
