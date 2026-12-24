# Version 1.1 — Analytical collision-only inversion

For `s1=1,s2=2`, longitudinal equality gives `t = (u1-u2) mod N`. Side parity chooses either `d` or `d+N` in the 2N window. The proposed witness was `P1=(d,+1)`, with `P2=(0,+1)` for `tau<N` and `P2=(0,-1)` otherwise.

Exhaustive testing of every state for every `N=2..100` tested 1,353,396 states with zero failures. The attack constructs any valid preimage using constant-size modular arithmetic. Classification: BROKEN; collision-only inversion is efficient and ambiguity is not hardness.
