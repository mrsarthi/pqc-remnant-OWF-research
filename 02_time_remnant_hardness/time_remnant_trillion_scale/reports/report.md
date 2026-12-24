# Trillion-Remnant Concealment Scaling Audit

## Model

Assume one genuine route and D decoy routes, for N=D+1 total apparently identical routes. Under perfect concealment, the genuine route is uniformly hidden.

For q distinct pursuers assigned uniformly without replacement:

\[P(\text{escape})=1-\frac{q}{D+1},\quad 0\le q\le D+1.\]

For independent choices with replacement:

\[P(\text{escape})=\left(1-\frac{1}{D+1}\right)^q.\]

## Main result: one trillion decoys

With D=1,000,000,000,000 decoys, N=1,000,000,000,001 total routes:

| Pursuers q | Escape probability (distinct routes) | Capture probability |
|---:|---:|---:|
| 5 | 99.999999999500% | 0.000000000500% |
| 1,000,000 | 99.999900000000% | 0.000100000000% |
| 1,000,000,000 | 99.900000000000% | 0.100000000000% |
| 500,000,000,000 | 50.000000000050% | 49.999999999950% |
| 1,000,000,000,000 | 0.000000000100% | 99.999999999900% |

For five pursuers, the exact escape probability is `1 - 5/1,000,000,000,001`, or approximately `99.9999999995%`. The capture probability is approximately `5×10⁻¹²` (about one in 200 billion).

## Repeated exposure

If the same genuine route remains in use and each session brings a fresh independent set of q distinct random pursuits, the probability it escapes every session is `(1-q/N)^m`. This drops as sessions accumulate. For five pursuers per session, after 200 billion sessions, the survival probability is about 36.8%.

## Critical interpretation

These striking numbers come entirely from the assumptions of perfect concealment and random pursuit. They do not show that the current particle construction can produce a trillion independently useful routes, that the routes are statistically indistinguishable, or that a computational attacker cannot exploit their structure. If the attacker can inspect candidates computationally, q is the number of candidates tested, not the number of physical pursuers. If the attacker can identify the genuine route from any signal or public rule, the escape probability can fall to zero regardless of D.

## Validation

A Monte Carlo sanity check on the small D=5, q=5 model used 200,000 trials with seed 20261219; observed escape was 0.166880, versus exact 0.166667 (standard error 0.000833). Large-scale values were calculated exactly from the formulas; 10^12 candidates were not materialized.
