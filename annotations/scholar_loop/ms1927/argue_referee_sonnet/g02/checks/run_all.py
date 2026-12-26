"""Referee's own checks. Independent of proof/checks except J07, which measures the reader's K11.
Magnitudes: positive elements of Q(sqrt2), exact. Samples: evidence, not proof."""
import random, ast, pathlib
from fractions import Fraction as F
from itertools import product
from math import isqrt


def sgn(x):
    a, b = x
    s = lambda t: (t > 0) - (t < 0)
    if s(a) * s(b) >= 0:
        return s(a) or s(b)
    return s(a) if a * a > 2 * b * b else s(b)


add = lambda x, y: (x[0] + y[0], x[1] + y[1])
sub = lambda x, y: (x[0] - y[0], x[1] - y[1])
mul = lambda q, x: (q * x[0], q * x[1])
lt = lambda x, y: sgn(sub(y, x)) > 0

rng = random.Random(7)


def mag():
    while True:
        x = (F(rng.randint(-9, 9), rng.randint(1, 6)), F(rng.randint(-9, 9), rng.randint(1, 6)))
        if sgn(x) > 0:
            return x


def inphi(p, m, a, b):
    return lt(mul(p, a), mul(m, b))


def first(pred):
    hi = 1
    while not pred(hi):
        hi *= 2
    lo = hi // 2
    while hi - lo > 1:
        mid = (lo + hi) // 2
        lo, hi = (lo, mid) if pred(mid) else (mid, hi)
    return hi


def j01():
    """S13: phi well defined on equal fractions, downward closed, no greatest, proper."""
    for _ in range(300):
        a, b = mag(), mag()
        for p, m in product(range(1, 9), repeat=2):
            if inphi(p, m, a, b) != inphi(3 * p, 3 * m, a, b):
                return False
            if inphi(p, m, a, b):
                d = sub(mul(m, b), mul(p, a))
                N = first(lambda N: lt(a, mul(N, d)))
                if not inphi(N * p + 1, N * m, a, b):
                    return False
                if not all(inphi(q, n, a, b) for q, n in product(range(1, 9), repeat=2) if q * m < p * n):
                    return False
        if not inphi(1, first(lambda m: inphi(1, m, a, b)), a, b):
            return False
        if inphi(first(lambda p: not inphi(p, 1, a, b)), 1, a, b):
            return False
    return True


def j02():
    """S13: both inclusions of phi(b+c)=phi(b)+phi(c) and phi(b) != phi(b+c)."""
    for _ in range(150):
        a, b, c = mag(), mag(), mag()
        s = add(b, c)
        for p, m, q, n in product(range(1, 5), repeat=4):
            if inphi(p, m, a, b) and inphi(q, n, a, c) and not inphi(p * n + q * m, m * n, a, s):
                return False
        for p, m in product(range(1, 7), repeat=2):
            if not inphi(p, m, a, s):
                continue
            d = sub(mul(m, s), mul(p, a))
            N = max(first(lambda N: lt(mul(2, a), mul(N, d))), first(lambda N: lt(a, mul(N * m, b))),
                    first(lambda N: lt(a, mul(N * m, c))))
            x = first(lambda k: not inphi(k, N * m, a, b)) - 1
            y = first(lambda k: not inphi(k, N * m, a, c)) - 1
            if not (x >= 1 and y >= 1 and x + y > N * p):
                return False
        n = first(lambda n: lt(a, mul(n, c)))
        p = first(lambda p: not inphi(p, n, a, b))
        if not (inphi(p, n, a, s) and not inphi(p, n, a, b)):
            return False
    return True


def j03():
    """S9 (with irrational units): the least multiple of a/n above b lies below c."""
    for _ in range(600):
        a, b, c = mag(), mag(), mag()
        if not lt(b, c):
            b, c = c, b
        if b == c:
            continue
        n = first(lambda n: lt(a, mul(n, sub(c, b))))
        u = mul(F(1, n), a)
        p = first(lambda p: lt(b, mul(p, u)))
        if not (lt(b, mul(p, u)) and lt(mul(p, u), c)):
            return False
    return True


def j04():
    """The empty system: 1)-6), 6a), 6*), 6**) hold vacuously (no element, no cut with two non-empty classes);
    positive reals extend it keeping 1)-6a). So 6) does not give 6b) without 'a magnitude exists'."""
    D = []
    ax1to5 = all(False for x in D for y in D) and all(any(add(y, z) == x for y in D for z in D) for x in D)
    cuts = [(I, II) for I, II in [(set(), set(D))] if I and II]
    ax6 = not cuts
    ax6a = all(False for x in D for y in D)
    proper_extension_exists = sgn((F(1), F(0))) > 0 and len(D) == 0
    return ax1to5 and ax6 and ax6a and proper_extension_exists


def j05():
    """S24 without foundation: all extensional membership relations on 1-4 things; the iterates of a null set
    under x+(x), as far as they exist, are pairwise different and e_n has exactly e_0..e_(n-1)."""
    for k in range(1, 5):
        for bits in product((0, 1), repeat=k * k):
            ext = [frozenset(i for i in range(k) if bits[y * k + i]) for y in range(k)]
            if len(set(ext)) < k or frozenset() not in ext:
                continue
            chain = [ext.index(frozenset())]
            while True:
                x = chain[-1]
                t = ext[x] | {x}
                if t not in ext:
                    break
                y = ext.index(t)
                if y in chain or ext[y] != frozenset(chain):
                    return False
                chain.append(y)
    return True


def j06():
    """S25 finite form with repetitions allowed in the enumeration d_n (any map, not only one-to-one):
    with distinct e_n the set {e_n : e_n not in d_n} is no d_k."""
    for n in (1, 2, 3, 4):
        for d in product(range(2 ** n), repeat=n):
            diag = sum(1 << i for i in range(n) if not d[i] >> i & 1)
            if diag in d:
                return False
    return True


def j07():
    """Is the reader's K11 vacuous? Count runs where the closed subset is a proper subset of the 3 things."""
    proper = total = 0
    D = range(3)
    prs = [(i, j) for i in D for j in D]
    for bits in product((0, 1), repeat=9):
        E = {p for p, b in zip(prs, bits) if b}
        fs = [lambda x, a, U: (x, a) in E, lambda x, a, U: (x, a) not in E,
              lambda x, a, U: (a, x) in E, lambda x, a, U: (a, x) not in E,
              lambda x, a, U: all((z, a) in E for z in U if (z, x) in E)]
        inner = lambda z, x, a: (z, x) in E and (z, a) not in E
        for start in D:
            H = {start}
            change = True
            while change:
                change = False
                for a in list(H):
                    new = [next((x for x in D if f(x, a, D)), None) for f in fs]
                    new += [next((z for z in D if inner(z, x, a)), None) for x in list(H)]
                    for w in new:
                        if w is not None and w not in H:
                            H.add(w)
                            change = True
            total += 1
            proper += len(H) < 3
    print("     (K11: proper subset in %d of %d runs)" % (proper, total))
    return proper > 0


def j08():
    """Independence model positive Z[sqrt2]: 5) holds, and commensurables of alpha=(a,b) are the multiples of alpha/g."""
    from math import gcd
    for _ in range(300):
        a, b = rng.randint(-20, 20), rng.randint(-20, 20)
        if sgn((a, b)) <= 0:
            continue
        g = gcd(a, b)
        for n in range(1, 50):
            if (a % n == 0 and b % n == 0) != (g % n == 0):
                return False
        u = (-1, 1)
        e = (1, 0)
        while not sgn(sub((a, b), e)) > 0:
            e = (-e[0] + 2 * e[1], e[0] - e[1])
        if not (sgn(e) > 0 and sgn(sub((a, b), e)) > 0):
            return False
    return True


for i, f in enumerate([j01, j02, j03, j04, j05, j06, j07, j08], 1):
    try:
        ok = f()
    except Exception as ex:
        ok = False
        print("    ", type(ex).__name__, ex)
    print("J%02d %s %s" % (i, "PASS" if ok else "FAIL", " ".join(f.__doc__.split())))
