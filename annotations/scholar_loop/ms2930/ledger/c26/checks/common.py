import sys, os, itertools
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
from logic import *
R = {}          # id -> function returning (bool or None, text)
def claim(k):
    def d(f): R[k] = f; return f
    return d
# Zermelo numbers 0, (0), ((0)), ... as frozensets
def num(n):
    s = frozenset()
    for _ in range(n): s = frozenset([s])
    return s
# hereditarily finite sets coded by naturals (Ackermann): n e m iff bit n of m is 1
def el(n, m): return (m >> n) & 1 == 1
def elems(m): return [i for i in range(m.bit_length()) if el(i, m)]
