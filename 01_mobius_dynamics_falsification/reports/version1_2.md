# Version 1.2 — General constant-velocity family

With `Delta s=s1-s2` and `g=gcd(Delta s,N)`, longitudinal meetings solve `Delta u+t Delta s=0 mod N`. A solution exists iff `g` divides `Delta u`; when solvable there are exactly `g` residues modulo N, spaced by `N/g`. Möbius side parity filters these residues.

Positive, equal, negative, coprime, non-coprime, prime, and composite cases were tested. Analytical candidate construction plus exact signature verification passed all tested cases. The complete signature can be inverted by polynomial-in-N candidate checking; this is exponential in binary `log2(N)` if the explicit observation is not counted. Classification: analytically invertible and information-theoretically ambiguous.
