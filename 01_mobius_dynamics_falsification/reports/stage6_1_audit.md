# Stage 6.1 — Interaction scaling and cryptanalytic audit

Audited persistent memory, rule modification, position transformation, orientation transformation, and merge/split with and without metadata for `N=4,8,16,32,64` and `lambda=ceil(log2(N))`.

Bounded modular memory has `O(log N)` state bits. Merge without metadata is many-to-one but any-preimage recovery remains easy; original-state recovery falls as N grows. Retained metadata makes merge/split bijective. Fixed transition costs are constant, while exhaustive state enumeration is exponential in binary parameter length. Data: `data/interaction_audit.json`.
