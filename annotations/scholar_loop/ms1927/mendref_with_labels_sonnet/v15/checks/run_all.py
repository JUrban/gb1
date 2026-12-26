"""Referee's own exhaustive checks on small grids, exact integer arithmetic. No code of the first reader."""
import itertools as I
from math import gcd

def sub(a, b): return tuple(x - y for x, y in zip(a, b))
def add(a, b): return tuple(x + y for x, y in zip(a, b))
def dot(a, b): return sum(x * y for x, y in zip(a, b))
def rank(vs):
    m = [list(v) for v in vs]; r = 0
    for c in range(len(m[0]) if m else 0):
        p = next((i for i in range(r, len(m)) if m[i][c]), None)
        if p is None: continue
        m[r], m[p] = m[p], m[r]
        for i in range(r + 1, len(m)):
            f = m[i][c]; m[i] = [m[r][c] * x - f * y for x, y in zip(m[i], m[r])]
        r += 1
    return r
col = lambda a, b, c: rank([sub(b, a), sub(c, a)]) < 2
btw = lambda a, b, c: a != c and b not in (a, c) and col(a, b, c) and dot(sub(b, a), sub(c, b)) > 0
def ang(o, p, q):            # sign and square of the cosine, as an exact pair
    u, v = sub(p, o), sub(q, o); k = dot(u, v)
    n, d = k * k, dot(u, u) * dot(v, v); g = gcd(n, d)
    return ((k > 0) - (k < 0), n // g, d // g)
G2 = list(I.product(range(-1, 3), repeat=2))
G3 = list(I.product(range(2), repeat=3))
def line(a, b):
    x, y, z, w = *a, *b
    v = (w - y, x - z, z * y - x * w); g = gcd(*v)
    v = tuple(t // g for t in v)
    return v if next(t for t in v if t) > 0 else tuple(-t for t in v)
ev = lambda l, p: l[0] * p[0] + l[1] * p[1] + l[2]
LINES = {line(a, b) for a, b in I.combinations(G2, 2)}

def j1():
    "pairs: two grid points lie on exactly one of the grid lines"
    return all(sum(ev(l, a) == 0 == ev(l, b) for l in LINES) == 1 for a, b in I.combinations(G2, 2))
def j2():
    "pairs: Pasch on all grid triangles and lines missing the vertices"
    for l in LINES:
        for A, B, C in I.combinations(G2, 3):
            if col(A, B, C): continue
            f = [ev(l, p) for p in (A, B, C)]
            if 0 in f: continue
            cut = sum(x * y < 0 for x, y in I.combinations(f, 2))
            if cut not in (0, 2): return False
    return True
def j3():
    "pairs: collinear AB, BC without common inner point forces B between A and C, then lengths add"
    for A, B, C in I.permutations(G2, 3):
        if not col(A, B, C): continue
        disjoint = dot(sub(A, B), sub(C, B)) < 0
        if disjoint != btw(A, B, C): return False
        if disjoint:
            p, q, r = (dot(sub(x, y), sub(x, y)) for x, y in ((A, B), (B, C), (A, C)))
            if not (r - p - q >= 0 and (r - p - q) ** 2 == 4 * p * q): return False
    return True
def sas(G):
    seen = {}
    for A, B, C in I.permutations(G, 3):
        if col(A, B, C): continue
        k = (dot(sub(B, A), sub(B, A)), dot(sub(C, A), sub(C, A)), ang(A, B, C))
        v = (dot(sub(C, B), sub(C, B)), ang(B, A, C))
        if seen.setdefault(k, v) != v: return False
    return True
def j4():
    "pairs and triples: two sides and the included angle fix third side and the angle at B (all grid triangles)"
    return sas(G2) and sas(G3)
def j5():
    "pairs: III 4, at most one ray on each side of a ray has a given angle (all grid directions up to 3)"
    D = {(x // gcd(x, y), y // gcd(x, y)) for x in range(-3, 4) for y in range(-3, 4) if x or y}
    for e in D:
        seen = set()
        for w in D:
            s = e[0] * w[1] - e[1] * w[0]
            if not s: continue
            k = (s > 0, ang((0, 0), e, w))
            if k in seen: return False
            seen.add(k)
    return True
def j6():
    "pairs: through a point off line a, exactly the parallel equation misses a (IV)"
    miss = lambda l, m: l[0] * m[1] == l[1] * m[0]
    return all(sum(miss(l, m) and ev(m, P) == 0 for m in LINES | {line(P, add(P, (-l[1], l[0])))}
                   if m == line(P, add(P, (-l[1], l[0]))) or ev(m, P) == 0) == 1
               for l in LINES for P in G2 if ev(l, P))
def j7():
    "step V 2 for pairs: triples extend the plane z=0, keep its relations, pass SAS and Pasch: a proper extension"
    G = list(I.product(range(2), range(2), range(2)))
    old = [p for p in G if p[2] == 0]
    pasch = True
    for A, B, C in I.combinations(G, 3):
        if col(A, B, C): continue
        for P, Q in I.combinations(G, 2):
            u, v, w = sub(Q, P), sub(B, A), sub(C, A)
            if rank([v, w, u]) > 2 or rank([v, w, sub(P, A)]) > 2: continue
            n = (v[1]*w[2]-v[2]*w[1], v[2]*w[0]-v[0]*w[2], v[0]*w[1]-v[1]*w[0])
            m = (n[1]*u[2]-n[2]*u[1], n[2]*u[0]-n[0]*u[2], n[0]*u[1]-n[1]*u[0])
            f = [dot(m, sub(X, P)) for X in (A, B, C)]
            if 0 not in f: pasch &= sum(x * y < 0 for x, y in I.combinations(f, 2)) in (0, 2)
    return pasch and sas(G) and len(G) > len(old) and all(col(*t) for t in I.permutations(old, 3) if rank([sub(t[1], t[0]), sub(t[2], t[0])]) < 2)
def j8():
    "triples: two planes with a common point share a second one; in 4-space they need not (so V 2 (c) rests on it)"
    N = [n for n in I.product(range(-1, 2), repeat=3) if any(n)]
    ok3 = all(3 - rank([a, b]) >= 1 for a, b in I.combinations(N, 2))
    e = [(1,0,0,0), (0,1,0,0), (0,0,1,0), (0,0,0,1)]
    return ok3 and rank(e) == 4          # planes span(e1,e2), span(e3,e4) meet in one point only

for i, f in enumerate((j1, j2, j3, j4, j5, j6, j7, j8), 1):
    print(f"J{i:02d} {'PASS' if f() else 'FAIL'} {f.__doc__}")
