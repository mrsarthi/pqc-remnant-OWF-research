# Independent n=96 instances: seeds 20261222098 and 20261222099

All runs used unchanged generated JSON/CNF pairs and CryptoMiniSat 5.18.1, one thread. Every SAT model was independently checked against exact-6 constraints and the original CNF.

| Instance seed | Mode | Solver seed | Limit | Result | Wall s | Valid | Classification |
|---:|---|---:|---:|---|---:|---|---|
|20261222098|CNF-only|1|60|TIMEOUT/UNKNOWN|60.000|—|—|
|20261222098|Explicit XOR|1|60|TIMEOUT/UNKNOWN|60.024|—|—|
|20261222098|CNF-only|2|60|TIMEOUT/UNKNOWN|60.011|—|—|
|20261222098|Explicit XOR|2|60|SAT|37.450|yes|other-valid|
|20261222098|CNF-only|3|60|TIMEOUT/UNKNOWN|60.008|—|—|
|20261222098|Explicit XOR|3|60|TIMEOUT/UNKNOWN|60.008|—|—|
|20261222099|CNF-only|1|60|TIMEOUT/UNKNOWN|60.002|—|—|
|20261222099|Explicit XOR|1|60|TIMEOUT/UNKNOWN|60.008|—|—|
|20261222099|CNF-only|2|60|TIMEOUT/UNKNOWN|60.001|—|—|
|20261222099|Explicit XOR|2|60|TIMEOUT/UNKNOWN|60.010|—|—|
|20261222099|CNF-only|3|60|TIMEOUT/UNKNOWN|60.184|—|—|
|20261222099|Explicit XOR|3|60|TIMEOUT/UNKNOWN|60.019|—|—|
|20261222099|CNF-only|1|300|SAT|282.734|yes|other-valid|
|20261222099|Explicit XOR|1|300|TIMEOUT/UNKNOWN|300.007|—|—|

Seed 20261222098 is difficult for most tested settings but has a 37.45-second explicit-XOR solve at seed 2. Seed 20261222099 timed out in all six 60-second runs, then yielded a valid alternative solution under the 300-second CNF-only test; explicit XOR still timed out at 300 seconds. This demonstrates strong instance/encoding/seed variability. It does not establish hardness: every timeout is UNKNOWN, and both instances have demonstrated valid any-solution attacks.

The checkpoint runner was restarted after completion and skipped all existing records. No n=108 tests were started.
