"""The derivations for page 96.  D is the German A, K, B, C the other German letters; o is 0, u' the successor of u.
B(a) must not contain v (condition of the rule of r25); any further parameters may be thought present in D, K, B, C."""
from kernel import *

EXI = "ex a. D(a,z)"                                   # Sol D, existence
UNI = "D(a,z) & D(b,z) -> a = b"                       # Sol D, uniqueness
SOL = [EXI, UNI]
KW = "(K(a,u) -> K(b,u'))"
R17 = f"ex a. ex b. (D(a,u) & D(b,u') & {KW})"
START = "ex a. (D(a,o) & K(a,o))"
R20 = f"ex a. (D(a,u) & (ex b. (D(b,u') & {KW})))"
R22 = "D(c,u) -> (ex b. (D(b,u') & (K(c,u) -> K(b,u'))))"
R23 = "D(c,u) -> (ex b. (K(c,u) -> K(b,u') & D(b,u')))"
R24 = "D(c,u) & K(c,u) -> (ex b. (K(b,u') & D(b,u')))"
R19 = "D(a,u) & K(a,u) -> (ex b. (D(b,u') & K(b,u')))"
STEP = "(ex a. (D(a,u) & K(a,u))) -> (ex a. (D(a,u') & K(a,u')))"
END = "ex a. (D(a,u) & K(a,u))"

BODY = "D(a,u) & D(b,v) & (B(a) -> C(a,b,v))"
R26 = f"ex a. ex b. ({BODY})"                          # with the bracket pair of [S37]
R27 = "ex a. (D(a,u) & (B(a) -> (ex b. (D(b,v) & C(a,b,v)))))"
R28 = "ex a. (D(a,u) & (B(a) -> (all v. ex b. (D(b,v) & C(a,b,v)))))"
MEAN1 = "all a. all b. (D(a,u) & D(b,v) -> (B(a) -> C(a,b,v)))"
MEAN2 = "all a. all b. all v. (D(a,u) & D(b,v) -> (B(a) -> C(a,b,v)))"


def I(a, b): return ("imp", P(a), P(b))
def A(*x):
    f = P(x[0])
    for g in x[1:]: f = ("and", f, P(g))
    return f


def transfer(p, M):
    """r18, r29: D(a,u) & M(a) -> (D(c,u) -> M(c)) from uniqueness and equality"""
    M = P(M); un = p.sub(p.sub(p.hyp(UNI), "z", "u"), "b", "c")
    return p.by(I(A("D(a,u)", M), I("D(c,u)", put(M, "a", "c"))), un, p.eq("a", "c", M))


def chain(p, *ii):
    """A -> B, B -> C, ... gives A -> C"""
    return p.by(I(p.f(ii[0])[1], p.f(ii[-1])[2]), *ii)


def step():
    p = Proof(); m = {}
    h = p.hyp(R17)
    # r20: the second existential sign inwards
    inner = P(f"D(b,u') & {KW}"); Q = ("ex", "b", inner)
    i = p.by(I(f"D(a,u) & D(b,u') & {KW}", A("D(a,u)", Q)), p.exax("b", inner, "b"))
    i = chain(p, i, p.exax("a", A("D(a,u)", Q), "a"))
    m["r20"] = r20 = p.mp(h, p.ex("a", p.ex("b", i)))
    # r18 for the inner formula, r22
    m["r18"] = t = transfer(p, Q)
    m["r22"] = r22 = p.mp(r20, p.ex("a", t))
    # r23
    G = P("K(c,u) -> K(b,u') & D(b,u')")
    i = p.by(I("D(b,u') & (K(c,u) -> K(b,u'))", G)); i = p.ex("b", chain(p, i, p.exax("b", G, "b")))
    m["r23"] = r23 = p.by(R23, r22, i)
    # r24
    H = P("K(b,u') & D(b,u')"); i = p.by(I(G, I("K(c,u)", ("ex", "b", H))), p.exax("b", H, "b"))
    m["r24"] = r24 = p.by(R24, r23, p.ex("b", i))
    # r19, the framed formula: conjuncts exchanged, a for c
    H2 = P("D(b,u') & K(b,u')"); i = p.by(I(H, H2)); i = p.ex("b", chain(p, i, p.exax("b", H2, "b")))
    m["r19"] = p.sub(p.by(I("D(c,u) & K(c,u)", ("ex", "b", H2)), r24, i), "c", "a")
    return p, m


def induction():
    p, m = step()
    m["step"] = s = p.ren(p.ex("a", m["r19"]), STEP)
    m["end"] = p.ind(p.hyp(START), s, "u")
    return p, m


def allrule(split=False):
    p = Proof(); m = {}
    h = p.hyp(R26)
    # r27 from r26: no use of Sol
    G = P("D(b,v) & C(a,b,v)"); M = I("B(a)", ("ex", "b", G)); N = A("D(a,u)", M)
    i = p.by(I(BODY, N), p.exax("b", G, "b"))
    i = chain(p, i, p.exax("a", N, "a"))
    m["r27"] = r27 = p.mp(h, p.ex("a", p.ex("b", i)))
    # r29: transfer formula with the conjunct repeated
    t = transfer(p, M); Mc = put(M, "a", "c")
    m["r29"] = r29 = p.ex("a", p.by(I(N, I("D(c,u)", A("D(c,u)", Mc))), t))
    # D(c,u) -> (B(c) -> (v)(Eb)...): v is not free in D(c,u) & B(c)
    i = p.by(I("D(c,u) & B(c)", Mc[2]), r27, r29)
    m["gen"] = i = p.all("v", i)
    W = A("D(c,u)", I("B(c)", p.f(i)[2]))
    i = p.by(I("D(c,u)", W), i)
    i = p.ex("c", chain(p, i, p.exax("c", W, "c")))
    ex = p.sub(p.hyp(EXI), "z", "u"); ex = p.ren(ex, "ex c. D(c,u)")
    m["r28"] = p.ren(p.mp(ex, i), R28)
    return p, m


def two(p):
    """D(a,u) & D(c,u) -> a = c and D(b,v) & D(d,v) -> b = d"""
    un = p.hyp(UNI)
    return p.sub(p.sub(un, "z", "u"), "b", "c"), p.sub(p.sub(p.sub(p.sub(un, "z", "v"), "b", "d"), "a", "e"), "e", "b")


def close(p, i, *xs):
    for x in xs: i = p.all(x, i)
    return i


def mean1():
    """under Sol: the first formula of r26 <-> what the premiss of the rule says of the things described"""
    p = Proof(); u1, u2 = two(p)
    F = P("B(a) -> C(a,b,v)"); e1 = p.eq("a", "c", F); F2 = P("B(c) -> C(c,b,v)"); e2 = p.eq("b", "d", F2)
    i = p.by(I(BODY, I("D(c,u) & D(d,v)", "B(c) -> C(c,d,v)")), u1, u2, e1, e2)
    i = p.ex("a", p.ex("b", i))
    i = p.ren(close(p, i, "d", "c"), I(R26, MEAN1))
    j1 = p.allax("a", P(MEAN1)[2], "a"); j2 = p.allax("b", P(MEAN1)[2][2], "b")
    k = p.by(I(BODY, R26), chain(p, p.exax("b", BODY, "b"), p.exax("a", ("ex", "b", P(BODY)), "a")))
    k = p.by(I("D(b,v)", I("D(a,u)", I(MEAN1, R26))), j1, j2, k)
    k = p.ex("b", k); eb = p.ren(p.sub(p.hyp(EXI), "z", "v"), "ex b. D(b,v)")
    k = p.ex("a", p.mp(eb, k)); k = p.mp(p.sub(p.hyp(EXI), "z", "u"), k)
    p.by(("iff", P(R26), P(MEAN1)), i, k)
    return p


def mean2():
    """under Sol: the second formula of r26, r28 <-> what the conclusion of the rule says"""
    p = Proof(); u1, u2 = two(p)
    V = P(R28)[2][2][2]; E = V[2]; G = E[2]                    # (v)(Eb)(D & C), (Eb)(D & C), D(b,v) & C(a,b,v)
    # ->
    e2 = p.eq("b", "d", "C(a,b,v)")
    i = p.ex("b", p.by(I(G, I("D(d,v)", "C(a,d,v)")), u2, e2))
    i = chain(p, p.allax("v", E, "v"), i)                      # V(a) -> (D(d,v) -> C(a,d,v))
    e1 = p.eq("a", "c", "B(a) -> (D(d,v) -> C(a,d,v))")
    i = p.ex("a", p.by(I(P(R28)[2], I("D(c,u) & D(d,v)", "B(c) -> C(c,d,v)")), i, u1, e1))
    i = p.ren(close(p, i, "v", "d", "c"), I(R28, MEAN2))
    # <-
    X = P(MEAN2)[2][2][2]
    j = p.by(I(MEAN2, X), p.allax("a", P(MEAN2)[2], "a"), p.allax("b", P(MEAN2)[2][2], "b"), p.allax("v", X, "v"))
    j = p.by(I("D(b,v)", I(A(MEAN2, "D(a,u) & B(a)"), E)), j, p.exax("b", G, "b"))
    eb = p.ren(p.sub(p.hyp(EXI), "z", "v"), "ex b. D(b,v)")
    j = p.all("v", p.mp(eb, p.ex("b", j)))
    j = p.by(I("D(a,u)", I(MEAN2, P(R28)[2])), j)
    j = p.by(I("D(a,u)", I(MEAN2, R28)), j, p.exax("a", P(R28)[2], "a"))
    j = p.mp(p.sub(p.hyp(EXI), "z", "u"), p.ex("a", j))
    p.by(("iff", P(R28), P(MEAN2)), i, j)
    return p
