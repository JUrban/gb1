"""Referee's own checks; nothing is taken from proof/checks.  Numbers begin with 1."""
import itertools, math, random, sys
from functools import lru_cache
from fractions import Fraction as Fr
bad = 0; num = 0
def J(ok, msg):
    global bad, num; num += 1; bad += not ok
    print(f"J{num:02d} {'PASS' if ok else 'FAIL'} {msg}")

# --- semantic types: what formulas of quantifier depth q in Seq, = and the constant 1 can see
@lru_cache(None)
def tp(t, q):
    if q == 0:
        s = (1,)+t
        return hash(tuple((x == y, y == x+1) for x in s for y in s))
    top = max((1,)+t)+2**q+2          # a point further out is as isolated as the last ones tried
    return hash((tp(t, 0), frozenset(tp(t+(c,), q-1) for c in range(1, top+1))))
def alike(a, b, T):
    a, b = (1,)+a, (1,)+b
    return all(a[i]-a[j] == b[i]-b[j] or min(abs(a[i]-a[j]), abs(b[i]-b[j])) > T
               for i in range(len(a)) for j in range(i))
ok, n = True, 0
for k, q, N in ((1, 0, 12), (1, 1, 14), (1, 2, 16), (1, 3, 13), (2, 0, 9), (2, 1, 10), (2, 2, 12), (3, 1, 6)):
    ts = list(itertools.product(range(1, N+1), repeat=k))
    for a, b in itertools.combinations(ts, 2):
        if alike(a, b, 2**q): n += 1; ok &= tp(a, q) == tp(b, q)
J(ok and n > 0, f"lemma of B: {n} pairs of tuples alike for 2^q have the same semantic type of depth q")

# --- Consequence 2 on semantic types: every cut splits a class of depth q
ok, n = True, 0
cuts = {Fr(p, q) for p in range(1, 6) for q in range(1, 6)}
for q, N in ((0, 14), (1, 26), (2, 36)):
    cl = {}
    for x in range(1, N+1):
        for y in range(1, N+1):
            if q < 2 or (x > 5 and y > 5 and abs(x-y) > 4 and (x*7+y) % 5 == 0): cl.setdefault(tp((x, y), q), []).append(Fr(x, y))
    for r in cuts: n += 1; ok &= any(min(v) < r <= max(v) for v in cl.values())
J(ok, f"no union of classes of depth 0, 1, 2 is a cut: {n} (cut, depth) cases, each splits a class")

# --- S(R) => R(x,y) iff x/y<r : all relations on a finite set of ratios with conditions 1-3
rat = sorted({Fr(x, y) for x in range(1, 5) for y in range(1, 5)})
ok, n = True, 0
pairs = [(x, y) for x in range(1, 4) for y in range(1, 5)]
for bits in range(1, 2**len(pairs)-1):
    R = {p for i, p in enumerate(pairs) if bits >> i & 1}
    if all((u, v) in R for x, y in R for u, v in pairs if u*y < v*x):
        n += 1; r = max(Fr(*p) for p in R)
        ok &= all((p in R) if Fr(*p) < r else Fr(*p) == r or p not in R for p in pairs)
J(ok, f"conditions 1-3 fix R except at the bound itself: {n} relations out of {2**len(pairs)-2}")

# --- A, first paragraph: existence needs more than induction and 'f(b) fixes f(b')'
suc = {1: 2, 2: 1}
def reach():
    s = {1}
    while any(suc[x] not in s for x in s): s |= {suc[x] for x in s}
    return s
sol = [f for f in itertools.product(range(1, 41), repeat=2) if f[0] == 1 and all(f[suc[b]-1] == f[b-1]+1 for b in (1, 2))]
J(reach() == {1, 2} and not sol, "ring of two things: induction holds, f(b) fixes f(b'), and f(1)=1, f(b')=f(b)' has no solution")

# --- A, second paragraph: the product without + in the list
def rec1(g, h):
    def f(a, b):
        v = g(a)
        for i in range(1, b): v = h(a, i, v)
        return v
    return f
P = rec1(lambda a: a+1+1, lambda a, i, v: v+1)            # a+b', successor only
V = lambda b: rec1(lambda a: 1, lambda a, i, v: i)(1, b)  # predecessor, V(1)=1
M = rec1(lambda a: a, lambda a, i, v: V(P(v, a)))
rng = range(1, 13)
J(all(M(a, b) == a*b for a in rng for b in rng) and all(P(a, b) != a+b for a in rng for b in rng),
  "successor, P(a,b)=a+b', V=predecessor give a.b by recursion; none of the listed functions is +")

# --- A, second paragraph closed: without the own value every function stays within a constant of an argument or of 1
random.seed(5)
def gen(depth):
    """a function of (a,b) built without own values, with its constant"""
    k = random.choice("abcSRR") if depth else random.choice("abc")
    if k == "a": return (lambda a, b: a), 0
    if k == "b": return (lambda a, b: b), 0
    if k == "c": m = random.randint(1, 3); return (lambda a, b: m), m-1
    if k == "S": f, C = gen(depth-1); return (lambda a, b: f(a, b)+1), C+1
    (g, C), (h, D), (u, E), (v, F) = (gen(depth-1) for _ in range(4))
    return (lambda a, b: g(u(a, b), 1) if v(a, b) == 1 else h(u(a, b), v(a, b)-1)), max(C, D)+max(E, F)+1
ok, n = True, 0
for _ in range(1500):
    f, C = gen(3); n += 1
    ok &= all(min(abs(f(a, b)-z) for z in (a, b, 1)) <= C for a in (1, 2, 9, 60, 150) for b in (1, 3, 60, 151))
    w = 2*C+5; ok &= f(w, w) != 2*w
J(ok, f"{n} functions built from earlier functions without own values keep that bound; none is a+b")

# --- C1, rational half, with + as the only operation
def times(k, x):
    s = x
    for _ in range(k-1): s = s+x
    return s
less = lambda a, b: any(a+c == b for c in range(1, b+1))
ok = True
for p, q in itertools.product(range(1, 5), repeat=2):
    R = lambda x, y: less(times(q, x), times(p, y))
    T = {(x, y): R(x, y) for x in range(1, 15) for y in range(1, 15)}
    ok &= any(T.values()) and not all(T.values()) and all(T[k] == (Fr(*k) < Fr(p, q)) for k in T)
    ok &= all(R(x+p, y+q) and x*(y+q) < y*(x+p) for (x, y), t in T.items() if t)
J(ok, "p/q, p and q to 4: the relation in + alone is the cut, and (x+p,y+q) is a greater ratio in it")

# --- C1, irrational half after elimination: every small condition, golden ratio
F = [1, 1]
while len(F) < 40: F.append(F[-1]+F[-2])
(x, y), (u, v) = ((60*F[31], 60*F[30]), (60*F[32], 60*F[31]))
side = lambda x, y: x*x < x*y+y*y           # x/y < golden ratio
ok = side(x, y) != side(u, v); n = 0
for a in range(-12, 13):
    for b in range(-12, 13):
        for c in (-40, -7, -1, 0, 1, 7, 40):
            n += 1; ok &= (a*x+b*y+c < 0) == (a*u+b*v+c < 0) and all((a*x+b*y+c-a*u-b*v-c) % m == 0 for m in range(1, 7))
J(ok, f"golden ratio: {n} linear conditions with all moduli to 6 agree at a pair inside and a pair outside the cut")

# --- C2
ok = True
R2 = lambda x, y: x*x < 2*y*y
G = [(x, y) for x in range(1, 26) for y in range(1, 26)]
ok &= all(R2(u, v) for x, y in G if R2(x, y) for u, v in G if u*y < v*x)
ok &= all(R2(3*x+4*y, 2*x+3*y) and x*(2*x+3*y) < y*(3*x+4*y) for x, y in G if R2(x, y)) and R2(1, 1) and not R2(2, 1)
J(ok, "x.x<2.y.y: the four conditions on all pairs to 25")

# --- C3 with the remainder written out in + and . (no remainder operation)
def rem(u, m, c): return less(c, m) and (u == c or any(w*m+c == u for w in range(1, u//m+1)))
def expr(g, h, b, u, v, c, top):
    ds = [[d for d in range(1, top+1) if rem(u, 1+i*v, d)] for i in range(1, b+1)]
    return ds[0] == [g] and all(ds[i] == [h(i, ds[i-1][0])] for i in range(1, b)) and c in ds[-1]
ok, n = True, 0
for g, h, b in ((1, lambda i, d: d+1, 3), (2, lambda i, d: 2*d, 2), (1, lambda i, d: d*(i+1), 3), (3, lambda i, d: 1, 3), (1, lambda i, d: d+i, 3)):
    want = g
    for i in range(1, b): want = h(i, want)
    got = {c for v in range(1, 13) for u in range(1, 700) for c in (want-1, want, want+1) if c > 0 and u % (1+v) == g and expr(g, h, b, u, v, c, 8)}
    n += 1; ok &= got == {want}
J(ok, f"{n} recursions: searching u to 699, v to 12, the written-out formula holds for the true value and for no neighbour")
ok = all(math.gcd(1+i*v, 1+j*v) == 1 for n in range(2, 7) for k in range(1, 6) for v in (k*math.factorial(n),) for i in range(1, n+1) for j in range(1, i))
J(ok, "1+i.v coprime in pairs for v a multiple of n!, n to 6")

# --- C4 as an identity of polynomials in a,b,c
def mul(p, q):
    r = {}
    for m, x in p.items():
        for k, y in q.items():
            z = tuple(i+j for i, j in zip(m, k)); r[z] = r.get(z, 0)+x*y
    return r
def add(p, q, s=1):
    r = dict(p)
    for k, y in q.items(): r[k] = r.get(k, 0)+s*y
    return {k: x for k, x in r.items() if x}
a, b, c, one = {(1, 0, 0): 1}, {(0, 1, 0): 1}, {(0, 0, 1): 1}, {(0, 0, 0): 1}
S = lambda p: add(p, one)
d = add(mul(S(mul(a, c)), S(mul(b, c))), S(mul(mul(c, c), S(mul(a, b)))), -1)
J(d == add({}, mul(c, add(add(a, b), c, -1))), "left side minus right side is c(a+b-c), identically")

# --- the uniqueness half of K10 cannot fail: it passes with any table whatever in place of the remainder
random.seed(3); hit = 0; ok = True
for _ in range(20000):
    t = [random.randint(1, 9) for _ in range(3)]
    if t[0] == 2 and all(t[i] == 2*t[i-1] for i in (1, 2)): hit += 1; ok &= t[2] == 8
J(ok and hit > 0, f"K10, 'no other value': the same assertion holds for random tables ({hit} met its condition), so it tests nothing")
sys.exit(bad > 0)
