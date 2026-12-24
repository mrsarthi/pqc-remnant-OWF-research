from __future__ import annotations
from decimal import Decimal, getcontext
import random

def exponential(A,k,t): return Decimal(str(A))*(-Decimal(str(k))*Decimal(t)).exp()
def power_law(A,p,t): return Decimal(str(A))/(Decimal(1)+Decimal(t))**Decimal(str(p))
def stretched(A,k,p,t): return Decimal(str(A))*(-Decimal(str(k))*(Decimal(t)**Decimal(str(p)))).exp()
def logistic(L,k,t,x0): return Decimal(str(L))/(Decimal(1)+((Decimal(str(L))-Decimal(str(x0)))/Decimal(str(x0)))*(-Decimal(str(k))*Decimal(t)).exp())
def threshold(value, cutoff): return value >= cutoff
def seeded_survival(seed, probability, trials):
    rng=random.Random(seed); return [rng.random()<probability for _ in range(trials)]
