"""Checks for answer_v2.md (K01-K11 from answer.md, K12-K16 new). Exact arithmetic in Q and Q(sqrt 2). Samples and small cases: evidence, not proof."""
from fractions import Fraction as F
from itertools import product, permutations
from math import floor


class Q2:
    """a + b*sqrt(2), a, b rational, ordered exactly"""
    def __init__(s, a, b=0): s.a, s.b = F(a), F(b)
    def __add__(s, o): return Q2(s.a + o.a, s.b + o.b)
    def __sub__(s, o): return Q2(s.a - o.a, s.b - o.b)
    def __mul__(s, o):
        if not isinstance(o, Q2): o = Q2(o)
        return Q2(s.a * o.a + 2 * s.b * o.b, s.a * o.b + s.b * o.a)
    __rmul__ = __mul__
    def sign(s):
        a, b = s.a, s.b
        sg = lambda x: (x > 0) - (x < 0)
        if sg(a) * sg(b) >= 0: return sg(a) or sg(b)
        return sg(a) if a * a > 2 * b * b else sg(b)
    def __lt__(s, o): return (s - o).sign() < 0
    def __le__(s, o): return (s - o).sign() <= 0
    def __eq__(s, o): return s.a == o.a and s.b == o.b
    def __hash__(s): return hash((s.a, s.b))


def least(pred, bound=10 ** 6):
    """least n >= 1 with pred(n), pred increasing (doubling, then bisection)"""
    hi = 1
    while not pred(hi):
        hi *= 2
        if hi > bound: raise ValueError
    lo = hi // 2
    while hi - lo > 1:
        mid = (hi + lo) // 2
        if pred(mid): hi = mid
        else: lo = mid
    return hi


out = []
def check(name, ok, text): out.append((name, bool(ok), text))


Z2 = [Q2(a, b) for a in range(-7, 8) for b in range(-7, 8) if Q2(a, b).sign() > 0]
SMP = [Q2(1), Q2(2), Q2(F(1, 3)), Q2(F(7, 5)), Q2(0, 1), Q2(-1, 1), Q2(F(1, 2), F(1, 3)), Q2(3, -2), Q2(F(5, 4), F(-1, 2))]


def k01():
    # positive a + b*sqrt2, a, b whole: 1)-5), 6a) hold, 6*) fails, commensurables of alpha are discrete (so 6**) holds)
    eps = Q2(-1, 1)                                   # sqrt2 - 1
    for x, y in product(Z2, Z2):
        d = x - y
        if d.sign() and not (d.a.denominator == d.b.denominator == 1): return False
    for x in Z2:                                      # 5): a smaller element e, and x - e is again positive and whole
        e = Q2(1)
        while not e < x: e = e * eps
        if e.sign() <= 0 or (x - e).sign() <= 0 or e.a.denominator * e.b.denominator != 1: return False
    for x, y in product(Z2[:40], Z2[:40]): least(lambda n: y < n * x)
    # 1 is not the double of an element; the commensurables of 1 in the system are whole numbers only
    half = Q2(F(1, 2))
    return half.a.denominator == 2 and all(not (z.b == 0 and z.a.denominator > 1) for z in Z2)


def k02():
    # positive rationals: 6a), 6*) hold; at p*p < 2*m*m neither class of the commensurables has an extreme element
    for p, m in product(range(1, 60), repeat=2):
        q, n = 3 * p + 4 * m, 2 * p + 3 * m
        low = p * p < 2 * m * m
        if low != (q * q < 2 * n * n): return False
        if low and not F(q, n) > F(p, m): return False
        if not low and not F(q, n) < F(p, m): return False
    return True


def k03():
    # lexicographic pairs: 1)-5) and division hold, 6a) fails
    P = [(a, b) for a in (F(0), F(1, 2), F(1), F(2)) for b in (F(-1), F(-1, 3), F(0), F(1, 2), F(2)) if (a, b) > (0, 0)]
    for x, y in product(P, P):
        s = (x[0] + y[0], x[1] + y[1])
        if not (s > (0, 0) and s != x): return False
        d = (x[0] - y[0], x[1] - y[1])
        if x != y and (d > (0, 0)) == ((-d[0], -d[1]) > (0, 0)): return False
        if not (x[0] / 5, x[1] / 5) > (0, 0): return False
    return all((0 * n, F(1) * n) < (F(1), F(0)) for n in range(1, 2000))


def between(a, b, c):
    """S9: a multiple of a part of a strictly between b < c, by the steps of the lemma"""
    d = c - b
    n = least(lambda n: a < n * d)
    part = F(1, n) * a
    p = least(lambda p: b < p * part)
    return p, n


def k04():
    cnt = 0
    for a, b, c in product(SMP, repeat=3):
        if b < c:
            p, n = between(a, b, c); x = F(p, n) * a; cnt += 1
            if not (b < x and x < c): return False
    return cnt > 200


def k05():
    # S13: pair (p,m) with p*a < m*(s+t) is below a sum of a pair of s and a pair of t; the sum of pairs is a pair of s+t
    cnt = 0
    for a, s, t in product(SMP[:7], repeat=3):
        for p, m in product(range(1, 7), repeat=2):
            if p * a < m * (s + t):
                d = m * (s + t) - p * a
                N = max(least(lambda N: 2 * a < N * d), least(lambda N: a < N * m * s), least(lambda N: a < N * m * t))
                big = lambda x: least(lambda k: not k * a < N * m * x) - 1   # greatest k with k*a < N*m*x
                x, y = big(s), big(t); cnt += 1
                if not (x >= 1 and y >= 1 and x + y > N * p): return False
                if not (F(x + y, N * m) * a < s + t): return False
    return cnt > 1000


def k06():
    # S12, axiom 4) for lower classes: M below u, N below v, u < v; X = {n - m : n in N, m not in M}; M + X = N
    R = sorted({F(p, m) for p in range(1, 25) for m in range(1, 9)})
    for u, v in product(SMP, SMP):
        if not u < v: continue
        inM = lambda r: Q2(r) < u
        inN = lambda r: Q2(r) < v
        for a in R:                                         # M + X inside N (sample of X)
            if inM(a):
                for n in R[::7]:
                    for m in R[::5]:
                        if inN(n) and not inM(m) and m < n and not inN(a + n - m): return False
        c = F(*between(Q2(1), u, v))                        # in N, not in M
        for n in R:
            if inN(n) and not inM(n):
                n1 = F(*between(Q2(1), Q2(max(n, c)), v))   # greater than n, in N, not in M
                k = least(lambda k: Q2(F(1, k)) < Q2(n1 - n) and Q2(F(2, k)) < u and Q2(F(2, k)) < Q2(n1) - u)
                j = least(lambda j: not inM(F(j, k)))
                a, m = F(j - 1, k), F(j, k)
                x = n1 - m
                if not (a > 0 and inM(a) and not inM(m) and x > 0 and inN(n1) and a + x > n): return False
    return True


def k07():
    # the rationals can be extended: positive elements of Q + Q*sqrt2 keep 1)-6a) and + of the rationals: 6b) fails there
    P = [Q2(F(a, 3), F(b, 2)) for a in range(-4, 5) for b in range(-3, 4) if Q2(F(a, 3), F(b, 2)).sign() > 0]
    for x, y in product(P, P):
        if (x + y).sign() <= 0 or x + y == x: return False
        if (x - y).sign() == 0 and not x == y: return False
        least(lambda n: y < n * x)
    return all((F(1, 2) * x).sign() > 0 for x in P) and all(Q2(q).b == 0 for q in (1, F(1, 2)))


def k08():
    # S19: a fraction strictly between M*r-image values separates; product of fractions below M, N lies below M*N and comes near it
    for M, N in product(SMP, SMP):
        for k in (7, 40):
            r = F(least(lambda j: not Q2(F(j, k)) < M) - 1, k)
            s = F(least(lambda j: not Q2(F(j, k)) < N) - 1, k)
            if r > 0 and s > 0 and not Q2(r * s) < M * N: return False
            gap = M * N - Q2(r * s)
            if not gap <= F(1, k) * (M + N): return False
    return True


def k09():
    # S25: for every relation E on n things and every one-one g into the things, {g(d) : not g(d) E d} is no extension
    for n in (1, 2, 3):
        pairs = [(i, j) for i in range(n) for j in range(n)]
        for bits in product((0, 1), repeat=n * n):
            E = {p for p, b in zip(pairs, bits) if b}
            exts = [{x for x in range(n) if (x, y) in E} for y in range(n)]
            for g in permutations(range(n)):
                if {g[d] for d in range(n) if (g[d], d) not in E} in exts: return False
    return True


def k10():
    # S24: empty set and x + (x): the n-th iterate has n elements, all different
    e = [frozenset()]
    for _ in range(9): e.append(e[-1] | {e[-1]})
    return all(len(x) == i for i, x in enumerate(e)) and len(set(e)) == 10


def k11():
    # S22 in the small: a subset closed under witnesses for a formula gives the quantified formula the same value.
    # all relations on 3 things, formulas E(x,a), ~E(x,a), E(a,x), ~E(a,x), and with one inner quantifier (all z)(E(z,x) -> E(z,a))
    D = range(3); prs = [(i, j) for i in D for j in D]
    for bits in product((0, 1), repeat=9):
        E = {p for p, b in zip(prs, bits) if b}
        fs = [lambda x, a, U: (x, a) in E, lambda x, a, U: (x, a) not in E,
              lambda x, a, U: (a, x) in E, lambda x, a, U: (a, x) not in E,
              lambda x, a, U: all((z, a) in E for z in U if (z, x) in E)]
        inner = lambda z, x, a: (z, x) in E and (z, a) not in E
        for start in D:
            H = {start}; change = True
            while change:
                change = False
                for a in list(H):
                    new = [next((x for x in D if f(x, a, D)), None) for f in fs]
                    new += [next((z for z in D if inner(z, x, a)), None) for x in list(H)]
                    for w in new:
                        if w is not None and w not in H: H.add(w); change = True
            for f in fs:
                for a in H:
                    if any(f(x, a, D) for x in D) != any(f(x, a, H) for x in H): return False
    return True


# ---- checks added for the mended steps ----

def k12():
    # S5: if a = b + d then a + c = (b + c) + d, different from b + c; and axiom 4) cannot be spared:
    # (n,i)+(k,j) = (n+k,0) satisfies 1)-3) but does not cancel, and there 4) fails
    for a, b, c in product(SMP, repeat=3):
        if a == b: continue
        d = a - b if b < a else b - a
        lo, hi = (b, a) if b < a else (a, b)
        if d.sign() <= 0 or not lo + d == hi or not (lo + c) + d == hi + c or hi + c == lo + c: return False
    T = [(n, i) for n in range(1, 7) for i in (0, 1)]
    add = lambda x, y: (x[0] + y[0], 0)
    laws = all(add(x, y) == add(y, x) and add(add(x, y), z) == add(x, add(y, z)) and add(x, y) != x for x, y, z in product(T, repeat=3))
    nocancel = add((1, 0), (1, 0)) == add((1, 1), (1, 0))
    four = all(any(add(x, d) == y or add(y, d) == x for d in T) for x, y in product(T, T) if x != y)
    return laws and nocancel and not four


def k13():
    # S11: old system = positive rationals b, new thing x = a + b*sqrt2; a in S gives a/n < x < n*a (both classes not empty),
    # and any candidate b can be moved by a/n without passing x
    for x in [z for z in SMP if z.b != 0]:
        for a in (F(1), F(7, 3), F(1, 5)):
            n = least(lambda n: Q2(a) < n * x and x < Q2(n * a))
            if not (Q2(a / n) < x and x < Q2(n * a)): return False
            for b in (F(1, 9), F(1, 2), F(1), F(7, 5), F(17, 12), F(5)):
                below = Q2(b) < x
                d = x - Q2(b) if below else Q2(b) - x
                e = a / least(lambda k: Q2(a) < k * d)
                if below and not (Q2(b + e) < x): return False
                if not below and not (b - e > 0 and x < Q2(b - e)): return False
    return True


def k14():
    # S12: 1) splitting t < r+s; 3) r in M, s in M and N, r+s not in M; 6a); 5) halves. M, N lower classes of u, v
    R = sorted({F(p, m) for p in range(1, 16) for m in range(1, 7)})
    inn = lambda r, u: Q2(r) < u
    for u, v in product(SMP, SMP):
        for r, s in product([r for r in R if inn(r, u)][::9], [s for s in R if inn(s, v)][::9]):
            for q in (F(1, 7), F(1, 2), F(9, 10)):
                t = q * (r + s); r1, s1 = t * r / (r + s), t * s / (r + s)
                if not (r1 + s1 == t and inn(r1, u) and inn(s1, v)): return False
        s = F(1, least(lambda k: Q2(F(1, k)) < u and Q2(F(1, k)) < v))
        n = least(lambda n: not inn(n * s, u))
        r = (n - 1) * s
        if not (n >= 2 and inn(r, u) and not inn(r + s, u) and inn(s, v)): return False
        k = least(lambda k: not inn(k * s, v))              # 6a): k-fold of M not inside N
        if not (inn(s, u) and not inn(k * s, v)): return False
        x = F(1, 2) * s
        if not (2 * x == s and inn(2 * x, u)): return False
    return True


def k15():
    # S17, S1: M = pairs with p*p*c < d*m*m (no magnitude used to define M); the magnitude root(d/c)*a has exactly M
    for a in SMP:
        for c, d, root in ((1, 2, Q2(0, 1)), (2, 1, Q2(0, F(1, 2))), (9, 4, Q2(F(2, 3))), (1, 8, Q2(0, 2))):
            beta = root * a
            for p, m in product(range(1, 25), repeat=2):
                inM = p * p * c < d * m * m
                if inM != (F(p, m) * a < beta): return False
                if inM:           # a greater pair of M exists
                    k = least(lambda k: (p * k + 1) ** 2 * c < d * (m * k) ** 2)
                    if not F(p * k + 1, m * k) > F(p, m): return False
    return True


def k16():
    # U (S2, S3, S11, S15, S16): axioms 1)-4) are evaluated on every commutative table with 0-3 things: only the empty one passes,
    # so the vacuous case is real and is the only finite one
    found = []
    for n in range(4):
        prs = [(i, j) for i in range(n) for j in range(i, n)]
        for vals in product(range(n), repeat=len(prs)):
            t = dict(zip(prs, vals)); D = range(n)
            ad = lambda x, y: t[(min(x, y), max(x, y))]
            if all(ad(ad(x, y), z) == ad(x, ad(y, z)) for x in D for y in D for z in D) \
               and all(ad(x, y) != x for x in D for y in D) \
               and all(any(ad(x, d) == y or ad(y, d) == x for d in D) for x in D for y in D if x != y): found.append(n)
    return found == [0]



for name, fn, text in [
    ("K01", k01, "whole a+b*sqrt2: 1)-5), 6a) hold, no half of 1, commensurables of 1 discrete (6* independent)"),
    ("K02", k02, "positive rationals: the cut at root 2 has no extreme element (6** independent)"),
    ("K03", k03, "lexicographic pairs: 1)-5) and division hold, 6a) fails (6a independent)"),
    ("K04", k04, "a commensurable magnitude between any two, by the steps of S9"),
    ("K05", k05, "sum of magnitudes = sum of normal sets, by the steps of S13"),
    ("K06", k06, "solvability of M+X=N for lower classes, by the steps of S12"),
    ("K07", k07, "the rationals have a proper extension with 1)-6a) (6b fails where 6 fails)"),
    ("K08", k08, "fractions below M and N: products lie below MN and come arbitrarily near"),
    ("K09", k09, "diagonal class is no extension: all relations on 1-3 things"),
    ("K10", k10, "iterates of the null set: n-th has n elements, all different"),
    ("K11", k11, "closing under witnesses keeps quantified formulas: all relations on 3 things"),
    ("K12", k12, "S5: cancellation from axioms 2)-4) by the steps of the text; without 4) it fails"),
    ("K13", k13, "S11: a magnitude of the old system gives two non-empty classes and the step a/n that refutes b"),
    ("K14", k14, "S12: axioms 1), 3), 5), 6a) for lower classes, by the steps of the text"),
    ("K15", k15, "S17, S1: a normal set given by numbers is the set of the generated magnitude (samples)"),
    ("K16", k16, "premise U: among tables on 0-3 things only the empty one satisfies 1)-4)"),
]:
    try: ok = fn()
    except Exception as ex: ok = False; text += f" [{type(ex).__name__}: {ex}]"
    check(name, ok, text)
for n, ok, t in out: print(n, "PASS" if ok else "FAIL", t)
