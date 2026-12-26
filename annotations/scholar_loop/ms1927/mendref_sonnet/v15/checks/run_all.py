"""Referee's own checks: Hilbert's axioms on small lattices with exact integer arithmetic
(finite samples, not proofs), and tests of what two steps of answer.md rest on."""
import itertools, random
from fractions import Fraction as F
from math import gcd

def sub(a, b): return tuple(x - y for x, y in zip(a, b))
def dot(a, b): return sum(x * y for x, y in zip(a, b))
def cross(a, b):
    a = a + (0,) * (3 - len(a)); b = b + (0,) * (3 - len(b))
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def col(a, b, c): return cross(sub(b, a), sub(c, a)) == (0, 0, 0)
def between(a, b, c):
    return a != c and col(a, b, c) and dot(sub(b, a), sub(c, b)) > 0
def d2(a, b): return dot(sub(a, b), sub(a, b))
def ang(v, a, b):
    u, w = sub(a, v), sub(b, v); k = dot(u, w)
    return ((k > 0) - (k < 0), F(k * k, dot(u, u) * dot(w, w)))
G2 = list(itertools.product(range(4), repeat=2))
G3 = list(itertools.product(range(3), repeat=3))
rng = random.Random(1927)
CHECKS = []
def check(f): CHECKS.append(f); return f

def triangles(g):
    return [t for t in itertools.permutations(g, 3) if not col(*t)]

@check
def sas():
    "III5 on all ordered triangles of the 4x4 and 3x3x3 lattices: equal two sides and included angle give equal angle at B and third side"
    seen, n = {}, 0
    for g in (G2, G3):
        for a, b, c in triangles(g):
            key = (d2(a, b), d2(a, c), ang(a, b, c)); val = (ang(b, a, c), d2(b, c)); n += 1
            if seen.setdefault(key, val) != val: return False, n
    return True, n

@check
def segment_add():
    "III3 on all collinear triples with disjoint open segments (4x4, 3x3x3): B is between A and C and the lengths add"
    n = 0
    for g in (G2, G3):
        for a, b, c in itertools.permutations(g, 3):
            if not col(a, b, c): continue
            i = max(range(len(a)), key=lambda k: abs(b[k] - a[k]) + abs(c[k] - a[k]))
            p, q, r = a[i], b[i], c[i]
            disjoint = max(min(p, q), min(q, r)) >= min(max(p, q), max(q, r))
            if disjoint != between(a, b, c): return False, n
            if not disjoint: continue
            x, y, z = d2(a, b), d2(b, c), d2(a, c); n += 1
            if not (z >= x + y and (z - x - y) ** 2 == 4 * x * y): return False, n
    return True, n

def line_eq(p, q):
    a, b = q[1] - p[1], p[0] - q[0]
    return (a, b, a * p[0] + b * p[1])

@check
def pasch_parallel():
    "II4 and IV in the 4x4 lattice plane: every lattice line against every triangle; one parallel through each outside point"
    lines = {}
    for p, q in itertools.combinations(G2, 2):
        a, b, c = line_eq(p, q); g = gcd(gcd(a, b), c)
        s = 1 if (a, b) > (0, 0) else -1
        lines[(s*a//g, s*b//g, s*c//g)] = (a, b, c)
    n = 0
    for a, b, c in lines:
        f = lambda p: a * p[0] + b * p[1] - c
        for A, B, C in itertools.combinations(G2, 3):
            v = [f(A), f(B), f(C)]
            if col(A, B, C) or 0 in v: continue
            n += 1
            if sum(v[i] * v[j] < 0 for i, j in ((0, 1), (0, 2), (1, 2))) not in (0, 2): return False, n
        for P in G2:
            if f(P) == 0: continue
            par = set()                              # primitive directions whose line through P misses a
            for x, y in itertools.product(range(-3, 4), repeat=2):
                if gcd(x, y) != 1: continue
                det = a * x + b * y                  # P + t(x,y) meets a iff det != 0, at t = -f(P)/det
                if det != 0:
                    t = F(-f(P), det)
                    if f((P[0] + t * x, P[1] + t * y)) != 0: return False, n
                else: par.add(max((x, y), (-x, -y)))
            n += 1
            if len(par) != 1: return False, n
    return True, n

@check
def angle_layoff():
    "III4 in the lattice plane: for each angle, base ray and side, the lattice rays with that angle number are at most one, and exactly one for rotations by quarter turns"
    dirs = [(x, y) for x in range(-4, 5) for y in range(-4, 5) if gcd(x, y) == 1]
    o, n = (0, 0), 0
    for e in dirs:
        for side in (1, -1):
            seen = {}
            for w in dirs:
                if cross(e, w)[2] * side > 0:
                    k = ang(o, e, w); n += 1
                    if k in seen: return False, n
                    seen[k] = w
            turned = (-side * e[1], side * e[0])
            if seen.get((0, F(0))) != turned: return False, n
    return True, n

@check
def segment_layoff():
    "III1 uniqueness: on rays with rational unit direction, distinct parameters r>0 give distinct lengths"
    n = 0
    for m, k in itertools.product(range(1, 6), repeat=2):
        t = F(m, k); e = ((1 - t*t) / (1 + t*t), 2*t / (1 + t*t))
        rs = [F(i, j) for i in range(1, 6) for j in range(1, 4)]
        for r, s in itertools.combinations(sorted(set(rs)), 2):
            n += 1
            if not (dot(e, e) == 1 and r*r*dot(e, e) < s*s*dot(e, e)): return False, n
    return True, n

@check
def planes_step_d():
    "V2(d) supplied argument: planes pi through Q, R off pi, two planes through line QR cut pi in two different lines (3x3x3 samples)"
    n = 0
    while n < 4000:
        Q, A, B, R, S, T = rng.sample(G3, 6)
        if col(Q, A, B) or col(Q, R, S) or col(Q, R, T): continue
        np_ = cross(sub(A, Q), sub(B, Q)); na = cross(sub(R, Q), sub(S, Q)); nb = cross(sub(R, Q), sub(T, Q))
        if dot(np_, sub(R, Q)) == 0 or cross(na, nb) == (0, 0, 0): continue
        d1, d3 = cross(np_, na), cross(np_, nb); n += 1
        if d1 == (0, 0, 0) or d3 == (0, 0, 0) or cross(d1, d3) == (0, 0, 0): return False, n
    return True, n

@check
def cited_axioms_too_weak():
    "V2(a) as cited: with every segment congruent to every other, III1-III3 hold on a line, yet a copy of a smaller segment passes r+1; so III1 and III3 alone do not give the bound"
    pts = [F(i, 8) for i in range(0, 25)]
    cong = lambda s, t: True
    iii1 = all(any(cong((0, 1), (a, b)) for b in pts if b > a) for a in pts[:-1])
    r, P, q, end = F(0), F(1, 8), F(1, 4), F(2)          # rP shorter than [r, q]
    copy_of_rP = cong((r, P), (r, end))                  # end lies on the ray and is an admissible copy
    return iii1 and P < q and copy_of_rP and end > r + 1, 1

if __name__ == "__main__":
    for i, f in enumerate(CHECKS, 1):
        try: ok, n = f()
        except Exception as x: ok, n = False, repr(x)
        print(f"J{i:02d} {'PASS' if ok else 'FAIL'} [{n} cases] {f.__doc__}")
