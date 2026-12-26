"""Referee's own checks (independent of the first reader's code). Exact arithmetic; samples, not proofs.
Run: /project/rocm-venv/bin/python -I -B checks/run_all.py"""
import random, sys
from fractions import Fraction as F
from math import isqrt

random.seed(7)
BAD = 0; N = 0
def out(ok, msg):
    global BAD, N
    N += 1; BAD += (not ok); print(f"J{N:02d} {'PASS' if ok else 'FAIL'} {msg}")

class R:  # a+b*sqrt2
    def __init__(s, a, b=0): s.a, s.b = F(a), F(b)
    def __add__(s, o): return R(s.a + o.a, s.b + o.b)
    def __sub__(s, o): return R(s.a - o.a, s.b - o.b)
    def __rmul__(s, k): return R(k * s.a, k * s.b)
    def sign(s):
        a, b = s.a, s.b
        if not b: return (a > 0) - (a < 0)
        if not a: return 1 if b > 0 else -1
        if (a > 0) == (b > 0): return 1 if a > 0 else -1
        return (1 if a * a > 2 * b * b else -1) * (1 if a > 0 else -1)
    def __lt__(s, o): return (o - s).sign() > 0
    def __le__(s, o): return (o - s).sign() >= 0
    def __eq__(s, o): return (o - s).sign() == 0

def least(pred):  # least k>=1, pred monotone
    hi = 1
    while not pred(hi): hi *= 2
    lo = hi // 2
    while hi - lo > 1:
        m = (lo + hi) // 2
        lo, hi = (lo, m) if pred(m) else (m, hi)
    return hi

def rnd(den=12):
    while True:
        x = R(F(random.randint(-30, 30), random.randint(1, den)), F(random.randint(-20, 20), random.randint(1, den)))
        if x.sign() > 0: return x

def between(al, b, g):
    m = least(lambda k: al < k * (g - b)); u = F(1, m) * al
    p = least(lambda k: b < k * u)
    return F(p, m)

ok = True
for _ in range(3000):
    al, b, g = rnd(), rnd(), rnd()
    if b == g: continue
    b, g = (b, g) if b < g else (g, b)
    c = between(al, b, g) * al; ok &= b < c < g
# controls: without 6a (lex pairs) and without 6* (a,b whole) the lemma fails
ok &= not any((1, 0) < (F(p, m), 0) < (1, 1) for p in range(1, 60) for m in range(1, 60))
ok &= not any(R(F(1, 10)) < R(k) < R(F(9, 10)) for k in range(1, 50))
out(ok, "lemma A on 3000 random triples of positive Q(sqrt2); controls without 6a and without 6* fail")

# contrapositive of part B: a b other than the generator of a cut does not separate the commensurables
ok = True
for _ in range(2000):
    al, t, b = rnd(), rnd(), rnd()
    if t == b: continue
    lo, hi = (b, t) if b < t else (t, b)
    c = between(al, lo, hi) * al
    ok &= (c < t and b < c) if b < t else (t < c and c < b)
out(ok, "B: every b other than the generator t has a commensurable on the wrong side (2000 cuts)")

# D, 6*: with m*eps<=delta equality gives m*(beta-eps)=alpha; a smaller eps is needed and exists
al, m, be = F(1), 3, F(1, 2)
d = m * be - al; eps = d / m
out(m * (be - eps) == al and al < m * (be - eps / 2), "D 6*: eps with m*eps=delta leaves beta-eps in class I; halving eps repairs it")

# E, second point: upper and lower bounds for the measure
ok = True
for _ in range(300):
    al, b, g = rnd(), rnd(), rnd(); n = random.randint(1, 200)
    gr = lambda x: least(lambda k: x < k * al) - 1
    p, q = gr(n * b), gr(n * g)
    ok &= n * (b + g) < (p + q + 2) * al
    for s in (1, 7, 50, 333):
        r = least(lambda k: s * (b + g) < k * al) - 1   # greatest r with r*al<=s*(b+g)
        ok &= F(r, s) <= F(p + q + 2, n)
        ok &= F(gr(s * b) + gr(s * g), s) <= F(r, s)
out(ok, "E2: r/s <= (p+q+2)/N and superadditivity of the approximations (300 triples)")

# C without 6*: a+b*sqrt2 with whole a,b
ok = True
half = R(F(1, 2)); step = R(-1, 1); tiny = R(1)
for k in range(12):
    tiny = R(-tiny.a + 2 * tiny.b, tiny.a - tiny.b)  # times (sqrt2-1)
    ok &= tiny.sign() > 0 and tiny.a.denominator == 1 and tiny.b.denominator == 1
for _ in range(500):
    x = R(random.randint(-40, 40), random.randint(-30, 30))
    if x.sign() <= 0: continue
    e = R(1)
    while not (e < (half - x if x < half else x - half) and e < x):
        e = R(-e.a + 2 * e.b, e.a - e.b)
    ok &= (x + e < half) if x < half else (half < x - e)
out(ok, "C without 6*: cut at 1/2 has no greatest and no least element (500 elements)")

# C without 6a: 6** in the lexicographic model, cut at an irrational multiple r=sqrt2 of omega
ok = True
for om in ((F(0), F(3)), (F(2), F(-5)), (F(1, 3), F(0))):
    rw = (R(0, om[0]), R(0, om[1]))   # sqrt2*omega, componentwise
    lex = lambda x, y: x[0] < y[0] or (x[0] == y[0] and x[1] < y[1])
    for q in (F(i, 97) for i in range(1, 400)):
        qw = (R(q * om[0]), R(q * om[1]))
        ok &= lex(qw, rw) if q * q < 2 else lex(rw, qw)
out(ok, "C without 6a: r*omega separates the commensurable cut also for irrational r (samples)")

# C without 6**: positive rationals, cut r^2<2
ok = True
for i in range(1, 400):
    r = F(i, 101); s = (2 * r + 2) / (r + 2)
    ok &= (r < s and s * s < 2) if r * r < 2 else (s < r and s * s > 2)
out(ok, "C without 6**: from every rational a better one on the same side of the cut")

print(f"{N - BAD} of {N} pass"); sys.exit(BAD > 0)
