# Independent-instance campaign — batch 1

This batch used the existing exact-uniform sampler and encoder without changing any instance or constraint. The checkpointed runner saves atomically after every individual solve and skips completed record IDs on restart.

| n | instance seed | mode | solver seed | result | wall seconds | valid exact-6 | valid CNF | solution |
|---:|---:|---|---:|---|---:|---|---|---|
|96|20261222096|CNF-only|1|TIMEOUT/UNKNOWN|60.261|—|—|—|
|96|20261222096|explicit-XOR|1|SAT|42.810|yes|yes|other-valid|
|96|20261222097|CNF-only|1|TIMEOUT/UNKNOWN|60.002|—|—|—|
|96|20261222097|explicit-XOR|1|TIMEOUT/UNKNOWN|60.325|—|—|—|

Both instances passed integrity validation: 40 constraints, L=5 regularity, 12 distinct variables per constraint, planted exact-6 satisfaction, CNF correspondence, GF(2) rank 40 and nullity 56 (=7n/12).

The one SAT assignment was independently checked against the original integer constraints and CNF, and was neither the planted assignment nor its complement. The three timeout results are UNKNOWN, not UNSAT and not evidence of a lower bound. The next batch should apply solver seeds 2 and 3 only to the two instances where both initial encodings timed out: seed 20261222097 qualifies; seed 20261222096 does not.
