# Version 0 — Minimal Möbius dynamics

The state is two canonical particles `(u,v)` with `u in Z_N` and `v in {-1,+1}`. Crossing `u=N` wraps modulo `N` and flips `v`. Default parameters were `N=12`, `P1=(0,+1)`, `P2=(6,-1)`, `s1=1`, `s2=2`.

The full state period is 24. One-step predecessor search over `4N^2=576` states found a unique predecessor for the tested target. The relative coordinate is

```text
r(t) = r(0) + t(s1-s2) mod N.
```

The system is finite, exactly reversible, periodic, and algebraically simple. Classification: DEAD/BROKEN for cryptographic hardness.
