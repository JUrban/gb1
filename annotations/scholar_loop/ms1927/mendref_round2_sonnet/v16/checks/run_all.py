"""Referee's own checks (independent code).  Numbers begin with 1."""
import itertools, math
from functools import lru_cache

bad = 0
def J(n, ok, msg):
    global bad
    bad += not ok
    print(f"J{n:02d} {'PASS' if ok else 'FAIL'} {msg}")

# exact rank-q types in (numbers, Seq, =); new elements are tried far beyond max + 2^q
def atoms(t):
    return tuple((x == y, y == x + 1, x == 1) for x in t for y in t)

@lru_cache(maxsize=None)
def typ(t, q):
    if q == 0:
        return atoms(t)
    top = max(t, default=1) + 2 ** (q + 1) + 2
    return (atoms(t), frozenset(typ(t + (c,), q - 1) for c in range(1, top + 1)))

def alike_key(t, T):
    s = (1,) + t
    return tuple(s[i] - s[j] if abs(s[i] - s[j]) <= T else None for i in range(len(s)) for j in range(i))

ok, pairs = True, 0
for q, k, N in ((1, 1, 14), (1, 2, 12), (1, 3, 8), (2, 1, 20), (2, 2, 16), (3, 1, 24)):
    seen = {}
    for t in itertools.product(range(1, N + 1), repeat=k):
        key = alike_key(t, 2 ** q)
        v = typ(t, q)
        if key in seen:
            pairs += 1
            ok &= seen[key] == v
        else:
            seen[key] = v
J(1, ok and pairs > 0, f"lemma of B: {pairs} comparisons of alike tuples give equal exact types (ranks 1-3, small tuples)")

ok = True
for q in (1, 2, 3):
    T = 2 ** q
    a, b, c = (3 * T, 6 * T), (6 * T, 3 * T), (5 * T, 7 * T)
    ok &= typ(a, q) == typ(b, q) == typ(c, q)
J(2, ok, "far pairs with ratios 1/2, 2, 5/7 have one type at ranks 1-3, so no formula of that rank cuts them")

# the sum without own values: all tables on a grid from depth-limited chains
pts = [(a, b) for a in range(1, 13) for b in range(1, 13)]
big = [(a, b) for a in range(1, 14) for b in range(1, 14)]
base = {tuple(a for a, b in big), tuple(b for a, b in big), tuple(1 for _ in big)}
idx = {p: i for i, p in enumerate(big)}
fs = set(base)
for depth in range(2):
    cur = list(fs)
    new = {tuple(x + 1 for x in f) for f in cur}
    for g in cur:
        for h in cur:
            new.add(tuple(g[idx[a, 1]] if b == 1 else h[idx[a, b - 1]] for a, b in big))
    fs |= new
cur = list(fs)
for F in cur[:120]:
    for u in cur[:80]:
        for v in cur[:80]:
            if all(u[idx[p]] <= 13 and v[idx[p]] <= 13 for p in pts):
                fs.add(tuple(F[idx[u[idx[p]], v[idx[p]]]] if p in pts else 1 for p in big))
target = [a + b for a, b in pts]
ok = all([f[idx[p]] for p in pts] != target for f in fs)
J(3, ok, f"none of {len(fs)} tables from a bounded family of chains without own value equals a+b on 12x12 (sample)")

# product: no successor-only step term, searched over all variables and constants up to 60
dom = [(a, b) for a in range(1, 8) for b in range(1, 8)]
cands = [lambda a, b, w: a, lambda a, b, w: b, lambda a, b, w: w, lambda a, b, w: 1]
ok = not any(all(x(a, b, a * b) + c == a * b + a for a, b in dom) for x in cands for c in range(61))
J(4, ok, "no term x+c (x = a, b, own value, 1; c to 60) is a step of the product")

# C: the formula with existential u, v, searched: which c satisfy it?  f(1)=2, f(b')=f(b)+2
def beta(u, v, i):
    return u % (1 + i * v)
got = {1: set(), 2: set(), 3: set()}
for v in range(1, 25):
    for u in range(1, 6000):
        if beta(u, v, 1) != 2:
            continue
        for b in (1, 2, 3):
            if all(beta(u, v, i + 1) == beta(u, v, i) + 2 for i in range(1, b)):
                got[b].add(beta(u, v, b))
J(5, got == {1: {2}, 2: {4}, 3: {6}}, f"search over u to 5999, v to 24: the formula for f(b)=2b holds for exactly {got}")

# C1, C2: the four conditions on a box, addition only for the rational cut (repeated addition)
def rep(n, x):
    s = x
    for _ in range(n - 1):
        s += x
    return s
ok = True
for p, q in itertools.product(range(1, 6), repeat=2):
    R = lambda x, y: any(rep(q, x) + c == rep(p, y) for c in range(1, p * y + 1))
    ok &= all(R(x, y) == (q * x < p * y) for x in range(1, 15) for y in range(1, 15))
    ok &= all(R(x + p, y + q) for x in range(1, 15) for y in range(1, 15) if R(x, y))
S = lambda x, y: x * x < 2 * y * y
box = [(x, y) for x in range(1, 25) for y in range(1, 25)]
ok &= all(S(u, v) for x, y in box if S(x, y) for u, v in box if u * y < v * x)
ok &= all(S(3 * x + 4 * y, 2 * x + 3 * y) and x * (2 * x + 3 * y) < y * (3 * x + 4 * y) for x, y in box if S(x, y))
J(6, ok, "rational cuts p,q to 5 by addition alone and the cut x.x<2.y.y meet the conditions on a box")

# chains whose step terms use the successor only (own value allowed) stay linearly bounded: the recursion cases
ok = True
for x in range(3):              # step term: own value+c, a+c, b+c
    for c in range(1, 5):
        for a in range(1, 30):
            w = a
            for b in range(1, 30):
                ok &= w <= c * (a + b)
                w = (w, a, b)[x] + c
J(7, ok, "with successor-only steps (own value allowed) a recursion with g(a)=a stays below c(a+b), unlike a.b")
raise SystemExit(bad > 0)
