"""Referee's own checks for item 11 (unit n08).  Uses none of the first reader's code."""
import itertools
import random
from fractions import Fraction as F
from math import isqrt

random.seed(11)
N = 0


def report(ok, text):
    global N
    N += 1
    print(f"J{N:02d} {'PASS' if ok else 'FAIL'} {text}")


# ---------- definable relations over a finite domain, three number variables ----------
def closure(n, basics):
    """All sets of triples got from the basics by complement, intersection, (Ex_i); bit masks."""
    D = range(n)
    pts = list(itertools.product(D, repeat=3))
    ix = {p: i for i, p in enumerate(pts)}
    full = (1 << len(pts)) - 1

    def mask(f):
        return sum(1 << ix[p] for p in pts if f(p))

    lines = [[sum(1 << ix[p[:i] + (d,) + p[i + 1:]] for d in D) for p in pts if p[i] == 0] for i in range(3)]

    def ex(i, m):
        r = 0
        for l in lines[i]:
            if m & l:
                r |= l
        return r

    got = set()
    todo = [mask(lambda p, i=i, j=j, b=b: b(p[i], p[j])) for b in basics for i in range(3) for j in range(3)]
    while todo:
        m = todo.pop()
        if m in got:
            continue
        got.add(m)
        new = [full ^ m] + [ex(i, m) for i in range(3)] + [m & k for k in list(got)]
        todo += [k for k in new if k not in got]
        if len(got) > 40000:
            raise RuntimeError("bound")
    un, bi = set(), set()
    for m in got:
        if ex(1, m) == m and ex(2, m) == m:
            un.add(frozenset(p[0] for p in pts if m >> ix[p] & 1))
        if ex(2, m) == m:
            bi.add(frozenset((p[0], p[1]) for p in pts if m >> ix[p] & 1))
    return un, bi


def eq(a, b):
    return a == b


def rnd(depth):
    """A random expression: number variables 0,1,2; relation variables R0,R1 (two places), P0 (one place)."""
    if depth == 0:
        k = random.randrange(3)
        i, j = random.randrange(3), random.randrange(3)
        return [("eq", i, j), ("R", random.randrange(2), i, j), ("P", i)][k]
    k = random.choice(["not", "and", "exn", "exn", "exR", "exP"])
    if k == "not":
        return (k, rnd(depth - 1))
    if k == "and":
        return (k, rnd(depth - 1), rnd(depth - 1))
    if k == "exn":
        return (k, random.randrange(3), rnd(depth - 1))
    if k == "exR":
        return (k, random.randrange(2), rnd(depth - 1))
    return (k, rnd(depth - 1))


def ev(f, v, R, P, D, K1, K2):
    o = f[0]
    if o == "eq":
        return v[f[1]] == v[f[2]]
    if o == "R":
        return (v[f[2]], v[f[3]]) in R[f[1]]
    if o == "P":
        return v[f[1]] in P
    if o == "not":
        return not ev(f[1], v, R, P, D, K1, K2)
    if o == "and":
        return ev(f[1], v, R, P, D, K1, K2) and ev(f[2], v, R, P, D, K1, K2)
    if o == "exn":
        return any(ev(f[2], v[:f[1]] + (d,) + v[f[1] + 1:], R, P, D, K1, K2) for d in D)
    if o == "exR":
        return any(ev(f[2], v, R[:f[1]] + (r,) + R[f[1] + 1:], P, D, K1, K2) for r in K2)
    return any(ev(f[1], v, R, p, D, K1, K2) for p in K1)


ok = True
tried = 0
kinds = set()
for n in (2, 3):
    D = range(n)
    K1, K2 = closure(n, [eq])
    ok &= len(K1) == 2 < 2 ** n and len(K2) == 4 < 2 ** (n * n)
    for _ in range(1500):
        f = rnd(5)
        # close all variables but number variables 0 (and 1)
        g2 = ("exR", 0, ("exR", 1, ("exP", ("exn", 2, f))))
        g1 = ("exn", 1, g2)
        A1 = frozenset(x for x in D if ev(g1, (x, 0, 0), (None, None), None, D, K1, K2))
        A2 = frozenset((x, y) for x in D for y in D if ev(g2, (x, y, 0), (None, None), None, D, K1, K2))
        ok &= A1 in K1 and A2 in K2
        kinds.add((n, A2))
        tried += 1
report(ok and len(kinds) >= 6, "finite domains do NOT force a full range: domains 2, 3 with = alone, the axiom holds "
       f"for {tried} random higher expressions, range 2 predicates and 4 relations")

K1, K2 = closure(2, [eq, lambda a, b: b == a + 1])
ok = len(K1) == 4 and len(K2) == 16
for n in range(1, 8):
    # "1" has no predecessor; k+1 is the successor of k: every singleton, so every predicate, is written down
    cur = {x for x in range(n) if not any(x == z + 1 for z in range(n))}
    for k in range(n):
        ok &= cur == {k}
        cur = {x for x in range(n) if any(z in cur and x == z + 1 for z in range(n))}
report(ok, "with Seq on a segment 1..n every single thing is defined, so the range is full (there the remark is true; n<=7)")

# ---------- R103, base Seq and = alone: oddness is given by one (EP) over finite sets ----------
ok = True
M = 13
for x in range(1, M + 1):
    found = False
    for m in range(1 << x):
        P = {i + 1 for i in range(x) if m >> i & 1}
        if x in P and all(y == 1 or y - 2 in P for y in P):
            found = True
            break
    ok &= found == (x % 2 == 1)
report(ok, "x is odd iff some finite P has P(x) and each member is 1 or the second successor of a member (x<=13)")


# ---------- R103: the clauses up to e fix R up to e and leave it free above ----------
def mkforms(k):
    fs = [("eq", 0, 1), ("seq", 0, 1), ("eq", 1, 1)]
    while len(fs) < k:
        i = len(fs)
        fs.append(random.choice([("not", random.randrange(i)), ("and", random.randrange(i), random.randrange(i)),
                                 ("ex", random.randrange(2), random.randrange(i))]))
    return fs


DD = (1, 2, 3)
AS = list(itertools.product(DD, repeat=2))


def cl(f, R, s):
    if f[0] == "eq":
        return s[f[1]] == s[f[2]]
    if f[0] == "seq":
        return s[f[1]] + 1 == s[f[2]]
    if f[0] == "not":
        return not R[f[1], s]
    if f[0] == "and":
        return R[f[1], s] and R[f[2], s]
    return any(R[f[2], (d, s[1]) if f[1] == 0 else (s[0], d)] for d in DD)


def direct(fs, d, s):
    f = fs[d]
    if f[0] in ("eq", "seq"):
        return cl(f, None, s)
    if f[0] == "not":
        return not direct(fs, f[1], s)
    if f[0] == "and":
        return direct(fs, f[1], s) and direct(fs, f[2], s)
    return any(direct(fs, f[2], (d2, s[1]) if f[1] == 0 else (s[0], d2)) for d2 in DD)


def Cl(fs, R, e):
    return all(R[d, s] == cl(fs[d], R, s) for d in range(e + 1) for s in AS)


ok = True
for _ in range(60):
    fs = mkforms(8)
    T = {(d, s): direct(fs, d, s) for d in range(8) for s in AS}
    for e in range(8):
        S = {k: (v if k[0] <= e else random.random() < .5) for k, v in T.items()}
        ok &= Cl(fs, S, e)
        for k in [k for k in T if k[0] <= e]:
            S2 = dict(S)
            S2[k] = not S2[k]
            ok &= not Cl(fs, S2, e)
        for _ in range(5):
            S3 = {k: random.random() < .5 for k in T}
            ok &= not Cl(fs, S3, e) or all(S3[k] == T[k] for k in T if k[0] <= e)
report(ok, "satisfaction up to e: truth fulfils the clauses, any change up to e breaks them, values above e are free")

# ---------- R101 step 4 without recursion ----------
ok = True
cnt = 0
for L in range(1, 11):
    for a in itertools.product((0, 1), repeat=L):
        if not any(a):
            continue
        for tail in (F(0), F(1, 3 * 4 ** L)):          # nothing after place L, or all ones after it
            c = sum(F(d, 4 ** k) for k, d in enumerate(a, 1)) + tail
            for k in range(1, L + 1):
                q = 4 ** (k - 1)
                ms = [m for m in range(q if q < 5 else 0, -1, -1)] if q < 5 else None
                near = ms if ms is not None else range(int(c * q) - 2 if c * q >= 2 else 0, int(c * q) + 4)
                good = [m for m in near if (m == 0 or F(2 * m - 1, 2 * q) < c) and not F(2 * m + 1, 2 * q) < c]
                ok &= len(good) == 1 and (F(8 * good[0] + 1, 8 * q) < c) == bool(a[k - 1])
                cnt += 1
report(ok, f"A(k) read off V without recursion: m nearest to c*4^(k-1), then V at (8m+1)/(8*4^(k-1)) ({cnt} places)")

# ---------- R101 step 3 with irrational bounds ----------
ok = True
sq = [2, 3, 5, 7, 10]


def below(p, q, n):
    return p * p < n * q * q


for n in sq:
    for x in range(1, 31):
        for y in range(1, 31):
            # some rational p/q with x/y < p/q < sqrt n, searched among q<=5000
            hit = False
            for q in range(1, 5001):
                p = x * q // y + 1
                if below(p, q, n):
                    hit = True
                    break
            ok &= hit == below(x, y, n)
seps = all(any(isqrt(m * q * q) < isqrt(n * q * q) for q in range(1, 50)) for m, n in zip(sq, sq[1:]))
report(ok and seps, "V of the rational cuts below sqrt n is the cut of sqrt n (n=2,3,5,7,10; searched, pairs <=30), all different")

# ---------- R099: the fourth condition is needed for the side lemma ----------
G = [(x, y) for x in range(1, 21) for y in range(1, 21)]
R = {p for p in G if F(*p) < F(1, 2)} | {(1, 2)}
c3 = all(p in R for r in R for p in G if F(*p) < F(*r))
c4 = any(F(*p) > F(1, 2) for p in R)
report(c3 and not c4 and (1, 2) in R and (2, 4) not in R,
       "conditions 1-3 without 4 do not make R depend on the fraction only")

# ---------- R106, R107: finite sets as nested frozensets, against the coding ----------
V = [frozenset()]
for _ in range(3):
    V = [frozenset(s) for r in range(len(V) + 1) for s in itertools.combinations(V, r)]


def code(s):
    return sum(1 << code(m) for m in s)


ok = len(V) == 16 and sorted(map(code, V)) == list(range(16))
ok &= all((b in a) == bool(code(a) >> code(b) & 1) for a in V for b in V)
ok &= all(code(a | {x}) == code(a) + 2 ** code(x) for a in V for x in V if x not in a)
ok &= all(code(frozenset(z for m in a for z in m)) < 16 for a in V)
for a in V:
    subs = [frozenset(s) for r in range(len(a) + 1) for s in itertools.combinations(a, r)]
    ok &= all(b in V for b in subs)                            # every part of a is there
    ok &= all((b in subs) == all(u in a for u in b) for b in V)
    ok &= code(frozenset(subs)) == sum(1 << code(b) for b in subs)
report(ok, "the 16 sets of rank<=3: coding exact, 1b with x not in a, separation, union, set of parts")
ok = any(code(a) + 2 ** code(x) != code(a | {x}) for a in V for x in V if x in a)
report(ok, "a+2^x is wrong when x is in a: the page's condition 'x not in a' is needed for the formula of the answer")
