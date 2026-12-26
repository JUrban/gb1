"""Referee's own checks; no code of the first reader is used.
Run: /project/rocm-venv/bin/python -I -B checks/run_all.py"""
import itertools, sys
from fractions import Fraction as Q
N = BAD = 0
def out(ok, msg):
    global N, BAD
    N += 1; BAD += (not ok); print(f"J{N:02d} {'PASS' if ok else 'FAIL'} {msg}")

# numbers a+b*sqrt(D), exact
class R:
    __slots__ = ('a', 'b', 'D')
    def __init__(s, a, b=0, D=2): s.a, s.b, s.D = a, b, D
    def __add__(s, o): return R(s.a + o.a, s.b + o.b, s.D)
    def __sub__(s, o): return R(s.a - o.a, s.b - o.b, s.D)
    def t(s, k): return R(k * s.a, k * s.b, s.D)
    def times(s, o): return R(s.a * o.a + s.D * s.b * o.b, s.a * o.b + s.b * o.a, s.D)
    def sg(s):
        a, b = s.a, s.b
        if b == 0: return (a > 0) - (a < 0)
        if a == 0 or (a > 0) == (b > 0): return 1 if b > 0 else -1
        big_a = a * a > s.D * b * b
        return ((a > 0) - (a < 0)) if big_a else ((b > 0) - (b < 0))
    def __lt__(s, o): return (o - s).sg() > 0
    def __le__(s, o): return (o - s).sg() >= 0
    def __eq__(s, o): return s.a == o.a and s.b == o.b
    def __hash__(s): return hash((s.a, s.b))

def sample(D, hi, dens):
    S = {R(Q(a, d), Q(b, d), D) for a in range(-hi, hi + 1) for b in range(-hi, hi + 1) for d in dens}
    return [x for x in S if x.sg() > 0]

# --- section A, other field and other units than the first reader's
def witness(al, b, g):
    d = g - b; m = 1
    while not al < d.t(m): m += 1
    u = al.t(Q(1, m)); p = 1
    while not b < u.t(p): p += 1
    return m, p, u.t(p)
S3 = sample(3, 3, (1, 2)); cnt = 0; ok = True
for al in (R(Q(2), Q(-1), 3), R(Q(7, 2), Q(0), 3)):
    for b in S3:
        for g in S3:
            if b < g:
                m, p, c = witness(al, b, g); cnt += 1
                ok &= b < c and c < g
out(ok and cnt > 1000, f"lemma A by its own construction in Q(sqrt3): {cnt} pairs, 2 units")

lex = [(Q(a, 2), Q(b, 2)) for a in range(4) for b in range(-4, 5) if (a, b) > (0, 0)]
out(all((0, n) < (1, 0) for n in range(1, 500)) and
    not any((0, 1) < (Q(p, m), Q(0)) < (0, 2) for p in range(1, 40) for m in range(1, 40)),
    "control: lexicographic pairs, unit (1,0): no commensurable one between (0,1) and (0,2) (sample)")

# --- section B, abstractly: weak orders of named points, classes, set K; every premise can be switched off
def worlds(k):
    seen = set()
    for r in itertools.product(range(k), repeat=k):
        if len(set(r)) != max(r) + 1: continue
        for cut in range(max(r) + 2):               # class I = ranks below cut
            for K in itertools.product((0, 1), repeat=max(r) + 1):
                w = (r, cut, K)
                if w not in seen: seen.add(w); yield w
def bad(w, drop=None):
    """points b,g,c : b generates the cut of K, c in K between b and g, but g shows b no extreme of its class."""
    (b, g, c), cut, K = w
    if b == g or (b < cut) != (g < cut): return False
    if not ((b < cut and g > b) or (b >= cut and g < b)): return False
    if drop != 'between' and not min(b, g) < c < max(b, g): return False
    if drop != 'c in K' and not K[c]: return False
    if drop != 'b generates':
        for x in (b, g, c):
            if K[x] and ((x < cut and x > b) or (x >= cut and x < b)): return False
    return True
W3 = list(worlds(3))
out(not any(bad(w) for w in W3), f"section B step 3, both cases: no failure in all {len(W3)} order worlds of b, g, c")
out(all(any(bad(w, d) for w in W3) for d in ('between', 'c in K', 'b generates')),
    "each of its three premises is needed: dropping any one gives a failure")

ok = True; n = 0
for w in worlds(4):
    (b, *xs), cut, K = w; n += 1
    I = [x for x in xs if K[x] and x < cut]; J = [x for x in xs if K[x] and x >= cut]
    case = (K[b] and b < cut and all(x <= b for x in I)) or (K[b] and b >= cut and all(b <= y for y in J)) or \
           (all(x < b for x in I) and all(b < y for y in J))
    if case: ok &= all(x <= b for x in I) and all(b <= y for y in J)
out(ok, f"section B step 2: the three cases of 6**) give x<=b<=y, {n} order worlds of b and three others")

# --- the statement on real cuts: positive Q(sqrt3), K = positive rationals (alpha=1); the cut at t
ok = True; n = 0; one = R(Q(1), Q(0), 3)
for t in S3:
    for b in S3:
        if b == t: continue
        n += 1; lo, hi = (b, t) if b < t else (t, b)
        c = witness(one, lo, hi)[2]                 # rational strictly between: b misplaces it
        ok &= c.b == 0 and lo < c < hi and (c < t) == (b < t)
out(ok and n > 1000, f"the generator of the restricted cut at t is t alone and generates the whole cut: {n} pairs (t, other candidate)")

# --- section C
ok = True
for i in range(1, 200):
    for d in (1, 7, 50):
        r = Q(i, d); s = (3 * r + 3) / (r + 3)
        ok &= (r * r < 3 and r < s and s * s < 3) or (r * r > 3 and s < r and s * s > 3)
out(ok, "without 6**): positive rationals, cut r^2<3 (another cut): every one of 597 candidates is improved")

ok = all((x[0], x[1] + 1) > x and (x[0], x[1] + 1)[0] == 0 for x in lex if x[0] == 0)
ok &= all((0, 0) < (x[0], x[1] - 1) < x and x[0] > 0 for x in lex if x[0] > 0)
ok &= all((m * (x[0] / m), m * (x[1] / m)) == x and (x[0] / m, x[1] / m) > (0, 0) for x in lex for m in range(1, 12))
out(ok, "without 6a): lexicographic pairs: parts exist, neither class of the cut 0/positive has an extreme (sample)")

W = [R(a, b) for a in range(-6, 7) for b in range(-6, 7) if R(a, b).sg() > 0]
ok = True
for al in W:
    # commensurable by brute force: n*beta = m*alpha for some n, m (n up to 12)
    C = {(m * al.a // k, m * al.b // k) for k in range(1, 13) for m in range(1, 13)
         if m * al.a % k == 0 and m * al.b % k == 0}
    least = min((R(*c) for c in C))
    for c in C:
        if least.a: ok &= c[0] % least.a == 0 and least.t(c[0] // least.a) == R(*c)
        else: ok &= c[1] % least.b == 0 and least.t(c[1] // least.b) == R(*c)
out(ok, f"without 6*): whole a+b*sqrt2, {len(W)} units: commensurable ones are multiples of the least (brute force)")

e = R(-1, 1); P = [e]
for _ in range(30): P.append(P[-1].times(e))        # (sqrt2-1)^k, whole coefficients, tends to 0
def small(d): return next(x for x in P if x < d)
ok = True; n = 0
for m in range(2, 6):
    for x in W:
        for y in (x, x.times(e), x.times(e).times(e)):
            v = R(1, 0) - y.t(m); n += 1
            ok &= v.sg() != 0
            if v.sg() > 0: ok &= (y + small(R(Q(v.a, m), Q(v.b, m)))).t(m) < R(1, 0)
            else:
                z = y - small(R(Q(-v.a, m), Q(-v.b, m))); ok &= z.sg() > 0 and R(1, 0) < z.t(m)
out(ok, f"without 6*): there the cut m*x<=1, m=2..5, has no greatest and no least: {n} candidates improved")

ok = True
for x in W:
    u = x.times(e); v = x - u
    ok &= u.sg() > 0 and v.sg() > 0 and u.t(2) < x
out(ok, "axiom 5) holds in it: x = (sqrt2-1)x + (2-sqrt2)x, whole coefficients")

# --- section D: failure of 6a) refutes 6)
al = (Q(0), Q(1)); ok = True
for x in lex:
    under = x[0] == 0                               # below some multiple of al
    if under: ok &= any((0, k) > x for k in range(1, 9)) and (x[0], x[1] + 1) > x
    else: ok &= all((0, k) <= (x[0], x[1] - 1) for k in range(1, 99)) and (x[0], x[1] - 1) < x
out(ok, "section D, 6)=>6a): the cut 'below some multiple of (0,1)' has neither extreme (sample)")

# --- section E, first point: "both classes are non-empty by 6a)"
rat = sorted({Q(k, d) for k in range(1, 13) for d in range(1, 6)}); whole = [Q(k) for k in range(1, 30)]
c = Q(1, 2)
ext_ok = all(any(k * x > y for k in range(1, 62)) for x in rat for y in rat) and \
    all(x / 2 > 0 and x / 2 + x / 2 == x for x in rat)
cuts_ok = all(max(w for w in whole if w < b) in whole for b in whole if b > 1)   # every cut has a greatest in I
out(ext_ok and cuts_ok and not [w for w in whole if w < c] and any(w > c for w in whole),
    "gap: whole numbers (1)-4), 6), 6a)) inside the positive rationals (1)-6a)): nothing old lies below the new 1/2; 5) or 6*) is used (sample)")
ok = True; n = 0
for c in sample(2, 3, (1, 2, 3, 7)):
    al = R(3, 2); m = 1                             # old = whole a+b*sqrt2, closed under the split of J11
    while not al < c.t(m): m += 1
    x, k = al, 0
    while 2 ** k < m: x = x.times(e); k += 1        # smaller part, k times: 2^k*x <= al
    n += 1; ok &= x.t(m) <= al and x < c and x.sg() > 0
out(ok, f"gap closed: repeated 5) in the old system gives an old one below the new c: {n} cases")

# --- section E, second point: the measure
ok = True; n = 0; T = sample(2, 2, (1, 3))[:22]
for al in (R(1, 1), R(Q(5, 2), Q(-1))):
    def top(x, k):                                  # greatest p>=0 with p*al <= k*x
        p = 0
        while al.t(p + 1) <= x.t(k): p += 1
        return p
    for b in T:
        for g in T:
            for k in (1, 4, 9):
                p, q, s = top(b, k), top(g, k), top(b + g, k); n += 1
                ok &= p + q <= s <= p + q + 1 and (b + g).t(k) < al.t(p + q + 2)
out(ok, f"section E, additivity: p+q <= greatest for the sum < p+q+2 with incommensurable magnitudes, {n} cases")
print(f"{N - BAD} of {N} pass"); sys.exit(BAD > 0)
