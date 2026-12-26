"""Hertz's sentences K -> b (K a finite set of elements, b an element).
A sentence is derivable by syllogism, trivial sentences and immediate inference from a system S exactly if b lies in the
smallest set that contains K and respects S (this is itself checked on 4 elements in L16)."""
import itertools
from fractions import Fraction as Fr

def S(K, b): return (frozenset(K), b)
def close(K, sys):
    M = set(K); ch = True
    while ch:
        ch = False
        for (p, c) in sys:
            if c not in M and p <= M:
                M.add(c); ch = True
    return M
def der(s, sys): return s[1] in close(s[0], sys)
def true(s, M): return not s[0] <= set(M) or s[1] in M
def indep(sys, i): return not der(sys[i], sys[:i] + sys[i + 1:])
def subsets(E):
    E = list(E)
    return (c for r in range(len(E) + 1) for c in itertools.combinations(E, r))
# example 1
def base1(N): return [S([0], k) for k in range(1, N + 1)] + [S([k + 1], k) for k in range(1, N)]
def A(k): return S(range(k), k)                 # a_0...a_{k-1} -> a_k
def D(k): return S([k + 1], k)                  # a_{k+1} -> a_k
def sys1(N): return [A(k) for k in range(1, N + 1)] + [D(k) for k in range(1, N)]
# example 2
def level(n):
    """the sentences whose new element has denominator 2^n"""
    if n == 0: return [S([Fr(0)], Fr(1))]
    q = 2 ** n; out = []
    for p in range(1, q, 2):
        l, m, r = Fr(p - 1, q), Fr(p, q), Fr(p + 1, q)
        out += [S([l, r], m), S([m], r)]
    return out
def sys2(n): return [s for i in range(n + 1) for s in level(i)]
def points(n): return [Fr(p, 2 ** n) for p in range(2 ** n + 1)]
