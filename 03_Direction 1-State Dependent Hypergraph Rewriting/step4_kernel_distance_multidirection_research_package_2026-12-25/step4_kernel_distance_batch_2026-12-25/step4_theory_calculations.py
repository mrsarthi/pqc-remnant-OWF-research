import math


def H2(p: float) -> float:
    if p == 0.0 or p == 1.0:
        return 0.0
    return -(p * math.log2(p) + (1-p) * math.log2(1-p))

# GV point for binary rate R=1/2.
lo, hi = 1e-12, 0.499999999
for _ in range(100):
    mid = (lo + hi) / 2
    if H2(mid) > 0.5:
        hi = mid
    else:
        lo = mid

delta = (lo + hi) / 2
print('delta_GV =', delta)
print('d/N coefficient =', delta)
print('d/n coefficient for N=2n =', 2*delta)

# Quantum Prange exponent at R=1/2 and weight delta*N:
# sqrt( C(N,w) / C(N/2,w) ) => exponent per N:
# 0.5 * [H(delta) - 0.5 H(2 delta)]
E_qprange_N = 0.5 * (H2(delta) - 0.5 * H2(2*delta))
print('quantum Prange exponent per N =', E_qprange_N)
print('quantum Prange exponent per n =', 2*E_qprange_N)

# Weight enumerator exponent for alpha*N codewords.
for alpha in [delta, 0.12, 0.15, 0.18, 0.20, 0.25]:
    print(f'alpha={alpha:.9f}, count exponent/N={H2(alpha)-0.5:.9f}')
