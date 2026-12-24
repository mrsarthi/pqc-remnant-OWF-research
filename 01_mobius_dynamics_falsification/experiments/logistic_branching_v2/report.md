# Independent Logistic-Map Branching/Pruning Experiment
## Scope and caveat
This is a clean-room prototype based on the Stage 9I specification shared in the conversation. It is not a run of the user's Windows code and does not verify that implementation.
## Model used
- Two initial particles.
- Each particle branches along all three outgoing edges of a discrete 2xN graph.
- Möbius graph: forward, backward (with a side flip at the seam), and transverse rung.
- Cycle control: 2N-cycle with forward, backward, and opposite-vertex chord.
- Each route applies a public deterministic offset to the fixed-point logistic state, then the logistic map.
- Integer edge cost accumulates as decay.
- A particle survives iff `X/Q >= theta` and `decay < D`.
- Aggregation key is `(vertex, X, decay)` and multiplicity is preserved.
## Logistic-map diagnostics
| r | Lyapunov estimate (double diagnostic) | p=8 max cycle | p=8 max transient | p=12 max cycle | p=12 max transient |
|---:|---:|---:|---:|---:|---:|
| 2.8 | -0.223144 | 2 | 17 | 2 | 30 |
| 3.2 | -0.916291 | 2 | 23 | 2 | 45 |
| 4.0 | 0.693121 | 4 | 26 | 9 | 115 |

Lyapunov values are numerical diagnostics for the real-valued map, not a security metric. Finite fixed-point maps are finite-state and ultimately periodic.
## Threshold sweep summary
80 independently sampled two-particle initial populations per setting; N=12, T=6, p=8. Simple-cycle has out-degree 2; the other two controls have out-degree 3.
| Graph | theta | D | Mean final particles | Empty trials | Selective-pruning trials | Mean pruned |
|---|---:|---:|---:|---:|---:|---:|
| mobius | 0/1 | 8 | 1.48 | 6/80 | 80/80 | 104.25 |
| mobius | 0/1 | 12 | 49.24 | 0/80 | 80/80 | 375.16 |
| mobius | 0/1 | 16 | 367.79 | 0/80 | 80/80 | 636.09 |
| mobius | 0/1 | 24 | 1369.00 | 0/80 | 80/80 | 84.40 |
| mobius | 1/4 | 8 | 0.64 | 37/80 | 80/80 | 72.89 |
| mobius | 1/4 | 12 | 20.01 | 0/80 | 80/80 | 218.74 |
| mobius | 1/4 | 16 | 151.79 | 0/80 | 80/80 | 392.06 |
| mobius | 1/4 | 24 | 513.17 | 0/80 | 80/80 | 179.53 |
| mobius | 1/2 | 8 | 0.38 | 53/80 | 79/80 | 48.20 |
| mobius | 1/2 | 12 | 8.18 | 3/80 | 80/80 | 119.22 |
| mobius | 1/2 | 16 | 54.09 | 0/80 | 80/80 | 202.69 |
| mobius | 1/2 | 24 | 163.36 | 0/80 | 80/80 | 146.16 |
| mobius | 3/4 | 8 | 0.07 | 74/80 | 75/80 | 22.48 |
| mobius | 3/4 | 12 | 2.15 | 36/80 | 75/80 | 48.58 |
| mobius | 3/4 | 16 | 7.90 | 24/80 | 75/80 | 58.75 |
| mobius | 3/4 | 24 | 31.18 | 7/80 | 78/80 | 75.25 |
| simple_cycle | 0/1 | 8 | 0.86 | 24/80 | 80/80 | 21.82 |
| simple_cycle | 0/1 | 12 | 7.03 | 0/80 | 80/80 | 49.91 |
| simple_cycle | 0/1 | 16 | 34.40 | 0/80 | 80/80 | 62.49 |
| simple_cycle | 0/1 | 24 | 116.00 | 0/80 | 80/80 | 11.26 |
| simple_cycle | 1/4 | 8 | 0.39 | 54/80 | 80/80 | 15.69 |
| simple_cycle | 1/4 | 12 | 3.24 | 10/80 | 80/80 | 33.15 |
| simple_cycle | 1/4 | 16 | 13.49 | 0/80 | 80/80 | 40.54 |
| simple_cycle | 1/4 | 24 | 48.29 | 1/80 | 80/80 | 21.34 |
| simple_cycle | 1/2 | 8 | 0.20 | 66/80 | 73/80 | 11.05 |
| simple_cycle | 1/2 | 12 | 1.70 | 31/80 | 76/80 | 21.70 |
| simple_cycle | 1/2 | 16 | 6.38 | 13/80 | 78/80 | 25.11 |
| simple_cycle | 1/2 | 24 | 21.16 | 12/80 | 74/80 | 18.61 |
| simple_cycle | 3/4 | 8 | 0.05 | 76/80 | 69/80 | 8.46 |
| simple_cycle | 3/4 | 12 | 0.84 | 56/80 | 65/80 | 12.03 |
| simple_cycle | 3/4 | 16 | 2.12 | 36/80 | 72/80 | 14.40 |
| simple_cycle | 3/4 | 24 | 7.19 | 22/80 | 69/80 | 13.85 |
| circulant3 | 0/1 | 8 | 0.11 | 71/80 | 80/80 | 102.24 |
| circulant3 | 0/1 | 12 | 39.25 | 0/80 | 80/80 | 381.25 |
| circulant3 | 0/1 | 16 | 362.31 | 0/80 | 80/80 | 644.29 |
| circulant3 | 0/1 | 24 | 1388.20 | 0/80 | 80/80 | 69.80 |
| circulant3 | 1/4 | 8 | 0.00 | 80/80 | 80/80 | 66.53 |
| circulant3 | 1/4 | 12 | 15.91 | 0/80 | 80/80 | 223.79 |
| circulant3 | 1/4 | 16 | 142.45 | 0/80 | 80/80 | 381.52 |
| circulant3 | 1/4 | 24 | 533.29 | 0/80 | 80/80 | 193.09 |
| circulant3 | 1/2 | 8 | 0.00 | 80/80 | 80/80 | 45.02 |
| circulant3 | 1/2 | 12 | 5.10 | 8/80 | 80/80 | 116.53 |
| circulant3 | 1/2 | 16 | 42.49 | 0/80 | 80/80 | 183.29 |
| circulant3 | 1/2 | 24 | 131.91 | 0/80 | 80/80 | 143.81 |
| circulant3 | 3/4 | 8 | 0.00 | 80/80 | 77/80 | 25.35 |
| circulant3 | 3/4 | 12 | 0.29 | 66/80 | 74/80 | 37.09 |
| circulant3 | 3/4 | 16 | 3.83 | 15/80 | 80/80 | 61.92 |
| circulant3 | 3/4 | 24 | 8.49 | 19/80 | 77/80 | 56.14 |

## r-regime comparison
| Graph | r | theta | D | Mean final particles | Empty trials | Selective-pruning trials |
|---|---:|---:|---:|---:|---:|---:|
| mobius | 14/5 | 1/2 | 16 | 14.47 | 9/80 | 77/80 |
| mobius | 14/5 | 1/4 | 16 | 119.41 | 0/80 | 80/80 |
| mobius | 14/5 | 3/4 | 16 | 0.00 | 80/80 | 0/80 |
| mobius | 16/5 | 1/2 | 16 | 33.54 | 5/80 | 78/80 |
| mobius | 16/5 | 1/4 | 16 | 149.65 | 0/80 | 80/80 |
| mobius | 16/5 | 3/4 | 16 | 0.26 | 68/80 | 62/80 |
| mobius | 4/1 | 1/2 | 16 | 51.62 | 0/80 | 80/80 |
| mobius | 4/1 | 1/4 | 16 | 143.44 | 0/80 | 80/80 |
| mobius | 4/1 | 3/4 | 16 | 8.09 | 19/80 | 75/80 |
| simple_cycle | 14/5 | 1/2 | 16 | 5.22 | 19/80 | 72/80 |
| simple_cycle | 14/5 | 1/4 | 16 | 17.76 | 2/80 | 79/80 |
| simple_cycle | 14/5 | 3/4 | 16 | 0.00 | 80/80 | 0/80 |
| simple_cycle | 16/5 | 1/2 | 16 | 6.69 | 10/80 | 72/80 |
| simple_cycle | 16/5 | 1/4 | 16 | 17.95 | 1/80 | 80/80 |
| simple_cycle | 16/5 | 3/4 | 16 | 0.11 | 74/80 | 47/80 |
| simple_cycle | 4/1 | 1/2 | 16 | 7.30 | 10/80 | 74/80 |
| simple_cycle | 4/1 | 1/4 | 16 | 15.32 | 0/80 | 80/80 |
| simple_cycle | 4/1 | 3/4 | 16 | 2.00 | 35/80 | 67/80 |
| circulant3 | 14/5 | 1/2 | 16 | 1.49 | 38/80 | 79/80 |
| circulant3 | 14/5 | 1/4 | 16 | 66.40 | 0/80 | 80/80 |
| circulant3 | 14/5 | 3/4 | 16 | 0.00 | 80/80 | 0/80 |
| circulant3 | 16/5 | 1/2 | 16 | 12.16 | 5/80 | 80/80 |
| circulant3 | 16/5 | 1/4 | 16 | 98.41 | 0/80 | 80/80 |
| circulant3 | 16/5 | 3/4 | 16 | 0.00 | 80/80 | 68/80 |
| circulant3 | 4/1 | 1/2 | 16 | 41.91 | 0/80 | 80/80 |
| circulant3 | 4/1 | 1/4 | 16 | 137.16 | 0/80 | 80/80 |
| circulant3 | 4/1 | 3/4 | 16 | 2.27 | 29/80 | 75/80 |

## Explicit versus aggregated validation
- Cases checked: 180
- Exact matches: True

## Small exhaustive output-distribution audit
| Graph | Initial inputs | Distinct compact outputs | Max compact preimages | Distinct full outputs | Max full preimages |
|---|---:|---:|---:|---:|---:|
| mobius | 5184 | 982 | 144 | 1003 | 144 |
| simple_cycle | 5184 | 193 | 900 | 271 | 900 |
| circulant3 | 5184 | 1380 | 24 | 1409 | 24 |

## Interpretation
1. The logistic map can produce different survival patterns when route offsets and nonuniform edge costs are used; this avoids the earlier uniform-decay/all-or-nothing pruning defect in this independent model.
2. Chaos is a property of the real-valued logistic map at appropriate parameters. A fixed-point implementation is a finite deterministic map and eventually cycles.
3. At r=4, the real logistic map has an explicit two-branch inverse. It is not a one-way function by itself.
4. Compact aggregate outputs are lossy by design. Their many-to-one nature does not establish computational hardness.
5. Exact state aggregation is correct for the independent-particle model tested because future evolution depends only on `(vertex, X, decay)`. If future pairwise collisions or population-wide interactions are added, this key may be insufficient.
6. The current experiment does not establish a polynomial-time compact forward algorithm for exponentially many branches, nor any-preimage hardness.
7. The v2 controls distinguish a true simple cycle from a degree-matched directed circulant graph. A graph-only encoding may discard the embedding/non-orientability data of the continuous Mobius strip; this experiment tests the graph model actually specified, not the full continuous topology.

## Final classification
- Logistic pruning behaviour: **mathematically interesting as a selective deterministic pruning mechanism**.
- Finite-precision logistic map: **finite-state and ultimately periodic**.
- Any-preimage hardness: **not established**.
- Quantum resistance: **not established**.
- Cryptographic candidate: **not yet**.

See the JSON file for complete diagnostic tables and per-generation statistics.
