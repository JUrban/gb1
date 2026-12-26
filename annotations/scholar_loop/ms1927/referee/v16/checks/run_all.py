"""Referee's own checks; nothing taken from proof/checks.  Numbers begin with 1."""
import itertools, math, random, sys
from functools import lru_cache
from fractions import Fraction as Fr
bad = 0
def J(n, ok, msg):
    global bad; bad += not ok
    print(f"J{n:02d} {'PASS' if ok else 'FAIL'} {msg}")

# true rank-q types of (N,Seq,=), by the game itself.  An element beyond max+2 behaves (for the remaining
# moves) like others far out; the bound max+pad is tested against a larger pad in J01.
def mk(pad):
    ids = {}
    @lru_cache(None)
    def ty(t, q):
        # q moves left; the constant 1 is NOT put in: it must be recovered by quantifiers
        if q == 0:
            v = tuple((x == y, y == x+1) for x in t for y in t)
        else:
            v = (ty(t, 0), frozenset(ty(t+(c,), q-1) for c in range(1, max(t)+pad+1)))
        return ids.setdefault((q, v), len(ids))
    return ty
def alike(a, b, T):
    a, b = (1,)+a, (1,)+b
    return all(a[i]-a[j] == b[i]-b[j] or min(abs(a[i]-a[j]), abs(b[i]-b[j])) > T for i in range(len(a)) for j in range(i))
t1, t2 = mk(9), mk(13)
def partition(ty, dom, q):
    d = {}
    for t in dom: d.setdefault(ty(t, q), []).append(t)
    return sorted(map(tuple, d.values()))
P2 = list(itertools.product(range(1, 15), repeat=2))
J(1, all(partition(t1, P2, q) == partition(t2, P2, q) for q in (0, 1, 2)), "game types of pairs to 14, rank 0..2: search bound does not matter")
ok, n = True, 0
for dom, qs in ((P2, (0, 1, 2)), ([(x,) for x in range(1, 25)], (0, 1, 2, 3)), (list(itertools.product(range(1, 8), repeat=3)), (0, 1))):
    for q in qs:
        for a, b in itertools.combinations(dom, 2):
            if alike(a, b, 2**q): n += 1; ok &= t1(a, q) == t1(b, q)
J(2, ok and n > 1000, f"lemma of B against the game itself: {n} alike pairs of tuples, none told apart")
J(3, any(alike(a, b, 1) and t1(a, 2) != t1(b, 2) for a, b in itertools.combinations(P2, 2)), "control: threshold 1 is too small for rank 2, and the game shows it")
P3 = list(itertools.product(range(1, 23), repeat=2)); ok, n = True, 0
types = {t: t1(t, 2) for t in P3}
for r in sorted({Fr(p, q) for p in range(1, 7) for q in range(1, 7) if Fr(1, 3) <= Fr(p, q) <= 3}):
    n += 1; ok &= bool({types[t] for t in P3 if Fr(*t) < r} & {types[t] for t in P3 if Fr(*t) >= r})
J(4, ok, f"no rank-2 relation is one of {n} cuts between 1/3 and 3 (pairs to 22)")

# S(R), third condition: on a finite square exactly the initial pieces by ratio survive
pts = list(itertools.product(range(1, 5), repeat=2)); n = 0; ok = True
low = [(p, [q for q in pts if q[0]*p[1] < p[0]*q[1]]) for p in pts]
for m in range(1 << 16):
    R = {p for i, p in enumerate(pts) if m >> i & 1}
    if all(p not in R or all(q in R for q in l) for p, l in low):
        n += 1
        if R and len(R) < 16:
            top = max(Fr(*p) for p in R)
            ok &= all(Fr(*p) >= top for p in pts if p not in R)
J(5, ok, f"third condition on all 65536 relations on 4x4: the {n} that satisfy it are initial in the order of ratios")

# recursion clause from successor terms only: x+c or a constant
def rows(g, h):
    out = []
    for a in range(1, 5):
        v = g(a); row = [v]
        for b in range(1, 4): v = h(a, b, v); row.append(v)
        out.append(tuple(row))
    return tuple(out)
G = [lambda a, c=c: a+c for c in range(6)]+[lambda a, c=c: c for c in range(1, 7)]
def H(own):
    return [lambda a, b, v, c=c: a+c for c in range(6)]+[lambda a, b, v, c=c: b+c for c in range(6)]+[lambda a, b, v, c=c: c for c in range(1, 7)]+([lambda a, b, v, c=c: v+c for c in range(6)] if own else [])
S = tuple(tuple(a+b for b in range(1, 5)) for a in range(1, 5)); M = tuple(tuple(a*b for b in range(1, 5)) for a in range(1, 5))
w, wo = ({rows(g, h) for g in G for h in H(o)} for o in (True, False))
J(6, S in w and S not in wo and M not in w, f"{len(w)} functions by one recursion in the successor: sum only with the own value, product never")

# identities, proved by grids larger than the degree in each letter (2)
g = range(-2, 3)
J(7, all((a*c+1)*(b*c+1)-(c*c*(a*b+1)+1) == c*(a+b-c) for a in g for b in g for c in g), "C4: difference of the two sides is c(a+b-c), so zero exactly for a+b=c")
J(8, all((3*x+4*y)**2-2*(2*x+3*y)**2 == x*x-2*y*y and (3*x+4*y)*y-(2*x+3*y)*x == 2*(2*y*y-x*x) for x in g for y in g)
  and all((x+p)*y-(y+q)*x == p*y-q*x for x in g for y in g for p in g for q in g), "C1, C2: the greater ratio, as identities")

# beta: moduli, and the formula with its quantifier written out, uniqueness over ALL u, v in a box
J(9, all(math.gcd(1+i*v, 1+j*v) == 1 for n in range(2, 9) for k in range(1, 40) for v in [k*math.factorial(n)] for i in range(1, n+1) for j in range(1, i)), "moduli coprime in pairs, n to 8, 39 multiples of n! each")
def rem(u, m):          # c with c<m and (u=c or (Eq) u=q.m+c), numbers from 1; None if there is none
    s = [c for c in range(1, m) if u == c or (u > c and (u-c) % m == 0)]
    return s[0] if len(s) == 1 else None
R = [("a^b", lambda a: a, lambda a, i, d: d*a), ("b!", lambda a: 1, lambda a, i, d: d*(i+1)), ("a+b", lambda a: a+1, lambda a, i, d: d+1), ("d+i+a", lambda a: a, lambda a, i, d: d+i+a)]
hits = {k: 0 for k, *_ in R}; ok = True
for v in range(1, 25):
    tab = [[rem(u, 1+i*v) for i in (1, 2, 3)] for u in range(1, 700)]
    for k, g0, h in R:
        for a in (1, 2, 3):
            f = [g0(a)]; f += [h(a, 1, f[0])]; f += [h(a, 2, f[1])]
            for r in tab:
                if None not in r and r[0] == g0(a) and r[1] == h(a, 1, r[0]) and r[2] == h(a, 2, r[1]):
                    hits[k] += 1; ok &= r == f
J(10, ok and min(hits.values()) > 0, f"C3 formula at b=3, all u<700, v<25: true for some code and only for the value; codes {list(hits.values())}")

# C1: every linear condition with small coefficients is constant on far pairs both sides of root 2; a rational slope is not
def sep(lo, hi, A, C, t):
    return any((a*lo[0]*t+b*lo[1]*t+c < 0) != (a*hi[0]*t+b*hi[1]*t+c < 0) for a in range(-A, A+1) for b in range(-A, A+1) for c in (-C, 0, C))
inside, outside = (1393, 985), (577, 408)
J(11, 1393**2 < 2*985**2 and 577**2 > 2*408**2 and not sep(inside, outside, 25, 1000, 27720*1000)
  and sep((14, 10), (16, 10), 3, 0, 1), "all conditions with |a|,|b|<=25 agree on two far pairs either side of root 2 (moduli to 12); control 3/2 is separated")
sys.exit(bad > 0)
