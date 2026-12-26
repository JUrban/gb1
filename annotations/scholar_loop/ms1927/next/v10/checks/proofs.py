"""The proofs of answer.md, step by step, for ARBITRARY normal sets M, N, K.  Every line is checked by kernel.py."""
from kernel import *
M, N, K, X, Y = map(sym, "MNKXY")
OUT = []                                   # (key, what, error or None)
def part(key, what):
    def deco(f):
        try: f(); OUT.append((key, what, None))
        except Err as e: OUT.append((key, what, str(e)[:150]))
    return deco

def sep(c, S, a, b):
    """a in S, b not in S  =>  a < b"""
    return c.have(LT(a, b), lambda q: q.split(LT(a, b), lambda y: None, lambda n: (n.down(S, b, a), n.absurd())))
def mid(c, a, b):
    c.lt(a, (a + b) / 2, (sp.Rational(1, 2), LT(a, b))); c.lt((a + b) / 2, b, (sp.Rational(1, 2), LT(a, b))); return (a + b) / 2

@part("K01", "lemma A: M normal, d>0: some r in M with r+d not in M (induction, conditions 1, 2, 4)")
def _():
    d = fresh("d"); f = lambda t: NI(M, t + d)
    def no(c):
        r = c.some(M); x = c.out(M); u, v = c.frac(x); a, b = c.frac(d)
        P = lambda k: IN(M, r + k * d)
        c.induct(P, (u + 1) * (b + 1), lambda q: None, lambda q, k: q.inst(M, f, r + k * d))
        # d = (a+1)/(b+1), x = (u+1)/(v+1), k = (u+1)(b+1):  k d = (u+1)(a+1) >= x
        k = (u + 1) * (b + 1); e1 = EQ(x, (u + 1) / (v + 1)); e2 = EQ(d, (a + 1) / (b + 1))
        c.lt(x, r + k * d, (1, e1), (-k, e2)); c.down(M, x, r + k * d); c.absurd()
    theorem("lemma A", [], EX(lambda w: [IN(M, w), NI(M, w + d)]),
            lambda c: c.split_some(M, f, lambda q, t: q.witness(t), no))

@part("K02", "lemma B: M normal, t>1: some r in M with t*r not in M")
def _():
    t = fresh("t"); g = LT(1, t)
    def pf(c):
        r0 = c.some(M); d = (t - 1) * r0; c.lt(0, d, (r0, g)); r = c.lemA(M, d)
        def small(q):                      # r < r0: r0 is the witness
            q.have(NI(M, t * r0), lambda h: h.split(IN(M, t * r0),
                lambda y: (y.lt(0, r + d, (1, LT(0, d))), y.lt(r + d, t * r0, (1, LT(r, r0))), y.down(M, r + d, t * r0), y.absurd()), lambda n: None))
            q.witness(r0)
        def large(q):                      # r0 <= r
            q.have(NI(M, t * r), lambda h: h.split(IN(M, t * r),
                lambda y: (y.lt(0, r + d, (1, LT(0, d))), y.le(r + d, t * r, (1, g, LE(r0, r))), y.down(M, r + d, t * r), y.absurd()), lambda n: None))
            q.witness(r)
        c.split(LT(r, r0), small, large)
    theorem("lemma B", [g], EX(lambda w: [IN(M, w), NI(M, t * w)]), pf)

@part("K03", "M+N, equal pairs as one, is a normal set (4 conditions)")
def _():
    S = Sum(M, N)
    def some(c): r = c.some(M); s = c.some(N); c.intro(S, r + s, r, s); c.witness(r + s)
    def out(c):
        a = c.out(M); b = c.out(N)
        def y(q): r, s = q.elim(S, a + b); q.absurd((1, sep(q, M, r, a)), (1, sep(q, N, s, b)), (1, EQ(a + b, r + s)))
        c.have(NI(S, a + b), lambda h: h.split(IN(S, a + b), y, lambda n: None)); c.witness(a + b)
    def up(c, y):
        r, s = c.elim(S, y); r2 = c.up(M, r); c.intro(S, r2 + s, r2, s)
        c.lt(y, r2 + s, (1, EQ(y, r + s)), (1, LT(r, r2))); c.witness(r2 + s)
    def down(c, z, y):
        r, s = c.elim(S, y); r2, s2 = r * z / y, s * z / y; g = LT(z, y)
        c.lt(r2, r, (r / y, g)); c.lt(s2, s, (s / y, g)); c.down(M, r2, r); c.down(N, s2, s)
        c.eq(z, r2 + s2, (z / y, EQ(y, r + s))); c.intro(S, z, r2, s2)
    normality("sum", S, [], some, out, up, down)

@part("K04", "M.N, equal pairs as one, is a normal set (4 conditions)")
def _():
    S = Prod(M, N)
    def some(c): r = c.some(M); s = c.some(N); c.intro(S, r * s, r, s); c.witness(r * s)
    def out(c):
        a = c.out(M); b = c.out(N)
        def y(q):
            r, s = q.elim(S, a * b)      # ab = rs, r<a, s<b:  0 = (a-r)b + r(b-s) + (rs-ab)
            q.absurd((b, sep(q, M, r, a)), (r, sep(q, N, s, b)), (1, EQ(a * b, r * s)))
        c.have(NI(S, a * b), lambda h: h.split(IN(S, a * b), y, lambda n: None)); c.witness(a * b)
    def up(c, y):
        r, s = c.elim(S, y); r2 = c.up(M, r); c.intro(S, r2 * s, r2, s)
        c.lt(y, r2 * s, (1, EQ(y, r * s)), (s, LT(r, r2))); c.witness(r2 * s)
    def down(c, z, y):
        r, s = c.elim(S, y); r2 = r * z / y; c.lt(r2, r, (r / y, LT(z, y))); c.down(M, r2, r)
        c.eq(z, r2 * s, (z / y, EQ(y, r * s))); c.intro(S, z, r2, s)
    normality("prod", S, [], some, out, up, down)

al, be, ga, et = (fresh(n, "mag") for n in ("alpha", "beta", "gamma", "eta"))
@part("K05", "for magnitudes alpha, beta the set {r: r.alpha<beta} is normal (uses 6a, not named on the page)")
def _():
    S = Meas(al, be)
    def some(c):
        n = c.arch(al, be); c.lt(al / n, be, (1 / n, LT(al, n * be))); c.intro(S, 1 / n); c.witness(1 / n)
    def out(c):
        n = c.arch(be, al)
        c.have(NI(S, n), lambda h: h.split(IN(S, n), lambda y: (y.elim(S, n), y.absurd((1, LT(n * al, be)), (1, LT(be, n * al)))), lambda q: None))
        c.witness(n)
    def up(c, y):
        c.elim(S, y); d = be - y * al; c.lt(0, d, (1, LT(y * al, be))); n = c.arch(al, d); w = y + 1 / n
        c.lt(w * al, be, (1 / n, LT(al, n * d))); c.intro(S, w); c.lt(y, w); c.witness(w)
    def down(c, z, y): c.elim(S, y); c.lt(z * al, be, (1, LT(y * al, be)), (al, LT(z, y))); c.intro(S, z)
    normality("meas", S, [], some, out, up, down)

@part("K06", "the measure of beta+gamma is the set M+N of r02-r03 (both inclusions)")
def _():
    A, B, S = Meas(al, be), Meas(al, ga), Meas(al, be + ga)
    def p1(c, z):
        r, s = c.elim(Sum(A, B), z); c.elim(A, r); c.elim(B, s)
        c.lt(z * al, be + ga, (1, LT(r * al, be)), (1, LT(s * al, ga)), (al, EQ(z, r + s))); c.intro(S, z)
    subset("sum in measure", [], Sum(A, B), S, p1)
    def p2(c, z):
        y = c.up(S, z); c.elim(S, y); d = y - z; c.lt(0, d, (1, LT(z, y))); r = c.lemA(A, d)
        c.have(LE(be, (r + d) * al), lambda h: h.split(LT((r + d) * al, be), lambda q: (q.lt(0, r + d, (1, LT(0, d))), q.intro(A, r + d), q.absurd()), lambda q: None))
        def small(q):
            s = z - r; q.lt(0, s, (1, LT(r, z)))
            q.lt(s * al, ga, (1, LT(y * al, be + ga)), (1, LE(be, (r + d) * al))); q.intro(B, s); q.intro(Sum(A, B), z, r, s)
        def large(q):
            q.down(A, z, r); s0 = q.some(B); s = s0 * z / (s0 + z); q.lt(s, s0); q.down(B, s, s0)
            t = z - s; q.lt(0, t, (z / (s0 + z), LT(0, z))); q.lt(t, z); q.down(A, t, z); q.intro(Sum(A, B), z, t, s)
        c.split(LT(r, z), small, large)
    subset("measure in sum", [], S, Sum(A, B), p2)

@part("K07", "eta with measure N in the unit beta has in the unit alpha the measure M.N of r05-r06")
def _():
    A, B, S = Meas(al, be), Meas(be, et), Meas(al, et)
    def p1(c, z):
        r, s = c.elim(Prod(A, B), z); c.elim(A, r); c.elim(B, s)
        c.lt(z * al, et, (s, LT(r * al, be)), (1, LT(s * be, et)), (al, EQ(z, r * s))); c.intro(S, z)
    subset("product in measure", [], Prod(A, B), S, p1)
    def p2(c, z):
        y = c.up(S, z); c.elim(S, y); t = y / z; c.lt(1, t, (1 / z, LT(z, y))); r = c.lemB(A, t)
        c.have(LE(be, t * r * al), lambda h: h.split(LT(t * r * al, be), lambda q: (q.intro(A, t * r), q.absurd()), lambda q: None))
        s = z / r; c.lt(s * be, et, (s, LE(be, t * r * al)), (1, LT(y * al, et))); c.intro(B, s); c.intro(Prod(A, B), z, r, s)
    subset("measure in product", [], S, Prod(A, B), p2)

@part("K08", "1) commutative and associative laws of sum and product")
def _():
    for O, op in ((Sum, lambda a, b: a + b), (Prod, lambda a, b: a * b)):
        def comm(c, z): r, s = c.elim(O(M, N), z); c.eq(z, op(s, r), (1, EQ(z, op(r, s)))); c.intro(O(N, M), z, s, r)
        subset("comm", [], O(M, N), O(N, M), comm)
        def ass(c, z):
            y, k = c.elim(O(O(M, N), K), z); r, s = c.elim(O(M, N), y); w = op(s, k); c.intro(O(N, K), w, s, k)
            cf = 1 if O is Sum else k
            c.eq(z, op(r, w), (1, EQ(z, op(y, k))), (cf, EQ(y, op(r, s)))); c.intro(O(M, O(N, K)), z, r, w)
        subset("ass", [], O(O(M, N), K), O(M, O(N, K)), ass)      # the converse follows with comm

@part("K09", "1) distributive law M(N+K)=MN+MK, both inclusions")
def _():
    L, R = Prod(M, Sum(N, K)), Sum(Prod(M, N), Prod(M, K))
    def p1(c, z):
        r, y = c.elim(L, z); s, k = c.elim(Sum(N, K), y); c.intro(Prod(M, N), r * s, r, s); c.intro(Prod(M, K), r * k, r, k)
        c.eq(z, r * s + r * k, (1, EQ(z, r * y)), (r, EQ(y, s + k))); c.intro(R, z, r * s, r * k)
    subset("dist 1", [], L, R, p1)
    def p2(c, z):
        a, b = c.elim(R, z); r, s = c.elim(Prod(M, N), a); q, k = c.elim(Prod(M, K), b)
        c.intro(Sum(N, K), s + k, s, k); e = [(1, EQ(z, a + b)), (1, EQ(a, r * s)), (1, EQ(b, q * k))]
        def one(h): h.intro(L, q * (s + k), q, s + k); h.lt(z, q * (s + k), *e, (s, LT(r, q))); h.down(L, z, q * (s + k))
        def two(h): h.intro(L, r * (s + k), r, s + k); h.le(z, r * (s + k), *e, (k, LE(q, r))); h.down(L, z, r * (s + k))
        c.split(LT(r, q), one, two)
    subset("dist 2", [], R, L, p2)

@part("K10", "2) M+N has a member outside M")
def _():
    def pf(c):
        s = c.some(N); r = c.lemA(M, s); c.intro(Sum(M, N), r + s, r, s); c.witness(r + s)
    theorem("two", [], EX(lambda w: [IN(Sum(M, N), w), NI(M, w)]), pf)

@part("K11", "of two normal sets one contains the other; beta<gamma gives a proper part")
def _():
    a = fresh("a")
    def pf(c, z): c.lt(z, a, (1, sep(c, N, z, a))); c.down(M, z, a)
    subset("comparable", [IN(M, a), NI(N, a)], N, M, pf)
    A, B, g = Meas(al, be), Meas(al, ga), LT(be, ga)      # beta<gamma: measure of beta a proper part of that of gamma
    subset("order 1", [g], A, B, lambda c, z: (c.elim(A, z), c.lt(z * al, ga, (1, LT(z * al, be)), (1, g)), c.intro(B, z)))
    def pp(c):
        d = ga - be; c.lt(0, d, (1, g)); n = c.arch(al, d); r = c.lemA(A, 1 / n); w = r + 1 / n; c.elim(A, r)
        c.lt(w * al, ga, (1, LT(r * al, be)), (1 / n, LT(al, n * d))); c.intro(B, w); c.witness(w)
    theorem("order 2", [g], EX(lambda w: [IN(B, w), NI(A, w)]), pp)

D = Diff(N, M); c0 = fresh("c"); H = [SUB(M, N), IN(N, c0), NI(M, c0)]
@part("K12", "3) M a proper part of N: X={x: some r not in M with r+x in N} is normal")
def _():
    def some(c):
        y = c.up(N, c0); x = y - c0; c.lt(0, x, (1, LT(c0, y))); c.intro(D, x, c0); c.witness(x)
    def out(c):
        b = c.out(N)
        def y(q): r = q.elim(D, b); q.lt(b, r + b); q.down(N, b, r + b); q.absurd()
        c.have(NI(D, b), lambda h: h.split(IN(D, b), y, lambda n: None)); c.witness(b)
    def up(c, y):
        r = c.elim(D, y); w = c.up(N, r + y); x = w - r; c.lt(y, x, (1, LT(r + y, w))); c.lt(0, x, (1, LT(r + y, w)))
        c.intro(D, x, r); c.witness(x)
    def down(c, z, y): r = c.elim(D, y); c.lt(r + z, r + y, (1, LT(z, y))); c.down(N, r + z, r + y); c.intro(D, z, r)
    normality("diff", D, H, some, out, up, down)

@part("K13", "3) and M+X=N (both inclusions)")
def _():
    def p1(c, z):
        s, x = c.elim(Sum(M, D), z); r = c.elim(D, x); g = sep(c, M, s, r)
        c.lt(z, r + x, (1, EQ(z, s + x)), (1, g)); c.down(N, z, r + x)
    subset("three 1", H, Sum(M, D), N, p1)
    def p2(c, z):
        def inM(q):
            x0 = q.some(D); x = x0 * z / (x0 + z); q.lt(x, x0); q.down(D, x, x0); t = z - x
            q.lt(0, t, (z / (x0 + z), LT(0, z))); q.lt(t, z); q.down(M, t, z); q.intro(Sum(M, D), z, t, x)
        def notM(q):
            y = q.up(N, z); d = y - z; q.lt(0, d, (1, LT(z, y))); r = q.lemA(M, d); x = z - r
            q.lt(0, x, (1, sep(q, M, r, z))); q.lt(0, r + d, (1, LT(0, d))); q.intro(D, x, r + d); q.intro(Sum(M, D), z, r, x)
        c.split(IN(M, z), inM, notM)
    subset("three 2", H, N, Sum(M, D), p2)

@part("K14", "3) M+X=N makes M a part of N (proper by 2)); M+X=N and N+Y=M exclude each other")
def _():
    def p(c, z): x = c.some(X); c.intro(Sum(M, X), z + x, z, x); c.bysub(Sum(M, X), N, z + x); c.lt(z, z + x); c.down(N, z, z + x)
    subset("order", [SUB(Sum(M, X), N)], M, N, p)
    def both(c):
        x = c.some(X); y = c.some(Y); r = c.lemA(M, x + y); c.intro(Sum(M, X), r + x, r, x); c.bysub(Sum(M, X), N, r + x)
        c.intro(Sum(N, Y), r + x + y, r + x, y); c.bysub(Sum(N, Y), M, r + x + y); c.absurd()
    theorem("not both", [SUB(Sum(M, X), N), SUB(Sum(N, Y), M)], LT(0, 0), both)

@part("K15", "the sets (a)={r<a} for rational a are normal; (a)+(b)=(a+b), (a).(b)=(ab)")
def _():
    a, b = fresh("a"), fresh("b"); A, B = Below(a), Below(b)
    def some(c): c.lt(a / 2, a); c.intro(A, a / 2); c.witness(a / 2)
    def out(c): c.have(NI(A, a), lambda h: h.split(IN(A, a), lambda y: (y.elim(A, a), y.absurd((1, LT(a, a)))), lambda n: None)); c.witness(a)
    def up(c, y): c.elim(A, y); w = mid(c, y, a); c.intro(A, w); c.witness(w)
    def down(c, z, y): c.elim(A, y); c.lt(z, a, (1, LT(z, y)), (1, LT(y, a))); c.intro(A, z)
    normality("below", A, [], some, out, up, down)
    def s1(c, z): r, s = c.elim(Sum(A, B), z); c.elim(A, r); c.elim(B, s); c.lt(z, a + b, (1, EQ(z, r + s)), (1, LT(r, a)), (1, LT(s, b))); c.intro(Below(a + b), z)
    subset("(a)+(b) 1", [], Sum(A, B), Below(a + b), s1)
    def s2(c, z):
        c.elim(Below(a + b), z); g = LT(z, a + b); r, s = a * z / (a + b), b * z / (a + b)
        c.lt(r, a, (a / (a + b), g)); c.lt(s, b, (b / (a + b), g)); c.intro(A, r); c.intro(B, s); c.intro(Sum(A, B), z, r, s)
    subset("(a)+(b) 2", [], Below(a + b), Sum(A, B), s2)
    def m1(c, z): r, s = c.elim(Prod(A, B), z); c.elim(A, r); c.elim(B, s); c.lt(z, a * b, (1, EQ(z, r * s)), (s, LT(r, a)), (a, LT(s, b))); c.intro(Below(a * b), z)
    subset("(a)(b) 1", [], Prod(A, B), Below(a * b), m1)
    def m2(c, z):
        c.elim(Below(a * b), z); y = mid(c, z, a * b); r = y / b; s = b * z / y
        c.lt(r, a, (1 / b, LT(y, a * b))); c.lt(s, b, (b / y, LT(z, y))); c.intro(A, r); c.intro(B, s); c.intro(Prod(A, B), z, r, s)
    subset("(a)(b) 2", [], Below(a * b), Prod(A, B), m2)

@part("K16", "4) M.E=M with E=(1) (both inclusions)")
def _():
    def p1(c, z): r, s = c.elim(Prod(M, E), z); c.elim(E, s); c.lt(z, r, (1, EQ(z, r * s)), (r, LT(s, 1))); c.down(M, z, r)
    subset("unit 1", [], Prod(M, E), M, p1)
    def p2(c, z): r = c.up(M, z); c.lt(z / r, 1, (1 / r, LT(z, r))); c.intro(E, z / r); c.intro(Prod(M, E), z, r, z / r)
    subset("unit 2", [], M, Prod(M, E), p2)

I = Inv(M)
@part("K17", "5) X={x: some t not in M with xt<1} is normal and M.X=E (both inclusions)")
def _():
    def some(c): t = c.out(M); x = 1 / (2 * t); c.lt(x * t, 1); c.intro(I, x, t); c.witness(x)
    def out(c):
        r = c.some(M); x = 1 / r
        def y(q): t = q.elim(I, x); q.absurd((1 / r, sep(q, M, r, t)), (1, LT(x * t, 1)))
        c.have(NI(I, x), lambda h: h.split(IN(I, x), y, lambda n: None)); c.witness(x)
    def up(c, y):
        t = c.elim(I, y); w = (y + 1 / t) / 2; h = sp.Rational(1, 2); g = LT(y * t, 1)
        c.lt(y, w, (1 / (2 * t), g)); c.lt(w * t, 1, (h, g)); c.intro(I, w, t); c.witness(w)
    def down(c, z, y): t = c.elim(I, y); c.lt(z * t, 1, (t, LT(z, y)), (1, LT(y * t, 1))); c.intro(I, z, t)
    normality("inv", I, [], some, out, up, down)
    def p1(c, z):
        r, x = c.elim(Prod(M, I), z); t = c.elim(I, x); c.lt(z, 1, (1, EQ(z, r * x)), (x, sep(c, M, r, t)), (1, LT(x * t, 1))); c.intro(E, z)
    subset("inverse 1", [], Prod(M, I), E, p1)
    def p2(c, z):
        y = c.up(E, z); c.elim(E, y); t = 1 / y; c.lt(1, t, (1 / y, LT(y, 1))); r = c.lemB(M, t); x = z / r
        c.lt(x * (t * r), 1, (1 / y, LT(z, y))); c.intro(I, x, t * r); c.intro(Prod(M, I), z, r, x)
    subset("inverse 2", [], E, Prod(M, I), p2)

@part("K18", "5) the solution is unique (hence (n).M=(1) gives M=(1/n))")
def _():
    def p(c, x):
        u = c.up(X, x); c.lt(x / u, 1, (1 / u, LT(x, u))); c.intro(E, x / u); c.bysub(E, Prod(M, Y), x / u)
        r, y = c.elim(Prod(M, Y), x / u); c.intro(Prod(M, X), r * u, r, u); c.bysub(Prod(M, X), E, r * u); c.elim(E, r * u)
        c.lt(x, y, (u, EQ(x / u, r * y)), (y, LT(r * u, 1))); c.down(Y, x, y)
    subset("unique", [SUB(Prod(M, X), E), SUB(E, Prod(M, Y))], X, Y, p)

@part("K19", "(a)<M exactly if a belongs to M (r09-r11)")
def _():
    a = fresh("a"); A = Below(a)
    subset("ex 1", [IN(M, a)], A, M, lambda c, z: (c.elim(A, z), c.down(M, z, a)))
    theorem("ex 2", [], NI(A, a), lambda c: c.split(IN(A, a), lambda y: (y.elim(A, a), y.absurd((1, LT(a, a)))), lambda n: None))
    s = fresh("s")
    def p(c): c.have(LE(a, s), lambda h: h.split(LT(s, a), lambda y: (y.intro(A, s), y.absurd()), lambda n: None)); c.down(M, a, s)
    theorem("ex 3", [IN(M, s), NI(A, s)], IN(M, a), p)

@part("K20", "{r^2<2} is normal and its square is (2) (r11)")
def _():
    R = Root2; T = Below(2)
    def some(c): c.lt(1, 2); c.intro(R, 1); c.witness(1)
    def out(c): c.have(NI(R, 2), lambda h: h.split(IN(R, 2), lambda y: (y.elim(R, 2), y.absurd((1, LT(4, 2)))), lambda n: None)); c.witness(2)
    def up(c, y):
        c.elim(R, y); g = LT(y * y, 2); w = (2 * y + 2) / (y + 2); c.lt(y, w, (1 / (y + 2), g)); c.lt(w * w, 2, (2 / (y + 2)**2, g)); c.intro(R, w); c.witness(w)
    def down(c, z, y): c.elim(R, y); c.lt(z * z, 2, (z + y, LT(z, y)), (1, LT(y * y, 2))); c.intro(R, z)
    normality("root2", R, [], some, out, up, down)
    def p1(c, z):
        r, s = c.elim(Prod(R, R), z); c.elim(R, r); c.elim(R, s)
        def big(q): q.absurd((z + 2, LE(2, z)), (s * s, LT(r * r, 2)), (2, LT(s * s, 2)), (z + r * s, EQ(z, r * s)))
        c.have(LT(z, 2), lambda h: h.split(LT(z, 2), lambda y: None, big)); c.intro(T, z)
    subset("root 1", [], Prod(R, R), T, p1)
    def p2(c, z):
        c.elim(T, z); y = mid(c, z, 2); t = y / z; c.lt(1, t, (1 / z, LT(z, y))); r = c.lemB(R, t); s = z / r
        c.have(LE(2, (t * r)**2), lambda h: h.split(LT((t * r)**2, 2), lambda q: (q.intro(R, t * r), q.absurd()), lambda n: None))
        # s^2 = z^2/r^2 <= y^2/2 < 2
        c.le(s * s, y * y / 2, (z**2 / (2 * r * r), LE(2, (t * r)**2)))
        c.lt(s * s, 2, (1, LE(s * s, y * y / 2)), ((y + 2) / 2, LT(y, 2))); c.intro(R, s); c.intro(Prod(R, R), z, r, s)
    subset("root 2", [], T, Prod(R, R), p2)
