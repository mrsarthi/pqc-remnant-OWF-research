"""Exact rational-coordinate rotation models, separate from integer Möbius runs."""
from fractions import Fraction
from math import sqrt

def continued_fraction_convergent(n):
    # convergents of 1/phi=[0;1,1,1,...]
    a,b=0,1
    for _ in range(n): a,b=b,a+b
    return Fraction(a,b)

def exact_reference(t): return (sqrt(5)-1)/2 * t

def rational_position(x: Fraction, omega: Fraction, t: int): return (x+omega*t)%1

def period(omega: Fraction): return omega.denominator

def report(n=10):
    q=continued_fraction_convergent(n); exact=(sqrt(5)-1)/2
    return {'exact_reference':'omega=(sqrt(5)-1)/2 (not used for exact finite computation)',
            'continued_fraction_approximation':str(q),'approximation_error':abs(float(q)-exact),
            'implementation_domain':'Fraction','period_of_rational_model':period(q),
            'finite_precision_note':'float simulation is a third, separate model'}
