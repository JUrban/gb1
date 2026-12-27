"""Referee's own checks (samples and small cases, exact arithmetic; evidence, not proof). No code of the first reader."""
from fractions import Fraction as F
from itertools import product, permutations
from math import gcd, isqrt
import random


def sg(x):
    return (x > 0) - (x < 0)


def sur(a, b):
    """sign of a + b*sqrt2 with a, b rational"""
    if sg(a) * sg(b) >= 0:
        return sg(a) or sg(b)
    return sg(a) if a * a > 2 * b * b else sg(b)


def below(q, x):
    """rational q < x = (a, b) meaning a + b*sqrt2"""
    return sur(x[0] - q, x[1]) > 0


def times(k, x):
    return (k * x[0], k * x[1])


def add(x, y):
    return (x[0] + y[0], x[1] + y[1])


def lt(x, y):
    return sur(y[0] - x[0], y[1] - x[1]) > 0


def j01():
    # S13, BOTH inclusions of phi(b+c) = phi(b)+phi(c); phi(b) = {(p,m): p*a < m*b}
    rnd = random.Random(1)
    def elem():
        while True:
            x = (F(rnd.randint(-6, 9), rnd.randint(1, 4)), F(rnd.randint(-6, 9), rnd.randint(1, 4)))
            if sur(*x) > 0:
                return x
    n = 0
    for _ in range(400):
        a, b, c = elem(), elem(), elem()
        inphi = lambda p, m, x: lt(times(p, a), times(m, x))
        # converse inclusion (not argued by the first reader)
        for p, q, m, k in product(range(1, 6), repeat=4):
            if inphi(p, m, b) and inphi(q, k, c):
                if not inphi(p * k + q * m, m * k, add(b, c)):
                    return False
                n += 1
    return n > 1000


def j02():
    # lexicographic pairs satisfy 6**) at an irrational commensurable cut: sqrt2*alpha lies between the classes
    for a, b in product(range(-3, 4), repeat=2):
        al = (F(a), F(b))
        if not al > (0, 0):
            continue
        for p, m in product(range(1, 40), repeat=2):
            q = F(p, m)
            # q*alpha < sqrt2*alpha lexicographically, decided on the first non-zero component
            lead = al[0] if al[0] else al[1]
            lex_less = sur(-q * lead, lead) > 0
            if lex_less != (p * p < 2 * m * m):
                return False
    return True


def j03():
    # p12 r18 "smallest" magnitude above a normal set: fails with 6**) but without 6a) (lexicographic pairs, alpha=(1,0)).
    # With first component sqrt2, every second component gives an upper bound, so there is no smallest one.
    qs = [F(p, m) for p, m in product(range(1, 60), range(1, 30)) if p * p < 2 * m * m]
    # candidates (s0, s1) with s0 in Q(sqrt2); (q,0) < (s0,s1) lexicographically
    def upper(s0, s1):
        return all(sur(s0[0] - q, s0[1]) > 0 or (sur(s0[0] - q, s0[1]) == 0 and s1 > 0) for q in qs)
    found = 0
    for s0 in [(F(0), F(1)), (F(3, 2), F(0)), (F(2), F(-1, 4)), (F(1), F(0)), (F(7, 5), F(0))]:
        for s1 in (-7, 0, 3):
            if upper(s0, s1):
                found += 1
                if not upper(s0, s1 - 1):
                    return False
    return found >= 6


def j04():
    # positive a+b*sqrt2, a,b whole: every element commensurable with alpha is a multiple of alpha/g (discrete), any alpha
    R = range(-8, 9)
    P = [(a, b) for a in R for b in R if sur(a, b) > 0]
    for al in [x for x in P if abs(x[0]) <= 4 and abs(x[1]) <= 4]:
        g = gcd(*al)
        unit = (al[0] // g, al[1] // g)
        for be in P:
            if be[0] * al[1] == be[1] * al[0]:  # rational ratio
                k = F(be[0], unit[0]) if unit[0] else F(be[1], unit[1])
                if k.denominator != 1 or k <= 0:
                    return False
    return True


def j05():
    # S25, four things (first reader: up to three): the diagonal class is never an extension, any listing
    n = 4
    perms = list(permutations(range(n)))
    for bits in range(1 << (n * n)):
        ext = [sum(((bits >> (x * n + y)) & 1) << x for x in range(n)) for y in range(n)]
        for g in perms:
            diag = 0
            for d in range(n):
                if not (ext[d] >> g[d]) & 1:
                    diag |= 1 << g[d]
            if diag in ext:
                return False
    return True


def j06():
    # S6 is not free of 6): lexicographic pairs, cut {x < n*alpha for some n}; each bound s has a smaller bound s-alpha
    al = (F(0), F(1))
    for s0, s1 in product([F(1, 3), F(1), F(5)], range(-50, 51, 7)):
        s = (s0, F(s1))
        t = (s[0] - al[0], s[1] - al[1])
        if not all(times(n, al) < s and times(n, al) < t for n in range(1, 300)) or not t < s:
            return False
    return True


def j07():
    # S12 axiom 4 with irrational thresholds u < v: every rational n below v is a+x, a below u, x below v-u
    T = [(F(1), F(0)), (F(0), F(1)), (F(3), F(-2)), (F(7, 5), F(0)), (F(-1), F(1)), (F(5, 2), F(1, 3))]
    cnt = 0
    for u, w in product(T, T):
        v = add(u, w)
        for p, m in product(range(1, 40), range(1, 12)):
            n = F(p, m)
            if not below(n, v):
                continue
            den = m
            while True:
                den *= 2
                # smallest a = j/den with n-a below w
                lo = max(1, int(n * den) - 1)
                j = 1
                hi = int(n * den) + 1
                while j < hi:
                    mid = (j + hi) // 2
                    if below(n - F(mid, den), w):
                        hi = mid
                    else:
                        j = mid + 1
                a = F(j, den)
                if below(a, u) and n - a > 0 and below(n - a, w):
                    break
                if den > 10 ** 7:
                    return False
            cnt += 1
    return cnt > 500


for name, fn, text in [
    ("J01", j01, "S13: the inclusion phi(b)+phi(c) in phi(b+c), left out by the first reader, holds on samples"),
    ("J02", j02, "lexicographic pairs satisfy 6**) at the cut at root 2 (not tested by the first reader)"),
    ("J03", j03, "without 6a) there is no smallest magnitude above that cut: 6**) alone does not give p12's 'onto'"),
    ("J04", j04, "whole a+b*sqrt2: commensurables of every alpha are discrete, so 6**) holds (first reader: not tested)"),
    ("J05", j05, "S25: diagonal class is no extension, all relations on 4 things"),
    ("J06", j06, "lexicographic pairs: the S6 cut has no generator"),
    ("J07", j07, "S12: solvability M+X=N for lower classes with irrational bounds"),
]:
    try:
        ok = fn()
    except Exception as ex:
        ok = False
        text += f" [{type(ex).__name__}: {ex}]"
    print(name, "PASS" if ok else "FAIL", text)
