# Locked CSP — independent attack experiment

Date: 2026-12-21

## Purpose

Test the strongest surviving locked-CSP benchmark with independent CSP-style attacks rather than relying on the previous HiGHS/MILP timeout.

Constraint family:

    sum_{i in e} x_i = 6

for every 12-variable constraint e.

The benchmark parameter of interest is regular variable degree L=5.

## Attack 1: Belief propagation

A belief-propagation implementation for exact-6-of-12 factors was tested on relabelled switch-chain samples.

For L=5 it converged to an essentially symmetric/uninformative state: the rounded assignment had approximately 50% overlap with the planted assignment (up to global complement), and the message bias did not provide useful recovery.

Interpretation: consistent with the known BP-hard region; NOT a proof of hardness.

## Attack 2: WalkSAT-style local search

A min-conflicts/WalkSAT-style solver was tested on the same family.

In a separate run on L=5, n=60..120, 3 trials per size, it found no satisfying assignment within 3 restarts x 20,000 flips. This is only a weak negative result because the implementation is not a production SAT solver.

## Attack 3: exact DPLL with cardinality propagation

The solver branches on variables and propagates:

    sum(e) > 6           -> conflict
    sum(e)+unassigned < 6 -> conflict
    sum(e) = 6           -> remaining variables forced to 0
    sum(e)+unassigned = 6 -> remaining variables forced to 1

Vertex labels were randomly permuted before the attack, so the planted partition was not exposed by numbering.

Control results:

L=2: solved essentially instantly.
L=3: solved in milliseconds.
L=4: mixed; examples ranged from milliseconds to ~0.87 s at n=60.
L=5: all four tested n=60/72 instances exceeded the 5 s limit.

Additional L=5 tests:
n=60: one instance solved in 8.40 s with ~1.03 million search nodes under a 20 s limit.
n=72 and n=84: separate instances exceeded 20 s.

## Important sampling limitation

These experiments used a degree-preserving switch-chain sampler, not the exact configuration-model rejection sampler from the previous benchmark.

Therefore they are NOT evidence about the exact uniform regular ensemble studied by Zdeborová–Krzakala.

They are an independent diagnostic showing that, for a structurally randomized regular planted construction, the solver difficulty increases sharply around L=5.

## Conclusion

This is a stronger signal than the earlier single HiGHS timeout because:

1. It uses a different exact-search algorithm.
2. It includes easier-degree controls.
3. It includes a randomized vertex relabeling.
4. It shows a qualitative difficulty transition as L increases.

But:

    NOT PROVEN: average-case hardness
    NOT PROVEN: exponential inversion cost
    NOT PROVEN: cryptographic one-wayness
    NOT PROVEN: post-quantum hardness

The correct status is:

    EXPERIMENTALLY SUPPORTED — worth continuing.

Next justified test:

Use an actual production SAT/CSP solver (CDCL + cardinality encoding) on the exact uniform regular degree-5 6-in-12 instances, and compare its scaling with the DPLL results. Do not generate arbitrary new rewrite variants until that comparison is complete.
