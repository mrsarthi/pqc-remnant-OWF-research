# Experiment matrix

| System | Duplication | Chaotic pruning | Interaction | Purpose |
|---|---:|---:|---:|---|
| A baseline | No | No | No | Forward/inversion control |
| B duplication | Yes | No | No | Measure raw history growth |
| C pruning | Yes | Yes | No | Test selective public pruning |
| D interaction | Yes | Yes | Yes | Determine whether coupling changes inversion |
| Fixed-prune control | Yes | Fixed rule | No | Separate chaos from deterministic selection |
| Pseudorandom control | Yes | Public PRNG rule | No | Compare deterministic schedule structure |
| Random control | Yes | Random | No | Diagnostic only; not a deterministic construction |

Each cell is independently parameterized by `lambda`, branching factor, horizon,
state width, output function, and pruning threshold.
