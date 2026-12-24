"""Individual velocity mechanisms; exact where the definition permits it."""
from __future__ import annotations
from fractions import Fraction
from decimal import Decimal, getcontext
import random

def constant(value): return lambda t,u=None,other=None: value
def periodic(values): return lambda t,u=None,other=None: values[t % len(values)]
def fibonacci():
    return lambda t,u=None,other=None: _recurrence(t,0,1)
def lucas():
    return lambda t,u=None,other=None: _recurrence(t,2,1)
def pell():
    return lambda t,u=None,other=None: _pell(t)
def _recurrence(t,a,b):
    for _ in range(t): a,b=b,a+b
    return a
def _pell(t):
    a,b=0,1
    for _ in range(t): a,b=b,2*b+a
    return a
def polynomial(coefficients):
    return lambda t,u=None,other=None: sum(c*t**i for i,c in enumerate(coefficients))
def irrational_rotation(numerator=1, denominator=1, precision=80):
    getcontext().prec=precision; phi=(Decimal(5).sqrt()+1)/2
    value=Decimal(numerator)/Decimal(denominator)/phi
    return lambda t,u=None,other=None: value*t
def position_dependent(base, coefficient): return lambda t,u=None,other=None: base+coefficient*(u or 0)
def coupled(base, coefficient): return lambda t,u=None,other=None: base+coefficient*(other or 0)
def seeded_stochastic(values, seed):
    rng=random.Random(seed); schedule=[rng.choice(values) for _ in range(10000)]
    return lambda t,u=None,other=None: schedule[t]
