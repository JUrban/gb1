"""Page 11.  a, b: magnitudes alpha, beta (positive rationals on a grid larger than the degree, which proves the identity)."""
from common import *
import sys, itertools
from logic import follows

def rep(n, v):                       # n-fold by recursion: 1v = v, n'v = nv + v ; v a vector (free commutative semigroup)
    r = v
    for _ in range(n - 1): r = tuple(x + y for x, y in zip(r, v))
    return r
def vadd(u, v): return tuple(x + y for x, y in zip(u, v))
V = [(1, 0, 2), (0, 1, 0), (3, 1, 1)]
N6 = range(1, 7)
def idt(e, names):
    n, ok = mutants(e, names)
    return grid(e, names), f"identity on the full grid 1..5; {len(ok)} of {n} one-letter changes also hold"

def L01():
    ok = all(vadd(rep(p, v), rep(q, v)) == rep(p+q, v) for p in N6 for q in N6 for v in V)
    g, t = idt("p*a+q*a==(p+q)*a", "pqa"); return ok and g, "repeated addition p,q<=6; " + t
def L02():
    ok = all(rep(p, vadd(u, v)) == vadd(rep(p, u), rep(p, v)) for p in N6 for u in V for v in V)
    g, t = idt("p*(a+b)==p*a+p*b", "pab"); return ok and g, "repeated addition p<=6; " + t
def L03():
    ok = all(rep(p, rep(q, v)) == rep(p*q, v) for p in N6 for q in N6 for v in V)
    g, t = idt("p*(q*a)==(p*q)*a", "pqa"); return ok and g, "repeated addition p,q<=6; " + t
def L04():
    ok = all(rep(p*q, v) == rep(q, rep(p, v)) for p in N6 for q in N6 for v in V)
    g, t = idt("(p*q)*a==q*(p*a)", "pqa"); return ok and g, "repeated addition p,q<=6; " + t
def L05(): return idt("p*(a/n)==(p*a)/n", "pna")
def L06(): return idt("n*(a/n)==a", "na")
def L07():
    g = grid("n*(p*(a/n))==p*(n*(a/n)) and p*(n*(a/n))==p*a", "pna") and grid("(n*a==n*b)==(a==b)", "nab")
    return g, "n(p.a/n)=p(n.a/n)=pa by 3) and the reason; equal n-folds only from equal magnitudes"

# --- induction: a structure with a non-standard number, where the recursion equations hold
def padd(f, g):
    n = max(len(f), len(g)); f = f + (0,)*(n-len(f)); g = g + (0,)*(n-len(g))
    r = [x + y for x, y in zip(f, g)]
    while r and r[-1] == 0: r.pop()
    return tuple(r)
def pscale(k, f): return tuple(F(k)*x for x in f)
def pos(f): return bool(f) and f[-1] > 0
POLY = [(F(1),), (F(2),), (F(0), F(1)), (F(-3), F(1)), (F(1), F(0), F(2))]     # magnitudes: polynomials in T, leading coefficient > 0
def act(x, f):                       # number x=(i,k): T^(deg+i) + k f for i>0 ; k f for i=0
    i, k = x
    if i == 0: return pscale(k, f)
    d = len(f) - 1 + i
    return padd((F(0),)*d + (F(1),), pscale(k, f))
def nadd(x, y): return (x[0]+y[0], x[1]+y[1])
def L08():
    nums = [(0, k) for k in range(1, 5)] + [(i, k) for i in (1, 2) for k in range(-3, 4)]
    one = (0, 1)
    rec = all(act(one, f) == f and all(act(nadd(x, one), f) == padd(act(x, f), f) and pos(act(x, f)) for x in nums) for f in POLY)
    recadd = all(nadd(x, nadd(y, one)) == nadd(nadd(x, y), one) for x in nums for y in nums)
    e1 = all(act(nadd(x, y), f) == padd(act(x, f), act(y, f)) for x in nums for y in nums for f in POLY)
    e2 = all(act(x, padd(f, g)) == padd(act(x, f), act(x, g)) for x in nums for f in POLY for g in POLY)
    assert rec and recadd
    # claim: only 3) needs induction, i.e. 1) and 2) hold wherever the recursion equations hold
    return e1 and e2, f"non-standard number, recursion equations hold; 1) holds: {e1}, 2) holds: {e2}"
def L09():
    # numbers: 1,2,3.. and positive Z-polynomials in X ; x.a = phi(x)*a, phi additive, X^2 -> T^3
    def phi(x): return tuple(F(c) for c in ((x + (0,)*3)[:2] + (0,) + (x + (0,)*3)[2:]))
    def strip(f):
        f = list(f)
        while f and f[-1] == 0: f.pop()
        return tuple(f)
    def mul(f, g):
        r = [F(0)]*(len(f)+len(g))
        for i, x in enumerate(f):
            for j, y in enumerate(g): r[i+j] += x*y
        return strip(r)
    nums = [(1,), (2,), (3,), (0, 1), (-2, 1), (5, 2), (0, 0, 1), (1, -1, 1)]
    A = lambda x, f: mul(strip(phi(x)), f)
    e0 = all(A((1,), f) == f and pos(A(x, f)) for x in nums for f in POLY)
    e1 = all(A(padd(x, y), f) == padd(A(x, f), A(y, f)) for x in nums for y in nums for f in POLY)
    e2 = all(A(x, padd(f, g)) == padd(A(x, f), A(x, g)) for x in nums for f in POLY for g in POLY)
    rm = all(mul(x, padd(y, (1,))) == padd(mul(x, y), x) for x in nums for y in nums)
    e3 = all(A(x, A(y, f)) == A(mul(x, y), f) for x in nums for y in nums for f in POLY)
    return e0 and e1 and e2 and rm and not e3, f"structure with 1), 2) and recursion for the product: 3) holds there: {e3}; so 3) does need induction"
def L10(): return idt("a/n+b/n==(a+b)/n", "nab")
def L11(): return idt("a/(m*n)==(a/m)/n", "mna")
def L12():
    e = "(p*(a/m)==q*(a/n))==(n*p==m*q)"; n, ok = mutants("(p*(a/m)==q*(a/n))==(n*p==m*q)", "pqmna", (1, 2, 3))
    return grid(e, "pqmna", (1, 2, 3, 4)) and grid("p*(a/m)-q*(a/n)==a*(n*p-m*q)/(m*n)", "pqmna", (1, 2, 3)), f"difference = a(np-mq)/(mn), identity on the grid; {len(ok)} of {n} one-letter changes hold"
def L13():
    e = "(p*(a/m)<q*(a/n))==(n*p<m*q)"; n, ok = mutants(e, "pqmna", (1, 2, 3))
    return grid(e, "pqmna", (1, 2, 3, 4)), f"same difference, sign; {len(ok)} of {n} one-letter changes hold"
def L14():
    tri = lambda a, b, c: [f"{a} | {b} | {c}", f"~({a} & {b})", f"~({a} & {c})", f"~({b} & {c})"]
    P = tri("e", "l", "g") + tri("E", "L", "G")
    back = follows(P + ["e -> E", "l -> L", "g -> G"], "(E -> e) & (L -> l)")
    forth = follows(P + ["E -> e", "L -> l", "G -> g"], "(e -> E) & (l -> L)")
    alone = follows(P + ["e -> E"], "E -> e")
    return bool(back and forth), f"one half of 7) and 8) with trichotomy gives the other (either half serves); the half of 7) alone would do: {bool(alone)}"
