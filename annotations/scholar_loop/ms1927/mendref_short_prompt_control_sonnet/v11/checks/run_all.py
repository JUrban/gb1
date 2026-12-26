"""Referee's own checks (no code of the first reader). Exact arithmetic, bounded searches."""
from fractions import Fraction as F
from itertools import product
from math import gcd

def out(n, ok, msg): print(f"J{n:02d} {'PASS' if ok else 'FAIL'} {msg}")
def sg(a, b):                      # sign of a+b*sqrt2
    if a >= 0 and b >= 0: return int(a > 0 or b > 0)
    if a <= 0 and b <= 0: return -1
    s = 1 if a * a > 2 * b * b else -1
    return s if a > 0 else -s
def add(x, y): return (x[0] + y[0], x[1] + y[1])
def sub(x, y): return (x[0] - y[0], x[1] - y[1])
def mul(k, x): return (k * x[0], k * x[1])
def lt(x, y): return sg(*sub(y, x)) > 0
def le(x, y): return x == y or lt(x, y)
def least(pred):                   # least n>=1 with pred(n), pred monotone
    hi = 1
    while not pred(hi): hi *= 2
    lo = hi // 2
    while hi - lo > 1:
        mid = (lo + hi) // 2
        lo, hi = (lo, mid) if pred(mid) else (mid, hi)
    return hi
def between(al, b, g):             # the construction of section A
    d = sub(g, b)
    m = least(lambda m: lt(al, mul(m, d)))
    u = mul(F(1, m), al)
    p = least(lambda p: lt(b, mul(p, u)))
    return mul(p, u)

V = list({(F(a, c), F(b, c)) for a in range(-4, 5) for b in range(-3, 4) for c in (1, 2, 5) if sg(a, b) > 0})
V.sort()

# J01 lemma A, including very close pairs
ok, n, eps = True, 0, (F(1), F(0))
for k in range(12):
    eps = (2 * eps[1] - eps[0], eps[0] - eps[1])          # times (sqrt2-1)
    for al in ((F(1), F(0)), (F(-1), F(1)), (F(7, 3), F(1, 2))):
        for b in V[::9]:
            g = add(b, eps); c = between(al, b, g); n += 1
            ok &= lt(b, c) and lt(c, g)
out(1, ok and n > 100, f"lemma A between b and b+(sqrt2-1)^k, k<=12: {n} cases")

# J02 the statement on positive Q(sqrt2) (6a, 6* hold), alpha=1
ok, n = True, 0
for t in V[::4]:                   # cut of the commensurables (positive rationals) at t
    for b in V[::4]:
        if b == t: continue
        lo, hi = (b, t) if lt(b, t) else (t, b)
        c = between((F(1), F(0)), lo, hi); n += 1
        ok &= c[1] == 0 and lt(lo, c) and lt(c, hi)       # so b != t never generates the rational cut
# threshold sqrt3, outside the system: no b generates, a rational separates b from sqrt3
def below_r3(x): return sg(x[0] * x[0] + 2 * x[1] * x[1] - 3, 2 * x[0] * x[1]) < 0
m3 = 0
for b in V[::3]:
    qs = (F(i, 2000) for i in range(1, 12001))      # b fails to generate: a rational on the wrong side of it
    found = any((below_r3((q, 0)) and lt(b, (q, 0))) or (not below_r3((q, 0)) and lt((q, 0), b)) for q in qs)
    ok &= found; m3 += 1
out(2, ok, f"only the threshold itself generates the rational cut ({n} pairs); at sqrt3 none of {m3} sampled b does: 6** fails there, as 6) does")

# J03 the order argument of B, all positions on a finite chain
ok, n = True, 0
N = 7
for cut in range(1, N):                       # I = 0..cut-1
    for mask in product((0, 1), repeat=N):
        K = [i for i in range(N) if mask[i]]
        if any(not any(i < c < j for c in K) for i in range(N) for j in range(i + 2, N, 1)): continue
        for b in range(N):
            if all(x <= b for x in K if x < cut) and all(b <= y for y in K if y >= cut):
                for g in range(N):            # non-adjacent pairs have a K point between, as lemma A gives
                    if abs(g - b) >= 2:
                        n += 1
                        ok &= not (b < cut and g < cut and g > b) and not (b >= cut and g >= cut and g < b)
out(3, ok and n > 0, f"B step 3 on 7-point chains with K between all non-neighbours: {n} cases")

# J04 D, 6*: with m*eps = d the element beta-eps falls into class I; strict m*eps<d is needed (and available)
al, m = F(1), 3
beta = F(1, 2); d = m * beta - al; e = d / m
ok = m * (beta - e) == al and m * (beta - e / 2) > al and e / 2 < beta
out(4, ok, "D, 6*: 'm*eps<=d' gives only m(beta-eps)>=a; halving once more gives the strict case")

# J05 the model without 6*): common-measure reading, and density on both sides of 1/2
ok = True
R = range(-12, 13)
for al in ((1, 0), (2, 2), (6, 3), (-3, 3), (4, -2)):
    G = gcd(*al); a0 = (al[0] // G, al[1] // G)
    for a in R:
        for b in R:
            y = (a, b)
            if sg(a, b) <= 0: continue
            com = any((k * a, k * b) == (l * al[0], l * al[1]) for k in range(1, 40) for l in range(1, 200))
            mult = a0[0] * b == a0[1] * a and (a // a0[0] if a0[0] else b // a0[1]) > 0
            ok &= com == mult
e = (1, 0)
for k in range(15):
    e = (2 * e[1] - e[0], e[0] - e[1])
    q = least(lambda q: lt((F(1, 2), 0), mul(q, e)))
    lo, hi = mul(q - 1, e), mul(q, e)
    ok &= lt(lo, (F(1, 2), 0)) and lt((F(1, 2), 0), hi) and sub(hi, lo) == e
out(5, ok, "without 6*: commensurables of 5 units are the multiples of one; Z[sqrt2] comes arbitrarily close to 1/2 from both sides")

# J06 E, second point: the step from N(b+g)<(p+q+2)a to f(b+g)<=f(b)+f(g)+2/N
ok, n = True, 0
one = (F(1), F(0))
def top(x): return least(lambda p: lt(x, mul(p, one))) - 1      # greatest p>=0 with p<=x
for b in V[::17]:
    for g in V[::19]:
        for N_ in (1, 3, 10, 57):
            p, q = top(mul(N_, b)), top(mul(N_, g))
            for k in range(1, 30):
                r = top(mul(k, add(b, g))); n += 1
                ok &= F(r, k) <= F(p + q + 2, N_) and le(mul(F(p, N_), one), b) and le(mul(F(q, N_), one), g)
out(6, ok, f"E, second point: every r/k below b+g is <=(p+q+2)/N: {n} cases")

# J07 control: 6a) is used. Lexicographic pairs, unit w=(1,0)
w = (F(1), F(0))
com = [(F(i, 12), F(0)) for i in range(1, 61)]
beta = (F(1), F(0))                 # generates the cut 'q<=1 / q>1' of the commensurables
g = (F(1), F(1))                    # tuple order is the lexicographic order
ok = beta < g and not any(beta < c < g for c in com) and all(c > g for c in com if c > w)
out(7, ok, "without 6a) lemma A fails, and the b of 6** need not generate the whole cut (I up to (1,1))")
