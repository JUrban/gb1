"""Referee's own checks (independent of proof/checks).  Numbers begin with 1.  All samples are bounded."""
import itertools, random, sys
from fractions import Fraction as Fr
from functools import lru_cache
bad = 0
def J(n, ok, msg):
    global bad; bad += not ok
    print(f"J{n:02d} {'PASS' if ok else 'FAIL'} {msg}")
random.seed(2026)

# random formulas in Seq, = and the constant 1; variable 0 is the constant 1
def gen(nv, q, d):
    k = random.choice(["at", "not", "and", "or"] + (["ex", "all"] * 3 if q else [])) if d else "at"
    if q and d and nv <= 3 and random.random() < .3: k = random.choice(["ex", "all"])
    if k == "at": return (random.choice("ES"), random.randrange(nv), random.randrange(nv))
    if k == "not": return ("not", gen(nv, q, d-1))
    if k in ("and", "or"): return (k, gen(nv, q, d-1), gen(nv, q, d-1))
    return (k, gen(nv+1, q-1, d-1))
def ev(f, env, N):
    k = f[0]
    if k == "E": return env[f[1]] == env[f[2]]
    if k == "S": return env[f[2]] == env[f[1]] + 1
    if k == "not": return not ev(f[1], env, N)
    if k == "and": return ev(f[1], env, N) and ev(f[2], env, N)
    if k == "or": return ev(f[1], env, N) or ev(f[2], env, N)
    g = any if k == "ex" else all
    return g(ev(f[1], env+(c,), N) for c in range(1, N+1))

# J01 the statement "no definable relation has S(R)": definable relations of rank <= 2 are constant on far pairs
far = [(10, 20), (20, 10), (11, 30), (30, 11), (25, 14), (14, 25)]
ok, n = True, 1500
for _ in range(n):
    f = gen(3, 2, 5)
    ok &= len({ev(f, (1, x, y), 40) for x, y in far}) == 1
J(1, ok, f"{n} random formulas R(x,y) of rank <= 2 take one value on pairs of both ratio sides (witnesses to 40)")

# J02 the lemma: tuples alike for 2^q satisfy the same formulas of rank q
def key(t, T):
    t = (1,)+t
    return tuple(t[i]-t[j] if abs(t[i]-t[j]) <= T else "far" for i in range(len(t)) for j in range(i))
ok, cnt = True, 0
for q in (1, 2):
    cls = {}
    for t in itertools.product(range(1, 17), repeat=2): cls.setdefault(key(t, 2**q), []).append(t)
    big = [v for v in cls.values() if len(v) > 1]
    for _ in range(1500):
        f = gen(3, q, 5); v = random.choice(big); a, b = random.sample(v, 2); cnt += 1
        ok &= ev(f, (1,)+a, 30) == ev(f, (1,)+b, 30)
J(2, ok, f"lemma on {cnt} random (formula, alike pair) cases, ranks 1 and 2")

# J03 all chains without own value (closure of value tables on a grid) miss a+b
G = [(a, b) for a in (1, 2, 5, 9) for b in (1, 2, 5, 9)]
def tab(f): return tuple(f(a, b) for a, b in G)
M = 30
base = [lambda a, b: a, lambda a, b: b, lambda a, b: 1]
fs = {tuple(f(a, b) for a in range(1, M) for b in range(1, M)): 0 for f in base}
at = lambda t, a, b: t[(a-1)*(M-1)+b-1]
def clip(x): return min(x, M-1)
for _ in range(3):
    cur = random.sample(list(fs), min(len(fs), 45))
    new = [tuple(x+1 for x in t) for t in cur]
    for g in cur:
        for h in cur:
            new.append(tuple(at(g, a, 1) if b == 1 else at(h, a, b-1) for a in range(1, M) for b in range(1, M)))
            new.append(tuple(at(g, clip(at(h, a, b)), b) for a in range(1, M) for b in range(1, M)))
    for t in new: fs[t] = 0
target = tuple(a+b for a in range(1, M) for b in range(1, M))
J(3, target not in fs, f"{len(fs)} tables of functions built by successor, substitution, recursion without own value: none is a+b")

# J04 no term x+c (successor only) is a.b+a; predecessor after P gives the product step
P = lambda a, b: a+b+1
ok = all(any(x(a, b)+c != a*b+a for a in range(1, 6) for b in range(1, 6))
         for x in (lambda a, b: a, lambda a, b: b, lambda a, b: a*b, lambda a, b: 0) for c in range(0, 60))
ok &= all(max(1, P(a*b, a)-1) == a*(b+1) for a in range(1, 30) for b in range(1, 30))
J(4, ok, "a.b+a is no x+c (c to 59); V(P(a.b,a)) = a.b'")

# J05 the remainder formula over numbers from 1 needs the case without quotient; then the recursion formula is right
def rem(u, m, c): return c < m and (u == c or any(u == k*m+c for k in range(1, u)))
ok = all(rem(u, m, c) == (u % m == c) for u in range(1, 60) for m in range(2, 12) for c in range(1, 12))
naive = any(k*5+2 == 2 for k in range(1, 10))
for a in (1, 2, 3):                         # f(a,1)=a, f(a,b')=f(a,b)+f(a,b): search all u, v
    found = set()
    for v in range(1, 25):
        for u in range(1, 3000):
            r = [u % (1+i*v) for i in (1, 2, 3)]
            if r[0] == a and r[1] == 2*r[0] and r[2] == 2*r[1]: found.add(r[2])
    ok &= found == {4*a}
J(5, ok and not naive, "remainder formula (with u=c as own case) = u mod m; recursion formula: a solution u,v exists, only value 4a")

# J06 sum from product and successor; the step for x.x < 2.y.y
ok = all(((a*c+1)*(b*c+1) == c*c*(a*b+1)+1) == (a+b == c) for a in range(1, 60) for b in range(1, 60) for c in range(1, 130))
ok &= all((3*x+4*y)**2-2*(2*x+3*y)**2 == x*x-2*y*y and Fr(3*x+4*y, 2*x+3*y) > Fr(x, y)
          for x in range(1, 80) for y in range(1, 80) if x*x < 2*y*y)
J(6, ok, "identity for a+b=c (a, b < 60); (3x+4y, 2x+3y) greater ratio, same x^2-2y^2")

# J07 Consequence 2 and C1: for rational cuts the mediant; for addition-only conditions a cone far out is constant
ok = True
for p, q in itertools.product(range(1, 9), repeat=2):
    ok &= all(Fr(x, y) < Fr(x+p, y+q) < Fr(p, q) for x in range(1, 25) for y in range(1, 25) if q*x < p*y)
J(7, ok, "mediant (x+p, y+q) lies strictly between, p, q to 8")

# J08 existence and uniqueness: least closed set on an initial segment, random g, h
ok = True
for _ in range(3000):
    g = random.randrange(5); h = {(b, w): random.randrange(5) for b in range(1, 7) for w in range(5)}
    F = {(b, w) for b in range(1, 8) for w in range(5)}
    for p in sorted(F):                     # remove every pair that nothing requires, level by level
        b, w = p
        req = (b == 1 and w == g) or any(c == b-1 and h[c, u] == w for c, u in F)
        if not req: F.discard(p)
    ok &= sorted(b for b, _ in F) == list(range(1, 8))
J(8, ok, "3000 random recursions: removing unrequired pairs leaves exactly one value for each b <= 7")
sys.exit(bad > 0)
