"""python -I -B checks/run_all.py            one line a claim: number, PASS/FAIL/not checkable, what was computed
   python -I -B checks/run_all.py --ledger   also writes ledger.tsv"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from so import *
CL = []
def claim(page, place, kind, says, given, repair="-", ink="-", status="holds as read", earlier="-", note="-"):
    def d(f): CL.append((page, place, kind, says, given, repair, ink, status, earlier, note, f)); return f
    return d
def NC(page, place, kind, says, why, note="-"):
    claim(page, place, kind, says, "-", status="not checkable", note=note)(lambda: (None, why))
def wf(s, metas={}):
    try: return F(s, metas), ""
    except Bad as e: return None, str(e)
X, C_ = ("X", 0), ("C", 0)
imp = lambda a, b: ("imp", a, b)
# sample formulas for his Fraktur letters: v is the name of a formula variable without arguments, or a formula
def lit(v): return P(v) if isinstance(v, str) else v
S0 = {"v->v": lambda v: ("imp", lit(v), lit(v)), "v&C": lambda v: ("and", lit(v), P("C")), "not v": lambda v: ("not", lit(v)),
      "v or C": lambda v: ("or", lit(v), P("C")), "C->v": lambda v: ("imp", P("C"), lit(v)), "v~D(e)": lambda v: ("iff", lit(v), P("D", "e")),
      "v&(Ez)D(z)": lambda v: ("and", lit(v), ("ex", "z", P("D", "z")))}
S1 = {"(z)v(z)": lambda v: ("all", "z", P(v, "z")), "v(e)->(Ez)not v(z)": lambda v: ("imp", P(v, "e"), ("ex", "z", ("not", P(v, "z"))))}
SA = {**{k: (f, 0) for k, f in S0.items()}, **{k: (f, 1) for k, f in S1.items()}}
def lam(name, ar): ps = tuple("p%d" % i for i in range(ar)); return (ps, ("pred", name, ps))
def all_samples(fn, S=SA):
    """fn(sample formula function, arity) proves or decides; every sample has to pass"""
    for k, (f, ar) in S.items():
        if not fn(f, ar): return False, f"fails for A(v) = {k}"
    return True, len(S)
def pairs():
    for a, (f, i) in SA.items():
        for b, (g, j) in SA.items():
            if i == j: yield a, b, {"A": f, "B": g}, i

# ============================================================ page 115
def bindall(f, ar):
    t = assume(core(f("A"))); g = genc(t, ("A", ar)); return g.f[0] == "all" and mp(g, allE(g.f, lam("A", ar))).f == t.f
@claim(115, "r02", "step", "A free formula variable may be bound by a prefixed all-sign: from F(A) follows (X)F(X).", "premise F(A); rule; result (X)F(X), F = 9 sample contexts, X without and with one argument")
def _():
    ok, n = all_samples(bindall); return ok, f"derived in the proof checker for {n} sample contexts"
@claim(115, "r02", "step", "A free formula variable may be bound by a prefixed there-is-sign: from F(A) follows (EX)F(X).", "premise F(A); F(A) -> (EX)F(X); detachment")
def _():
    def f(g, ar):
        t = assume(core(g("A"))); q = ("ex", ar, close(t.f, "A", ar)); return mp(t, exI(q, lam("A", ar))).f == q
    ok, n = all_samples(f); return ok, f"derived for {n} sample contexts"
@claim(115, "r03", "step", "Conversely the all-sign may be left out: from (X)F(X) follows F(A).", "premise (X)F(X); (X)F(X) -> F(A); detachment", note="Said of the all-sign only; for the there-is-sign it would be false: (EX)X holds, A does not (computed as a control).")
def _():
    def f(g, ar):
        q = assume(("all", ar, close(core(g("A")), "A", ar))); return mp(q, allE(q.f, lam("A", ar))).f == core(g("A"))
    ok, n = all_samples(f); ctl = counter(F("(EX)X"), 2) is None and counter(F("A"), 2) is not None
    return ok and ctl, f"derived for {n} sample contexts; control: dropping (EX) is refuted"
def both(sign, conn):
    n = 0
    for a, b, m, ar in pairs():
        A, B = core(m["A"]("A")), core(m["B"]("A")); h = assume((conn, A, B)); l = lam("A", ar)
        qa, qb = (sign, ar, close(A, "A", ar)), (sign, ar, close(B, "A", ar))
        def one(h, A, B, qa, qb):
            if sign == "all": return gen(prop(imp(qa, B), h, allE(qa, l)), ("A", ar))
            return exgen(prop(imp(A, qb), h, exI(qb, l)), ("A", ar))
        t = one(prop(imp(A, B), h), A, B, qa, qb)
        if conn == "iff": t = prop(("iff", qa, qb), t, one(prop(imp(B, A), h), B, A, qb, qa))
        assert t.f == (conn, qa, qb); n += 1
    return True, f"derived for {n} pairs of sample contexts"
for sign, w in (("all", "all-sign"), ("ex", "there-is-sign")):
    for conn, u in (("imp", "implication"), ("iff", "equivalence")):
        claim(115, "r03-r04", "step", f"The {w} may be put before both sides of an {u}.", f"premise F(A) {'->' if conn=='imp' else '~'} G(A); result the same with {'(X)' if sign=='all' else '(EX)'} before both sides")(lambda s=sign, c=conn: both(s, c))
RIGHT = r"(X)(\mathfrak{A}(X) \& \mathfrak{B}(X)) \sim (X)\mathfrak{A}(X) \& (X)\mathfrak{B}(X)"
def valid_pairs(s, N=2):
    n = 0
    for a, b, m, ar in pairs():
        if counter(F(s, m), N): return False, f"countermodel for {a} / {b}"
        n += 1
    return True, f"no countermodel up to {N} things, {n} pairs of sample contexts"
@claim(115, "r06.1", "equivalence", "Distribution of the all-sign over a conjunction, as the line has it.", "the formula of r06.1 verbatim; both Fraktur letters = sample contexts",
       repair=r"r06.1: right side $(X)(\mathfrak{A}(X) \& X \mathfrak{B}(X))$ -> $(X)\mathfrak{A}(X) \& (X)\mathfrak{B}(X)$", ink="not shown 97", status="fails on the paper",
       note="Not a formula: a bare X stands before Fraktur B. The ink shows exactly this: opening bracket after the second (X), X without brackets, two closing brackets at the end. Slip of the pen for the distribution the text announces (L09). Computed: also the smallest repair, brackets round that X only, giving (X)(A(X) & (X)B(X)), is true, so the calculation alone does not decide what he meant; r05 does. No change of the reading.")
def _():
    f, e = wf(tok(115, "r06.1"), {"A": S0["v&C"], "B": S0["not v"]})
    r2 = valid_pairs(r"(X)(\mathfrak{A}(X) \& \mathfrak{B}(X)) \sim (X)(\mathfrak{A}(X) \& (X)\mathfrak{B}(X))")[0]
    return f is not None, f"not well formed ({e}); with (X) for X it would hold: {r2}"
@claim(115, "r05-r06", "provable", "The all-sign is distributed over the members of a conjunction.", "(X)(A(X)&B(X)) ~ (X)A(X) & (X)B(X)", note="The line r06 with the slip put right (L08).")
def _():
    n = 0
    for a, b, m, ar in pairs():
        g = F(RIGHT, m); L, R = g[1], g[2]; l = lam("A", ar)
        t1 = allE(L, l); A, B = t1.f[2][1:]
        x = gen(prop(imp(L, A), t1), ("A", ar)); y = gen(prop(imp(L, B), t1), ("A", ar))
        z = gen(prop(imp(R, ("and", A, B)), allE(R[1], l), allE(R[2], l)), ("A", ar))
        assert prop(g, x, y, z).f == g; n += 1
    return True, f"derived for {n} pairs of sample contexts"
@claim(115, "r07", "provable", "Correspondingly the there-is-sign over a disjunction.", "(EX)(A(X) v B(X)) ~ (EX)A(X) v (EX)B(X)", note="Control: the crossed forms, there-is over & and all over v, are refuted; so the pairing named in r05 is the right one.")
def _():
    n = 0
    for a, b, m, ar in pairs():
        g = F(r"(EX)(\mathfrak{A}(X) \lor \mathfrak{B}(X)) \sim (EX)\mathfrak{A}(X) \lor (EX)\mathfrak{B}(X)", m); L, R = g[1], g[2]; l = lam("A", ar)
        t1 = exI(L, l); A, B = t1.f[1][1:]
        x = exgen(prop(imp(A, L), t1), ("A", ar)); y = exgen(prop(imp(B, L), t1), ("A", ar))
        z = exgen(prop(imp(("or", A, B), R), exI(R[1], l), exI(R[2], l)), ("A", ar))
        assert prop(g, x, y, z).f == g; n += 1
    m = {"A": lambda v: P(v), "B": S0["not v"]}
    c1 = counter(F(r"(EX)(\frA(X) \& \frB(X)) \sim (EX)\frA(X) \& (EX)\frB(X)", m), 1); c2 = counter(F(r"(X)(\frA(X) \lor \frB(X)) \sim (X)\frA(X) \lor (X)\frB(X)", m), 1)
    return bool(c1 and c2), f"derived for {n} pairs; crossed forms refuted in one thing"
@claim(115, "r07", "provable", "The negation is formed as in the calculus of things: not-(X) is (EX)-not and not-(EX) is (X)-not.", "~(X)A(X) ~ (EX)~A(X);  ~(EX)A(X) ~ (X)~A(X)")
def _():
    def f(g, ar):
        A = core(g("A")); l = lam("A", ar); c = close(A, "A", ar); al, ex = ("all", ar, c), ("ex", ar, c); al_, ex_ = ("all", ar, ("not", c)), ("ex", ar, ("not", c)); v = ("A", ar)
        t = gen(prop(imp(("not", ex_), A), exI(ex_, l)), v); u = exgen(prop(imp(("not", A), ("not", al)), allE(al, l)), v)
        a = prop(("iff", ("not", al), ex_), t, u)
        t = gen(prop(imp(("not", ex), ("not", A)), exI(ex, l)), v); u = exgen(prop(imp(A, ("not", al_)), allE(al_, l)), v)
        return a and prop(("iff", ("not", ex), al_), t, u)
    ok, n = all_samples(f); return bool(ok), f"both derived for {n} sample contexts"
def prenex(f, c=[0]):
    """list of signs and a kernel, bound variables given new names"""
    k = f[0]
    if k in ("all", "ex"):
        c[0] += 1; n = f"q{c[0]}" if f[1] is None else f"Q{c[0]}"
        p, m = prenex(inst(f, n if f[1] is None else lam(n, f[1]))); return [(k, f[1], n)] + p, m
    if k == "iff": return prenex(("and", ("imp", f[1], f[2]), ("imp", f[2], f[1])))
    fl = lambda p: [("ex" if a == "all" else "all", b, n) for a, b, n in p]
    if k == "not": p, m = prenex(f[1]); return fl(p), ("not", m)
    if k in ("and", "or", "imp"):
        p, m = prenex(f[1]); q, o = prenex(f[2]); return (fl(p) if k == "imp" else p) + q, (k, m, o)
    return [], f
@claim(115, "r08", "equivalence", "Every formula has a normal form with all signs, of both sorts, in front.", "a program brings 5 sample formulas (the definition of Z, the identity equivalence, r20 of page 118, two mixed ones) to normal form and compares", note="Samples only; the general proof is the one for the calculus of things, by the rules of L04-L11.")
def _():
    for s in [tok(116, "r15.2"), tok(118, "r20.1"), "(X)(X(a) -> (Ey)X(y)) ~ (EX)(y)X(y)", "(x)(EX)(X(x) & (Y)(Y(x) v C))".replace("v", r"\lor"), "(X)[X(a) & (x)(y)(X(x) & Sq(x,y) \\seq X(y)) \\seq X(b)]"]:
        f = F(s.replace("->", r"\to").replace("~", r"\sim").replace("Sq(x,y) \\seq", "Sq(x,y) \\seq")); p, m = prenex(f); g = m
        for q, kd, n in reversed(p): g = (q, kd, close(g, n, kd))
        if not (p and counter(("iff", f, g), 2) is None): return False, s
    return True, "5 formulas: normal form found, no countermodel to the equivalence up to 2 things"
def swap(sign, k1, k2):
    n1, n2 = (("A", k1) if k1 is not None else "a"), (("B", k2) if k2 is not None else "b")
    a = P("A", *(["b"] if k1 == 1 and k2 is None else ["d"][:k1 or 0])) if k1 is not None else P("R", "a", "b" if k2 is None else "c")
    b = P("B", *(["a"] if k2 == 1 and k1 is None else ["d"][:k2 or 0])) if k2 is not None else P("R", "b", "a" if k1 is None else "c")
    K = core(("iff", ("imp", a, b), P("D")))
    nm = lambda n: n if isinstance(n, str) else n[0]; tm = lambda n: n if isinstance(n, str) else lam(*n)
    Q = lambda v, w: (sign, k1 if v == n1 else k2, close((sign, k1 if w == n1 else k2, close(K, nm(w), k1 if w == n1 else k2)), nm(v), k1 if v == n1 else k2))
    def one(v, w):       # Q(v,w) -> Q(w,v)
        q, r = Q(v, w), Q(w, v)
        if sign == "all":
            i = inst(q, tm(v)); t = prop(imp(q, K), allE(q, tm(v)), allE(i, tm(w))); t = gen(gen(t, v), w)
        else:
            i = inst(r, tm(w)); t = prop(imp(K, r), exI(r, tm(w)), exI(i, tm(v))); t = exgen(exgen(t, w), v)
        assert t.f == imp(q, r); return t
    return prop(("iff", Q(n1, n2), Q(n2, n1)), one(n1, n2), one(n2, n1))
@claim(115, "r08", "provable", "Neighbouring all-signs may be exchanged, and neighbouring there-is-signs.", "(X)(Y)K ~ (Y)(X)K and (EX)(EY)K ~ (EY)(EX)K, X and Y without or with one argument, K a sample kernel", note="Holds for signs of the same kind. Control: (X)(EY)(X~Y) -> (EY)(X)(X~Y) is refuted. The line does not say 'of the same kind' in so many words.")
def _():
    n = sum(1 for s in ("all", "ex") for i in (0, 1) for j in (0, 1) if swap(s, i, j))
    c = counter(F(r"(X)(EY)(X \sim Y) \to (EY)(X)(X \sim Y)"), 1); return n == 8 and c is not None, f"{n} cases derived; unlike signs refuted"
def ctx(place): return tok(115, place)
@claim(115, "r10-r12", "step", "From (X)F(X) one gets F(A), by substitution F(A(a)), then (x)F(A(x)), then (X)(x)F(X(x)).", "the five formulas of r10.1, r10.5, r11.1, r11.3, r12.1 verbatim, F = 7 sample contexts", note="X has no argument in the first formula and one in the last; so A also changes its number of places in the substitution.")
def _():
    for k, g in S0.items():
        m = {"A": g}; f = [F(ctx(p), m) for p in ("r10.1", "r10.5", "r11.1", "r11.3", "r12.1")]
        t = assume(f[0]); t = mp(t, allE(f[0], lam("A", 0))); assert t.f == f[1]
        t = subst(t, ("A", 0), ((), core(P("A", "a")))); assert t.f == f[2]
        t = genc(t, "a"); assert t.f == f[3]
        t = genc(t, ("A", 1)); assert t.f == f[4]
    return True, "each formula derived from the one before, 7 sample contexts"
@claim(115, "r13", "step", "Example: from A -> A one gets (X)(x)(X(x) -> X(x)).", "r13.3 and r13.7 verbatim; substitution of A(a), binding of a, binding of A")
def _():
    t = prop(F(ctx("r13.3"))); t = genc(genc(subst(t, ("A", 0), ((), core(P("A", "a")))), "a"), ("A", 1)); return t.f == F(ctx("r13.7")), "derived"
@claim(115, "r14.5", "other", "The formula from which the other order of binding starts is F(A(a)).", "r14.5 verbatim", repair=r"r14.5: $\mathfrak{A} A(a)$ -> $\mathfrak{A}(A(a))$", ink="not shown 96", status="fails on the paper",
       note="As written the bracket of the argument is missing; the ink has it so (Fraktur letter, space, script A(a), no outer bracket). An abbreviation or slip; r11.1 has the full form and L17 goes through with it. No change of the reading.")
def _():
    f, e = wf(ctx("r14.5"), {"A": S0["not v"]}); return f is not None, f"not well formed: {e}"
@claim(115, "r14-r15", "step", "From F(A(a)) one can also first bind A, (X)F(X(a)), and then a, (x)(X)F(X(x)).", "premise F(A(a)) (r14.5 completed as r11.1); r14.8, r15.3 verbatim")
def _():
    for g in S0.values():
        m = {"A": g}; t = genc(assume(F(ctx("r11.1"), m)), ("A", 1)); assert t.f == F(ctx("r14.8"), m); t = genc(t, "a"); assert t.f == F(ctx("r15.3"), m)
    return True, "derived for 7 sample contexts"
@claim(115, "r15-r16", "provable", "Neighbouring all-signs may be exchanged also between a variable for things and a formula variable.", "(X)(x)F(X(x)) ~ (x)(X)F(X(x)); and kernels in which X and x stand apart", note="Control: (x)(EX) and (EX)(x) may not be exchanged: (x)(EX)((y)(X(y)~y=x)) -> (EX)(x)(same) fails in two things.")
def _():
    for g in S0.values():
        m = {"A": g}; q, r = F(ctx("r12.1"), m), F(ctx("r15.3"), m); K = F(ctx("r11.1"), m)
        i = inst(q, lam("A", 1)); t = gen(gen(prop(imp(q, K), allE(q, lam("A", 1)), allE(i, "a")), ("A", 1)), "a")
        i = inst(r, "a"); u = gen(gen(prop(imp(r, K), allE(r, "a"), allE(i, lam("A", 1))), "a"), ("A", 1))
        assert prop(("iff", q, r), t, u)
    swap("all", None, 1); swap("all", None, 0); swap("ex", None, 1)
    c = counter(F(r"(x)(EX)(y)(X(y) \sim y=x) \to (EX)(x)(y)(X(y) \sim y=x)"), 2)
    return c is not None and c[0] == 2, "derived for 7 sample contexts and 3 further kernels; unlike signs refuted in 2 things"
NC(115, "r01", "other", "The rules are entirely the same as for the calculus of things.", "a statement about the whole calculus; its cases are L01-L13", "Every rule he lists afterwards passes.")
@claim(115, "r17", "other", "The former lemma holds again (which lemma is not said).", "taken as Skolem's lemma of page 095: (x)A(x) ~ (X)[(x)(A(x) -> X(x)) -> (x)X(x)]", status="not checkable", note="The page names no formula; the identification comes from the first reader. Computed for it: the lemma is a provable equivalence, derived in the checker, so nothing speaks against the identification.")
def _():
    g = F(r"(x)A(x) \sim (X)[(x)(A(x) \to X(x)) \to (x)X(x)]"); L, R = g[1], g[2]
    H = F(r"(x)(A(x) \to B(x))"); aB = F("(x)B(x)")
    t = gen(prop(imp(("and", L, H), F("B(a)")), allE(L, "a"), allE(H, "a")), "a"); t = gen(prop(imp(L, imp(H, aB)), t), ("B", 1))
    u = allE(R, lam("A", 1)); u = prop(imp(R, L), u, genc(prop(F(r"A(a) \to A(a)")), "a"))
    assert prop(g, t, u); return None, "no formula on the page; in the form of Skolem's lemma it is derived"

# ============================================================ page 116
f6 = lambda p: F(tok(116, p))
LEIB = lambda: assume(f6("r18.11"))
SYM = r"a = b \to (A(b) \to A(a))"
IDL = r"a = b \to (X)(X(a) \to X(b))"
@claim(116, "r02-r03", "provable", "From the second axiom of identity: a = b -> (X)(X(a) -> X(b)).", "axiom a=b -> (A(a)->A(b)); binding of A in the consequent (the formula runs over r03.1 and r02.1)")
def _():
    f = F(tok(116, "r03.1").strip("$") + " " + tok(116, "r02.1").strip("$")); return gen(LEIB(), ("A", 1)).f == f, "derived by one binding"
@claim(116, "r10.1", "provable", "(X)(X(a) -> X(b)) -> (A(a) -> A(b)).", "leaving out the all-sign")
def _(): f = f6("r10.1"); return allE(f[1], lam("A", 1)).f == f, "instance of (X)F(X) -> F(A)"
def L4():
    t = subst(allE(f6("r10.1")[1], lam("A", 1)), ("A", 1), (("c",), core(("eq", "a", "c")))); return t
@claim(116, "r12-r13", "step", "Substituting a = c for A(c) in r10 gives (X)(X(a) -> X(b)) -> (a = a -> a = b).", "r10.1, substitution r12.2/r12.4, result r13.1 verbatim", note="The bound X in the antecedent is not touched.")
def _(): return L4().f == f6("r13.1"), "the substitution gives r13.1 sign for sign"
@claim(116, "r14.4", "step", "From this: (X)(X(a) -> X(b)) -> a = b.", "r13.1 and the axiom a = a")
def _(): return prop(f6("r14.4"), L4(), assume(F("a = a"))).f == f6("r14.4"), "follows propositionally from r13.1 and a = a"
@claim(116, "r15.2", "provable", "Hence a = b ~ (X)(X(a) -> X(b)).", "r03/r02 and r14.4")
def _():
    g = f6("r15.2"); prop(g, gen(LEIB(), ("A", 1)), L4(), assume(F("a = a"))); return counter(g, 3) is None, "derived; no countermodel up to 3 things"
@claim(116, "r05-r06", "step", "By contraposition a = b -> (~A(b) -> ~A(a)).", "r05.1; r06.1 replaces the consequent of r05.1 (the second line continues after a = b)", note="Taken as one formula grouped to the right the two lines are a tautology as well.")
def _():
    a = F(tok(116, "r05.1").strip("$").replace("[", "")); c = F(r"a = b " + tok(116, "r06.1").strip("$")); assert prop(c, assume(a))
    prop(F(r"a = b \to ((A(a) \to A(b)) " + tok(116, "r06.1").strip("$") + ")")); return True, "propositional consequence; grouped to the right as one formula a tautology"
@claim(116, "r07", "step", "Putting ~A(c) for A(c) turns this into a = b -> (A(b) -> A(a)).", "substitution r07.2/r07.4 in r05-r06, double negations removed", note="The result is not written out; it is what r08 needs.")
def _():
    t = assume(F(r"a = b " + tok(116, "r06.1").strip("$"))); t = subst(t, ("A", 1), (("c",), F(tok(116, "r07.4")))); return prop(F(SYM), t).f == F(SYM), "substitution made, double negations removed by truth table"
def sym(): return prop(F(SYM), subst(LEIB(), ("A", 1), (("c",), F(r"\overline{A(c)}"))))
@claim(116, "r08.1", "step", "Binding A: a = b -> (X)(X(b) -> X(a)).", "from r07")
def _(): return gen(sym(), ("A", 1)).f == f6("r08.1"), "derived by one binding"
@claim(116, "r09.1", "step", "And so a = b -> (X)(X(a) ~ X(b)).", "from r03 and r08; r09.1 taken after a = b", note="Hence the one arrow in r15 gives the double one.")
def _():
    f = F("a = b " + tok(116, "r09.1").strip("$").rstrip("]")); t = gen(prop(F(r"a = b \to (A(a) \sim A(b))"), LEIB(), sym()), ("A", 1)); return t.f == f, "derived"
def noeq(f):
    D = F(r"(X)(X(a) \to X(b))")
    def go(f):
        if f[0] == "eq":  # arguments may be bound outside: shift by one under (X)
            s = lambda a: a + 1 if isinstance(a, int) else a
            return ("all", 1, ("imp", ("pred", 0, (s(f[1]),)), ("pred", 0, (s(f[2]),))))
        if f[0] == "pred": return f
        if f[0] in ("all", "ex"): return (f[0], f[1], go(f[2]))
        return (f[0],) + tuple(go(x) for x in f[1:])
    assert go(("eq", "a", "b")) == D; return go(f)
@claim(116, "r16-r17", "provable", "With r15 as definition of identity, a = a is derivable.", "a = a replaced by (X)(X(a) -> X(a)); no axiom of identity used")
def _(): return genc(prop(F(r"A(a) \to A(a)")), ("A", 1)).f == noeq(F("a=a")), "derived without axioms"
@claim(116, "r16-r17", "provable", "With r15 as definition of identity, a = b & a = c -> b = c is derivable.", "every = replaced by its definition; no axiom of identity used", note="The other axiom, a = b -> (A(a) -> A(b)), is then r10 itself.")
def _():
    f = noeq(F(r"a = b \& a = c \to b = c")); ab, ac = f[1][1], f[1][2]
    s = subst(allE(ab, lam("A", 1)), ("A", 1), (("c",), F(r"\overline{A(c)}")))
    t = gen(prop(imp(f[1], F(r"A(b) \to A(c)")), s, allE(ac, lam("A", 1))), ("A", 1)); return t.f == f, "derived without axioms"
@claim(116, "r18-r19", "other", "The essential thing is that the consequent A(a) -> A(b) can be used as a premise once A is bound.", "bound: (X)(X(a)->X(b)) -> a=b;  free: (A(a)->A(b)) -> a=b", note="The second is refuted, the first derived: the binding is indeed what matters.")
def _():
    c = counter(F(r"(A(a) \to A(b)) \to a = b"), 2); return c is not None and counter(f6("r14.4"), 3) is None, "with free A a countermodel in 2 things, with bound X none up to 3 (and derived, L24)"
NC(116, "r20", "other", "Such definitions are unsatisfactory in content; standpoint of set theory; totality of the logical functions.", "a judgement in key words, no formula")

# ============================================================ page 117
f7 = lambda p: F(tok(117, p))
UNI = r"(x)(y)(z)(Sq(x,y) \& Sq(x,z) \to y = z) \& (x)(y)(z)(Sq(x,z) \& Sq(y,z) \to x = y)"
@claim(117, "r05-r06", "axiom", "Axioms: Sq is one-one, everything has a successor, 0 has no predecessor.", UNI + " with r05.8 and r06.1", note="No finite model, as it must be for a number series; that the natural numbers with the successor are a model is evident. 'Umkehrbar eindeutig' is needed only in the direction 'different things have different successors'; without it a model with 2 things appears (computed).")
def _():
    f = ("and", F(UNI), ("and", f7("r05.8"), f7("r06.1"))); g = ("and", f7("r05.8"), f7("r06.1"))
    inj = F(r"(x)(y)(z)(Sq(x,z) \& Sq(y,z) \to x = y)"); assert satis(("and", inj, g), 3) is None
    return satis(f, 3) is None and satis(g, 2) is not None, "no model with 1 to 3 things; without one-one a model with 2"
@claim(117, "r07.4", "axiom", "Or without a proper name: there is something that follows nothing.", "r07.4 follows from r06.1; with one-one and r05.8 again no finite model", note="It does not say that there is only one such thing.")
def _():
    q = f7("r07.4"); t = exI(q, "0"); ok = t.f[1] == f7("r06.1")
    return ok and satis(("and", F(UNI), ("and", f7("r05.8"), q)), 3) is None, "r06.1 -> r07.4 is an instance of the there-is rule; no model with 1 to 3 things"
def reach(n, Sq, o):
    R = {o}
    while True:
        N = R | {y for x, y in Sq if x in R}
        if N == R: return R
        R = N
def structs(N):
    for n in range(1, N+1):
        for S in preds(n, 2):
            for o in range(n): yield n, S, o
@claim(117, "r09.1", "axiom", "Complete induction: A(0) & (x)(y)(A(x) & Sq(x,y) -> A(y)) -> A(a).", "r09.1 verbatim, A and a arbitrary: true in exactly those domains in which every thing is reached from 0 by steps Sq", note="All 1570 structures with 1 to 3 things.")
def _():
    f = f7("r09.1"); q = genc(assume(f), ("A", 1)).f; q = ("all", None, close(q, "a", None)); k = 0
    for n, S, o in structs(3):
        k += 1
        if ev(q, n, {("Sq", 2): S, "0": o}) != (len(reach(n, S, o)) == n): return False, str((n, S, o))
    return True, f"agrees with 'every thing reached from 0' in {k} structures"
ZB = f7("r16.3")[2]
def xZ(f): return tr(f, keepA, lambda n, a, d: apply((("a",), ZB), a, d) if n == "Z" else ("pred", n, a))
@claim(117, "r12-r14, r16.3", "equivalence", "Definition of being a number: Z(a) ~ (X)[X(0) & (x)(y)(X(x) & Sq(x,y) -> X(y)) -> X(a)].", "the right side of r16.3 evaluated for every a", note="It defines 'reached from 0 by steps Sq', that is, being a number, 0 included.")
def _():
    k = 0
    for n, S, o in structs(3):
        R = reach(n, S, o)
        for a in range(n):
            k += 1
            if ev(ZB, n, {("Sq", 2): S, "0": o, "a": a}) != (a in R): return False, str((n, S, o, a))
    return True, f"right side true exactly for the things reached from 0, {k} cases with up to 3 things"
@claim(117, "r11.4", "reading", "Dedekind takes the formula 'for the definition of the number one'.", "Z(a) of r16.3 holds of the successor of 0 and of nothing else", repair="r11.4: eins -> Seins", ink="shown 93", status="holds with a change the ink shows", earlier="required",
       note="first. The formula holds of 0 and of all numbers, so it does not define the number one (in a model of the axioms 0 is not a successor, r06, but Z(0) is derivable, L40); with 'des Zahl-Seins' the sentence says what L37 computes, and r14 ('Zahl sein') repeats it.")
def _():
    for n, S, o in structs(3):
        R = {a for a in range(n) if ev(ZB, n, {("Sq", 2): S, "0": o, "a": a})}
        if R != {y for x, y in S if x == o}: return False, f"refuted in {n} thing(s): Z holds of 0, which is not one"
    return True, "-"
@claim(117, "r15", "step", "For the converse 'if it holds for all A, a is a number' the variable A has to be bound.", "bound: (X)[..X(a)] -> Z(a);  free: [..A(a)] -> Z(a)", note="With free A the converse is refuted, so the binding is necessary.")
def _():
    f = imp(f7("r09.1"), ZB); c = counter(f, 2); return c is not None, f"with free A a countermodel in {c[0]} things; with bound X an identity"
H = F(r"(x)(y)(A(x)\,\&\,Sq(x,y) \seq A(y))"); IND = f7("r09.1")
@claim(117, "r17.5", "provable", "Z(0) can be derived.", "definition r16.3, no axiom on Sq", note="Proof not on the page.")
def _():
    f = IND[1]; t = genc(prop(imp(f, F("A(0)"))), ("A", 1)); return t.f == xZ(f7("r17.5")), "derived from the definition alone"
def Zstep():
    Za = xZ(F("Z(a)")); t = allE(Za, lam("A", 1)); h1 = allE(H, "a"); h2 = allE(inst(H, "a"), "b"); sq = F("Sq(a,b)")
    return gen(prop(imp(("and", Za, sq), imp(IND[1], F("A(b)"))), t, h1, h2), ("A", 1))
@claim(117, "r18.2", "provable", "Further (x)(y)(Z(x) & Sq(x,y) -> Z(y)).", "definition r16.3, no axiom on Sq", note="Proof not on the page.")
def _(): return genc(genc(Zstep(), "b"), "a").f == xZ(f7("r18.2")), "derived from the definition alone"
@claim(117, "r19.2", "reading", "Or: the same with free variables.", "r19.2 verbatim", repair=r"r19.2: $Z(a)\,\&\, Sq(a,b) \seq Z(b))$. -> $Z(a)\,\&\, Sq(a,b) \seq Z(b)$.", ink="shown 97", status="holds with a change the ink shows", earlier="required",
       note="first. Of all one-bracket deletions the program finds only this formula well formed.")
def _():
    s = tok(117, "r19.2").strip("$.").rstrip("$"); f, e = wf(s); good = {core(named(s[:i] + s[i+1:])) for i, c in enumerate(s) if c in "()" and wf(s[:i] + s[i+1:])[0]}
    return f is not None, f"not well formed ({e}); one deletion gives {len(good)} formula(s)"
@claim(117, "r19.2", "provable", "Z(a) & Sq(a,b) -> Z(b).", "r19.2 without the surplus bracket", repair="that of L42", ink="shown 97", status="holds with a change the ink shows", note="Same content as r18: each from the other by binding and leaving out (x)(y).")
def _(): return Zstep().f == xZ(F(r"Z(a)\,\&\, Sq(a,b) \seq Z(b)")), "derived from the definition alone"
@claim(117, "r06", "other", "Struck out on the paper after r06 (first reader's report): the axiom that everything but 0 has a predecessor.", r"(x)(\overline{x = 0} -> (Ey)Sq(y,x)) from r09.1 by putting c = 0 v (Ey)Sq(y,c) for A(c)", note="The struck-out formula is not in text.md; it is taken from the first reader. It follows from induction, so it is superfluous: a reason for the deletion.")
def _():
    lm = (("c",), F(r"c = 0 \lor (Ey)Sq(y,c)")); t = subst(assume(IND), ("A", 1), lm); G = F(r"a = 0 \lor (Ey)Sq(y,a)")
    e = F("(Ey)Sq(y,b)"); u = genc(genc(prop(inst(inst(t.f[1][2], "a"), "b"), exI(e, "a")), "b"), "a")
    r = genc(prop(F(r"\overline{a = 0} \seq (Ey)Sq(y,a)"), t, u, assume(F("0 = 0"))), "a"); return r.f == F(r"(x)(\overline{x = 0} \seq (Ey)Sq(y,x))"), "derived from the induction axiom and 0 = 0"

# ============================================================ page 118
def addbr(s):
    """all closed formulas that arise by putting in one bracket"""
    s = s.strip("$"); return {f for i in range(len(s)+1) for f in [wf(s[:i] + ")" + s[i:])[0]] if f}
SM = [r"A(x) \lor \overline{A(x)}", r"A(x)", r"A(x) \to (Ey)A(y)", r"(Ey)(A(y) \& \overline{A(x)})", r"(Ey)A(y) \& (Ey)\overline{A(y)}"]
def repr_(ex, qv="x"):
    """validity (satisfiability) in a domain of n things against truth of the formula with bound X"""
    for s in SM:
        f = F("(x)(" + s + ")"); g = F(("(EX)" if ex else "(X)") + f"({qv})(" + s.replace("A(", "X(").replace("(x)", f"({qv})").replace("y", "z") + ")")
        for n in (1, 2, 3):
            v = [ev(f, n, {("A", 1): p}) for p in preds(n, 1)]
            if (any(v) if ex else all(v)) != ev(g, n, {}): return False
    return True
BR = "first. One closing bracket is missing in the transcription; the ink has the long closing bracket after the negation bar."
for place, rep in (("r02.5", r"$(x)(A(x) \lor \overline{A(x)})$"), ("r03.6", r"$(X)(x)(X(x) \lor \overline{X(x)})$"), ("r10.1", r"$(y)(A(y) \lor \overline{A(y)})$.")):
    @claim(118, place, "reading", {"r02.5": "The formula whose validity is considered.", "r03.6": "The formula that represents this validity.", "r10.1": "The formula that then stands on the left."}[place], f"{place} verbatim",
           repair=f"{place}: {{as read}} -> {rep}", ink="shown 97", status="holds with a change the ink shows", earlier="required", note=BR + (" The point after it is in the ink too." if place == "r10.1" else ""))
    def _(place=place, rep=rep):
        s = tok(118, place); f, e = wf(s); c = {g for g in addbr(s) if not any(isinstance(z, str) for z in free(g))}
        assert F(rep) in c; return f is not None, f"not well formed ({e}); the repaired formula is the only one-bracket completion without a free thing-variable: {len(c) == 1}"
@claim(118, "r02-r03", "equivalence", "The validity of (x)(A(x) v ~A(x)) is represented by (X)(x)(X(x) v ~X(x)).", "domain by domain: the first true for every A <=> the second true; 5 sample formulas", repair="those of L45 and L46", ink="shown 97", status="holds with a change the ink shows")
def _(): return repr_(False), "agree for 5 formulas, domains of 1 to 3 things"
@claim(118, "r04", "equivalence", "The satisfiability of (x)A(x) is represented by (EX)(x)X(x).", "domain by domain: the first true for some A <=> the second true; 5 sample formulas")
def _(): assert repr_(True); return F(tok(118, "r04.5")) == F("(EX)(x)X(x)") and satis(F(tok(118, "r04.3")), 1) is not None, "agree for 5 formulas, domains of 1 to 3 things"
VX = F(r"(X)(x)(X(x) \lor \overline{X(x)})"); EXx = F(tok(118, "r04.5"))
@claim(118, "r05", "provable", "The first of the two formulas is provable, and that without more ado.", "(X)(x)(X(x) v ~X(x)): truth table, two bindings", repair="that of L46", ink="shown 97", status="holds with a change the ink shows")
def _(): return genc(genc(prop(F(r"A(a) \lor \overline{A(a)}")), "a"), ("A", 1)).f == VX, "derived: identity of the propositional calculus, bind a, bind A"
@claim(118, "r08.1", "provable", "(y)A(y) -> (EX)(x)X(x) is a formula of the calculus.", "instance of F(A) -> (EX)F(X), r08.1 verbatim")
def _(): return exI(EXx, lam("A", 1)).f == F(tok(118, "r08.1")), "instance of the there-is rule (alphabetic variants counted as equal)"
@claim(118, "r09-r10", "step", "Putting A(c) v ~A(c) for A(c), one has (y)(A(y) v ~A(y)) on the left.", "substitution r09.2/r09.7 in r08.1", repair="that of L47", ink="shown 97", status="holds with a change the ink shows")
def _(): t = subst(exI(EXx, lam("A", 1)), ("A", 1), (("c",), F(tok(118, "r09.7")))); return t.f == imp(F(r"(y)(A(y) \lor \overline{A(y)})"), EXx), "the substitution gives exactly this antecedent, the consequent unchanged"
@claim(118, "r10-r11, r05", "step", "That formula is derivable, so the antecedent can be left out and the second formula, (EX)(x)X(x), is provable.", "derivation of the antecedent, detachment", repair="that of L47", ink="shown 97", status="holds with a change the ink shows")
def _():
    t = subst(exI(EXx, lam("A", 1)), ("A", 1), (("c",), F(tok(118, "r09.7")))); a = genc(prop(F(r"A(a) \lor \overline{A(a)}")), "a"); return mp(a, t).f == EXx, "derived"
for place, r in (("r04.5", "$(EX)(y)X(y)$."), ("r08.1", r"$(y)A(y) \seq (EX)(y)X(y)$")):
    @claim(118, place, "reading", "Which bound variable stands in the consequent, x or y.", f"{place} as read against {r}", earlier="allowed",
           note="first. The proposal only renames a bound variable; no calculation can decide between them. " + ("With y the formula is sign for sign the case of F(A) -> (EX)F(X), with x up to renaming." if place == "r08.1" else ""))
    def _(place=place, r=r): return F(tok(118, place)) == F(r), "both readings are the same formula up to the name of a bound variable; both pass"
@claim(118, "r12-r14", "other", "In place of the assertion of validity or satisfiability we now have the provability of the corresponding formula with bound formula variables.", "(Ex)A(x) & (Ex)~A(x): satisfiable; (EX)[(Ex)X(x) & (Ex)~X(x)] false in one thing, so not provable", status="not checkable",
       note="A programme, not an equivalence he asserts. Computed as a limit: provable implies satisfiable, but not conversely; a formula can be satisfiable while the corresponding formula is unprovable.")
def _():
    f = F(r"(Ex)A(x) \& (Ex)\overline{A(x)}"); g = F(r"(EX)((Ex)X(x) \& (Ex)\overline{X(x)})"); assert satis(f, 2)[0] == 2 and counter(g, 2)[0] == 1
    return None, "replacement of one notion by another; example of a satisfiable formula whose (EX)-form is not provable"
PA = {"A": lambda A, B, a: ("imp", P(A, a), ("all", "u", P(A, "u"))), "B": lambda A, B, C, a, b: ("imp", P(A, a), P(A, b))}
@claim(118, "r16-r18", "equivalence", "Instead of 'A(A,B,a) is deductively equal to B(A,B,C,a,e)' we now have the equivalence of the formulas closed by all-signs.", "r18.2 verbatim for a sample pair that is deductively equal but not equivalent: A(a)->(x)A(x) and A(a)->A(b)",
       note="Example derived in both directions, first as deductive equality, then as equivalence; the open formulas are not equivalent (countermodel). Control with a pair that is not deductively equal: r18.2 fails. The general statement needs the deduction theorem for closed premises and is not a single formula.")
def _():
    f = F(tok(118, "r18.2"), PA); L, R = f[1], f[2]; l = lam("A", 1); W = F("(x)A(x)")
    a = F(r"A(a) \to (x)A(x)"); b = F(r"A(a) \to A(b)")
    t = genc(prop(b, assume(a), subst(allE(W, "b"), "b", "b")), "b"); u = gen(assume(b), "b"); assert u.f == a and inst(t.f, "b") == b      # deductive equality
    def opn(q, ts):
        th = prop(imp(q, q)); 
        for x in ts: th = prop(imp(q, inst(th.f[2], x)), th, allE(th.f[2], x))
        return th
    x = opn(L, [l, lam("B", 1 if L[2][1] == 1 else 0), "a"]); x = prop(imp(L, b), x, allE(W, "b"))
    y = opn(R, [l, lam("B", 0), lam("C", 0), "a", "b"]); y = gen(prop(imp(("and", R, F("A(a)")), F("A(b)")), y), "b"); y = prop(imp(R, a), y)
    for v in ("b", "a", ("C", 0), ("B", 0), ("A", 1)): x = gen(x, v)
    for v in ("a", ("B", 0), ("A", 1)): y = gen(y, v)
    assert x.f == imp(L, R) and y.f == imp(R, L) and prop(f, x, y)
    c = counter(("iff", a, b), 2); bad = F(tok(118, "r18.2"), {**PA, "B": lambda A, B, C, a, b: P(A, a)})
    return c is not None and counter(bad, 2) is not None, "derived for the sample pair; open formulas not equivalent; a pair not deductively equal fails"
@claim(118, "r17.1", "reading", "The second formula contains the free thing-variables a and e (transcription) or a and b (proposal).", "r18.2 closes the two free variables of r17.1 by (x)(y), whatever their names", earlier="allowed", note="first (as read e, proposal b). The first reader's reason, that with e the sign (y) would have no variable, does not hold: closing e by (y) gives the same formula. The pair a, b is his usual one, but no calculation requires it.")
def _():
    r = []
    for v in "eb":
        g = PA["B"]("A", "B", "C", "a", v); r.append(core(("all", "A", ("all", "a", ("all", v, g))))) 
    return r[0] == r[1], "closing a,e and closing a,b give the same formula; both pass"
@claim(118, "r19", "step", "Example: A is deductively equal to A & B.", "from A: put A & B for A;  from A & B: A", note="Both are refutable formulas, not equivalent to each other (countermodel A true, B false).")
def _():
    A, AB = F(tok(118, "r19.2")), F(tok(118, "r19.6")); assert subst(assume(A), ("A", 0), ((), AB)).f == AB and prop(A, assume(AB)).f == A
    return counter(("iff", A, AB), 1) is not None, "each derived from the other; the equivalence A ~ A & B itself is refuted"
@claim(118, "r20.1", "provable", "The corresponding equivalence: (X)X ~ (X)(Y)(X & Y).", "r20.1 verbatim", note="Both sides are false in every domain. The proof stands on page 119.")
def _():
    f = F(tok(118, "r20.1")); L, R = f[1], f[2]; AB = F(r"A \& B")
    x = gen(gen(allE(L, ((), AB)), ("B", 0)), ("A", 0)); y = gen(prop(imp(R, P("A")), allE(R, lam("A", 0)), allE(inst(R, lam("A", 0)), lam("B", 0))), ("A", 0))
    return prop(f, x, y).f == f and counter(f, 1) is None, "derived"

# ============================================================
def main():
    rows, n = [], {"PASS": 0, "FAIL": 0, "not checkable": 0}
    for i, (page, place, kind, says, given, repair, ink, status, earlier, note, f) in enumerate(CL, 1):
        try: r, what = f()
        except (Bad, AssertionError) as e: r, what = False, f"ERROR in the check: {type(e).__name__} {e}"
        v = "not checkable" if r is None else "PASS" if r else "FAIL"; n[v] += 1
        if (v == "PASS") != (status in ("holds as read", "holds with a change the ink shows") and kind != "reading") and not (v == "PASS" and earlier == "allowed") and not (v == "FAIL" and repair != "-") and v != "not checkable":
            what += "   <<< status does not fit"
        print(f"L{i:02d}\t{v}\t{what}")
        if "{as read}" in repair: repair = repair.replace("{as read}", tok(page, place))
        rows.append("\t".join([f"L{i:02d}", str(page), place, kind, says, given, v, repair, ink, status, earlier, note]))
    print(f"# claims {len(CL)}, " + ", ".join(f"{k} {v}" for k, v in n.items()))
    if "--ledger" in sys.argv: open(ROOT + "/ledger.tsv", "w", encoding="utf8").write("\n".join(rows) + "\n")
main()
