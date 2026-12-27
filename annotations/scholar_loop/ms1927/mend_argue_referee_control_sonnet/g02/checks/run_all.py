"""Referee checks, independent of proof/checks. Exact arithmetic. Samples and small cases only."""
from fractions import Fraction as F
from itertools import product
from math import isqrt, gcd
import random


def sgn(a, b):  # sign of a + b*sqrt2
    s = lambda x: (x > 0) - (x < 0)
    if s(a) * s(b) >= 0:
        return s(a) or s(b)
    return s(a) if a * a > 2 * b * b else s(b)


def lt(x, y): return sgn(y[0] - x[0], y[1] - x[1]) > 0
def add(x, y): return (x[0] + y[0], x[1] + y[1])
def sm(k, x): return (k * x[0], k * x[1])
def mul(x, y): return (x[0] * y[0] + 2 * x[1] * y[1], x[0] * y[1] + x[1] * y[0])


ONE = (F(1), F(0))
SMP = [(F(a), F(b)) for a, b in [(1, 0), (2, 0), (F(1, 3), 0), (0, 1), (-1, 1), (3, -2), (F(7, 5), 0), (F(1, 2), F(1, 3))]]


def below(p, m, a, b):  # pair (p,m) in phi(b) with unit a
    return lt(sm(p, a), sm(m, b))


def top(a, b, m):  # greatest p>=0 with p*a < m*b
    hi = 1
    while below(hi, m, a, b):
        hi *= 2
    lo = 0
    while hi - lo > 1:
        mid = (lo + hi) // 2
        lo, hi = (mid, hi) if below(mid, m, a, b) else (lo, mid)
    return lo


def j01():  # S13: phi(b+c) = phi(b)+phi(c), BOTH inclusions
    n = 0
    for a, b, c in product(SMP[:6], repeat=3):
        for p, m, q, k in product(range(1, 5), repeat=4):
            if below(p, m, a, b) and below(q, k, a, c):
                n += 1
                if not below(p * k + q * m, m * k, a, add(b, c)):
                    return False, "sum of pairs leaves phi(b+c)"
        for p, m in product(range(1, 6), repeat=2):
            if below(p, m, a, add(b, c)):
                N = 1
                while True:
                    x, y = top(a, b, N * m), top(a, c, N * m)
                    if x >= 1 and y >= 1 and x + y > N * p:
                        break
                    N *= 2
                    if N > 10 ** 6:
                        return False, "no N"
                n += 1
    return True, f"{n} instances"


def j02():  # normal sets (lower cuts) satisfy axiom 3: some r in M has r+s outside M (unargued in S12)
    for M, N in product(SMP, repeat=2):
        k = 1
        while not lt((F(2, k), F(0)), N) or not lt((F(1, k), F(0)), M):
            k *= 2
        s = F(1, k)
        t = 1
        while lt((t * s, F(0)), M):
            t += 1
        r = (t - 1) * s
        if not (r > 0 and lt((r, F(0)), M) and lt((s, F(0)), N) and not lt((r + s, F(0)), M)):
            return False, "no witness"
    return True, "witness found for all sample pairs"


def j03():  # empty system: 1)-6a) vacuous, 6 vacuous (no cut with non-empty classes), yet Q+ extends it keeping 1)-6a)
    S = []
    cuts = [None for _ in S]
    Q = sorted({F(p, q) for p in range(1, 6) for q in range(1, 6)})
    ok = not cuts and all(x + y != x and x / 2 + x / 2 == x for x, y in product(Q, Q))
    ok = ok and all(any(n * x > y for n in range(1, 200)) for x, y in product(Q, Q))
    return ok, "with no magnitude at all 6) holds and 6b) fails: S11/S15 need that a magnitude exists"


def j04():  # S10: without 6a the restricted cut can be empty on one side, so non-emptiness needs 6a
    alpha = (F(0), F(1))  # infinitely small among lexicographic pairs
    comm = [(F(0), F(p, m)) for p in range(1, 30) for m in range(1, 8)]
    II = [x for x in comm if x >= (F(1), F(0))]  # cut I = {x < (1,0)}
    return II == [] and alpha < (F(1), F(0)), "restriction of the cut below (1,0) to commensurables has an empty upper class"


def j05():  # independence of 6** in reader's model a+b*sqrt2 whole: m*(alpha/n) are exactly multiples of alpha/gcd
    for a0, a1 in product(range(-4, 5), repeat=2):
        if sgn(a0, a1) <= 0:
            continue
        g = gcd(a0, a1)
        step = (a0 // g, a1 // g)
        got = set()
        for n in range(1, 13):
            if a0 % n == 0 and a1 % n == 0:
                for m in range(1, 13):
                    got.add((m * a0 // n, m * a1 // n))
        for x in got:
            k = x[0] // step[0] if step[0] else x[1] // step[1]
            if (k * step[0], k * step[1]) != x or k < 1:
                return False, "not a multiple of alpha/gcd"
    return True, "commensurables form a discrete chain, so each of its cuts has a greatest element"


def j06():  # S9 with least p: commensurable strictly between b<c
    n = 0
    for a, b, c in product(SMP, repeat=3):
        if not lt(b, c):
            continue
        k = 1
        d = (c[0] - b[0], c[1] - b[1])
        while not lt(a, sm(k, d)):
            k += 1
        part = sm(F(1, k), a)
        p = 1
        while not lt(b, sm(p, part)):
            p += 1
        n += 1
        if not lt(sm(p, part), c):
            return False, "fails"
    return True, f"{n} instances"


def j07():  # S19: product of normal sets (p13) is phi(M*N), both inclusions
    n = 0
    for M, N in product(SMP, repeat=2):
        MN = mul(M, N)
        for p, m, q, k in product(range(1, 6), repeat=4):
            if below(p, m, ONE, M) and below(q, k, ONE, N):
                n += 1
                if not below(p * q, m * k, ONE, MN):
                    return False, "product leaves phi(MN)"
        for p, m in product(range(1, 6), repeat=2):
            if below(p, m, ONE, MN):
                t = 8
                while True:
                    x, y = top(ONE, M, t), top(ONE, N, t)
                    if F(x * y, t * t) > F(p, m):
                        break
                    t *= 2
                    if t > 10 ** 7:
                        return False, "no factorisation"
                n += 1
    return True, f"{n} instances"


def j08():  # S22: closure under witnesses keeps random formulas of depth 3 on random relations of 5 things
    rnd = random.Random(7)

    def gen(d, v):
        if d == 0 or rnd.random() < 0.25:
            return ("E", rnd.randrange(v), rnd.randrange(v))
        t = rnd.choice(["not", "and", "ex", "ex"])
        if t == "not":
            return ("not", gen(d - 1, v))
        if t == "and":
            return ("and", gen(d - 1, v), gen(d - 1, v))
        return ("ex", v, gen(d - 1, v + 1))

    def ev(f, env, R, U, wit):
        if f[0] == "E":
            return (env[f[1]], env[f[2]]) in R
        if f[0] == "not":
            return not ev(f[1], env, R, U, wit)
        if f[0] == "and":
            a = ev(f[1], env, R, U, wit)
            b = ev(f[2], env, R, U, wit)
            return a and b
        found = None
        for x in U:
            if ev(f[2], env + [x], R, U, None):
                found = x
                break
        if wit is not None and found is not None:
            wit.add(found)
            ev(f[2], env + [found], R, U, wit)
        return found is not None

    D = range(5)
    proper = 0
    for _ in range(300):
        R = {(i, j) for i in D for j in D if rnd.random() < 0.3}
        f = ("ex", 1, gen(2, 2))
        H = {0}
        while True:
            W = set(H)
            # witnesses for every subformula under every assignment from H
            def walk(g, depth):
                if g[0] == "not":
                    walk(g[1], depth)
                elif g[0] == "and":
                    walk(g[1], depth)
                    walk(g[2], depth)
                elif g[0] == "ex":
                    for env in product(sorted(H), repeat=g[1]):
                        for x in D:
                            if ev(g[2], list(env) + [x], R, D, None):
                                W.add(x)
                                break
                    walk(g[2], depth + 1)
            walk(f, 0)
            if W == H:
                break
            H = W
        for a in H:
            if ev(f, [a], R, D, None) != ev(f, [a], R, sorted(H), None):
                return False, "value differs"
        proper += len(H) < 5
    return proper > 0, f"300 cases, {proper} with a proper closed part"


def j09():  # reader's K01: its final assertion is constant whatever the model is
    half = F(1, 2)
    Z = [(F(a), F(b)) for a in range(-7, 8) for b in range(-7, 8)]
    const = half.denominator == 2 and all(not (b == 0 and a.denominator > 1) for a, b in Z)
    return const, "K01's last assertion is true by construction of its sample (whole a, b only)"


def j10():  # S24: iterates of x+(x) are distinct and never self-members
    e = frozenset()
    seen = []
    for i in range(12):
        if e in e or e in seen or len(e) != i:
            return False, "fails"
        seen.append(e)
        e = e | {e}
    return True, "12 iterates"


for i, f in enumerate([j01, j02, j03, j04, j05, j06, j07, j08, j09, j10], 1):
    try:
        ok, t = f()
    except Exception as ex:
        ok, t = False, repr(ex)
    print(f"J{i:02d}", "PASS" if ok else "FAIL", f.__name__, t)
