"""Every claim of pages 76-79 a program can decide.  Each function returns (True/False, what was computed)."""
from kernel import *
import random
CLAIMS = []
def claim(page, place, kind, says, formal, note="-", earlier="-", repair="-", ink="-", status="holds as read"):
    def deco(fn):
        CLAIMS.append(dict(id=f"L{len(CLAIMS)+1:02d}", page=page, place=place, kind=kind, says=says, formal=formal,
                           note=note, earlier=earlier, repair=repair, ink=ink, status=status, fn=fn)); return fn
    return deco
A = lambda *v: ("pred", "A", v)
B = lambda *v: ("pred", "B", v)
C = lambda *v: ("pred", "C", v)
def pr(*r): return fm(*r)
def s(f): return show(f)
def close(f):
    """universal closure: a formula with free letters is a theorem/starting formula for all values"""
    for v in sorted(fr(f)): f = ("all", "u_" + v, sb(f, v, "u_" + v))
    return f
def noway(p, q, n=2):
    """a structure where p (closed universally) holds and q (closed) does not: q not derivable from p"""
    return valid_upto(I(close(p), close(q)), n) is not None
def bad(f, n=2): return valid_upto(f, n) is not None
def thm(p, f, hyps=()): return is_(p, f) and p.hyps <= {s(h) for h in hyps}
def mutants(f):
    """all formulas that differ from f in one sign"""
    names = {}
    def col(g):
        if g[0] == "pred": names.setdefault(len(g[2]), set()).add(g[1])
        for x in g[1:]:
            if isinstance(x, tuple) and x and x[0] in ("pred","var","not","and","or","imp","iff","all","ex"): col(x)
    col(f); free = sorted(fr(f))
    def go(g, scope):
        k = g[0]
        if k == "var": yield N(g); return
        if k == "pred":
            yield N(g)
            for n in names[len(g[2])] - {g[1]}: yield (k, n, g[2])
            for i, a in enumerate(g[2]):
                for t in set(scope + free) - {a}: yield (k, g[1], g[2][:i] + (t,) + g[2][i+1:])
            return
        if k in ("all", "ex"):
            yield ("ex" if k == "all" else "all", g[1], g[2])
            for h in go(g[2], scope + [g[1]]): yield (k, g[1], h)
            return
        if k == "not": yield g[1]
        else:
            for o in ("and", "or", "imp", "iff"):
                if o != k: yield (o,) + g[1:]
        for i in range(1, len(g)):
            for h in go(g[i], scope): yield g[:i] + (h,) + g[i+1:]
    return list(dict.fromkeys(go(f, [])))
def sens(f, n=2):
    m = [g for g in mutants(f) if not same(g, f)]; r = sum(bad(g, n) for g in m)
    return f"{r} of {len(m)} one-sign changes would be refuted"

# ------------------------------------------------------------------ page 76
KINDS = "three kinds: r04 '1)', r13 '2.)', r15 '3.)'"
@claim("076", "r02", "count", "The rules are of three kinds; three numbered headings follow.", "number of rows whose first token is 1), 2.), 3.) = 3")
def _():
    n = [t for t in ("r04", "r13", "r15") if re.match(r"1:\d\.?\)", row("076", t))]; return len(n) == 3, f"{len(n)} headings"

F6 = r"(x)(Ey)(z) A(x,y,z)"
@claim("076", "r06", "step", "From A(a,b,c) one may pass to (x)(Ey)(z)A(x,y,z).", "{A(a,b,c)} |- all x. ex y. all z. A(x,y,z)", "the target has no token in text.md; formula taken from first/ (r06.4+)", ink="shown 97 (see L03)", repair="as L03", status="holds with a change the ink shows")
def _():
    p = gen(prem(A("a","b","c")), "c", "z", True); q = ("ex", "y", ("all", "z", A("a","y","z")))
    p = gen(tc([p, ax_ex(q, "b")], q), "a", "x", True)
    return thm(p, rd(F6), [A("a","b","c")]), "derived: scheme, (Ex)-formula, scheme"
@claim("076", "r06.4+", "reading", "The formula after 'zu' is (x)(Ey)(z)A(x,y,z).", "of the 8 prefixes: all derivable from A(a,b,c); the way back exists only for all-all-all", "first: under the heading 'einseitig' a prefix with at least one Ex is required; which sign is Ex the calculation does not say, the ink does: (x)(Ey)(z), read by me on r06_a too", earlier="allowed", ink="shown 97 (missing token)", repair="r06.4+: no token -> $(x)(Ey)(z) \\mathfrak{A}(x,y,z)$", status="holds with a change the ink shows")
def _():
    one = []
    for ks in itertools.product(("all", "ex"), repeat=3):
        f = A("x","y","z")
        for k, v in zip(ks[::-1], "zyx"): f = (k, v, f)
        if noway(f, A("a","b","c")): one.append(ks)
    return ("all","ex","all") in one and len(one) == 7 and ("all",)*3 not in one, "one-sided for 7 of 8 prefixes, the read one among them"
@claim("076", "r04, r06", "other", "This passage is one-sided: no way back from (x)(Ey)(z)A(x,y,z) to A(a,b,c).", "all x. ex y. all z. A(x,y,z) does not give A(a,b,c)", "formula as in L03", ink="shown 97 (see L03)", repair="as L03", status="holds with a change the ink shows")
def _(): return noway(rd(F6), A("a","b","c")), "countermodel with 2 things"
P7 = pr("076", ("r07", [2])); P8 = pr("076", ("r08", [2]))
@claim("076", "r07-r08", "step", "From A(a,b) -> B(a,b) one may pass to (Ex)(y)A(x,y) -> (Ex)(y)B(x,y).", s(P7) + "  |-  " + s(P8))
def _(): return thm(mono("ex", mono("all", prem(P7), "b", "y"), "a", "x"), P8, [P7]), "derived: rule 2 twice, from the two schemes"
@claim("076", "r04, r07-r08", "other", "This passage too is one-sided.", s(P8) + " does not give " + s(P7))
def _(): return noway(P8, P7), "countermodel with 2 things"
@claim("076", "r10-r11", "step", "The same passage holds for an equivalence.", "A(a,b) <-> B(a,b)  |-  (ex x. all y. A(x,y)) <-> (ex x. all y. B(x,y))")
def _():
    h = E(A("a","b"), B("a","b")); return thm(cong("ex", cong("all", prem(h), "b", "y"), "a", "x"), E(P8[1], P8[2]), [h]), "derived"
F9 = pr("076", "r09"); F12 = pr("076", ("r12", [1]))
@claim("076", "r09", "axiom", "A(a) ~ not not A(a) is an identical formula.", s(F9))
def _(): return thm(taut_(F9), F9), "tautology"
@claim("076", "r12.1", "step", "By rule 2 it gives (x)A(x) ~ (x) not not A(x).", s(F9) + "  |-  " + s(F12), "the bars stand over the letter only; bars over the whole A(x) say the same")
def _(): return thm(cong("all", taut_(F9), "a", "x"), F12), "derived; " + sens(F12)
@claim("076", "r12.2-4", "step", "Likewise with (Ex).", "(ex x. A(x)) <-> (ex x. ~~A(x))")
def _(): return thm(cong("ex", taut_(F9), "a", "x"), rd(r"(Ex)A(x) \sim (Ex)\overline{\overline{A}}(x)")), "derived"
L14, R14 = [rd(x) for x in raw("076", "r14").split(" : ")]
@claim("076", "r13-r14", "equivalence", "A(a,b,c) and (x)(y)(z)A(x,y,z) are derivable from each other.", s(L14) + "  -||-  " + s(R14))
def _():
    p = prem(L14); q = prem(R14)
    for a, x in ("cz", "by", "ax"): p = gen(p, a, x, True)
    for a in "abc": q = tc([q, ax_all(q.f, a)], sb(q.f[2], q.f[1], a))
    return thm(p, R14, [L14]) and thm(q, L14, [R14]), "derived both ways"
@claim("076", "r13-r15", "other", "Deduction-equality is a different relation from transformability: the pair of r14 is not an equivalence formula.", s(E(L14, R14)) + "  is not valid", "implied by the three-fold division, stated on p. 71")
def _(): return bad(E(L14, R14)), "countermodel with 2 things"
F16 = [pr("076", ("r16", [i])) for i in (1, 4)]
def eqc(place, says, f, p, **k):
    @claim(place[0], place[1], "equivalence", says, s(f), **k)
    def _(): return thm(p(), f), "derived; " + sens(f)
eqc(("076", "r16"), "(x)(y)A(x,y) can be transformed into (y)(x)A(x,y).", E(*F16), lambda: swap("all", "x", "y", A("x","y")))
eqc(("076", "r17-r18"), "Likewise for the existential sign.", rd(r"(Ex)(Ey)A(x,y) \sim (Ey)(Ex)A(x,y)"), lambda: swap("ex", "x", "y", A("x","y")))
F19 = E(*[pr("076", ("r19", [i])) for i in (1, 4)]); a0 = ("var", "A")
eqc(("076", "r19"), "(x)(A -> B(x)) can be transformed into A -> (x)B(x).", F19, lambda: pull("all", "imp", a0, "x", B("x")))
@claim("076", "r20-r21", "other", "Mind the collision of variables: with x in the first member the transformation of r19 is wrong.", "(all x. A(x) -> B(x)) <-> (A(x) -> all x. B(x))  is not valid (last A(x) outside the sign)", "same for the disjunction of r22")
def _():
    f = E(("all","x",I(A("x"),B("x"))), I(A("c"), ("all","x",B("x"))))
    g = E(("all","x",("or",A("x"),B("x"))), ("or",A("c"), ("all","x",B("x"))))
    return bad(f) and bad(g), "countermodels with 2 things for -> and v"
F22 = E(*[pr("076", ("r22", [i])) for i in (1, 4)])
eqc(("076", "r22"), "(x)(A v B(x)) can be transformed into A v (x)B(x).", F22, lambda: pull("all", "or", a0, "x", B("x")))
for op, w in (("imp", "\\to"), ("or", "\\vee")):
    eqc(("076", "r23-r24"), f"Both also for the existential sign: the {'implication' if op=='imp' else 'disjunction'}.", rd(f"(Ex)(A {w} B(x)) \\sim (A {w} (Ex)B(x))"), lambda op=op: pull("ex", op, a0, "x", B("x")), note="needs a non-empty domain; the formula (Ex)-axiom supplies it")
@claim("076", "r25", "equivalence", "Correspondingly for the conjunction.", "(all x. A & B(x)) <-> A & (all x. B(x));  (ex x. A & B(x)) <-> A & (ex x. B(x))")
def _(): return all(thm(pull(k, "and", a0, "x", B("x")), E((k,"x",("and",a0,B("x"))), ("and",a0,(k,"x",B("x"))))) for k in ("all","ex")), "both derived"
eqc(("076", "r26"), "(x)(A(x) & B(x)) can be transformed into (x)A(x) & (x)B(x).", E(*[pr("076", ("r26", [i])) for i in (2, 5)]), lambda: dist("all", "and", "x", A("x"), B("x")))
eqc(("076", "r27"), "(Ex)(A(x) v B(x)) can be transformed into (Ex)A(x) v (Ex)B(x).", E(*[pr("076", ("r27", [i])) for i in (1, 4)]), lambda: dist("ex", "or", "x", A("x"), B("x")))
eqc(("076", "r28"), "not (x)A(x) can be transformed into (Ex) not A(x).", E(*[pr("076", ("r28", [i])) for i in (1, 4)]), lambda: negall(("all","x",A("x"))))
eqc(("076", "r29"), "not (Ex)A(x) can be transformed into (x) not A(x).", E(*[pr("076", ("r29", [i])) for i in (1, 4)]), lambda: negex(("ex","x",A("x"))))

# ------------------------------------------------------------------ page 77
G = {r: pr("077", r) for r in ("r03", "r04", "r06", "r07", "r11", "r15", "r17", "r19")}; G["r12"] = pr("077", ("r12", [1]))
def lpull(g):
    """(kx P) op Q  ~  kx (P op Q)"""
    op, l, r = g; k, x, P = l; e = new()
    return trans(taut_(E(g, (op, r, l))), trans(sym(pull(k, op, r, x, P)), cong(k, taut_(E((op, r, sb(P,x,e)), (op, sb(P,x,e), r))), e, x)))
def rpull(g): return sym(pull(g[2][0], g[0], g[1], g[2][1], g[2][2]))
def eq77(a, b, says, p, place, note="-", kind="step"):
    @claim("077", place, kind, says, s(E(G[a], G[b])), note)
    def _(): return thm(p(), E(G[a], G[b])), "derived; " + sens(E(G[a], G[b]))
def t34():
    p = taut_(E(G["r03"], ("or", N(G["r03"][1]), G["r03"][2])))
    return then(p, lambda g: side(1, lambda h: then(negall(h[1]), lambda q: under(lambda w: negex(w[1]), q)), g))
eq77("r03", "r04", "The implication is transformed into (Ex)(y) not B v (Ex)(z)C.", t34, "r03-r04")
eq77("r04", "r06", "Renaming of x into u in the second member.", lambda: refl(G["r04"]), "r04-r06", "renaming of bound variables (p. 59); one-sign changes counted against r04")
def order(o):
    """pull the signs of r06 out in the order o, a word in x y u z"""
    def go(o, g):
        if not o: return refl(g)
        p = lpull(g) if o[0] in "xy" else rpull(g)
        return then(p, lambda t: under(lambda h: go(o[1:], h), t))
    return go(o, G["r06"])
eq77("r06", "r07", "The four signs are taken in front: first normal form.", lambda: order("xyuz"), "r06-r07")
SG = dict(x="ex", y="all", u="ex", z="all"); MX = ("or", N(B("x","y")), C("u","z"))
def pf(o):
    f = MX
    for v in o[::-1]: f = (SG[v], v, f)
    return f
OK = [o for o in map("".join, itertools.permutations("xyuz")) if o.index("x") < o.index("y") and o.index("u") < o.index("z")]
@claim("077", "r08-r09", "equivalence", "Great freedom in the order of the signs: every order with (Ex) before (y) and (Eu) before (z) will do.", "r06 <-> each of the 6 prefixes xyuz xuyz xuzy uxyz uxzy uzxy before (~B(x,y) | C(u,z))")
def _(): return len(OK) == 6 and all(thm(order(o), E(G["r06"], pf(o))) for o in OK), "all 6 derived"
@claim("077", "r08-r09", "count", "Only this is necessary: no other order gives an equivalent formula.", "r06 <-> each of the other 18 prefixes is refuted")
def _():
    L = [o for o in map("".join, itertools.permutations("xyuz")) if o not in OK]
    r = [o for o in L if bad(E(G["r06"], pf(o)))]; return len(L) == 18 == len(r), f"{len(r)} of {len(L)} refuted with at most 2 things"
def t11():
    P, Q = G["r04"][1][2], G["r04"][2][2]; return sym(dist("ex", "or", "x", P, Q))
eq77("r04", "r11", "The two members are put together under one (Ex).", t11, "r10-r11", "starts from r04 (equal letters), not from r06")
eq77("r11", "r12", "(y) and (z) are taken in front: second normal form.", lambda: under(lambda g: then(lpull(g), lambda t: under(rpull, t)), G["r11"]), "r11-r12.1", "arrow struck, v written above it: with the arrow under the bar the formula fails, see L34")
@claim("077", "r02-r12", "other", "r07 and r12 are both normal forms of r03.", s(E(G["r03"], G["r07"])) + ";  " + s(E(G["r03"], G["r12"])))
def _():
    p = trans(trans(t34(), refl(G["r06"])), order("xyuz")); q = trans(trans(t34(), t11()), under(lambda g: then(lpull(g), lambda t: under(rpull, t)), G["r11"]))
    return thm(p, E(G["r03"], G["r07"])) and thm(q, E(G["r03"], G["r12"])) and is_prenex(G["r07"]) and is_prenex(G["r12"]), "both chains derived, both forms prenex"
IMP = ("ex","x",("all","y",("all","z", I(B("x","y"), C("x","z")))))
@claim("077", "r12.2-r13", "equivalence", "Here the implication can be brought in again.", s(E(G["r12"], IMP)))
def _(): return thm(under(lambda f: under(lambda g: under(lambda h: taut_(E(h, I(h[1][1], h[2]))), g), f), G["r12"]), E(G["r12"], IMP)), "derived"
ARR = ("ex","x",("all","y",("all","z", I(N(B("x","y")), C("x","z")))))
@claim("077", "r12.1", "reading", "The struck arrow was rightly replaced by v.", s(E(G["r11"], ARR)) + "  is not valid", "first: arrow struck, v above it (keep); the text as it stands passes in L31 and L33", earlier="-")
def _(): return bad(E(G["r11"], ARR)), "with the arrow: countermodel"
pA = lambda: ax_ex(("ex","x",A("x","b")), "a")
def p17(p19): return gen(chain(ax_all(("all","y",A("a","y")), "b"), p19), "b", "y")
@claim("077", "r15", "provable", "(Ex)(y)A(x,y) -> (y)(Ex)A(x,y) is provable.", s(G["r15"]))
def _(): return thm(exi(p17(pA()), "a", "x"), G["r15"]), "derived; " + sens(G["r15"])
@claim("077", "r15.1", "reading", "After the arrow (y)(Ex) stands rightly in place of the blotted (x)(Ey).", "(ex x. all y. A(x,y)) -> (all x. ex y. A(x,y))  is not valid", "first: keep, with the correction on the paper noted; the text as it stands passes in L35")
def _(): return bad(rd(r"(Ex)(y)A(x,y) \to (x)(Ey)A(x,y)")), "blotted version: countermodel"
@claim("077", "r16-r17", "step", "For r15 it suffices to prove (y)A(a,y) -> (y)(Ex)A(x,y).", s(G["r17"]) + "  |-  " + s(G["r15"]))
def _(): return thm(exi(prem(G["r17"]), "a", "x"), G["r15"], [G["r17"]]), "one use of the scheme for (Ex)"
@claim("077", "r18-r19", "step", "r17 follows at once from A(a,b) -> (Ex)A(x,b).", s(G["r19"]) + "  |-  " + s(G["r17"]))
def _(): return thm(p17(prem(G["r19"])), G["r17"], [G["r19"]]), "chain with (y)A(a,y) -> A(a,b), then the scheme"
@claim("077", "r19", "axiom", "A(a,b) -> (Ex)A(x,b) is an instance of A(a) -> (Ex)A(x).", s(G["r19"]))
def _(): return thm(pA(), G["r19"]), "instance; " + sens(G["r19"])

# ------------------------------------------------------------------ page 78
H = {r: pr("078", r) for r in ("r02", "r03", "r06", "r08", "r10", "r11", "r13", "r21", "r22")}
ant = lambda f: f[1]
H["r04"] = I(ant(H["r03"]), rd(raw("078", "r04", [1]).replace("\\to", ""))); H["r05"] = I(ant(H["r03"]), rd(raw("078", "r05").replace("\\to", "")))
H["r07"] = I(ant(H["r06"]), rd(raw("078", "r07").replace("\\to", "", 1))); H["r14"] = I(ant(H["r13"]), rd(raw("078", "r14").replace("\\to", "", 1)))
H["r18"] = pr("078", "r17", "r18"); H["r20"] = pr("078", "r19", "r20")
def c78(place, kind, says, p, f, hyps=(), **k):
    @claim("078", place, kind, says, ("; ".join(s(h) for h in hyps) + "  |-  " if hyps else "") + s(f), **k)
    def _(): return thm(p(), f, hyps), "derived" + ("" if hyps else "; " + sens(f))
def d03():
    q = H["r03"][1]; return chain(ax_all(q, "a"), ax_all(sb(q[2], "x", "a"), "b"))
def d06(): 
    p10 = tc([ax_all(ant(H["r08"]), "a")], H["r10"]); p13 = chain(ax_all(ant(H["r11"]), "a"), p10); return tc([genp(p13)], H["r06"])
def genp(p):
    """scheme for (x) behind two antecedents: importation, scheme, exportation"""
    f = p.f; q = gen(tc([p], I(("and", f[1], f[2][1]), f[2][2])), "a", "x"); return tc([q], I(f[1], I(f[2][1], q.f[2])))
c78("r02", "provable", "(x)(y)A(x,y) -> (x)A(x,x) is provable.", lambda: gen(put(d03(), "b", "a"), "a", "x"), H["r02"])
c78("r03", "provable", "(x)(y)A(x,y) -> A(a,b).", d03, H["r03"])
c78("r04", "step", "-> A(a,a), by substitution.", lambda: put(prem(H["r03"]), "b", "a"), H["r04"], [H["r03"]])
c78("r05", "step", "-> (x)A(x,x), which is r02.", lambda: gen(prem(H["r04"]), "a", "x"), H["r02"], [H["r04"]], note="r05 with the antecedent of r03 is r02, sign for sign")
c78("r06", "provable", "(x)(A(x) -> B(x)) -> ((x)A(x) -> (x)B(x)).", d06, H["r06"])
def d07():
    p10 = tc([ax_all(ant(H["r08"]), "a")], H["r10"]); q = ("ex","x",B("x"))
    p = tc([p10, ax_ex(q, "a")], I(A("a"), I(ant(H["r08"]), q))); return tc([exi(p, "a", "x")], H["r07"])
c78("r07", "provable", "(x)(A(x) -> B(x)) -> ((Ex)A(x) -> (Ex)B(x)).", d07, H["r07"], note="arrow and antecedent continue r06")
@claim("078", "r07.5", "reading", "The second (Ex), written over (x), is the right one.", "(all x. A(x) -> B(x)) -> ((ex x. A(x)) -> (all x. B(x)))  is not valid", "first: (Ex) over (x) (keep); the text as it stands passes in L45")
def _(): return bad(I(ant(H["r07"]), I(H["r07"][2][1], ("all","x",B("x"))))), "with (x): countermodel"
c78("r08", "axiom", "(x)(A(x) -> B(x)) -> (A(a) -> B(a)): instance of (x)A(x) -> A(a).", lambda: ax_all(ant(H["r08"]), "a"), H["r08"])
@claim("078", "r09", "other", "The struck beginning A(a) -> (x)A(x could not have been used.", "A(a) -> (all x. A(x))  is not valid", "bracket supplied; the formula is broken off and struck", )
def _(): return bad(rd(raw("078", "r09") + ")")), "countermodel with 2 things"
c78("r10", "step", "A(a) -> ((x)(A(x) -> B(x)) -> B(a)).", lambda: tc([prem(H["r08"])], H["r10"]), H["r10"], [H["r08"]], note="exchange of the antecedents")
c78("r11", "axiom", "(x)A(x) -> A(a).", lambda: ax_all(ant(H["r11"]), "a"), H["r11"])
c78("r12-r13", "step", "Under the line: from r10 and r11 by the chain inference.", lambda: chain(prem(H["r11"]), prem(H["r10"])), H["r13"], [H["r11"], H["r10"]])
c78("r14", "step", "-> ((x)(A(x) -> B(x)) -> (x)B(x)), the scheme for (x) behind two antecedents.", lambda: genp(prem(H["r13"])), H["r14"], [H["r13"]], note="importation, scheme, exportation; a stands in neither antecedent")
c78("r15.1-3", "step", "Exchange of the antecedents gives r06.", lambda: tc([prem(H["r14"])], H["r06"]), H["r06"], [H["r14"]])
def d15():
    q = ("ex","x",B("x")); p = tc([prem(H["r10"]), ax_ex(q, "a")], I(A("a"), I(ant(H["r08"]), q))); return tc([exi(p, "a", "x")], H["r07"])
c78("r15.5-8", "step", "Correspondingly for the existential sign: r07.", d15, H["r07"], [H["r10"]], note="with B(a) -> (Ex)B(x), the scheme for (Ex), exchange; r11 is not used")
def d18():
    P, Q = H["r18"][1][1:]; return gen(tc([ax_all(P, "a"), ax_all(Q, "a")], I(H["r18"][1], I(A("a"), C("a")))), "a", "x")
c78("r17-r18", "provable", "Formula for the first figure of inference (barbara).", d18, H["r18"])
def d20():
    P, Q = H["r20"][1][1:]; R = H["r20"][2]; return tc([exi(tc([ax_all(P, "a"), ax_ex(R, "a")], I(sb(Q[2], "x", "a"), I(P, R))), "a", "x")], H["r20"])
c78("r19-r20", "provable", "Formula for the second figure of inference.", d20, H["r20"])
b0 = ("var", "B")
c78("r21", "equivalence", "(x)(A(x) -> B) ~ ((Ex)A(x) -> B).", lambda: pullant("all", "x", A("x"), b0), H["r21"], note="first: a dot before ~ ; whether blot or separating dot, the bracketing is the same")
c78("r22", "equivalence", "(Ex)(A(x) -> B) ~ ((x)A(x) -> B).", lambda: pullant("ex", "x", A("x"), b0), H["r22"], note="needs a non-empty domain")
def nfpair(f, neg):
    l, r = f[1:]; c = lambda h: taut_(E(h, ("or", N(h[1]), h[2])))
    p = under(c, l); q = then(then(c(r), lambda g: side(1, lambda h: neg(h[1]), g)), lpull); return p, q
for r, neg in (("r21", negex), ("r22", negall)):
    @claim("078", f"r24 (for {r})", "equivalence", "Proof by setting up the normal form on both sides: the two sides come out the same.", "normal form of the left side = normal form of the right side of " + r, "steps: -> into v, rule 6, rule 4")
    def _(r=r, neg=neg):
        p, q = nfpair(H[r], neg); return p.f[2] == q.f[2] and is_prenex(p.f[2]) and thm(trans(p, sym(q)), H[r]), "both sides: " + s(p.f[2])

# ------------------------------------------------------------------ page 79
K = {r: pr("079", r) for r in ("r03", "r04", "r07")}; K["r08"] = pr("079", ("r08", [2]))
@claim("079", "r02-r04", "step", "Rule 1, binding of the free variables: from A(a,b) to (x)(Ey)A(x,y).", s(K["r03"]) + "  |-  " + s(K["r04"]))
def _():
    q = ("ex","y",A("a","y")); return thm(gen(tc([prem(K["r03"]), ax_ex(q, "b")], q), "a", "x", True), K["r04"], [K["r03"]]), "derived"
@claim("079", "r05-r06", "other", "The process can be undone only if universal signs alone are prefixed.", "for all 14 prefixes of 1 to 3 signs: prefix A(x..) gives A(a..) back exactly when every sign is all")
def _():
    back = []; tot = 0
    for n in (1, 2, 3):
        for ks in itertools.product(("all","ex"), repeat=n):
            f = A(*"xyz"[:n]); tot += 1
            for k, v in zip(ks[::-1], "xyz"[:n][::-1]): f = (k, v, f)
            if set(ks) == {"all"}:
                q = prem(f)
                for a in "abc"[:n]: q = tc([q, ax_all(q.f, a)], sb(q.f[2], q.f[1], a))
                if thm(q, A(*"abc"[:n]), [f]): back.append(ks)
            elif not noway(f, A(*"abc"[:n])): return False, f"no countermodel for {ks}"
    return len(back) == 3 and tot == 14, "3 derived back, 11 refuted with 2 things"
@claim("079", "r06-r08", "step", "Hence the passage from (x)(y)A(x,y) to A(a,b).", s(K["r07"]) + "  |-  " + s(K["r08"]))
def _():
    q = prem(K["r07"])
    for a in "ab": q = tc([q, ax_all(q.f, a)], sb(q.f[2], q.f[1], a))
    return thm(q, K["r08"], [K["r07"]]), "derived"
@claim("079", "r09-r10", "step", "Rule 2: universal or existential signs before both sides of an implication or an equivalence.", "A(a) -> B(a) |- (Qx)A(x) -> (Qx)B(x);  A(a) <-> B(a) |- (Qx)A(x) <-> (Qx)B(x);  Q = all, ex", "first: wording of r09 (r09.1+) read from the ink; no other reading to compute", earlier="allowed")
def _():
    ok = []
    for op, rule in (("imp", mono), ("iff", cong)):
        for k in ("all","ex"):
            h = (op, A("a"), B("a")); ok.append(thm(rule(k, prem(h), "a", "x"), (op, (k,"x",A("x")), (k,"x",B("x"))), [h]))
    return all(ok), "4 cases derived"
@claim("079", "r09-r10", "other", "Rule 2 is a rule, not a formula: the same sign must stand on both sides.", "A(a) -> B(a) does not give (ex x. A(x)) -> (all x. B(x)); (A(a) -> B(a)) -> ((all x. A(x)) -> (all x. B(x))) is not valid", "sharpens the claim; the page only says 'on both sides'")
def _():
    h = I(A("a"),B("a")); return noway(h, I(("ex","x",A("x")),("all","x",B("x")))) and bad(I(h, I(("all","x",A("x")),("all","x",B("x"))))), "both refuted with 2 things"
@claim("079", "r11", "step", "Corollary: transformations can be carried out behind universal and existential signs.", "A(a,b) <-> B(a,b)  |-  (Qx)(Ry)A(x,y) <-> (Qx)(Ry)B(x,y), all four Q, R", "first: Ausfuehrbarkeit for Ueberfuehrbarkeit (r11.2) is a matter of wording; both words name the same formulas", earlier="allowed")
def _():
    h = E(A("a","b"),B("a","b")); return all(thm(cong(k, cong(l, prem(h), "b","y"), "a","x"), E((k,"x",(l,"y",A("x","y"))),(k,"x",(l,"y",B("x","y")))), [h]) for k in ("all","ex") for l in ("all","ex")), "4 cases derived"
@claim("079", "r12", "equivalence", "Rule 3: exchange of consecutive universal signs, or of consecutive existential signs.", "(Qx)(Qy)A(x,y) <-> (Qy)(Qx)A(x,y), Q = all, ex;  the mixed case is not valid", "first: wording of r12.1+; the restriction to like signs is needed, unlike signs fail; text.md has no wording", earlier="allowed")
def _():
    a = all(thm(swap(k,"x","y",A("x","y")), E((k,"x",(k,"y",A("x","y"))),(k,"y",(k,"x",A("x","y"))))) for k in ("all","ex"))
    return a and bad(rd(r"(x)(Ey)A(x,y) \sim (Ey)(x)A(x,y)")), "2 derived, mixed case refuted"
@claim("079", "r13", "equivalence", "Rule 4: distribution of signs in front over members with separate variables.", "(Qx)(Ry)(A(x) op B(y)) <-> (Qx)A(x) op (Ry)B(y), all Q, R, op = &, |", "first: wording of r13.1+; 'separate variables' is needed: with a common variable (all, |) and (ex, &) fail (L70); members are those of & and v, for -> the sign before the antecedent changes", earlier="allowed")
def _():
    n = 0
    for op in ("and","or"):
        for k in ("all","ex"):
            for l in ("all","ex"):
                f = (op,(k,"x",A("x")),(l,"y",B("y"))); p = then(lpull(f), lambda t: under(rpull, t)); n += thm(sym(p), E((k,"x",(l,"y",(op,A("x"),B("y")))), f))
    return n == 8 and bad(rd(r"(x)(y)(A(x) \to B(y)) \sim ((x)A(x) \to (y)B(y))")), "8 cases derived; not for -> without change of sign"
@claim("079", "r14-r15", "equivalence", "Rule 5: universal signs over members of a conjunction, existential signs over members of a disjunction.", "(all x. A(x) & B(x)) <-> ...;  (ex x. A(x) | B(x)) <-> ...", "first: wording of r14.1+", earlier="allowed")
def _(): return all(thm(dist(k,op,"x",A("x"),B("x")), E((k,"x",(op,A("x"),B("x"))),(op,(k,"x",A("x")),(k,"x",B("x"))))) for k, op in (("all","and"),("ex","or"))), "both derived"
@claim("079", "r14-r15", "reading", "Conjunction goes with the universal, disjunction with the existential sign, not crosswise.", "(all x. A(x) | B(x)) <-> (all x. A(x)) | (all x. B(x));  (ex x. A(x) & B(x)) <-> (ex x. A(x)) & (ex x. B(x)):  not valid", "first: r14.1+ and r15.6; the exchanged reading fails, so of the two assignments this one is needed; text.md has no wording at r14", earlier="allowed")
def _(): return bad(rd(r"(x)(A(x) \vee B(x)) \sim (x)A(x) \vee (x)B(x)")) and bad(rd(r"(Ex)(A(x) \& B(x)) \sim (Ex)A(x) \& (Ex)B(x)")), "both crossed forms refuted with 2 things"
@claim("079", "r14.0+, r15.1", "other", "The brace marks rules 3-5 as transformations (equivalences); rules 1 and 2 are not.", "3-5: L67-L69;  A(a,b) <-> (all x. ex y. A(x,y))  and  (A(a) -> B(a)) <-> ((all x. A(x)) -> (all x. B(x)))  not valid", "first: r14.0+ 'Umformungen'; rule 6 is an equivalence too (L72) but stands outside the brace", earlier="allowed")
def _(): return bad(E(K["r03"], K["r04"])) and bad(E(I(A("a"),B("a")), I(("all","x",A("x")),("all","x",B("x"))))), "rules 1 and 2 refuted as equivalences"
@claim("079", "r16", "equivalence", "Rule 6, the negation of the signs.", "~(all x. A(x)) <-> (ex x. ~A(x));  ~(ex x. A(x)) <-> (all x. ~A(x))", "first: r16.1+ Bildung or Bindung: a word, no calculation decides it", earlier="allowed")
def _(): return thm(negall(("all","x",A("x"))), rd(r"\overline{(x)}A(x) \sim (Ex)\overline{A(x)}")) and thm(negex(("ex","x",A("x"))), rd(r"\overline{(Ex)}A(x) \sim (x)\overline{A(x)}")), "both derived"
@claim("079", "r02-r16", "count", "The list has six numbered rules.", "numbers 1) to 6) in the rows, in order")
def _():
    n = [int(m) for r in range(2, 18) for m in re.findall(r"\d+:(\d)\)", row("079", f"r{r:02d}"))]; return n == [1,2,3,4,5,6], str(n)
def rnd(R, d, free, k):
    if d == 0: return R.choice([("pred",p,(R.choice(free),)) for p in "AB"] + [("pred","C",(R.choice(free),R.choice(free)))])
    c = R.choice(("all","ex","all","ex","not","and","or","imp","iff"))
    if c in ("all","ex"): v = R.choice("xyz"); return (c, v, rnd(R, d-1, free + [v], k))
    if c == "not": return N(rnd(R, d-1, free, k))
    return (c, rnd(R, d-1, free, k), rnd(R, R.randrange(d), free, k))
@claim("079", "r17", "other", "With these rules the normal form can be set up (for every formula).", "200 random formulas F, depth 4: a theorem F <-> F', F' prenex", "a sample, not the proof (induction in proofs.md). Renaming is used and is not among the six: (all x. A(x)) | (all x. B(x)) has no prenex form with x as its only letter (32 forms tried, all refuted)")
def _():
    R = random.Random(79); n = 0
    while n < 200:
        f = rnd(R, 4, ["a"], 0)
        if len(show(f)) > 90: continue
        p = prenex(f)
        if not (is_(p, E(f, p.f[2])) and is_prenex(p.f[2]) and not p.hyps): return False, show(f)
        n += 1
    t = rd(r"(x)A(x) \vee (x)B(x)"); cells = list(itertools.product((True,False), repeat=2)); good = 0
    for bits in itertools.product((True,False), repeat=4):
        m = ("and", A("x"), N(A("x")))
        for c, b in zip(cells, bits):
            if b: m = ("or", m, ("and", A("x") if c[0] else N(A("x")), B("x") if c[1] else N(B("x"))))
        good += sum(not bad(E(t, (k,"x",m))) for k in ("all","ex"))
    return good == 0, "200 of 200 derived; without renaming impossible in general"
@claim("077", "r05", "other", "A struck remark of three outlines after r04.", "-", "not read by anybody; the step r04-r06 goes through without it (L26)", status="not checkable")
def _(): return None, "no text"
@claim("079", "r16.1+", "reading", "Bildung or Bindung der Negation.", "-", "first: a choice between two words, one outline; the rule computed in L72 is the same", earlier="-", status="not checkable")
def _(): return None, "a word, not a formula"
