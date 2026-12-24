# Experiment design

Each execution contains 16 candidates and a hidden genuine index sampled
uniformly. The random-guess baseline is exactly `1/16 = 0.0625`.

Signals are integer tuples `(destination, signal)`. The genuine destination is
either fixed at 7 or regenerated uniformly, according to the arrangement. Fake
destinations are regenerated uniformly. Signal leakage is controlled by
`delta`: genuine signal is `destination + delta + noise`, fake signal is
`destination + noise`, all modulo 64. `delta=0` is the indistinguishable
control; larger delta intentionally leaks information.

The public-verification control defines an openly computable toy derivation
`public_key(private_repr) = (37*private_repr + 11) mod 65537`. The registered
key is generated from the genuine candidate representation. An attacker may
derive every candidate public key and compare it to the registered key.
This is deliberately a transparent attack surface, not cryptography.

Seeds are fixed: 20261219 for the main campaign and 20261220 for the
train/test classifier split. No hidden randomness exists outside the declared
execution RNG.
