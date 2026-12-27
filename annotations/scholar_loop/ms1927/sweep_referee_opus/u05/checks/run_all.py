"""Referee's own checks for u05; shares no code with proof/checks. Exact arithmetic, fixed seed."""
import itertools
import random
from fractions import Fraction as F
from math import isqrt

random.seed(1927)
num = bad = 0


def J(ok, text):
    global num, bad
    num += 1
    bad += not ok
    print("J%02d %s %s" % (num, "PASS" if ok else "FAIL", text))


# ---------- R054
J(all((sum(e) == 0) or (sum(e) > 0 and any(e)) for n in range(1, 7) for e in itertools.product((0, 1), repeat=n)),
  "R054 no two-valued countermodel with 1 to 6 things")


def forced(d0, d1, p0, p1):
    """two states 0<=1, domains d0 in d1, P persistent; is (all x ~P) or (ex x P) forced at 0?"""
    ex = any(x in p0 for x in d0)
    alln = all(x not in p1 for x in d1)      # P persistent, so state 1 decides all later refutations
    return ex or alln


fixed = grow = 0
for n0 in (1, 2, 3):
    for n1 in range(n0, 4):
        d0, d1 = range(n0), range(n1)
        for bits in itertools.product((0, 1), repeat=n1):
            p1 = {x for x in d1 if bits[x]}
            p0 = {x for x in d0 if x in p1}   # decided for the things present at state 0
            if not forced(d0, d1, p0, p1):
                if n1 == n0:
                    fixed += 1
                else:
                    grow += 1
J(fixed == 0 and grow > 0, "R054 two-state models, P decided: forced in every one with fixed domain, refuted in %d growing ones" % grow)

# ---------- R059: cut (sqrt a) = {r > 0 : r^2 < a}; membership in M+N etc. searched directly.
# At a scale D the best x in M is the largest k/D in M, so one candidate a scale settles that scale.
SCALES = [2 ** k for k in range(1, 40, 3)] + [3 ** 9, 10 ** 7]


def isin(r, a):
    return r > 0 and r * r < a


def top(a, D):
    """largest k with k/D in (sqrt a)"""
    k = isqrt((a * D * D).__floor__())
    while F(k, D) ** 2 >= a:
        k -= 1
    return k


def in_sum(r, a, b):
    for D in SCALES:
        x = F(top(a, D), D)
        if x >= r:
            x = F((r * D).__ceil__() - 1, D)
        if isin(x, a) and isin(r - x, b):
            return True
    return False


def in_prod(r, a, b):
    return any(top(a, D) > 0 and isin(r / F(top(a, D), D), b) for D in SCALES)


def in_diff(z, a, b):
    """answer.md, 3): z > 0 and u+z in N for some u outside M; smallest u is best"""
    return z > 0 and any(isin(F(top(a, D) + 1, D) + z, b) for D in SCALES)


def in_inv(z, a):
    """answer.md, 5)"""
    return z > 0 and any(z * F(top(a, D) + 1, D) < 1 for D in SCALES)


def lt_sum(r, a, b):          # r < sqrt a + sqrt b
    t = r * r - a - b
    return t < 0 or t * t < 4 * a * b


def lt_diff(r, a, b):         # r < sqrt b - sqrt a
    t = b - a - r * r
    return t > 0 and 4 * r * r * a < t * t


A = [F(1, 9), F(1, 2), F(1), F(2), F(9, 4), F(3), F(7), F(16)]
R = sorted({F(p, q) for q in range(1, 9) for p in range(1, 8 * q + 1)})
J(all(in_sum(r, a, b) == lt_sum(r, a, b) for a in A for b in A for r in R),
  "R059 M+N is the cut of the sum: %d memberships searched" % (64 * len(R)))
J(all(in_prod(r, a, b) == (r * r < a * b) for a in A for b in A for r in R),
  "R059 MN is the cut of the product: %d memberships searched" % (64 * len(R)))
J(all(in_diff(r, a, b) == lt_diff(r, a, b) for a in A for b in A if a < b for r in R),
  "R059 3) the set X of answer.md is the cut of the difference, all M<N of the sample")
J(all(in_diff(r, a, b) is False for a in A for b in A if a >= b for r in R),
  "R059 3) X is empty when N is not greater than M: no solution the wrong way round")
J(all(in_inv(r, a) == (r * r * a < 1) for a in A for r in R),
  "R059 5) the set X of answer.md is the cut of the reciprocal")
top_set = {(p, m) for m in range(1, 13) for p in range(1, 13) if p < m} | {(1, 1)}
down = all((q, n) in top_set for (p, m) in top_set for q in range(1, 13) for n in range(1, 13) if q * m < p * n)
J(down and (2, 2) not in top_set, "R059 opening: closed under smaller pairs alone does not give closed under equal pairs; 'no greatest' is needed (the sentence has it)")

# ---------- R057, V2: what the step cites (linear order, III1-3, V1, old relations kept) without uniqueness of laying off
# points (x, n, r) in lexicographic order, old point x = (x,0,0); value x+r; class of a segment = value(right)-value(left)


def val(p):
    return p[0] + p[2]


def cls(p, q):
    p, q = min(p, q), max(p, q)
    return val(q) - val(p)


def lay(p, c, side):
    """III1: a point on the given side of p at class c, in the next layer of the same column"""
    return (p[0], p[1] + side, side * c + p[2])


def rnd():
    return (F(random.randint(-9, 9), random.randint(1, 4)), random.randint(-3, 3), F(random.randint(-9, 9), random.randint(1, 4)))


ok1 = ok3 = okV = okold = True
for _ in range(5000):
    p, q, s = rnd(), rnd(), rnd()
    if p == q:
        continue
    c = cls(p, q)
    for side in (1, -1):
        t = lay(s, c, side)
        ok1 &= (t > s if side > 0 else t < s) and cls(s, t) == c
    a, b, d = sorted([p, q, s])
    ok3 &= cls(a, b) + cls(b, d) == cls(a, d)
    # V1: from p towards q one laying-off of a segment of class e passes q: same value in a farther column
    e = cls(q, s) if q != s else c
    side = 1 if q > p else -1
    far = q[0] + side
    t = (far, 0, val(p) + side * e - far)
    okV &= (t > q if side > 0 else t < q) and cls(p, t) == e
    x, y = (p[0], 0, F(0)), (q[0], 0, F(0))
    okold &= (x < y) == (p[0] < q[0]) and cls(x, y) == abs(p[0] - q[0])
J(ok1 and ok3 and okV and okold,
  "R057 V2 countermodel: a proper extension of the line keeps order, old congruence, III1-3 and V1 (some laying-off passes), laying-off not unique")
T0, P0 = (F(0), 0, F(0)), (F(0), 0, F(1))
J(all(T0 < P0 < (F(1, k), 0, F(0)) for k in range(1, 500)) and cls(T0, P0) == cls(T0, (F(1), 0, F(0))),
  "R057 V2 in it TP lies inside every old interval at T and is yet congruent to the unit segment: 'inside' does not give 'shorter'")
# with unique laying-off (translations of Q x Q, lexicographic) the same position of P breaks V1, as the step wants
J(all((F(0), N * F(1)) < (F(1), F(0)) for N in range(1, 2000)),
  "R057 V2 with unique laying-off N copies of such a TP stay below the unit (N < 2000)")

# ---------- R057: the axioms themselves on points of space


def dot(u, v):
    return sum(a * b for a, b in zip(u, v))


def add(u, v, k=1):
    return tuple(a + k * b for a, b in zip(u, v))


def cross(u, v):
    return (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])


def pt():
    return tuple(F(random.randint(-6, 6)) for _ in range(3))


ok = True
n = 0
while n < 1500:
    a, b, c, d = pt(), pt(), pt(), pt()
    N = cross(add(b, a, -1), add(c, a, -1))
    if N == (0, 0, 0):
        continue
    t = F(random.randint(1, 9), 10)
    m = add(a, add(b, a, -1), t)                         # point of side AB
    u = add(add(b, a, -1), add(c, a, -1), F(random.randint(-9, 9), 7))
    w = cross(N, u)                                      # line m + s u in the plane: dot(w, x-m) = 0
    f = [dot(w, add(x, m, -1)) for x in (a, b, c)]
    if 0 in f:
        continue
    hits = 0
    for (p, fp), (q, fq) in (((a, f[0]), (c, f[2])), ((b, f[1]), (c, f[2]))):
        if fp != fq:
            s = fp / (fp - fq)
            z = add(p, add(q, p, -1), s)
            hits += 0 < s < 1 and dot(N, add(z, a, -1)) == 0 and cross(u, add(z, m, -1)) == (0, 0, 0)
    ok &= hits == 1
    n += 1
J(ok, "R057 Pasch: 1500 random triangles in space, the line meets exactly one other side, meeting point computed")

circ = sorted({(F(p * p - q * q, p * p + q * q) * s1, F(2 * p * q, p * p + q * q) * s2)
               for p in range(1, 9) for q in range(1, 9) for s1 in (1, -1) for s2 in (1, -1)})
frames = [((F(2, 3), F(1, 3), F(2, 3)), (F(-2, 3), F(2, 3), F(1, 3))), ((F(3, 5), F(4, 5), F(0)), (F(0), F(0), F(1)))]
ok = True
for u, v in frames:
    rays = [tuple(x * i + y * j for i, j in zip(u, v)) for x, y in circ]
    for (x, y) in circ:
        if y > 0:
            ok &= sum(dot(r, u) == x and dot(r, v) > 0 and dot(r, r) == 1 for r in rays) == 1
J(ok, "R057 III4: in two rational frames exactly one of %d unit rays on the given side has the given cosine" % len(circ))

ok = True
n = 0
while n < 1500:
    a, b, c = pt(), pt(), pt()
    ab, ac, bc = add(b, a, -1), add(c, a, -1), add(c, b, -1)
    if cross(ab, ac) == (0, 0, 0):
        continue
    # inner product at B from the three data of III5 alone (AB^2, AC^2, AB.AC)
    e, g, h = dot(ab, ab), dot(ac, ac), dot(ab, ac)
    ok &= dot(add(a, b, -1), bc) == e - h and dot(bc, bc) == e + g - 2 * h
    n += 1
J(ok, "R057 III5: side BC and the angle at B depend only on the two sides and the angle at A (1500 triangles)")

print("own checks passed: %d of %d" % (num - bad, num))
