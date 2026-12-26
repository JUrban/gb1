"""Referee's own checks.  J01-J09 use none of the first reader's code; J10, J11 test his checker from outside."""
import sys, os, random, itertools
from fractions import Fraction as F
from math import factorial, gcd
random.seed(5)
bad = 0
def line(k, ok, t):
    global bad; bad += not ok; print(k, "PASS" if ok else "FAIL", t)

# a normal set as a cut {x>0 : x^k < c}; membership is exact
CUTS = [(1,F(3,5)),(1,F(1)),(1,F(7,3)),(1,F(1,7)),(2,F(2)),(2,F(1,3)),(2,F(9,4)),(3,F(5)),(3,F(1,2)),(3,F(1)),(2,F(17))]
mem = lambda M, x: x > 0 and x ** M[0] < M[1]
W = 10 ** 40
def encl(M):                       # rational lo <= root <= hi
    k, c = M
    if k == 1: return c, c
    lo, hi = 0, 100 * W
    while hi - lo > 1:
        m = (lo + hi) // 2
        if F(m, W) ** k <= c: lo = m
        else: hi = m
    return (F(lo, W),) * 2 if F(lo, W) ** k == c else (F(lo, W), F(hi, W))
EN = {M: encl(M) for M in CUTS}
def below(z, lo, hi):              # inside the 1e-39 window: equality with an algebraic number of small height, so not below
    return z < lo or (z == lo and lo != hi and False)
insum  = lambda M, N, z: z > 0 and below(z, EN[M][0] + EN[N][0], EN[M][1] + EN[N][1])
inprod = lambda M, N, z: z > 0 and below(z, EN[M][0] * EN[N][0], EN[M][1] * EN[N][1])
def A(M, d):                       # r in M, r+d not in M
    r = d
    while not mem(M, r): r /= 2
    while mem(M, r + d): r += d
    return r
def B(M, t):                       # as the text of lemma B: from lemma A with d=(t-1)r0, larger of r, r0
    r0 = F(1)
    while not mem(M, r0): r0 /= 2
    return max(A(M, (t - 1) * r0), r0)
Z = sorted({F(i, j) for i in range(1, 31) for j in range(1, 12)})
PAIRS = list(itertools.product(CUTS, CUTS))

ok = all(mem(M, A(M, d)) and not mem(M, A(M, d) + d) for M in CUTS for d in Z[::9])
ok &= all(mem(M, B(M, 1 + e)) and not mem(M, (1 + e) * B(M, 1 + e)) for M in CUTS for e in Z[::9])
line("J01", ok, "lemmas A and B with the witnesses named in the text, 11 cuts of degree 1 to 3")

n = 0; ok = True; c1 = c2 = 0
for M, N in PAIRS:
    for z in Z[::7]:
        if not insum(M, N, z): continue
        e = F(1)
        while not insum(M, N, z + e): e /= 2
        r = A(M, e); n += 1
        if r < z: ok &= mem(N, z - r); c1 += 1          # must hold at once, no search for s
        else:
            c2 += 1; ok &= mem(M, z); s = z / 2
            while not mem(N, s): s /= 2
            ok &= mem(M, z - s)
line("J02", ok and c1 > 50 and c2 > 50, f"sum, step 3: both cases exactly as written ({c1} with r<z, {c2} with r>=z)")

n = 0; ok = True
for M, N in PAIRS:
    for z in Z[::7]:
        if inprod(M, N, z):
            t = F(2)
            while not inprod(M, N, z * t): t = 1 + (t - 1) / 2
            r = B(M, t); ok &= mem(M, r) and mem(N, z / r); n += 1
line("J03", ok and n > 500, f"product, step 3: r from lemma B, s=z/r in N ({n} members)")

ok = True; n = 0                   # brute: finite grids of pairs, both inclusions, whole numbers only
R = 14; P = [(p, m) for p in range(1, R) for m in range(1, R)]
for M, N in random.sample(PAIRS, 40):
    for (p, m), (q, k) in itertools.product([x for x in P if mem(M, F(*x))][::3], [x for x in P if mem(N, F(*x))][::3]):
        ok &= insum(M, N, F(p*k + q*m, m*k)) and inprod(M, N, F(p*q, m*k)); n += 1
line("J04", ok and n > 10000, f"no pair of the page's form lies outside the measure ({n} combinations)")

def intset(a, b): return [(d, a // d) for d in range(1, a + 1) if a % d == 0]
ok = True; n = 0; kinds = set()    # literal product, built as in the text, but with the interval made explicit
for M, N in PAIRS:
    K = 2
    while mem(M, F(K)) or mem(N, F(K)): K += 1
    m1, n1 = mem(M, F(1)), mem(N, F(1)); kinds.add((m1, n1))
    lo = lambda X: EN[X][1]
    def mk(X, Y):                  # t>1 in X, r in Y, tr not in Y
        e = F(1)
        while not mem(X, 1 + e): e /= 2
        return (1 + e) * B(Y, 1 + e)
    if m1 and n1: u = mk(N, M) if EN[N][0] <= EN[M][0] else mk(M, N)
    elif m1: u = mk(M, N)
    elif n1: u = mk(N, M)
    else: u = min(F(1), EN[M][0] * EN[N][0] / 2)
    ok &= inprod(M, N, u)
    e = u
    while not inprod(M, N, u + e): e /= 2
    Kf = factorial(K); b = int(Kf / e) + 2
    while any(b % d == 0 for d in range(2, int(b ** .5) + 1)): b += 1
    i = int(u * b); a = i + 1 + (-(i + 1) + 1) % Kf
    ok &= u < F(a, b) <= u + e and a % Kf == 1 % Kf and inprod(M, N, F(a, b))
    if a < 3 * 10 ** 5:
        n += 1
        ok &= not any(mem(M, F(p, x)) and mem(N, F(q, y)) for p, q in intset(a, 0) for x, y in ((1, b), (b, 1)))
line("J05", ok and len(kinds) == 4 and n > 60, f"literal product: missing pair built by the text's recipe, all four cases on 1 in M, 1 in N; factorised for {n} of 121")

ok = all(insum(M, N, F(1, 40)) for M, N in PAIRS)      # pn+qm=1 is impossible in whole numbers from 1
line("J06", ok, "literal sum: a pair with first number 1 lies in M+N for all 121, and pn+qm=1 has no solution from 1 on")

ok = True; n = 0                   # property 3) and 5) for irrational cuts, X tested against its definition
for M, N in PAIRS:
    if EN[M][1] < EN[N][0]:
        for z in Z[::11]:
            if mem(N, z) and not mem(M, z):
                e = F(1)
                while not mem(N, z + e): e /= 2
                r = A(M, e); x = z - r; ok &= x > 0 and not mem(M, r + e) and mem(N, (r + e) + x); n += 1
for M in CUTS:
    for z in Z:
        if z < 1:
            y = (z + 1) / 2; r = B(M, 1 / y); x = z / r; t = r / y; ok &= not mem(M, t) and x * t < 1; n += 1
line("J07", ok and n > 300, f"properties 3) and 5): the witnesses of K13 and K17 on irrational cuts ({n})")

# the converse in the distributive law is not pair by pair, the larger multiplier repairs it
ok = True; dif = 0
for _ in range(4000):
    r, r2, s, k = (F(random.randint(1, 20), random.randint(1, 20)) for _ in range(4)); g = max(r, r2)
    ok &= r * s + r2 * k <= g * (s + k); dif += r * s + r2 * k != g * (s + k)
line("J08", ok and dif > 3000, "distributive law: rs+r'k <= max(r,r')(s+k), equality is the exception")

# is normality needed? drop one condition at a time and test M.E=M or the closure
closed = lambda x: 0 < x <= 1
noclose = lambda x: closed(x) and x != F(1, 2)
ok = closed(F(1)) and not any(closed(F(1) / s) for s in Z if s < 1)
ok &= not noclose(F(1, 2)) and noclose(F(3, 4)) and F(3, 4) * F(2, 3) == F(1, 2)
line("J09", ok, "conditions 3 and 4 are both needed: dropping one makes M.E differ from M")

# his arithmetic rule from outside: whatever it accepts must be true at every point where the cited facts are true
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "proof", "checks"))
import kernel as k, sympy as sp
v = [k.fresh("j") for _ in range(3)]; T = [v[0], v[1], v[2], v[0]*v[1], v[0]+v[2], v[1]*v[2], v[0]+1, sp.Integer(1), v[1]*2, v[2]/v[0], -v[1]]
acc = 0; ok = True; grid = list(itertools.product((F(1,3), F(1), F(2), F(5)), repeat=3))
val = lambda e, g: F(str(sp.Rational(e.subs({x: sp.Rational(y.numerator, y.denominator) for x, y in zip(v, g)}))))
for _ in range(500):
    f = [getattr(k, random.choice(("LT", "LE", "EQ")))(*random.sample(T, 2)) for _ in range(2)]
    cs = [random.choice([sp.Integer(1), v[0], sp.Integer(-1), v[1], 1 / v[2]]) for _ in f]
    a = random.choice(T); b = sp.expand(a + sum(c * (p[2] - p[1]) for c, p in zip(cs, f)) + random.choice([0, 0, v[1], -v[0]]))
    try: r = k.Ctx(f)._arith(a, b, [(c, p) for c, p in zip(cs, f)])
    except k.Err: continue
    acc += 1
    for g in grid[::3]:
        h = all({"lt": x < y, "le": x <= y, "eq": x == y}[p[0]] for p in f for x, y in [(val(p[1], g), val(p[2], g))])
        if h: x, y = val(sp.S(a), g), val(sp.S(b), g); ok &= x < y if r else x <= y
line("J10", ok and acc > 60, f"the checker's arithmetic rule: {acc} random accepted steps are true at all test points")

M, N = k.sym("M"), k.sym("N"); z = k.fresh("z"); w = k.fresh("w")
def no(f):
    try: f(); return False
    except k.Err: return True
ok = no(lambda: k.theorem("x", [k.IN(M, z)], k.IN(N, z), lambda c: None))
ok &= no(lambda: k.theorem("x", [], k.EX(lambda t: [k.IN(M, t), k.NI(M, t)]), lambda c: c.witness(c.some(M))))
ok &= no(lambda: k.theorem("x", [k.IN(M, z)], k.IN(M, 2*z), lambda c: (c.induct(lambda t: k.IN(M, z + t*z), 1, lambda q: None, lambda q, t: None))))
ok &= no(lambda: k.theorem("x", [], k.EX(lambda t: [k.IN(M, t)]), lambda c: c.witness(c.some(k.Prod(M, N)))))
ok &= no(lambda: k.theorem("x", [k.IN(M, z), k.NI(M, w)], k.LT(w, z), lambda c: c.split(k.LT(w, z), lambda q: None, lambda q: q.absurd())))
line("J11", ok, "the checker refuses five false or unproved theorems of my own")
sys.exit(bool(bad))
