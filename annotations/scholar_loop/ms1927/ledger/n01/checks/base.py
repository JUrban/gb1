"""Shared tools: exact sets of positive reals, dual digits, polynomials.  Positive reals = Fractions (or square
roots of Fractions, compared by their squares); a set of reals = a list of components (lo, hi, lo_in, hi_in)."""
import os, sys, random
from fractions import Fraction as F
from math import ceil
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
from logic import follows, taut, valid_upto, contradiction

def point(x): return (F(x), F(x), True, True)

def sets(k, seed=1):
    """k bounded non-empty sets: finite unions of points and open/half-open/closed intervals"""
    r = random.Random(seed); out = []
    for _ in range(k):
        M = []
        for _ in range(r.randint(1, 4)):
            a, b = sorted((F(r.randint(1, 60), r.randint(1, 16)), F(r.randint(1, 60), r.randint(1, 16))))
            M.append(point(a) if a == b or r.random() < .4 else (a, b, r.random() < .5, r.random() < .5))
        out.append(M)
    return out

def exceeds(c, y):            # has the component a member > y ?
    return c[1] > y

def reaches(c, y):            # has the component a member >= y ?
    return c[1] > y or (c[1] == y and c[3])

def meets(c, v, w):           # has the component a member in the half-open interval (v, w] ?
    lo, hi, li, hin = c
    if lo == hi: return v < lo <= w
    # largest candidate zone: intersection of (v,w] with the component
    a, ain = (lo, li) if lo > v else (v, False)
    b, bin_ = (hi, hin) if hi < w else ((w, True) if w < hi else (w, hin))
    return a < b or (a == b and ain and bin_)

def digits(x, n, g=2):
    """strict development of ms page 16: a0 = greatest whole number < x (or 0), remainder in (0,1]"""
    a = [ceil(x) - 1]; m = x - a[0]
    for _ in range(n):
        d = ceil(g * m) - 1; a.append(d); m = g * m - d
    return a

def value(a, g=2): return sum(F(d, g ** i) for i, d in enumerate(a))

def begins(M, a, g=2):        # is there in M a number whose development begins with a ?
    v = value(a, g); return any(meets(c, v, v + F(1, g ** (len(a) - 1))) for c in M)

def frac(k): return [(m, n) for m in range(1, k) for n in range(1, k)]

class P:
    """polynomials with integer coefficients in named letters"""
    def __init__(s, d): s.d = {k: v for k, v in d.items() if v}
    def __add__(s, o):
        o = lift(o); d = dict(s.d)
        for k, v in o.d.items(): d[k] = d.get(k, 0) + v
        return P(d)
    def __neg__(s): return P({k: -v for k, v in s.d.items()})
    def __sub__(s, o): return s + (-lift(o))
    def __mul__(s, o):
        o = lift(o); d = {}
        for k, v in s.d.items():
            for l, w in o.d.items():
                m = tuple(sorted(k + l)); d[m] = d.get(m, 0) + v * w
        return P(d)
    def __eq__(s, o): return s.d == lift(o).d
    def positive(s): return bool(s.d) and all(v > 0 for v in s.d.values())
def lift(x): return x if isinstance(x, P) else P({(): x})
def var(names): return [P({(c,): 1}) for c in names]
