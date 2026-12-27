"""Checks for u05 (R054, R057, R059). Exact arithmetic; random samples use a fixed seed.
"sample" in a line means: the witness construction of answer.md is tried, not proved."""
import itertools, random
from fractions import Fraction as F

random.seed(5)
n_fail = 0
count = 0


def report(ok, text):
    global n_fail, count
    count += 1
    n_fail += not ok
    print("K%02d %s %s" % (count, "PASS" if ok else "FAIL", text))


# ---------------- R054: a natural-deduction derivation, checked line by line
P = ("P", "x")
Pa = ("P", "a")
EX = ("ex", "x", P)
ALLN = ("all", "x", ("not", P))
GOAL = ("or", ALLN, EX)
BOT = ("bot",)


def inst(f, v, t):
    if f[0] == "P":
        return ("P", t if f[1] == v else f[1])
    if f[0] in ("all", "ex"):
        return f if f[1] == v else (f[0], f[1], inst(f[2], v, t))
    return (f[0],) + tuple(inst(g, v, t) for g in f[1:])


def free(f):
    if f[0] == "P":
        return {f[1]}
    if f[0] in ("all", "ex"):
        return free(f[2]) - {f[1]}
    return set().union(*[free(g) for g in f[1:]]) if f[1:] else set()


def check(proof):
    """line = (formula, set of open assumptions, rule, args); only these rules."""
    L = []
    for f, hyp, rule, args in proof:
        hyp = frozenset(hyp)
        a = [L[i] for i in args]
        if rule == "assume":
            ok = hyp == {f}
        elif rule == "lem":
            ok = f[0] == "or" and f[2] == ("not", f[1]) and not hyp
        elif rule == "exI":
            ok = f[0] == "ex" and a[0][0] == inst(f[2], f[1], "a") and hyp == a[0][1]
        elif rule == "notE":
            ok = f == BOT and a[1][0] == ("not", a[0][0]) and hyp == a[0][1] | a[1][1]
        elif rule == "notI":
            ok = f[0] == "not" and a[0][0] == BOT and hyp == a[0][1] - {f[1]}
        elif rule == "allI":
            ok = (f[0] == "all" and a[0][0] == inst(f[2], f[1], "a") and hyp == a[0][1]
                  and all("a" not in free(h) for h in hyp) and "a" not in free(f))
        elif rule == "orI":
            ok = f[0] == "or" and a[0][0] in f[1:] and hyp == a[0][1]
        elif rule == "orE":
            d, l, r = a
            ok = (d[0][0] == "or" and l[0] == f and r[0] == f
                  and hyp == d[1] | (l[1] - {d[0][1]}) | (r[1] - {d[0][2]}))
        else:
            ok = False
        if not ok:
            return False
        L.append((f, hyp))
    return bool(L) and L[-1] == (GOAL, frozenset())


NEX = ("not", EX)
proof = [
    (("or", EX, NEX), [], "lem", []),                  # 0
    (EX, [EX], "assume", []),                          # 1
    (GOAL, [EX], "orI", [1]),                          # 2
    (NEX, [NEX], "assume", []),                        # 3
    (Pa, [Pa], "assume", []),                          # 4
    (EX, [Pa], "exI", [4]),                            # 5
    (BOT, [Pa, NEX], "notE", [5, 3]),                  # 6
    (("not", Pa), [NEX], "notI", [6]),                 # 7
    (ALLN, [NEX], "allI", [7]),                        # 8
    (GOAL, [NEX], "orI", [8]),                         # 9
    (GOAL, [], "orE", [0, 2, 9]),                      # 10
]
bad = [l for l in proof]
bad[8] = (ALLN, [Pa], "allI", [4])
report(check(proof) and not check(bad), "R054 derivation from one instance of excluded middle accepted; a broken one refused")

ok = all(all(not x for x in ext) or any(ext) for n in (1, 2) for ext in itertools.product([0, 1], repeat=n))
report(ok, "R054 true in every two-valued structure of 1 and 2 elements (one predicate: these decide it)")

# two states 0 <= 1; domain grows from {a} to {a,b}; P true of b only, at state 1
dom = {0: ["a"], 1: ["a", "b"]}
ext = {0: set(), 1: {"b"}}
later = {0: [0, 1], 1: [1]}
ex_root = any(d in ext[0] for d in dom[0])
alln_root = all(d not in ext[u] for w in later[0] for d in dom[w] for u in later[w])
decided = all((d in ext[w]) or all(d not in ext[u] for u in later[w]) for w in (0, 1) for d in dom[w])
report(decided and not ex_root and not alln_root, "R054 growing domain, P decided for each thing present: alternative not forced")


# ---------------- R059
def rq():
    return F(random.randint(1, 60), random.randint(1, 60))


def below(v):
    return F(random.randint(1, 999), 1000) * v


# sign for sign: M = N = {(p,m): p < m}
B = 40
one = [(p, m) for m in range(1, B) for p in range(1, m)]
S = {(p * n + q * m, m * n) for p, m in one for q, n in one}
T = {(p * q, m * n) for p, m in one for q, n in one}
report((4, 4) in S and (1, 2) not in {s for s in S if s[1] == 2 and s[0] < 1} and (1, 2) not in S
       and (9, 16) in T and (1, 2) not in T,
       "R059 sign for sign the sum and product of (1),(1) miss (1,2) although they hold larger pairs")

ok1 = ok2 = ok3 = True
for _ in range(20000):
    x, y, z, x2 = rq(), rq(), rq(), rq()
    w = below(x + y)
    s, t = w * x / (x + y), w * y / (x + y)
    ok1 &= s + t == w and 0 < s < x and 0 < t < y
    w = below(x * y)
    ok2 &= 0 < w / y < x and (w / y) * y == w
    m = max(x, x2)
    ok3 &= x * y + x2 * z <= m * (y + z)
report(ok1, "R059 sum set closed downward: s = wx/(x+y), t = wy/(x+y) (sample)")
report(ok2, "R059 product set closed downward: s = w/y (sample)")
report(ok3, "R059 distributive law: x1 y + x2 z <= max(x1,x2)(y+z) (sample)")

# cuts given by membership tests, rational and irrational boundaries
cuts = [lambda r, v=v: r < v for v in (F(1, 7), F(1), F(5, 3), F(40))]
cuts += [lambda r, v=v: r * r < v for v in (F(1, 50), F(2), F(10), F(900))]


def elem(c):
    r = F(1)
    while not c(r):
        r /= 2
    return r


def outside(c):
    r = F(1)
    while c(r):
        r *= 2
    return r


def higher(c, r):
    h = F(1)
    while not c(r + h):
        h /= 2
    return r + h


def straddle(c, x0, h):
    """last x0 + k h inside c (Archimedes)"""
    hi = 1
    while c(x0 + hi * h):
        hi *= 2
    lo = 0
    while hi - lo > 1:
        mid = (lo + hi) // 2
        lo, hi = (mid, hi) if c(x0 + mid * h) else (lo, mid)
    return x0 + lo * h


ok = True
for M in cuts:
    for _ in range(100):
        y = rq()
        x = straddle(M, elem(M), y)
        ok &= M(x) and not M(x + y)
    for _ in range(100):
        w = below(elem(M))
        y = below(w)
        ok &= M(w - y) and (w - y) + y == w
report(ok, "R059 axiom 2: M inside M+N, and some x+y outside M (sample)")

ok = True
tried = 0
for M, N in itertools.permutations(cuts, 2):
    c = straddle(N, elem(N), F(1, 1000))
    if M(c):          # need N not inside M
        continue
    for _ in range(40):
        w = elem(N)
        for _ in range(random.randint(0, 12)):
            w = higher(N, w)
        if M(w):
            # z0 in X: b' - b with b in N outside M
            b = c
            z0 = higher(N, b) - b
            d = min(z0, w) / 2
            x, z, a = w - d, d, b
        else:
            w1 = higher(N, w)
            h = (w1 - w) / 2
            x = straddle(M, min(elem(M), w / 2), h)
            a, z = x + h, w - x
        tried += 1
        ok &= M(x) and not M(a) and z > 0 and N(a + z) and x + z == w
report(ok and tried > 500, "R059 axiom 3: every w of N is x+z with x in M, z in X (sample, %d cases)" % tried)

ok = True
for M in cuts:
    x0 = elem(M)
    for _ in range(100):
        w = below(F(1))
        h = x0 * (1 / w - 1) / 2
        x = straddle(M, x0, h)
        u = x + h
        z = w / x
        ok &= M(x) and not M(u) and z * u < 1 and x * z == w
        u2 = outside(M) + rq()
        ok &= below(elem(M)) * below(1 / u2) < 1
report(ok, "R059 axiom 5: inverse set X gives M.X = (1), both inclusions (sample)")

ok = True
for M in cuts:
    u = outside(M)
    k = int(u) + 1
    ok &= u < k and not M(u)
    for _ in range(100):
        r = F(random.randint(1, 4000), random.randint(1, 60))
        # (r) proper part of M  <=>  r in M
        if M(r):
            ok &= higher(M, r) > r
        else:
            ok &= not M(r + rq())
report(ok, "R059 axioms 6 and 7: k above an outside pair; (m/n) below M iff (m,n) in M (sample)")


# ---------------- R057  (identities of degree <= 2 in each variable: the grid {0,1,2} is a proof)
def grid(n, f):
    return all(f(*v) for v in itertools.product(range(3), repeat=n))


def dot(a, b):
    return sum(i * j for i, j in zip(a, b))


def sub(a, b):
    return tuple(i - j for i, j in zip(a, b))


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


report(grid(6, lambda *v: dot(sub(v[:3], v[3:]), sub(v[:3], v[3:]))
            == dot(v[:3], v[:3]) + dot(v[3:], v[3:]) - 2 * dot(v[:3], v[3:])),
       "R057 III5: law of cosines, identity")
report(grid(6, lambda *v: dot(cross(v[:3], v[3:]), v[:3]) == 0 and dot(cross(v[:3], v[3:]), v[3:]) == 0
            and dot(cross(v[:3], v[3:]), cross(v[:3], v[3:]))
            == dot(v[:3], v[:3]) * dot(v[3:], v[3:]) - dot(v[:3], v[3:]) ** 2),
       "R057 I, III4: cross product orthogonal to both, Lagrange identity")
# Gram: u.u = n.n = 1, u.n = 0
report(grid(2, lambda c, s: c * c * 1 + 2 * c * s * 0 + s * s * 1 == c * c + s * s and c * 1 + s * 0 == c),
       "R057 III4: cu+sn has length^2 c^2+s^2 and product c with u")
report(grid(2, lambda t, L: t * L + (1 - t) * L == L), "R057 III3: the two parts t, 1-t of a segment add to the whole")
ok = True
for fa, fc in itertools.product([1, -1], repeat=2):
    fb = -fa
    ok &= ((fa * fc < 0) + (fb * fc < 0)) == 1
report(ok, "R057 II4 Pasch: all sign cases, the line leaves through exactly one other side")

print("checks passed: %d of %d" % (count - n_fail, count))
