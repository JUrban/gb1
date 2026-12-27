"""Checks for R026 (remark on induction) and R030 (sum and product of measures).
Run from the top of the folder: /project/rocm-venv/bin/python -I -B checks/run_all.py"""
from fractions import Fraction as F
from itertools import product
from math import comb, perm

# ---------------------------------------------------------------- equational derivations
# Terms: numbers (sort N) and magnitudes (sort M). A step is right if ONE subterm is replaced by means of
# the named law (either direction). Every step names its law; nothing else is accepted.


class T:
    def __init__(s, op, sort, args=()): s.op, s.sort, s.args = op, sort, tuple(args)
    def __eq__(s, o): return (s.op, s.sort, s.args) == (o.op, o.sort, o.args)
    def __hash__(s): return hash((s.op, s.sort, s.args))
    def __add__(s, o):
        assert s.sort == o.sort
        return T("+", s.sort, (s, o))
    def __mul__(s, o):                       # number*number or number*magnitude
        assert s.sort == "N"
        return T("*", o.sort, (s, o))
    def __truediv__(s, o):
        assert s.sort == "M" and o.sort == "N"
        return T("/", "M", (s, o))


ENV = {v: T(v, "N") for v in "pqmnk"} | {v: T(v, "M") for v in "abc"} | {"I": T("1", "N")}
def term(s): return eval(s, {"__builtins__": {}}, ENV)


def match(pat, t, sub, ground):
    if pat.sort != t.sort: return None
    if not pat.args:
        if ground or pat.op == "1": return sub if pat == t else None
        if pat.op in sub: return sub if sub[pat.op] == t else None
        return {**sub, pat.op: t}
    if pat.op != t.op: return None
    for x, y in zip(pat.args, t.args):
        sub = match(x, y, sub, ground)
        if sub is None: return None
    return sub


def step_ok(s, t, l, r, ground):
    """s and t differ by one use of l = r"""
    for u, v in ((l, r), (r, l)):
        sub = match(u, s, {}, ground)
        if sub is not None and match(v, t, sub, ground) is not None: return True
    if s.op == t.op and s.sort == t.sort and len(s.args) == len(t.args):
        d = [i for i in range(len(s.args)) if s.args[i] != t.args[i]]
        return len(d) == 1 and step_ok(s.args[d[0]], t.args[d[0]], l, r, ground)
    return False


LAW = {
    "ass": ("(a+b)+c", "a+(b+c)"), "com": ("a+b", "b+a"),                # magnitudes, axiom 2)
    "one": ("I*a", "a"), "suc": ("(p+I)*a", "p*a+a"),                    # multiples by recursion
    "add'": ("p+(q+I)", "(p+q)+I"), "mul1": ("p*I", "p"), "mul'": ("p*(q+I)", "p*q+p"),
    "ncom": ("p*q", "q*p"),                                              # arithmetic, page 7
    "part": ("n*(a/n)", "a"),                                            # definition of the part
    "1": ("p*a+q*a", "(p+q)*a"), "2": ("p*(a+b)", "p*a+p*b"),
    "3a": ("p*(q*a)", "(p*q)*a"), "3x": ("p*(q*a)", "q*(p*a)"),
    "4": ("p*(a/n)", "(p*a)/n"), "6": ("a/(m*n)", "(a/m)/n"),
}


def chain(start, steps, hyp=None):
    """steps: (law, next term); law IH = the hypothesis hyp, whose letters are fixed"""
    cur = term(start)
    for law, nxt in steps:
        l, r = hyp if law == "IH" else LAW[law]
        nx = term(nxt)
        if not step_ok(cur, nx, term(l), term(r), law == "IH"): return False
        cur = nx
    return True


def k_induction():
    ok = [
        chain("p*a+I*a", [("one", "p*a+a"), ("suc", "(p+I)*a")]),
        chain("p*a+(q+I)*a", [("suc", "p*a+(q*a+a)"), ("ass", "(p*a+q*a)+a"), ("IH", "(p+q)*a+a"),
                              ("suc", "((p+q)+I)*a"), ("add'", "(p+(q+I))*a")], LAW["1"]),
        chain("I*(a+b)", [("one", "a+b"), ("one", "I*a+b"), ("one", "I*a+I*b")]),
        chain("(p+I)*(a+b)", [("suc", "p*(a+b)+(a+b)"), ("IH", "(p*a+p*b)+(a+b)"), ("ass", "p*a+(p*b+(a+b))"),
                              ("ass", "p*a+((p*b+a)+b)"), ("com", "p*a+((a+p*b)+b)"), ("ass", "p*a+(a+(p*b+b))"),
                              ("ass", "(p*a+a)+(p*b+b)"), ("suc", "(p+I)*a+(p*b+b)"),
                              ("suc", "(p+I)*a+(p+I)*b")], LAW["2"]),
        chain("p*(I*a)", [("one", "p*a"), ("mul1", "(p*I)*a")]),
        chain("p*((q+I)*a)", [("suc", "p*(q*a+a)"), ("2", "p*(q*a)+p*a"), ("IH", "(p*q)*a+p*a"),
                              ("1", "(p*q+p)*a"), ("mul'", "(p*(q+I))*a")], LAW["3a"]),
        chain("I*(q*a)", [("one", "q*a"), ("one", "q*(I*a)")]),
        chain("(p+I)*(q*a)", [("suc", "p*(q*a)+q*a"), ("IH", "q*(p*a)+q*a"), ("2", "q*(p*a+a)"),
                              ("suc", "q*((p+I)*a)")], LAW["3x"]),
    ]
    # the checker must refuse a wrong step
    bad = [chain("p*(q*a)", [("3a", "(q*p)*a")]), chain("p*a+q*a", [("suc", "(p+q)*a")]),
           chain("(p+I)*(q*a)", [("IH", "q*((p+I)*a)")], LAW["3x"])]
    return all(ok) and not any(bad), f"{sum(ok)} of {len(ok)} base cases and induction steps derived; {len(bad)} wrong steps refused"


def k_parts():
    ok = [
        chain("n*(p*(a/n))", [("3x", "p*(n*(a/n))"), ("part", "p*a")]), chain("n*((p*a)/n)", [("part", "p*a")]),
        chain("n*(a/n+b/n)", [("2", "n*(a/n)+n*(b/n)"), ("part", "a+n*(b/n)"), ("part", "a+b")]),
        chain("(m*n)*((a/m)/n)", [("3a", "m*(n*((a/m)/n))"), ("part", "m*(a/m)"), ("part", "a")]),
        chain("(m*n)*(p*(a/m))", [("3x", "p*((m*n)*(a/m))"), ("ncom", "p*((n*m)*(a/m))"), ("3a", "p*(n*(m*(a/m)))"),
                                  ("part", "p*(n*a)"), ("3a", "(p*n)*a"), ("ncom", "(n*p)*a")]),
        chain("(m*n)*(q*(a/n))", [("3x", "q*((m*n)*(a/n))"), ("3a", "q*(m*(n*(a/n)))"), ("part", "q*(m*a)"),
                                  ("3a", "(q*m)*a"), ("ncom", "(m*q)*a")]),
    ]
    return all(ok), f"4)-8) from 1)-3): {sum(ok)} of {len(ok)} chains, no induction in them"


def k_measure_identities():
    ok = [
        chain("(p*n)*(a/(m*n))", [("6", "(p*n)*((a/m)/n)"), ("3a", "p*(n*((a/m)/n))"), ("part", "p*(a/m)")]),
        chain("(p*n+q*m)*(a/(m*n))", [("1", "(p*n)*(a/(m*n))+(q*m)*(a/(m*n))"), ("6", "(p*n)*((a/m)/n)+(q*m)*(a/(m*n))"),
              ("3a", "p*(n*((a/m)/n))+(q*m)*(a/(m*n))"), ("part", "p*(a/m)+(q*m)*(a/(m*n))"),
              ("ncom", "p*(a/m)+(q*m)*(a/(n*m))"), ("6", "p*(a/m)+(q*m)*((a/n)/m)"),
              ("3a", "p*(a/m)+q*(m*((a/n)/m))"), ("part", "p*(a/m)+q*(a/n)")]),
        chain("(p*q)*(a/(m*n))", [("ncom", "(q*p)*(a/(m*n))"), ("3a", "q*(p*(a/(m*n)))"), ("6", "q*(p*((a/m)/n))"),
              ("4", "q*((p*(a/m))/n)")]),
    ]
    return all(ok), f"{sum(ok)} of {len(ok)}: sum pair and product pair name the magnitudes meant"


# ---------------------------------------------------------------- models: positive polynomials over Q in t
def strip(f):
    f = list(f)
    while f and f[-1] == 0: f.pop()
    return tuple(f)
def padd(f, g):
    n = max(len(f), len(g))
    return strip([(f[i] if i < len(f) else 0) + (g[i] if i < len(g) else 0) for i in range(n)])
def pmul(f, g):
    r = [0]*(len(f)+len(g))
    for i, x in enumerate(f):
        for j, y in enumerate(g): r[i+j] += x*y
    return strip(r)
def ppos(f): return bool(f) and f[-1] > 0
POL = [strip(c) for c in product((F(-1), F(0), F(1, 2), F(2)), repeat=3)]
POL = [c for c in POL if ppos(c)]
# numbers (i,k): i=0,k>=1 the ordinary ones, i>=1 any integer k; next number (i,k+1)
NUM = [(0, k) for k in (1, 2, 3)] + [(i, k) for i in (1, 2) for k in (-3, 0, 2)]


def recursion_model(big):
    act = lambda x, a: padd(big(x[0], a) if x[0] else (), pmul((x[1],), a) if x[1] else ())
    ad = lambda x, y: (x[0]+y[0], x[1]+y[1])
    rec = all(act((0, 1), a) == a for a in POL) and all(
        act(ad(x, (0, 1)), a) == padd(act(x, a), a) and ppos(act(x, a)) for x in NUM for a in POL)
    e1 = all(act(ad(x, y), a) == padd(act(x, a), act(y, a)) for x in NUM for y in NUM for a in POL)
    e2 = all(act(x, padd(a, b)) == padd(act(x, a), act(x, b)) for x in NUM for a in POL for b in POL)
    return rec, e1, e2


def k_strict_1():
    r = recursion_model(lambda i, a: (0,)*i + a)                          # omega*i |-> t^i
    return r == (True, False, True), "recursion equations hold {}, 1) {}, 2) {}".format(*r)
def k_strict_2():
    r = recursion_model(lambda i, a: pmul((i,), (0,)*(1 + len(a) % 2) + a))   # t or t^2 after the parity of the degree
    return r == (True, True, False), "recursion equations hold {}, 1) {}, 2) {}".format(*r)


def k_3a_open():
    """numbers: positive polynomials over Z, commutative; T^n acts as t^n for n<2 and as t^(n+1) for n>=2"""
    phi = lambda x: strip(tuple(x[:2]) + (0,)*(len(x) > 2) + tuple(x[2:]))
    act = lambda x, a: pmul(phi(x), a)
    N = [strip(c) for c in product((-1, 0, 1, 2), repeat=3)]; N = [c for c in N if ppos(c)]
    P = POL[::3]
    e0 = all(ppos(act(x, a)) and act((1,), a) == a for x in N for a in P)
    e1 = all(act(padd(x, y), a) == padd(act(x, a), act(y, a)) for x in N for y in N for a in P)
    e2 = all(act(x, padd(a, b)) == padd(act(x, a), act(x, b)) for x in N for a in P for b in P)
    com = all(pmul(x, y) == pmul(y, x) for x in N for y in N)
    X = (0, 1); a = (F(1),)
    l, r = act(X, act(X, a)), act(pmul(X, X), a)
    return e0 and e1 and e2 and com and l != r, f"1) {e1}, 2) {e2}, pq=qp {com}; p(qa) of degree {len(l)-1}, (pq)a of degree {len(r)-1}"


# ---------------------------------------------------------------- Weyl algebra: yx = xy+1; element {(i,j): c} for c x^i y^j
def wadd(f, g):
    r = dict(f)
    for k, c in g.items(): r[k] = r.get(k, 0) + c
    return {k: c for k, c in r.items() if c}
def wmul(f, g):
    r = {}
    for (i, j), c in f.items():
        for (k, l), d in g.items():
            for s in range(min(j, k)+1):                                   # y^j x^k = sum C(j,s) k!/(k-s)! x^(k-s) y^(j-s)
                e = (i+k-s, j+l-s); r[e] = r.get(e, 0) + c*d*comb(j, s)*perm(k, s)
    return {k: c for k, c in r.items() if c}
def lead(f): return max(f, key=lambda e: (e[1], e[0]))
def wpos(f): return bool(f) and f[lead(f)] > 0


def k_3b_open():
    one = {(0, 0): 1}; mon = [(0, 0), (1, 0), (0, 1), (1, 1)]
    N = [{m: c for m, c in zip(mon, cs) if c} for cs in product((-1, 0, 1, 2), repeat=4)]
    N = [f for f in N if wpos(f)]
    S = N[::9] + [{(1, 0): 1}, {(0, 1): 1}]
    M = [{m: F(c, 2) for m, c in f.items()} for f in N[::17]]
    disc = all(f == one or wpos(wadd(f, {(0, 0): -1})) for f in N)         # every number but 1 has a predecessor
    order = all(wpos(wmul(f, g)) and lead(wmul(f, g)) == (lead(f)[0]+lead(g)[0], lead(f)[1]+lead(g)[1]) for f in S for g in S)
    e1 = all(wmul(wadd(p, q), a) == wadd(wmul(p, a), wmul(q, a)) for p in S for q in S for a in M)
    e2 = all(wmul(p, wadd(a, b)) == wadd(wmul(p, a), wmul(p, b)) for p in S for a in M for b in M)
    e3 = all(wmul(p, wmul(q, a)) == wmul(wmul(p, q), a) for p in S for q in S for a in M)
    same = all((wmul(p, wmul(q, a)) == wmul(q, wmul(p, a))) == (wmul(p, q) == wmul(q, p)) for p in S for q in S for a in M)
    x, y = {(1, 0): 1}, {(0, 1): 1}
    fails = wmul(y, x) == wadd(wmul(x, y), one) and wmul(y, wmul(x, one)) != wmul(x, wmul(y, one))
    return all((disc, order, e1, e2, e3, same, fails)), f"1) {e1}, 2) {e2}, p(qa)=(pq)a {e3}; p(qa)=q(pa) fails {fails}, exactly where pq=qp fails {same}"


def k_figures():
    """p.a = the figure p with every stroke replaced by a (page 57)"""
    mult = lambda p, w: "".join(w for _ in range(p))
    R = range(1, 8); free = swap = True; differ = 0
    for p, q in product(R, R):
        free &= mult(p, "a") + mult(q, "a") == mult(p+q, "a")
        free &= mult(p, mult(q, "ab")) == mult(len(mult(p, "1"*q)), "ab")
    for p in R:
        w = list(mult(p, "ab")); target = list(mult(p, "a") + mult(p, "b")); differ += w != target; n = 0
        while w != target:                                                  # exchange neighbours b a -> a b
            i = next(i for i in range(len(w)-1) if w[i:i+2] == ["b", "a"]); w[i:i+2] = ["a", "b"]; n += 1
        swap &= n == p*(p-1)//2
    return free and swap and differ == 6, f"1) and p(qa)=(pq)a same figure for p,q<=7; 2) another figure for {differ} of 7 p, joined by p(p-1)/2 exchanges"


# ---------------------------------------------------------------- magnitudes u+v*sqrt2 > 0, exact
class Q2:
    def __init__(s, u, v=0): s.u, s.v = F(u), F(v)
    def __add__(s, o): return Q2(s.u+o.u, s.v+o.v)
    def __sub__(s, o): return Q2(s.u-o.u, s.v-o.v)
    def x(s, r): return Q2(s.u*r, s.v*r)
    def pos(s):
        if s.u >= 0 and s.v >= 0: return s.u > 0 or s.v > 0
        if s.u <= 0 and s.v <= 0: return False
        return (s.u*s.u > 2*s.v*s.v) == (s.u > 0)
    def __lt__(s, o): return (o-s).pos()
    def fl(s): return float(s.u) + float(s.v)*2**.5


MAG = [Q2(1), Q2(F(3, 5)), Q2(0, 1), Q2(-1, 1), Q2(2, F(-1, 2))]
UNIT = [Q2(1), Q2(0, 1), Q2(F(5, 3), -1)]
def inset(p, m, a, b): return a.x(p) < b.x(m)                               # p*a/m < b


def between(lo, hi, unit):
    """(k,n) with lo < k*unit/n < hi; lo None means no lower condition"""
    for n in range(1, 4000):
        k = 1 if lo is None else max(1, int(lo.fl()*n/unit.fl()))
        for kk in (k, k+1):
            z = unit.x(F(kk, n))
            if (lo is None or lo < z) and z < hi: return kk, n


def k_sum():
    n1 = n2 = 0
    for al, be, ga in product(UNIT, MAG, MAG):
        tot = be + ga
        for a, b in product(range(1, 11), repeat=2):                        # every pair below the sum splits
            s = al.x(F(a, b))
            if s < tot:
                k = between(s-ga if ga < s else None, be if be < s else s, al)
                if k is None: return False, "no split found"
                (p, m), (q, n) = k, (a*k[1]-k[0]*b, b*k[1])
                if not (q > 0 and inset(p, m, al, be) and inset(q, n, al, ga) and (p*n+q*m)*b == a*m*n): return False, "wrong split"
                n1 += 1
        for p, m, q, n in product(range(1, 6), repeat=4):
            if inset(p, m, al, be) and inset(q, n, al, ga):
                if not inset(p*n+q*m, m*n, al, tot): return False, "sum pair outside"
                n2 += 1
    return True, f"{n1} pairs below b+c split by the construction of the proof, {n2} sum pairs lie below b+c"


def k_product():
    n1 = n2 = 0
    for al, be, et in product(UNIT, MAG, MAG):                              # N = {(q,n): q*be/n < et}
        for a, b in product(range(1, 11), repeat=2):
            s = al.x(F(a, b))
            if s < et:
                k = between(s, et, be)
                if k is None: return False, "no factor found"
                q, n = k; p, m = a*n, b*q
                if not (inset(p, m, al, be) and inset(q, n, be, et) and p*q*b == a*m*n): return False, "wrong factors"
                n1 += 1
        for p, m, q, n in product(range(1, 6), repeat=4):
            if inset(p, m, al, be) and inset(q, n, be, et):
                if not inset(p*q, m*n, al, et): return False, "product pair outside"
                n2 += 1
    return True, f"{n1} pairs below eta factored by the construction of the proof, {n2} product pairs lie below eta"


CHECKS = [k_induction, k_parts, k_strict_1, k_strict_2, k_3a_open, k_3b_open, k_figures,
          k_measure_identities, k_sum, k_product]
if __name__ == "__main__":
    good = 0
    for i, f in enumerate(CHECKS, 1):
        try: ok, msg = f()
        except Exception as e: ok, msg = False, f"{type(e).__name__}: {e}"
        good += bool(ok); print(f"K{i:02d} {'PASS' if ok else 'FAIL'} {f.__name__[2:]}: {msg}")
    print(f"{good} of {len(CHECKS)} checks pass")
