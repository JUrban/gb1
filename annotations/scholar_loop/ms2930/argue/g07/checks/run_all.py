"""python -I -B checks/run_all.py : one line a check.  K01-K07 the lemma of page 115 r17, K08-K13 page 101 r13-r17.
"derived" = built with the proof checker so.py of unit c28; "domains" = all interpretations in small domains."""
import itertools, os, re, sys
TOP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(TOP, "units/c28/checks"))
from so import *

def tok24(page, row, k):
    for l in open(f"{TOP}/units/c24/page{page}/text.md", encoding="utf8"):
        if l.startswith(row + " | "):
            return re.search(rf"(?:^|\s){k}:(.*?)(?=\s{k+1}:|$)", l.split(" | ", 2)[2].rstrip("\n")).group(1)
imp = lambda a, b: ("imp", a, b)
def lam(name, ar): ps = tuple("p%d" % i for i in range(ar)); return (ps, ("pred", name, ps))
def check(name, fn):
    try: ok, msg = fn()
    except (Bad, AssertionError) as e: ok, msg = False, f"{type(e).__name__} {e}"
    print(name, "PASS" if ok else "FAIL", msg)
def dom(f, N=4): return [n for n in range(1, N + 1) if all(ev(f, n, I) for I in interps(free(f), n))]

# sample formulas G(x) of the enlarged calculus: with free letters, and with bound formula variables
G = {"B(x)": "B(%s)", "(Ez)C(x,z)": "(Ez)C(%s,z)", "(Y)(Y(x)->Y(e))": r"(Y)(Y(%s) \to Y(e))",
     "(EY)(Y(x)&(z)~C(z,Y..))": r"(EY)(Y(%s) \& (Ez)(\overline{Y(z)} \& C(%s,z)))"}
def g(k, v): return G[k].replace("%s", v)

def lemma(k):
    """(x)G(x) ~ (X)[(x)(G(x)->X(x)) -> (x)X(x)], and the free form in both directions"""
    f = F(r"(x)" + g(k, "x") + r" \sim (X)[(x)(" + g(k, "x") + r" \to X(x)) \to (x)X(x)]"); L, R = f[1], f[2]
    H = F(r"(x)(" + g(k, "x") + r" \to A(x))"); aA = F("(x)A(x)")
    t = gen(prop(imp(("and", L, H), F("A(a)")), allE(L, "a"), allE(H, "a")), "a")
    free_form = prop(imp(H, aA), t, assume(L)); assert free_form.f == imp(H, aA)      # p. 95 r08-r10
    t = gen(prop(imp(L, imp(H, aA)), t), ("A", 1))
    body = (("c",), F(g(k, "c")))
    back = subst(assume(imp(H, aA)), ("A", 1), body)                                 # p. 95 r10-r12: G(c) for A(c)
    triv = genc(prop(F(g(k, "a") + r" \to " + g(k, "a"))), "a")
    assert mp(triv, back).f == L
    u = prop(imp(R, L), allE(R, body), triv)
    return prop(f, t, u).f == f
def K01():
    return all(lemma(k) for k in G), f"Skolem's lemma derived, free form both ways and bound equivalence, for {len(G)} formulas, two of them with bound formula variables"
check("K01", K01)

def K02():
    """prefix (Ex)(y) as p. 95 r13-r17, bound: (Ex)(y)B ~ (X)[(x)(y)(B->X) -> (Ex)(y)X]; then under a leading (x) with the exchange"""
    f = F(r"(Ex)(y)B(e,x,y) \sim (X)[(x)(y)(B(e,x,y) \to X(x,y)) \to (Ex)(y)X(x,y)]"); L, R = f[1], f[2]
    H = F(r"(x)(y)(B(e,x,y) \to A(x,y))"); C = F("(Ex)(y)A(x,y)")
    By, Ay = F("(y)B(e,a,y)"), F("(y)A(a,y)"); Ha = inst(H, "a")
    t = gen(prop(imp(("and", H, By), F("A(a,b)")), allE(H, "a"), allE(Ha, "b"), allE(By, "b")), "b")
    t = exgen(prop(imp(By, imp(H, C)), t, exI(C, "a")), "a"); assert t.f == imp(L, imp(H, C))
    t = gen(t, ("A", 2)); body = (("p", "q"), F("B(e,p,q)"))
    triv = genc(genc(prop(F(r"B(e,a,b) \to B(e,a,b)")), "b"), "a")
    th = prop(f, t, prop(imp(R, L), allE(R, body), triv))
    # leading (u): the bound sign must pass before (u), the exchange of p. 115 r15-r16
    q = F(r"(u)(Ex)(y)B(u,x,y)"); r = F(r"(X)(u)[(x)(y)(B(u,x,y) \to X(x,y)) \to (Ex)(y)X(x,y)]")
    i = R; body_e = inst(R, lam("A", 2))
    s = prop(imp(q, body_e), allE(q, "e"), th, allE(R, lam("A", 2))); s = gen(gen(s, "e"), ("A", 2)); assert s.f == imp(q, r)
    ra = inst(r, lam("A", 2)); w = gen(prop(imp(r, body_e), allE(r, lam("A", 2)), allE(ra, "e")), ("A", 2)); assert w.f == imp(r, R)
    w = gen(prop(imp(r, L), w, th), "e"); assert w.f == imp(r, q)
    return prop(("iff", q, r), s, w).f == ("iff", q, r), "lemma with prefix (Ex)(y) in bound form derived; under a leading (u) the sign (X) is brought to the front by the exchange of r15-r16"
check("K02", K02)

def K03():
    """without prefix, and page 116 r15 out of it"""
    f = F(r"B(b) \sim (X)[(x)(B(x) \to X(x)) \to X(b)]"); R = f[2]
    H = F(r"(x)(B(x) \to A(x))"); t = gen(prop(imp(F("B(b)"), imp(H, F("A(b)"))), allE(H, "b")), ("A", 1))
    triv = genc(prop(F(r"B(a) \to B(a)")), "a")
    th = prop(f, t, prop(imp(R, F("B(b)")), allE(R, (("c",), F("B(c)"))), triv))
    e = subst(th, ("B", 1), (("c",), F("a = c")))                 # a = b ~ (X)[(x)(a=x -> X(x)) -> X(b)]
    E = F(r"a = b \sim (X)[(x)(a = x \to X(x)) \to X(b)]"); assert e.f == E
    leib = assume(F(r"a = c \to (A(a) \to A(c))")); refl = assume(F("a = a"))
    J = F(r"(x)(a = x \to A(x))")
    m = prop(("iff", J, F("A(a)")), allE(J, "a"), refl, gen(prop(imp(F("A(a)"), F(r"a = c \to A(c)")), leib), "c"))
    P1, P2 = E[2], F(r"(X)(X(a) \to X(b))")
    x = gen(prop(imp(P1, inst(P2, lam("A", 1))), allE(P1, lam("A", 1)), m), ("A", 1))
    y = gen(prop(imp(P2, inst(P1, lam("A", 1))), allE(P2, lam("A", 1)), m), ("A", 1))
    goal = F(tok(116, "r15.2"))
    return prop(goal, e, x, y).f == goal, "116 r15 verbatim follows from the lemma without prefix, with a=x for the formula, and the two axioms of identity"
check("K03", K03)

def K04():
    """literal transfer to a leading (X) needs a formula variable with a formula variable as argument"""
    def bad(f):
        if f[0] == "pred": return any(a.isupper() for a in f[2])
        return any(bad(h) for h in f[1:] if isinstance(h, tuple))
    s = r"(X)(\mathfrak{A}(X) \to Z(X)) \to (X)Z(X)"; m = {"A": lambda v: ("imp", P(v, "e"), P(v, "e"))}
    ok = r"(x)(\mathfrak{A}(x) \to A(x)) \to (x)A(x)"; n = {"A": lambda v: P("B", v)}
    return bad(named(s, m)) and not bad(named(ok, n)), "with (X) for (x) the lemma contains Z(X), which 114 r05-r06 forbids; with (x) it is a formula"
check("K04", K04)

def K05():
    neg = F(r"(x)(\overline{A(x)} \to A(x)) \to (x)A(x)")
    return dom(neg, 3) == [1, 2, 3] and dom(F(r"(x)\overline{A(x)}"), 3) == [], "proviso: with ~A for the formula the lemma's formula is valid and (x)~A(x) is not"
check("K05", K05)

def K06():
    two = F(r"(EX)(Ex)(Ey)(X(x) \& \overline{X(y)})")
    return dom(two, 4) == [2, 3, 4], "rival lemma of 94 (valid for more things => for fewer) does NOT hold again: (EX)(Ex)(Ey)(X(x)&~X(y)) is true for 2, 3, 4 things, false for 1"
check("K06", K06)

def K07():
    n = 0
    f = F(r"(x)B(x) \sim (X)[(x)(B(x) \to X(x)) \to (x)X(x)]"); h = F(r"(u)(Ex)(y)B(u,x,y) \sim (X)(u)[(x)(y)(B(u,x,y) \to X(x,y)) \to (Ex)(y)X(x,y)]")
    bare = F(r"(x)B(x) \sim ((x)(B(x) \to A(x)) \to (x)A(x))")
    return dom(f, 4) == [1, 2, 3, 4] and dom(h, 2) == [1, 2] and dom(bare, 2) != [1, 2], "domains: bound forms true up to 4 and 2 things; with free A the equivalence itself fails, only deductive equality holds"
check("K07", K07)

# ---------------------------------------------------------------- page 101
M = r"(A(x) \& A(y) \to %s)"; EQ, NE = "x = y", r"\overline{x = y}"
def K08():
    f = F(tok24(101, "r17", 1))
    ex = inst(f, "a"); t = genc(prop(ex, exI(ex, "a"), assume(F("a = a"))), "a")
    return t.f == f and dom(f) == [1, 2, 3, 4], "r17 verbatim is derived from a = a (y := x); so it holds for every number of things"
check("K08", K08)
def K09():
    r = {(p, s): dom(F(p + M % m)) for p in ("(x)(y)", "(Ex)(y)", "(x)(Ey)", "(Ex)(Ey)") for s, m in (("=", EQ), ("#", NE))}
    al = [1, 2, 3, 4]
    ok = r[("(x)(y)", "=")] == [1] == r[("(Ex)(y)", "=")] and r[("(x)(Ey)", "=")] == al == r[("(Ex)(Ey)", "=")] and r[("(x)(Ey)", "#")] == [2, 3, 4]
    return ok, "same matrix, domains 1-4: " + "; ".join(f"{p} {s}: {''.join(map(str, d)) or 'none'}" for (p, s), d in r.items())
check("K09", K09)
def K10():
    r13 = F(r"(Ex)(Ey)(\overline{x = y} \& (z)(A(x) \& A(y) \to A(z)))")
    r14 = F(r"(Ex)(Ey)(A(x) \& A(y) \& \overline{x = y}) \to (z)A(z)")
    old = F(r"(Ex)(Ey)(z)(A(x) \& A(y) \& \overline{x = y} \to A(z))")
    return (dom(r13), dom(r14), dom(("and", r13, r14)), dom(old)) == ([2, 3, 4], [1, 2], [2], [1, 2, 3, 4]), \
        "r13: 234, r14: 12, both: 2; r14 with the struck (z) in the prefix and the arrow in its scope: 1234, trivial through y = x like r17"
check("K10", K10)
def K11():
    """94's criterion with identity, prefix (x)(Ey), one one-place letter: all matrices"""
    cells = [(p, q, e) for p in (0, 1) for q in (0, 1) for e in (0, 1) if not (e and p != q)]; bad = one = 0
    for bits in itertools.product((0, 1), repeat=len(cells)):
        T = dict(zip(cells, bits))
        v = lambda n: all(all(any(T[(A[x], A[y], int(x == y))] for y in range(n)) for x in range(n)) for A in itertools.product((0, 1), repeat=n))
        if v(1): one += 1; bad += not all(v(n) for n in (2, 3, 4, 5))
    return bad == 0 and one > 0, f"prefix (x)(Ey) with =: each of the {one} (of {2**len(cells)}) matrices identical for one thing is so for 2-5 things; r17 is such a case, A1 & A1 -> 1=1"
check("K11", K11)
def K12():
    f = F(r"(x)(Ey)(A(x) \& A(y) \to I(x,y))"); h = F(r"(x)I(x,x) \to (x)(Ey)(A(x) \& A(y) \to I(x,y))")
    q = h[1]; ex = inst(h[2], "a"); t = gen(prop(imp(q, ex), allE(q, "a"), exI(ex, "a")), "a")
    return t.f == h and dom(f, 3) == [], "with a letter I for = (page 102) r17 is not valid; from (x)I(x,x) alone it is derived"
check("K12", K12)
def K13():
    one = F(r"(x)(y)(A(x) \& A(y) \to x = y)"); I = lambda s: {("A", 1): frozenset((i,) for i in s)}
    return all(ev(one, 4, I(s)) == (len(s) <= 1) for k in range(5) for s in itertools.combinations(range(4), k)) and \
        all(ev(F(tok24(101, "r17", 1)), 4, I(s)) for k in range(5) for s in itertools.combinations(range(4), k)), "(x)(y) says 'at most one thing has A'; the r17 formula says nothing of A"
check("K13", K13)
