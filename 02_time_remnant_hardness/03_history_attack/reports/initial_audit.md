# Initial audit

The frozen pre-lattice model is well-defined for forward replay and local
survival verification. A history is not a cryptographic object in the current
output format: the public output is a final multiset and contains no branch
labels or ancestry metadata.

The first harness run tests one particle from the unchanged transition rule,
so it is a path-level audit rather than a full two-particle population attack.
For `(N,T,p)=(2,2,3)`, `(2,3,3)`, `(3,3,3)`, and `(3,4,4)`, it found valid
surviving paths in all cases. Backward traversal reproduced a valid root and
edge witness in every case, with exact forward verification. Raw branch counts
were 9, 27, 27, and 81; valid paths from the selected initial state were 5, 8,
4, and 12.

This demonstrates an efficient small-instance any-path attack against the
selected survivor path, not security failure or a general asymptotic result.
The next required control is full two-particle population matching, including
multiplicity and the original deterministic pairing/interaction rule, followed
by exhaustive-vs-optimized validation.
