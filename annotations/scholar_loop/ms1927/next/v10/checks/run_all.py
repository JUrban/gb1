"""Runs every check of answer.md:  /project/rocm-venv/bin/python -I -B checks/run_all.py"""
import sys, os, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction as F
from math import factorial, floor
import sympy as sp
import kernel
from kernel import *

# record every arithmetic step while the proofs run, for K25
steps = []; orig = Ctx._arith
def spy(self, a, b, cert):
    r = orig(self, a, b, cert); steps.append((list(self.f), a, b, cert, r)); return r
Ctx._arith = spy
import proofs
Ctx._arith = orig
bad = 0
def line(key, ok, text):
    global bad; bad += not ok; print(key, "PASS" if ok else "FAIL", text)
for key, what, err in proofs.OUT: line(key, err is None, what + (f"  [{err}]" if err else ""))

# K21: conditions 3 and 4 put every pair equal to a member into the set; p/m = q/n < r/k  =>  q/n < r/k in whole numbers
p, m, q, n, r, k = sp.symbols("p m q n r k", positive=True)
line("K21", sp.expand(m*(r*n - q*k) - n*(r*m - p*k) - k*(p*n - q*m)) == 0, "equal pairs: (p,m)=(q,n)<(r,k) gives (q,n)<(r,k), so a normal set is closed under equality")

# exact cuts: a normal set {x : x^2 < c} (c rational; the root rational or not)
cs = [F(1, 9), F(9, 25), F(1, 2), F(1), F(2), F(9, 4), F(3), F(7), F(9)]
mem = lambda c, x: x > 0 and x * x < c
def insum(a, b, z):                 # z < sqrt a + sqrt b, exactly
    t = z * z - a - b; return t < 0 or t * t < 4 * a * b
def inprod(a, b, z): return z * z < a * b
Z = sorted({F(i, j) for i in range(1, 25) for j in range(1, 8)})

# K22: the witnesses of K06/K07 computed for 81 pairs of cuts
def gridA(c, d):                    # r in M, r+d not in M
    x = d / 2
    while not mem(c, x): x /= 2
    while mem(c, x + d): x += d
    return x
def gridB(c, t):
    x = F(1)
    while not mem(c, x): x /= t
    while mem(c, x * t): x *= t
    return x
ok = True; cnt = 0
for a, b in itertools.product(cs, cs):
    for z in Z[::4]:
        if insum(a, b, z):
            e = F(1)
            while not insum(a, b, z + e): e /= 2
            x = gridA(a, e); s = z - x
            if s <= 0: s = z / 2
            while not (mem(b, s)) and mem(a, z): s /= 2
            ok &= mem(b, s) and mem(a, z - s); cnt += 1
        if inprod(a, b, z):
            e = F(1)
            while not inprod(a, b, z + e): e /= 2
            x = gridB(a, (z + e) / z); ok &= mem(a, x) and mem(b, z / x); cnt += 1
line("K22", ok and cnt > 500, f"samples: the witnesses of K06, K07 computed exactly for 81 pairs of cuts, {cnt} members")

# K23: literally, (1,b) is never of the form (pn+qm, mn), but belongs to the sum for large b
ok = all(p*n + q*m >= 2 for p, q, m, n in itertools.product(range(1, 7), repeat=4)) and \
     all(insum(a, b, F(1, 40)) for a in cs for b in cs)
line("K23", ok, "literal sum: numerator pn+qm >= 2, so (1,b) is always missing; (1,40) belongs to the sum of all 81 sample pairs")

# K24: literally, the product misses the pair constructed in answer.md
def missing(a, b):
    K = 2
    while mem(a, F(K)) or mem(b, F(K)): K += 1
    Kf = factorial(K)
    good = lambda u: inprod(a, b, u) and not (mem(a, F(1)) and mem(b, u)) and not (mem(b, F(1)) and mem(a, u))
    B = 1
    while True:                     # first prime b for which some a = 1 mod K! has a/b in the good interval
        B = sp.nextprime(B); i = 1
        while inprod(a, b, F(i, B)):
            if good(F(i, B)): return i, int(B), K
            i += Kf
divs = lambda x: [d for d in range(1, x + 1) if x % d == 0]
ok = True
for a, b in itertools.product(cs, cs):
    u, v, K = missing(a, b)
    ok &= sp.isprime(v) and inprod(a, b, F(u, v)) and not any(mem(a, F(d, e)) and mem(b, F(u // d, v // e)) for d in divs(u) for e in divs(v))
line("K24", ok, "literal product: the constructed missing pair (a,b), b prime, a=1 mod K!, confirmed by all factorisations, 81 pairs")

# K25: the checker is not too generous
def refused(f):
    try: f(); return False
    except Err: return True
rev = 0; nonzero = [s for s in steps if s[4] == 1 and not kernel.zero(S_(s[2]) - S_(s[1]))]
for f, a, b, cert, _ in nonzero: rev += refused(lambda: Ctx(f)._arith(b, a, cert))
x, y = fresh("x"), fresh("y"); A, B = sym("A"), sym("B")
neg = [lambda: Ctx([IN(A, x)]).down(A, y, x),                                  # nothing smaller known
       lambda: Ctx([IN(A, x), LT(x, y)]).down(A, y, x),                       # upwards
       lambda: Ctx([IN(A, x), IN(B, y)]).intro(Sum(A, B), x + 2*y, x, y),     # wrong sum
       lambda: Ctx([IN(A, x)]).up(Diff(A, B), x),                             # not known to be normal
       lambda: Ctx([IN(A, x)]).intro(Sum(A, B), x, x - y, y),                 # x-y not positive
       lambda: Ctx([LT(x, y)]).lt(y, x, (1, LT(x, y))),
       lambda: Ctx([LT(x, y)]).lt(x, y, (-1, LT(x, y))),
       lambda: subset("wrong", [], sym("M"), E, lambda c, z: None)]
kernel.PROVED.discard("lemma A"); neg.append(lambda: Ctx().lemA(A, x))        # lemma not yet proved
line("K25", rev == len(nonzero) and all(map(refused, neg)), f"controls: {rev} of {len(nonzero)} strict steps refused when reversed; {len(neg)} wrong steps refused")

# K26: without condition 3 the unit law and the difference fail: M = {r <= 1}
line("K26", all(not (F(a, b) <= 1 and F(b, a) < 1) for a in range(1, 40) for b in range(1, 40)),
     "condition 3 is needed: for {r<=1} the pair (1,1) is no product of a member and a member of E")
sys.exit(bool(bad))
