"""Every checkable claim of pages 74-77, one function a claim.  Run:  python -I -B checks/run_all.py"""
import sys, os, re, itertools
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from logic import parse, show, taut, equiv, follows, subst, instance_of, mp, value, atoms, valid_upto, holds, from_tex

P = parse


def tok(page, place):
    """The token as text.md has it (a row number may occur on two lines; the token number is unique)."""
    row, n = place.split(".")
    for line in open(f"{ROOT}/page{page:03d}/text.md", encoding="utf-8"):
        if line.startswith(row + " |"):
            m = re.search(rf"(?:^|\s){n}:(\$.*?\$)", line)
            if m:
                return m.group(1)
    raise KeyError((page, place))


def F(page, place, expect):
    """Propositional formula from the page; `expect` is the same formula written by hand, brackets and all."""
    got = from_tex(tok(page, place))
    assert got is not None and P(got) == P(expect), (page, place, got, expect)
    return expect


# ---------- 1. proofs from his propositional formulas: combinators checked by unification ----------
AX = {
    "K": "A -> (B -> A)", "W": "(A -> (A -> B)) -> (A -> B)", "C": "(A -> (B -> C)) -> (B -> (A -> C))",
    "B": "(B -> C) -> ((A -> B) -> (A -> C))",                                   # page 112, arrow alone
    "V": "A -> (~A -> B)", "Cl": "(~A -> A) -> A",                              # page 112, first pair
    "R": "(A -> B) -> ((A -> ~B) -> ~A)", "DN": "~~A -> A",                      # page 112, second pair
    "&1": "A & B -> A", "&2": "A & B -> B", "&i": "A -> (B -> A & B)",           # page 76
    "|1": "A -> (A | B)", "|2": "B -> (A | B)", "|e": "(A -> C) -> ((B -> C) -> ((A | B) -> C))"}


def fresh(f, n):
    if f[0] == "var":
        return ("meta", f"{f[1]}#{n}")
    return (f[0],) + tuple(fresh(x, n) for x in f[1:])


def walk(t, s):
    while t[0] == "meta" and t[1] in s:
        t = s[t[1]]
    return t


def unify(a, b, s):
    a, b = walk(a, s), walk(b, s)
    if a == b:
        return True
    if a[0] == "meta" or b[0] == "meta":
        if a[0] != "meta":
            a, b = b, a

        def occ(t):
            t = walk(t, s)
            return t == a or (t[0] not in ("var", "meta", "pred") and any(occ(x) for x in t[1:]))
        if occ(b):
            return False
        s[a[1]] = b; return True
    if a[0] in ("var", "pred") or a[0] != b[0]:
        return False
    return all(unify(x, y, s) for x, y in zip(a[1:], b[1:]))


def free_in(x, t):
    return t == x if isinstance(t, str) else any(free_in(x, u) for u in t)


def lam(x, t):
    """Bracket abstraction with K, W, C, B only; a term is a name or a pair (function, argument)."""
    if t == x:
        return (("W", "K"))                       # A -> A from (I) and (II)
    if not free_in(x, t):
        return ("K", t)
    f, a = t
    if not free_in(x, f):
        return f if a == x else (("B", f), lam(x, a))
    if not free_in(x, a):
        return (("C", lam(x, f)), a)
    return _s(lam(x, f), lam(x, a))


def _s(f, g):
    """f: X->(Y->Z), g: X->Y  give  X->Z:  C f : Y->(X->Z);  B (C f) g : X->(X->Z);  W contracts."""
    return ("W", (("B", ("C", f)), g))


def proves(term, goal, allowed, prem={}):
    """Is `term` a proof of `goal` by detachment alone from the formulas named in `allowed` and the premisses?"""
    s = {}; n = [0]

    def ty(t):
        if isinstance(t, str):
            if t in prem:
                return P(prem[t])
            assert t in allowed, t
            n[0] += 1; return fresh(P(AX[t]), n[0])
        f, a = ty(t[0]), ty(t[1]); n[0] += 1; r = ("meta", f"r{n[0]}")
        if not unify(f, ("imp", a, r), s):
            raise ValueError("detachment fails")
        return r
    try:
        return unify(ty(term), P(goal), s)
    except ValueError:
        return False


def app(f, *xs):
    for x in xs:
        f = (f, x)
    return f


POS = ["K", "W", "C", "B"]
chain = lambda g, f: app("B", g, f)              # from A->B (f) and B->C (g):  A->C


# ---------- 2. derivations with quantifiers, line by line ----------
def fv(f, bound=()):
    k = f[0]
    if k == "var":
        return set()
    if k == "pred":
        return {x for x in f[2] if x not in bound}
    if k in ("all", "ex", "all2", "ex2"):
        return fv(f[2], bound + (f[1],))
    return set().union(*[fv(x, bound) for x in f[1:]])


def put(f, a, b):
    """b for the free variable a; refuses capture."""
    k = f[0]
    if k == "var":
        return f
    if k == "pred":
        return ("pred", f[1], tuple(b if x == a else x for x in f[2]))
    if k in ("all", "ex", "all2", "ex2"):
        if f[1] == a:
            return f
        assert not (f[1] == b and a in fv(f[2])), "capture"
        return (k, f[1], put(f[2], a, b))
    return (k,) + tuple(put(x, a, b) for x in f[1:])


def skel(f, names):
    if f[0] in ("var", "pred", "all", "ex", "all2", "ex2"):
        return ("var", names.setdefault(f, f"p{len(names)}"))
    return (f[0],) + tuple(skel(x, names) for x in f[1:])


def derivation(lines):
    """lines: (formula, rule, data).  Every rule is one Bernays states; `prop` = elementary inference (truth values)."""
    L = [None]
    for f, rule, *d in lines:
        f = P(f) if isinstance(f, str) else f
        ok = False
        if rule == "given":
            ok = True
        elif rule == "taut":
            ok = taut(skel(f, {}))
        elif rule == "inst":
            ok = instance_of(f, d[0]) is not None
        elif rule == "mp":
            ok = mp(L[d[0]], L[d[1]], f)
        elif rule == "prop":
            nm = {}; ps = [skel(L[i], nm) for i in d]; ok = follows(ps, skel(f, nm))
        elif rule in ("ax_all", "ax_all2"):                    # (x)Fx -> Fy
            q = f[1]; ok = f[0] == "imp" and q[0] == rule[3:] and f[2] == put(q[2], q[1], d[0])
        elif rule in ("ax_ex", "ax_ex2"):                      # Fy -> (Ex)Fx
            q = f[2]; ok = f[0] == "imp" and q[0] == rule[3:] and f[1] == put(q[2], q[1], d[0])
        elif rule in ("r_all", "r_all2"):                      # A -> F(x)  gives  A -> (x)F(x), x not free in A
            g = L[d[0]]; x = d[1]; ok = g[0] == "imp" and x not in fv(g[1]) and f == ("imp", g[1], (rule[2:], x, g[2]))
        elif rule in ("r_ex", "r_ex2"):                        # F(x) -> A  gives  (Ex)F(x) -> A
            g = L[d[0]]; x = d[1]; ok = g[0] == "imp" and x not in fv(g[2]) and f == ("imp", (rule[2:], x, g[1]), g[2])
        elif rule == "sub":                                    # free variable
            ok = f == put(L[d[0]], d[1], d[2])
        if not ok:
            return False
        L.append(f)
    return True


# ---------- the claims ----------
CLAIMS = []


def claim(what):
    def deco(f):
        CLAIMS.append((f, what)); return f
    return deco


CH = "((R(a,b) -> S(a,c)) & (S(a,c) -> T(a,b,c))) -> (R(a,b) -> T(a,b,c))"


@claim("chain formula with relations is an instance of (A->B)&(B->C)->(A->C) of p.111, which is a tautology")
def L01():
    s = "((A -> B) & (B -> C)) -> (A -> C)"
    return taut(s) and instance_of(CH, s) == {"A": "R(a,b)", "B": "S(a,c)", "C": "T(a,b,c)"}


@claim("true for every system of values of a,b,c, all relations on 1 and 2 things: no countermodel")
def L02():
    return valid_upto(CH, 2) is None


@claim("premisses detached one by one: from R->S, S->T the formula of L01 gives R->T by detachment")
def L03():
    s = P(CH); a, b = s[1][1], s[1][2]
    return derivation([(a, "given"), (b, "given"), (s, "inst", "((A -> B) & (B -> C)) -> (A -> C)"),
                       (("imp", a, ("imp", b, s[1])), "inst", AX["&i"]), (("imp", b, s[1]), "mp", 1, 4),
                       (s[1], "mp", 2, 5), (s[2], "mp", 6, 3)])


BOOL = list(itertools.product((True, False), repeat=2))


@claim("tables in words for &, v, bar: 4+4+2 entries agree with the checker")
def L04():
    f, g, h = (F(75, "r06.3", "A & B"), F(75, "r07.1", "A | B"), F(75, "r08.1", "~A"))
    return all(value(f, {"A": a, "B": b}) == (True if a and b else False) and
               value(g, {"A": a, "B": b}) == (False if not a and not b else True) and
               value(h, {"A": a}) == (a is False) for a, b in BOOL)


@claim("not-A v B is false exactly for A true, B false: 4 entries")
def L05():
    f = F(75, "r09.6", "~A | B"); F(75, "r09.1", "A -> B")
    assert P(from_tex(tok(74, "r15.5"))) == P(f)
    return all(value(f, {"A": a, "B": b}) == (False if a and not b else True) for a, b in BOOL)


@claim("(A->B)&(B->A) is true exactly when A and B have the same value: 4 entries")
def L06():
    f = F(75, "r11.6", "(A -> B) & (B -> A)")
    return all(value(f, {"A": a, "B": b}) == (a == b) for a, b in BOOL) and equiv(f, "A <-> B")


def eq(p1, e1, p2, e2):
    return lambda: equiv(F(75, p1, e1), F(75, p2, e2))


L07 = claim("not(A&B) = not-A v not-B")(eq("r19.1", "~(A & B)", "r19.4", "~A | ~B"))
L08 = claim("not(AvB) = not-A & not-B")(eq("r20.1", "~(A | B)", "r20.4", "~A & ~B"))
L09 = claim("not(A->B) = A & not-B")(eq("r21.1", "~(A -> B)", "r21.4", "A & ~B"))
L10 = claim("A&A = A")(eq("r20.6", "A & A", "r20.8", "A"))
L11 = claim("AvA = A")(eq("r20.9", "A | A", "r20.11", "A"))


@claim("& and v commutative and associative: 4 equivalences")
def L12():
    return all(equiv(f"A {o} B", f"B {o} A") and equiv(f"(A {o} B) {o} C", f"A {o} (B {o} C)") for o in "&|")


L13 = claim("Av(B&C) = (AvB)&(AvC)")(eq("r15.2", "A | (B & C)", "r15.5", "(A | B) & (A | C)"))
L14 = claim("A&(BvC) = (A&B)v(A&C)")(eq("r16.1", "A & (B | C)", "r16.4", "(A & B) | (A & C)"))


def nf(f, neg=False):
    """Conjunctive normal form as a list of clauses (sets of literals), using only the laws of the page and double negation."""
    k = f[0]
    if k == "var":
        return [frozenset([(f[1], not neg)])]
    if k == "not":
        return nf(f[1], not neg)
    if k == "imp":
        return nf(("or", ("not", f[1]), f[2]), neg)
    if k == "iff":
        return nf(("and", ("imp", f[1], f[2]), ("imp", f[2], f[1])), neg)
    x, y = nf(f[1], neg), nf(f[2], neg)
    if (k == "and") != neg:
        return x + y
    return [c | d for c in x for d in y]


def back(cl, inner="or", outer="and"):
    def big(op, xs):
        r = xs[0]
        for x in xs[1:]:
            r = (op, r, x)
        return r
    return big(outer, [big(inner, [("var", v) if s else ("not", ("var", v)) for v, s in sorted(c)]) for c in cl])


def some_formulas():
    lit = [P(x) for x in "A B C ~A ~B ~C".split()]
    d1 = [(o, x, y) for o in ("and", "or", "imp", "iff") for x in lit[:3] for y in lit]
    d1 += [("not", x) for x in d1]
    return d1 + [(o, x, y) for o in ("and", "or", "imp", "iff") for x in d1[::5] for y in d1[::4]]


@claim("normal form computed by the laws of the page (with double negation) for every formula of a family in 3 variables: always equivalent")
def L15():
    fs = some_formulas()
    return len(fs) > 4000 and all(equiv(f, back(nf(f))) for f in fs)


def clauses(names):
    lits = [(v, s) for v in names for s in (True, False)]
    return [frozenset(c) for r in range(1, len(lits) + 1) for c in itertools.combinations(lits, r)]


def forms():
    c2, c3 = clauses("AB"), clauses("ABC")
    return [list(x) for r in (1, 2, 3) for x in itertools.combinations(c2, r)] + [list(x) for x in itertools.combinations(c3, 2)]


both = lambda c: any((v, not s) in c for v, s in c)


@claim("conjunctive form is valid iff every member has a variable with and without bar: all forms of up to 3 members in 2 variables, 2 members in 3")
def L16():
    return all(taut(back(cl)) == all(both(c) for c in cl) for cl in forms())


@claim("disjunctive form is satisfiable iff some member has no variable with and without bar: same family")
def L17():
    return all((not taut(("not", back(cl, "and", "or")))) == any(not both(c) for c in cl) for cl in forms())


@claim("from A and not-A any B: by A->(not-A->B) of p.112 and two detachments")
def L18():
    return taut(AX["V"]) and proves(app("V", "x", "y"), "B", ["V"], {"x": "A", "y": "~A"})


def ax(place, name):
    return lambda: taut(F(76, place, AX[name]))


L19 = claim("A&B->A is a tautology")(ax("r02.1", "&1"))
L20 = claim("A&B->B is a tautology")(ax("r03.1", "&2"))
L21 = claim("A->(B->A&B) is a tautology")(ax("r04.1", "&i"))
L22 = claim("A->AvB is a tautology")(ax("r01.3", "|1"))
L23 = claim("B->AvB is a tautology")(ax("r03.2", "|2"))
L24 = claim("(A->C)->((B->C)->(AvB->C)) is a tautology")(ax("r04.2", "|e"))
E1, E2 = "A -> ~~A", "(A -> B) -> (~B -> ~A)"


@claim("A->not-not-A proved by detachment from the arrow formulas and either pair of negation formulas of p.112")
def L25():
    g = F(76, "r07.1", E1)
    second = lam("x", app("R", ("K", "x"), ("W", "K")))                                  # ~A->A, ~A->~A
    first = lam("x", app("Cl", ("V", "x")))                                              # ~~~A -> ~~A needs A -> (~A -> ~~A)
    # from x:A get ~~~A -> ~~A :  ~~~A -> ~A (double negation, from V and Cl), then V x : ~A -> ~~A
    dne = lam("z", app("Cl", app("C", "V", "z")))
    first = lam("x", app("Cl", chain(("V", "x"), dne)))
    return proves(second, g, POS + ["R"]) and proves(first, g, POS + ["V", "Cl"])


@claim("(A->B)->(not-B->not-A) proved by detachment, again with either pair")
def L26():
    g = F(76, "r08.1", E2)
    second = lam("f", lam("n", app("R", "f", ("K", "n"))))
    dne = lam("z", app("Cl", app("C", "V", "z")))
    first = lam("f", lam("n", app("Cl", lam("z", app("V", app("f", (dne, "z")), "n")))))
    return proves(second, g, POS + ["R"]) and proves(first, g, POS + ["V", "Cl"])


def by_nf(s):
    cl = nf(P(s)); return equiv(s, back(cl)) and all(both(c) for c in cl)


L27 = claim("normal form of A->not-not-A has a variable with and without bar in every member")(lambda: by_nf(F(76, "r07.1", E1)))
L28 = claim("normal form of (A->B)->(not-B->not-A): the same")(lambda: by_nf(F(76, "r08.1", E2)))


@claim("replaceable iff both arrows valid: all 256 pairs of truth functions of two variables")
def L29():
    rows = [{"A": a, "B": b} for a, b in BOOL]
    fs = []
    for bits in itertools.product((True, False), repeat=4):
        cl = [frozenset([("A", not r["A"]), ("B", not r["B"])]) for r, b in zip(rows, bits) if not b] or [frozenset([("A", True), ("A", False)])]
        fs.append(back(cl))
    same = lambda f, g: all(value(f, r) == value(g, r) for r in rows)
    return len({tuple(value(f, r) for r in rows) for f in fs}) == 16 and \
        all(same(f, g) == (taut(("imp", f, g)) and taut(("imp", g, f))) for f in fs for g in fs)


@claim("from U->V and U->W follows U->V&W: by truth values, and by detachment from the page's formula A->(B->A&B)")
def L30():
    pr = {"p": F(76, "r10.3", "fU -> fV"), "q": F(76, "r11.1", "fU -> fW")}; g = F(76, "r11.4", "fU -> (fV & fW)")
    return follows(list(pr.values()), g) and proves(_s(chain("&i", "p"), "q"), g, POS + ["&i"], pr)


@claim("(a)Aa -> Ab: no countermodel up to 4 things")
def L31():
    return valid_upto("(all a. A(a)) -> A(b)", 4) is None


@claim("renaming: (a)Aa and (c)Ac follow from each other by axiom and rule (same for (Ea)); no countermodel up to 4")
def L32():
    d = lambda x, y: derivation([(f"(all {x}. A({x})) -> A({y})", "ax_all", y), (f"(all {x}. A({x})) -> (all {y}. A({y}))", "r_all", 1, y)])
    e = lambda x, y: derivation([(f"A({x}) -> (ex {y}. A({y}))", "ax_ex", x), (f"(ex {x}. A({x})) -> (ex {y}. A({y}))", "r_ex", 1, x)])
    return d("a", "c") and d("c", "a") and e("a", "c") and e("c", "a") and valid_upto("(all a. A(a)) <-> (all c. A(c))", 4) is None


@claim("rule for all: A->B(a) for every a gives A->(a)B(a), no countermodel up to 4; with a free in A it fails, so the condition is needed")
def L33():
    return valid_upto("(all a. (A -> B(a))) -> (A -> (all a. B(a)))", 4) is None and \
        valid_upto("(all a. (A(a) -> B(a))) -> (A(c) -> (all a. B(a)))", 2) is not None


@claim("Ab -> (Ea)Aa: no countermodel up to 4; it is the dual (contraposition with barred A) of L31")
def L34():
    return valid_upto("A(b) -> (ex a. A(a))", 4) is None and \
        valid_upto("(A(b) -> (ex a. A(a))) <-> ((all a. ~A(a)) -> ~A(b))", 4) is None


@claim("rule for there is: B(a)->A for every a gives (Ea)B(a)->A, no countermodel up to 4; with a free in A it fails")
def L35():
    return valid_upto("(all a. (B(a) -> A)) -> ((ex a. B(a)) -> A)", 4) is None and \
        valid_upto("(all a. (B(a) -> A(a))) -> ((ex a. B(a)) -> A(c))", 2) is not None


@claim("uniqueness: a second pair of operators with the same axioms and rules is derivably equivalent; and on 1 to 3 things only one operator of each kind meets axiom and rule")
def L36():
    A = lambda x: ("pred", "A", (x,)); al = lambda q, x: (q, x, A(x)); im = lambda x, y: ("imp", x, y)
    d = True
    for q, r in (("all", "all2"), ("all2", "all")):
        d = d and derivation([(im(al(q, "a"), A("b")), "ax_" + q, "b"), (im(al(q, "a"), al(r, "b")), "r_" + r, 1, "b")])
    for q, r in (("ex", "ex2"), ("ex2", "ex")):
        d = d and derivation([(im(A("b"), al(r, "a")), "ax_" + r, "b"), (im(al(q, "b"), al(r, "a")), "r_" + q, 1, "b")])
    for n in (1, 2, 3):
        subs = [frozenset(c) for k in range(n + 1) for c in itertools.combinations(range(n), k)]
        okA = okE = 0
        for bits in itertools.product((False, True), repeat=len(subs)):
            Q = dict(zip(subs, bits))
            okA += all((not Q[s] or b in s) for s in subs for b in range(n)) and \
                all(Q[s] or not h for s in subs for h in (False, True) if all((not h or a in s) for a in range(n)))
            okE += all((b not in s or Q[s]) for s in subs for b in range(n)) and \
                all(not Q[s] or h for s in subs for h in (False, True) if all((a not in s or h) for a in range(n)))
        d = d and okA == 1 and okE == 1
    return d


@claim("both rules with a further free variable as parameter: no countermodel up to 2")
def L37():
    return valid_upto("(all a. (A(c) -> B(a,c))) -> (A(c) -> (all a. B(a,c)))", 2) is None and \
        valid_upto("(all a. (B(a,c) -> A(c))) -> ((ex a. B(a,c)) -> A(c))", 2) is None


@claim("both rules with operators inside A and B, e.g. (x)A(x,c) and (Ey)B(a,y): no countermodel up to 2")
def L38():
    a, b = "(all x. A(x,c))", "(ex y. B(a,y))"
    return valid_upto(f"(all a. ({a} -> {b})) -> ({a} -> (all a. {b}))", 2) is None and \
        valid_upto(f"(all a. ({b} -> {a})) -> ((ex a. {b}) -> {a})", 2) is None


D = [("G(a)", "given"), ("G(a) -> ((~A | A) -> G(a))", "inst", AX["K"]), ("(~A | A) -> G(a)", "mp", 1, 2),
     ("(~A | A) -> (all a. G(a))", "r_all", 3, "a"), ("~A | A", "taut"), ("all a. G(a)", "mp", 5, 4)]
L39 = claim("Aa->(not-A v A -> A(a)) is an instance of A->(B->A) of p.112")(lambda: taut(AX["K"]) and derivation(D[:2]))
L40 = claim("detachment gives not-A v A -> Aa")(lambda: derivation(D[:3]))
L41 = claim("rule for all applies: a is not in not-A v A")(lambda: derivation(D[:4]))
L42 = claim("not-A v A is a tautology and detachment gives (a)Aa; as a formula A(a)->(a)Aa has a countermodel on 2 things")(lambda: taut(F(77, "r14.4", "~A | A")) and derivation(D)
    and valid_upto("G(c) -> (all a. G(a))", 2) is not None)


@claim("formulas with predicates and operators put for A,B,C in the six formulas of p.76: still tautologies in form, no countermodel up to 2")
def L43():
    m = {"A": "all x. P(x,c)", "B": "Q(c)", "C": "ex y. P(c,y)"}
    return all(valid_upto(subst(AX[k], m), 2) is None for k in ("&1", "&2", "&i", "|1", "|2", "|e"))


G0 = ("B -> (C -> G(a))", "given")
T = [G0, ("(B & C) -> G(a)", "prop", 1), ("(B & C) -> (all a. G(a))", "r_all", 2, "a"), ("B -> (C -> (all a. G(a)))", "prop", 3)]


@claim("B->(C->Aa) gives B&C->Aa: truth values, and detachment from the page's formulas for &")
def L44():
    t = lam("x", app("p", ("&1", "x"), ("&2", "x")))
    return derivation(T[:2]) and proves(t, "B & C -> G", POS + ["&1", "&2"], {"p": "B -> (C -> G)"})


@claim("rule for all gives B&C->(a)Aa when a is free in neither B nor C; with a free in B the conclusion fails")
def L45():
    return derivation(T[:3]) and valid_upto("(all a. ((B(a) & C) -> G(a))) -> ((B(c) & C) -> (all a. G(a)))", 2) is not None


@claim("B&C->(a)Aa gives B->(C->(a)Aa): truth values, and detachment")
def L46():
    t = lam("x", lam("y", ("p", app("&i", "x", "y"))))
    return derivation(T) and proves(t, "B -> (C -> G)", POS + ["&i"], {"p": "B & C -> G"})


Q = [("G(a) -> H(a)", "given"), ("(all a. G(a)) -> G(b)", "ax_all", "b"), ("G(b) -> H(b)", "sub", 1, "a", "b"),
     ("(all a. G(a)) -> H(b)", "prop", 2, 3), ("(all a. G(a)) -> (all b. H(b))", "r_all", 4, "b")]
L47 = claim("(a)Aa->Ab is the axiom of p.76 and Ab->Bb is the premiss with b for a")(lambda: derivation(Q[:3]))


@claim("chain inference gives (a)Aa->Bb (truth values, and detachment from (B->C)->((A->B)->(A->C)))")
def L48():
    return derivation(Q[:4]) and proves(chain("q", "p"), "X -> Z", POS, {"p": "X -> Y", "q": "Y -> Z"})


@claim("rule for all on b gives (a)Aa->(b)Bb; whole passage has no countermodel up to 4")
def L49():
    return derivation(Q) and valid_upto("(all a. (G(a) -> H(a))) -> ((all a. G(a)) -> (all b. H(b)))", 4) is None


@claim("bar constantly false on the values 0,1 keeps every law of rows 15-21 and breaks not-not-A = A: the laws listed do not contain double negation")
def N01():
    no = lambda x: 0
    im = lambda x, y: max(no(x), y)
    V = (0, 1); ok = True
    for x, y, z in itertools.product(V, repeat=3):
        ok = ok and no(min(x, y)) == max(no(x), no(y)) and no(max(x, y)) == min(no(x), no(y)) and no(im(x, y)) == min(x, no(y)) \
            and max(x, min(y, z)) == min(max(x, y), max(x, z)) and min(x, max(y, z)) == max(min(x, y), min(x, z)) \
            and min(x, x) == x == max(x, x) and min(x, y) == min(y, x) and max(x, y) == max(y, x)
    return ok and any(no(no(x)) != x for x in V)


def controls():
    """The machinery must reject wrong things."""
    assert not proves(lam("x", app("V", "x")), "A -> ~~A", POS + ["V"])
    assert not proves("K", "A -> (B -> B)", POS)
    assert not derivation([("A(a) -> B(a)", "given"), ("A(a) -> (all a. B(a))", "r_all", 1, "a")])
    assert not equiv("~(A -> B)", "~A & B")


if __name__ == "__main__":
    controls()
    names = [n for n in sorted(globals()) if re.fullmatch(r"[LN]\d\d", n)]
    what = {id(f): w for f, w in CLAIMS}
    assert len(names) == len(CLAIMS)
    for n in names:
        f = globals()[n]
        try:
            r = "PASS" if f() else "FAIL"
        except Exception as e:
            r = f"FAIL ({type(e).__name__}: {str(e)[:80]})"
        print(f"{n.replace('N01', 'L50')}\t{r}\t{what[id(f)]}")
