"""Referee's own checks (independent of the first reader's code). Exact integer/rational arithmetic."""
from itertools import combinations, permutations, product
from fractions import Fraction as F
from math import gcd

sub = lambda a, b: tuple(x - y for x, y in zip(a, b))
dot = lambda a, b: sum(x * y for x, y in zip(a, b))
cross = lambda a, b: (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
c2 = lambda a, b: a[0]*b[1] - a[1]*b[0]
G2 = list(product(range(4), repeat=2))
G3 = list(product(range(3), repeat=3))
sg = lambda x: (x > 0) - (x < 0)

def norm(v):
    g = 0
    for x in v: g = gcd(g, x)
    v = tuple(x // g for x in v)
    return v if next(x for x in v if x) > 0 else tuple(-x for x in v)

def line2(a, b):
    d = sub(b, a); return norm((-d[1], d[0], d[1]*a[0] - d[0]*a[1]))
on = lambda l, p: l[0]*p[0] + l[1]*p[1] + l[2]

def tri(G, dim):
    for a, b, c in permutations(G, 3):
        u, w = sub(b, a), sub(c, a)
        if (c2(u, w) if dim == 2 else any(cross(u, w))): yield a, b, c

L2 = {line2(a, b) for a, b in combinations(G2, 2)}

def J01():
    "I1-I2 plane, 4x4 grid: two points lie on exactly one of the lines ax+by=c"
    return all(sum(on(l, a) == 0 and on(l, b) == 0 for l in L2) == 1 for a, b in combinations(G2, 2))

def planes():
    P = {}
    for a, b, c in combinations(G3, 3):
        n = cross(sub(b, a), sub(c, a))
        if any(n):
            n = norm(n); P[(n, dot(n, a))] = 1
    return list(P)
PL = planes()

def J02():
    "I4-I7 space, {0,1,2}^3: one plane per non-collinear triple; meeting planes share a second point"
    pts = {p: frozenset(x for x in G3 if dot(p[0], x) == p[1]) for p in PL}
    for a, b, c in combinations(G3, 3):
        if any(cross(sub(b, a), sub(c, a))) and sum({a, b, c} <= s for s in pts.values()) != 1: return False
    for p, q in combinations(PL, 2):
        com = pts[p] & pts[q]
        if com:
            d = cross(p[0], q[0]); x = next(iter(com)); y = tuple(i+j for i, j in zip(x, d))
            if not (any(d) and dot(p[0], y) == p[1] and dot(q[0], y) == q[1]): return False
    return True

def J03():
    "II4 Pasch, every grid triangle and grid line missing the corners: exactly 0 or 2 sides are cut"
    for a, b, c in combinations(G2, 3):
        if not c2(sub(b, a), sub(c, a)): continue
        for l in L2:
            f = [on(l, p) for p in (a, b, c)]
            if 0 in f: continue
            if sum(f[i]*f[j] < 0 for i, j in ((0, 1), (0, 2), (1, 2))) not in (0, 2): return False
    return True

def btw(a, b, c):
    u, w = sub(b, a), sub(c, a)
    return c2(u, w) == 0 and 0 < dot(u, w) < dot(w, w)

def J04():
    "II1-II3 on the grid: betweenness symmetric, exactly one of three collinear points between"
    for a, b, c in combinations(G2, 3):
        if c2(sub(b, a), sub(c, a)): continue
        if btw(a, b, c) != btw(c, b, a) or btw(b, a, c) + btw(a, b, c) + btw(a, c, b) != 1: return False
    return True

def J05():
    "III3: for collinear grid points B between A and C gives |AB|+|BC|=|AC| (squared test)"
    for a, b, c in permutations(G2, 3):
        if btw(a, b, c):
            x, y, z = (dot(sub(q, p), sub(q, p)) for p, q in ((a, b), (b, c), (a, c)))
            if not (z - x - y >= 0 and (z - x - y)**2 == 4*x*y): return False
    return True

def ang(o, p, q):
    u, w = sub(p, o), sub(q, o); k = dot(u, w)
    return sg(k), F(k*k, dot(u, u)*dot(w, w))
def sas(G, dim):
    seen = {}
    for a, b, c in tri(G, dim):
        key = (dot(sub(b, a), sub(b, a)), dot(sub(c, a), sub(c, a)), ang(a, b, c))
        val = (ang(b, a, c), dot(sub(c, b), sub(c, b)))
        if seen.setdefault(key, val) != val: return False
    return True
def J06():
    "III5 (SAS) exhaustive: all triangle pairs of the 4x4 grid and of {0,1,2}^3"
    return sas(G2, 2) and sas(G3, 3)

def J07():
    "III4 uniqueness: same ray, same side, same angle give the same second ray (grid directions)"
    V = [v for v in product(range(-4, 5), repeat=2) if any(v)]
    for e in V:
        seen = {}
        for w in V:
            s = sg(c2(e, w))
            if s:
                r = (s, ang((0, 0), e, w)); g = gcd(*w); d = (w[0]//g, w[1]//g)
                if seen.setdefault(r, d) != d: return False
    return True

def J08():
    "step (b): D inside AB, P off line AB, line PD not through C meets AC or BC at E != D (grid)"
    for a, b, c in permutations(G2, 3):
        if not c2(sub(b, a), sub(c, a)): continue
        for d in G2:
            if not btw(a, d, b): continue
            for p in G2:
                if p == d: continue
                l = line2(p, d)
                if on(l, a) == 0 or on(l, c) == 0: continue
                if not (on(l, a)*on(l, c) < 0 or on(l, b)*on(l, c) < 0): return False
    return True

def J09():
    "step (d), missing argument: faces at Q of a tetrahedron cut any other plane through Q in two different lines"
    T = [(1, 0, 0), (0, 1, 0), (0, 0, 1)]
    faces = [norm(cross(x, y)) for x, y in combinations(T, 2)]
    for n in product(range(-3, 4), repeat=3):
        if any(n) and norm(n) not in faces:
            if len({norm(cross(n, f)) for f in faces}) < 2: return False
    return True

def J10():
    "step (a) as cited: with ALL segments congruent III1-III3 hold trivially, III5 fails, so III1+III3 cannot bound the copies"
    # III5: same (trivially congruent) sides and same angle at A, different angles at B
    a, b1, b2, c = (0, 0), (1, 0), (3, 0), (0, 1)
    # only the III5 failure is computed; that III1-III3 hold is by inspection
    return ang(a, b1, c) == ang(a, b2, c) and ang(b1, a, c) != ang(b2, a, c)

for f in (J01, J02, J03, J04, J05, J06, J07, J08, J09, J10):
    print(f.__name__, "PASS" if f() else "FAIL", f.__doc__)
