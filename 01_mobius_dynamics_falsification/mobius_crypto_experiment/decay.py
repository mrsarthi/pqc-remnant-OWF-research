from decimal import Decimal, getcontext
from fractions import Fraction
import math

def deterministic(A, k, t, precision=50):
    getcontext().prec=precision
    return Decimal(str(A)) * (-Decimal(str(k))*Decimal(t)).exp()

def invert_known(y, A, k, precision=50):
    getcontext().prec=precision
    return -((Decimal(str(y))/Decimal(str(A))).ln())/Decimal(str(k))

def quantize(y, step):
    from decimal import Decimal
    step = Decimal(str(step))
    return (y // step) * step

