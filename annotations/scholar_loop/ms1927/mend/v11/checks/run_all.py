"""Checks for answer_v2.md (K01-K19 from the first version, K20-K24 new).Run: /project/rocm-venv/bin/python -I -B checks/run_all.py  (from the folder's top)"""
import os, sys, itertools
from fractions import Fraction as Q
from math import gcd
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'units', 'd03', 'checks'))
from lib import prove
N = 0; BAD = 0
def out(ok, msg):
    global N, BAD
    N += 1; BAD += (not ok); print(f"K{N:02d} {'PASS' if ok else 'FAIL'} {msg}")

# ---- linear steps: every atom (a multiple such as "m*d" is one atom) is a rational; refutation is Fourier-Motzkin
def lin(s):
    d = {}
    for part in s.replace('-', '+-').split('+'):
        part = part.strip()
        if part in ('', '0'): continue
        k = -1 if part[0] == '-' else 1; part = part.lstrip('-').strip()
        w = part.split(' '); c = 1
        if len(w) == 2: c, part = int(w[0]), w[1]
        d[part] = d.get(part, 0) + k * c
    return d
def rel(s):
    for o in ('<=', '<', '='):
        if o in s:
            l, r = map(lin, s.split(o)); d = dict(r)
            for k, v in l.items(): d[k] = d.get(k, 0) - v
            if o == '=': return [(d, False), ({k: -v for k, v in d.items()}, False)]
            return [(d, o == '<')]
def unsat(hyps):
    S = [({k: Q(v) for k, v in c.items() if v}, st) for h in hyps for c, st in rel(h)]
    for v in sorted({k for c, _ in S for k in c}):
        P = [x for x in S if x[0].get(v, 0) > 0]; M = [x for x in S if x[0].get(v, 0) < 0]
        S = [x for x in S if not x[0].get(v, 0)]
        for (c, s) in P:
            for (d, t) in M:
                e = {k: c.get(k, 0) / c[v] - d.get(k, 0) / d[v] for k in set(c) | set(d)}
                S.append(({k: w for k, w in e.items() if w}, s or t))
    return any(not c and st for c, st in S)

assert not unsat(['0 < a', 'a < b']) and unsat(['0 < a', 'a < b', 'b <= 0'])   # the refuter refutes, and not everything

# ---- order steps: all weak orders of the named magnitudes with every division in classes I, II and every set K
def configs(names):
    n = len(names)
    for r in itertools.product(range(n), repeat=n):
        if set(r) != set(range(max(r) + 1)): continue
        R = dict(zip(names, r))
        for inI in itertools.product((0, 1), repeat=n):
            I = dict(zip(names, inI))
            if any(I[x] and not I[y] and not R[x] < R[y] for x in names for y in names): continue
            for k in itertools.product((0, 1), repeat=n):
                K = dict(zip(names, k))
                if any(R[x] == R[y] and K[x] != K[y] for x in names for y in names): continue
                yield R, I, K
def gen(R, I, K, b):   # b generates the cut of K: above or equal to K&I, below or equal to K&II
    return all((R[x] <= R[b] if I[x] else R[b] <= R[x]) for x in R if K[x])
def none(names, cond): return not any(cond(*c) for c in configs(names))

# A. between any two magnitudes lies a commensurable one
AX = ["x+(y+z)=(x+y)+z", "x+y=y+x"]
ok = prove("(m+n)+(d+x)=(m+d)+(n+x)", AX) is not None
out(ok, "m(d+x)=md+mx, induction step from associativity and commutativity (base is trivial)")
out(unsat(["a < m*d", "m*a = a", "m*a = m*d + m*x", "0 < m*x"]) and unsat(["a < m*d", "m*a = a", "m*a = m*d"]),
    "m*d>a gives a/m<d: a/m=d+x and a/m=d both refuted")
out(unsat(["0 < b", "u < d", "g = b + d", "g <= u"]), "least p with b<p*u is 1: u<g=b+d")
out(unsat(["r <= b", "pu = r + u", "u < d", "g = b + d", "g <= pu"]), "least p is >1: (p-1)u<=b gives pu<g")

def sg(x):  # sign of a+b*sqrt2, exact
    a, b = x
    if a >= 0 and b >= 0: return 1 if (a or b) else 0
    if a <= 0 and b <= 0: return -1
    s = a * a - 2 * b * b
    return (1 if s > 0 else -1) if a > 0 else (1 if s < 0 else -1)
sub = lambda x, y: (x[0] - y[0], x[1] - y[1])
mul = lambda k, x: (k * x[0], k * x[1])
lt = lambda x, y: sg(sub(y, x)) > 0
def between(al, b, g):
    d = sub(g, b); m = 1
    while not lt(al, mul(m, d)): m += 1
    u = mul(Q(1, m), al); p = 1
    while not lt(b, mul(p, u)): p += 1
    return p, m
S = [(Q(a, c), Q(b, c)) for a in range(-3, 4) for b in range(-2, 3) for c in (1, 3) if sg((a, b)) > 0]
S = list(dict.fromkeys(S)); n = 0; ok = True
for al in ((Q(1), Q(0)), (Q(0), Q(1)), (Q(5, 3), Q(-1))):
    for b in S:
        for g in S:
            if lt(b, g):
                p, m = between(al, b, g); c = mul(Q(p, m), al); n += 1; ok &= lt(b, c) and lt(c, g)
out(ok and n > 1000, f"the construction gives b<p*a/m<g in {n} pairs of Q(sqrt2), 3 units (exact)")

# B. the item: 6a), 6*), 6**) give 6)
out(none("xc", lambda R, I, K: I['x'] and R['c'] < R['x'] and not I['c']) and
    none("yc", lambda R, I, K: not I['y'] and R['y'] < R['c'] and I['c']) and
    unsat(["x <= u", "m*u = a", "a < m*x", "m*x <= m*u"]), "both classes of the restricted cut are non-empty (6a, 6*)")
def three(R, I, K):   # greatest of K&I, or least of K&II, or between: each gives gen
    A = [x for x in 'xy' if K[x] and I[x]]; B = [x for x in 'xy' if K[x] and not I[x]]
    lo = K['b'] and I['b'] and all(R[x] <= R['b'] for x in A)
    hi = K['b'] and not I['b'] and all(R['b'] <= R[x] for x in B)
    mid = all(R[x] < R['b'] for x in A) and all(R['b'] < R[x] for x in B)
    return (lo or hi or mid) and not gen(R, I, K, 'b')
out(none("bxy", three), "each of the three cases of 6**) gives x<=b<=y for commensurable x in I, y in II")
def up(R, I, K): return gen(R, I, K, 'b') and I['b'] and I['g'] and R['b'] < R['g']
def dn(R, I, K): return gen(R, I, K, 'b') and not I['b'] and not I['g'] and R['g'] < R['b']
mid = lambda R, K: K['c'] and min(R['b'], R['g']) < R['c'] < max(R['b'], R['g'])
out(none("bgc", lambda R, I, K: up(R, I, K) and mid(R, K)), "b in I: no greater g in I, so b is the greatest of I")
out(none("bgc", lambda R, I, K: dn(R, I, K) and mid(R, K)), "b in II: no smaller g in II, so b is the least of II")
out(not none("bg", up) and not none("bg", dn), "control: without the commensurable c between b and g both steps fail")
out(none("bgc", lambda R, I, K: I['b'] and not I['g'] and mid(R, K) and all((R[x] <= R['b']) if I[x] else (R['g'] <= R[x]) for x in R)),
    "not both a greatest in I and a least in II")

# C. none of the three can be left out
ok = all((lambda s: s - r == (2 - r * r) / (r + 2) and 2 - s * s == 2 * (2 - r * r) / (r + 2) ** 2)((2 * r + 2) / (r + 2))
         for r in (Q(i, 3) for i in range(1, 30)))
out(ok, "without 6**): positive rationals, cut r^2<2; r'=(2r+2)/(r+2) improves every candidate (identities, degree<=4, 29 points)")
lex = [(Q(a, 2), Q(b, 2)) for a in range(0, 4) for b in range(-3, 4) if (a, b) > (0, 0)]
ok = all(tuple(sorted([x, y]))[0] > (0, 0) and ((y[0] - x[0], y[1] - x[1]) > (0, 0)) != ((x[0] - y[0], x[1] - y[1]) > (0, 0))
         for x in lex for y in lex if x != y)
ok &= all((x[0] / m, x[1] / m) > (0, 0) for x in lex for m in range(1, 9)) and all((0, n) < (1, 0) for n in range(1, 999))
ok &= all((0, y) < (0, y + 1) for y in range(1, 50)) and all((x[0], x[1] - 1) < x and (x[0], x[1] - 1) > (0, 0) for x in lex if x[0] > 0)
out(ok, "without 6a): lexicographic real pairs; 6a) fails, cut first component =0 / >0 has no greatest, no least (samples; argument in answer.md)")
ok = True
for a in range(-12, 13):
    for b in range(-12, 13):
        if sg((a, b)) > 0:
            G = gcd(a, b)
            for n in range(1, 15):
                ok &= (a % n == 0 and b % n == 0) == (G % n == 0)
                if G % n == 0: ok &= all((k * a // n, k * b // n) == (k * (G // n) * (a // G), k * (G // n) * (b // G)) for k in range(1, 6))
ok &= not any((2 * a, 2 * b) == (1, 0) for a in range(-9, 10) for b in range(-9, 10)) and lt((0, 0), (-1, 1)) and lt((-1, 1), (Q(1, 2), 0))
out(ok, "without 6*): positive a+b*sqrt2, a,b whole; the magnitudes commensurable with a unit are the multiples of one of them; 1 has no half; 0<sqrt2-1<1/2")

# D. conversely 6) gives 6a), 6*), 6**)
out(unsat(["s = a + t", "t < na", "na1 = na + a", "na1 <= s"]) and unsat(["x < na", "na1 = na + a", "0 < a", "na1 <= x"]),
    "6)=>6a): no greatest and no least at the cut 'below some n*a'")
out(unsat(["d = u + v", "u <= v", "d < 2 u"]) and unsat(["mb < a", "a = mb + d", "me <= d", "a < mb + me"]) and
    unsat(["a < mb", "mb = a + d", "mb = mc + me", "me < d", "mc <= a"]), "6)=>6*): halving; m*b<a and m*b>a both refuted")
def ext(R, I, K): # A = K&I; I = all below or equal to some A (here a or e); b greatest of I
    A = [x for x in 'bae' if K[x] and I[x]]
    return A and I['b'] and any(R['b'] <= R[x] for x in A) and all(R[x] <= R['b'] for x in 'bae' if I[x]) and not (K['b'] and all(R[x] <= R['b'] for x in A))
out(none("bae", ext), "6)=>6**): greatest of the extended class is the greatest commensurable one")

# E. completeness 6b)
def Lc(R, I, K): # c new; I = names < c; b (old) generates; k commensurable between b and c
    old = 'bk'
    if any(bool(I[x]) != (R[x] < R['c']) for x in old) or R['b'] == R['c']: return False
    if not min(R['b'], R['c']) < R['k'] < max(R['b'], R['c']): return False
    return all(R[x] <= R['b'] for x in old if I[x]) if I['b'] else all(R['b'] <= R[x] for x in old if not I[x])
out(none("bkc", lambda R, I, K: not I['c'] and Lc(R, I, K)), "6a)&6)=>6b): a new c would equal the old b that generates its cut")
out(unsat(["Nb < p + a", "Ng < q + a", "p + q + 2 a <= Nb + Ng"]) and
    all((p * n + q * m) * al <= m * n * (b + g) for m in range(1, 5) for n in range(1, 5) for p in range(1, 6) for q in range(1, 6)
        for al in (6,) for b in range(1, 13) for g in range(1, 13) if p * al <= m * b and q * al <= n * g),
    "6a)&6b)=>6): the measure is additive (upper bound by 2/N, lower bound)")

# ---- added with answer_v2.md: the mended and corrected steps
# E, first point: both classes are non-empty. Old system: positive rationals; extension: positive Q(sqrt2); c new = irrational.
new = [c for c in S if c[1]]; ok = True; n = 0
for a in (Q(1), Q(5, 3), Q(7)):
    al = (a, Q(0))
    for c in new:
        m = next(k for k in range(1, 9999) if lt(al, mul(k, c))); h = next(k for k in range(1, 9999) if lt(c, mul(k, al)))
        part = mul(Q(1, m), al); n += 1
        ok &= mul(m, part) == al and part[1] == 0 and lt(part, c) and mul(h, al)[1] == 0
ok &= unsat(["a < m*c", "m*u = a", "m*u = m*c + m*x", "0 < m*x"]) and unsat(["a < m*c", "m*u = a", "m*u = m*c"])   # u=c+x, u=c
ok &= not unsat(["0 < a", "0 < m*c", "m*u = a", "m*u = m*c + m*x", "0 < m*x"])                                      # control: without m*c>a
out(ok and len(new) > 20 and n == 3 * len(new), f"E, first point, classes: m*c>a and the old part a/m give a/m<c, and h*a>c: refuted otherwise, and {n} cases (exact)")
# the referee's situation: old = positive whole numbers, extension = positive rationals, c = 1/2, 1/3, ...
ok = True
for d in range(2, 9):
    for a in range(1, 9):
        c = Q(1, d); m = next(k for k in range(1, 999) if k * c > a)
        ok &= not any(w < c for w in range(1, 99))          # the claim fails there
        ok &= not any(m * w == a for w in range(1, 99))     # and the old a/m that the step now cites does not exist
ok &= not any(x + y == 1 for x in range(1, 9) for y in range(1, 9))   # nor does D apply: axiom 5) fails for 1
out(ok, "E, first point, referee's situation: whole numbers in the rationals violate the old a/m now cited, and axiom 5) under it")
# E, first point: between old b and new c lies an old one, built from the old part a/m
ok = True; n = 0
for a in (Q(1), Q(5, 3)):
    al = (a, Q(0))
    for b in [x for x in S if not x[1]]:
        for c in new:
            lo, hi = (b, c) if lt(b, c) else (c, b)
            p, m = between(al, lo, hi); k = mul(p, mul(Q(1, m), al)); n += 1
            ok &= k[1] == 0 and lt(lo, k) and lt(k, hi)
ok &= not any(Q(1, 2) < w < 1 for w in range(1, 99))        # control: whole numbers, b=1 generates the cut of c=1/2, nothing old between
w = between((Q(1), Q(0)), (Q(1, 2), Q(0)), (Q(1), Q(0))); ok &= Q(1, w[1]).denominator > 1   # because its a/m is not old
out(ok and n > 100, f"E, first point: p*(a/m) with a/m old is old and lies between old b and new c, both sides, {n} cases; control without old parts")
# E, corrected remark: the order of a+b*sqrt2 is settled by whole numbers (a^2 against 2b^2)
P = [(a, b) for a in range(-7, 8) for b in range(-7, 8) if (a, b) != (0, 0)]; lo, hi = Q(141421356, 10**8), Q(141421357, 10**8)
ok = lo * lo < 2 < hi * hi and all(sg(x) == -sg((-x[0], -x[1])) != 0 for x in P)
ok &= all(sg((x[0] + y[0], x[1] + y[1])) == 1 for x in P for y in P if sg(x) == sg(y) == 1)
ok &= all((sg(x) == 1) == (min(x[0] + x[1] * lo, x[0] + x[1] * hi) > 0) for x in P)
out(ok, "E, remark: comparing a^2 with 2b^2 orders the a+b*sqrt2, sums of positives positive, agrees with 1.41421356<sqrt2<1.41421357 (small a, b)")
# D, 6**), second half: b least of II of the extended class
def ext2(R, I, K, least=True):   # I = all below or equal to some commensurable one of I
    T = 'bxyz'; A = [t for t in T if K[t] and I[t]]; B = [t for t in T if K[t] and not I[t]]
    if any(I[t] and not any(R[t] <= R[u] for u in A) for t in T): return False
    if I['b'] or (least and any(not I[t] and R[t] < R['b'] for t in T)): return False
    return not ((K['b'] and all(R['b'] <= R[t] for t in B)) or
                (not K['b'] and all(R[t] < R['b'] for t in A) and all(R['b'] < R[t] for t in B)))
out(none("bxyz", ext2) and not none("bxyz", lambda R, I, K: ext2(R, I, K, False)),
    "6)=>6**): least of II is the least of B or lies between A and B; control: not if b is not the least")
print(f"{N - BAD} of {N} pass"); sys.exit(BAD > 0)
