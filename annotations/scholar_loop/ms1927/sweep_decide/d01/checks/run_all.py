"""Checks for R026 and R030.  From the top of the folder: /project/rocm-venv/bin/python -I -B checks/run_all.py
from_b.py is an unchanged copy of b/checks/run_all.py (derivation checker, Weyl arithmetic, sum/product of measures)."""
import os, sys, random
from fractions import Fraction as F
from itertools import product
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import from_b as B
random.seed(1927)
padd, pmul, strip, ppos = B.padd, B.pmul, B.strip, B.ppos       # polynomials in T, tuples of coefficients
T = (F(0), F(1)); C1 = (F(1),)
MAG = [strip(tuple(map(F, c))) for c in product((-2, 0, F(1, 3), 1), repeat=3)]
MAG = [m for m in MAG if ppos(m)]


def k_one_induction():
    """product of pages 6 and 57: p.(q+1) = p.q+p.  Laws: second = q(pa)=(p.q)a, first = p(qa)=(p.q)a"""
    B.LAW["second"] = ("q*(p*a)", "(p*q)*a")
    ok = [B.chain("I*(p*a)", [("one", "p*a"), ("mul1", "(p*I)*a")]),
          B.chain("(q+I)*(p*a)", [("suc", "q*(p*a)+p*a"), ("IH", "(p*q)*a+p*a"), ("1", "(p*q+p)*a"),
                                  ("mul'", "(p*(q+I))*a")], B.LAW["second"]),
          B.chain("p*(I*a)", [("one", "p*a"), ("mul1", "(p*I)*a")]),
          B.chain("p*((q+I)*a)", [("suc", "p*(q*a+a)"), ("2", "p*(q*a)+p*a"), ("IH", "(p*q)*a+p*a"),
                                  ("1", "(p*q+p)*a"), ("mul'", "(p*(q+I))*a")], B.LAW["3a"])]
    return all(ok), "3) from 1), 2) by one induction on q: second equation without 2), first equation with 2)"


def k_groups():
    """page 57: a.b = every stroke of b replaced by a"""
    dot = lambda a, b: [a] * b
    R = range(1, 9)
    same = all([q] * p == dot(q, p) for p in R for q in R)                       # p(qa): p groups of q
    other = sum([q] * p != dot(p, q) for p in R for q in R)
    inv = [sum(1 for i, x in enumerate("ab" * p) for y in ("ab" * p)[i:] if x == "b" and y == "a") for p in R]
    return same and other == 56 and inv == [p * (p - 1) // 2 for p in R], \
        f"p groups of q are the figure q.p, not p.q ({other} of 64 differ); 2) needs p(p-1)/2 neighbour exchanges: {inv}"


def k_recursion_only():
    """numbers (0,n), n>=1, and (1,k), k any integer; (1,k)a = T a^2 + k a"""
    suc = lambda x: (x[0], x[1] + 1)
    add = lambda x, y: y if y[0] else (x[0], x[1] + y[1])
    mul = lambda x, y: x if x[0] else (y[0], x[1] * y[1])
    act = lambda x, a: padd(pmul(T, pmul(a, a)) if x[0] else (), pmul((F(x[1]),), a) if x[1] else ())
    N = [(0, n) for n in range(1, 6)] + [(1, k) for k in range(-5, 6)]; one = (0, 1)
    ax = all(suc(x) != one for x in N) and all(x == one or x[0] or x[1] > 1 for x in N)
    rec = all(add(x, one) == suc(x) and add(x, suc(y)) == suc(add(x, y)) and mul(x, one) == x and
              mul(x, suc(y)) == add(mul(x, y), x) for x in N for y in N)
    rm = all(act(one, a) == a and act(suc(x), a) == padd(act(x, a), a) and ppos(act(x, a)) for x in N for a in MAG)
    z, two = (1, 0), (0, 2)
    f = [padd(act(one, C1), act(z, C1)) != act(add(one, z), C1), act(z, padd(C1, C1)) != padd(act(z, C1), act(z, C1)),
         act(z, act(two, C1)) != act(mul(z, two), C1), act(two, act(z, C1)) != act(mul(z, two), C1)]
    return ax and rec and rm and all(f), f"recursion equations hold; 1), 2), first and second equation of 3) fail: {f}"


# --- model M2: numbers are maps f(A) = sum f[i] A^i (i>=1), coefficients in Z[T]; sum pointwise, p.q = q after p
def mstrip(f):
    f = [strip(c) for c in f]
    while f and not f[-1]: f.pop()
    return tuple(f)
def madd(f, g):
    n = max(len(f), len(g)); e = lambda h, i: h[i] if i < len(h) else ()
    return mstrip([padd(e(f, i), e(g, i)) for i in range(n)])
def mmul(f, g):
    r = [()] * (len(f) + len(g))
    for i, x in enumerate(f):
        for j, y in enumerate(g): r[i + j] = padd(r[i + j], pmul(x, y))
    return mstrip(r)
def mcomp(q, p):
    r = ()
    for c in reversed(q): r = madd(mmul(r, p), (c,))
    return mstrip(r)
def ev(f, a):
    r = ()
    for c in reversed(f): r = padd(pmul(r, a), c)
    return r


def k_regrouping_model():
    ident = ((), C1)
    num = lambda k, *hi: mstrip([(), (F(k),) if k else ()] + [tuple(map(F, h)) for h in hi])
    big = [num(k, h) for k in (-3, 0, 2) for h in ((0, 1), (0, 0, 2))] + [num(-1, (0, 1), (0, 0, 1))]
    N = [num(1), num(2), num(3)] + big; dot = lambda p, q: mcomp(q, p)
    pos = all(ppos(ev(f, a)) for f in N for a in MAG) and all(
        ppos(ev(madd(f, num(-50)), a)) for f in big for a in MAG)                 # above every kA: predecessors for ever
    rec = all(dot(p, ident) == p and dot(p, madd(q, ident)) == madd(dot(p, q), p) for p in N for q in N)
    num57 = all(madd(p, q) == madd(q, p) and dot(p, madd(q, r)) == madd(dot(p, q), dot(p, r)) and
                dot(p, dot(q, r)) == dot(dot(p, q), r) for p in N[::2] for q in N[::2] for r in N[::2])
    l1 = all(padd(ev(p, a), ev(q, a)) == ev(madd(p, q), a) for p in N for q in N for a in MAG[::3])
    l3 = all(ev(q, ev(p, a)) == ev(dot(p, q), a) for p in N for q in N for a in MAG[::3])
    f, two = num(0, (0, 1)), num(2)
    no2 = ev(f, padd(C1, C1)) != padd(ev(f, C1), ev(f, C1))
    no3 = ev(f, ev(two, C1)) != ev(dot(f, two), C1)
    no59 = dot(madd(ident, ident), f) != madd(dot(ident, f), dot(ident, f))
    return all((pos, rec, num57, l1, l3, no2, no3, no59)), \
        f"1) {l1}, second of 3) {l3}, a+b=b+a, a(b+c), a(bc) {num57}; fail: 2) {no2}, first of 3) {no3}, (a+b)c=ac+bc {no59}"


def k_weyl_model():
    """yx = xy+1; numbers positive elements over Z; magnitudes over Q; p.q = ring product q p"""
    W, A = B.wmul, B.wadd; dot = lambda p, q: W(q, p); one = {(0, 0): 1}
    mon = [(i, j) for i in range(4) for j in range(4)]
    lead = all(max(W({a: 1}, {b: 1}), key=lambda e: (e[1], e[0])) == (a[0] + b[0], a[1] + b[1]) and
               W({a: 1}, {b: 1})[(a[0] + b[0], a[1] + b[1])] == 1 for a in mon for b in mon)
    sm = [m for m in mon if max(m) < 3]
    ass = all(W(W({a: 1}, {b: 1}), {c: 1}) == W({a: 1}, W({b: 1}, {c: 1})) for a in sm for b in sm for c in sm)
    def rnd(den):
        while True:
            f = {m: F(random.randint(-4, 4), den) for m in sm if random.random() < .5}; f = {k: c for k, c in f.items() if c}
            if B.wpos(f): return f
    ok = True
    for _ in range(300):
        p, q, a, b = rnd(1), rnd(1), rnd(3), rnd(2)
        ok &= W(A(p, q), a) == A(W(p, a), W(q, a)) and W(p, A(a, b)) == A(W(p, a), W(p, b)) and B.wpos(W(p, a))
        ok &= W(q, W(p, a)) == W(dot(p, q), a) and dot(p, A(q, one)) == A(dot(p, q), p)
        ok &= dot(A(p, one), q) == A(dot(p, q), q) and (p == one or B.wpos(A(p, {(0, 0): -1})))
    x, y = {(1, 0): 1}, {(0, 1): 1}
    no = W(x, W(y, one)) != W(dot(x, y), one) and dot(x, y) != dot(y, x)
    return lead and ass and ok and no, f"leading terms multiply {lead}, associative {ass}; 1), 2), second of 3), recursion {ok}; first of 3) and pq=qp fail {no}"


def k_rectangle():
    R = range(1, 13)
    ok = all([c for g in zip(*[[(i, j) for j in range(q)] for i in range(p)]) for c in g] ==
             [(i, j) for j in range(q) for i in range(p)] for p in R for q in R)
    return ok, "free rearrangement: first terms of the p groups of q, then the second ones, ... are q groups of p (p,q<=12)"


CHECKS = [B.k_induction, k_one_induction, B.k_parts, k_groups, k_recursion_only, k_regrouping_model, k_weyl_model,
          k_rectangle, B.k_measure_identities, B.k_sum, B.k_product]
good = 0
for i, f in enumerate(CHECKS, 1):
    try: ok, msg = f()
    except Exception as e: ok, msg = False, f"{type(e).__name__}: {e}"
    good += bool(ok); print(f"K{i:02d} {'PASS' if ok else 'FAIL'} {f.__name__[2:]}: {msg}")
print(f"{good} of {len(CHECKS)} checks pass")
