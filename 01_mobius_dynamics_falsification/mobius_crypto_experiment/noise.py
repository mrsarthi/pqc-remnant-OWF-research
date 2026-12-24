from __future__ import annotations
import random

def bounded(value: int, q: int, bound: int, rng: random.Random):
    e=rng.randint(-bound,bound); return (value+e)%q, e

def discrete_gaussian(value: int, q: int, sigma: float, rng: random.Random):
    e=round(rng.gauss(0,sigma)); return (value+e)%q, e

def classification():
    return {'classification':'depends on observation map; test whether b_i=<a_i,s>+e_i mod q',
            'warning':'noise alone is not LWE and no security claim is made'}

