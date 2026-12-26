"""The claims of pp. 72-75, in the order of the pages.  Every formula is taken from text.md as it stands (calc.F)."""
import itertools
from calc import *
from logic import taut, counter, subst, contradiction, parse
C = []


def claim(page, place, kind, says, prog, rep="-", ink="-", status="holds as read", dec="-", note="", f=None):
    def d(fn): C.append(dict(id=f"L{len(C) + 1:02d}", page=page, place=place, kind=kind, says=says, prog=prog, rep=rep, ink=ink,
                             status=status, dec=dec, note=note, f=f, fn=fn, steps=None)); return fn
    return d


def fm(page, tok, kind, says, step, steps, left="", note="", place=None):
    """One formula row: the named step(s) from the rows before it, checked by rule, and the formula itself decided."""
    f = F(page, tok, left)
    def fn():
        bad = [n for n, t in steps(f) if not t]; ok, w = decide(f)
        return ok and not bad, ("step fails: " + ", ".join(bad) if bad else "step in order") + "; " + w
    claim(page, place or tok, kind, says, f"{show(f)}  BY  {step}", note=note, f=f)(fn)
    C[-1]["steps"] = steps
    return f


one = lambda name, test: (lambda f: [(name, test(f))])
NOT = lambda f: ("not", f)
P = parse
# ---------------------------------------------------------------- p. 72
@claim(72, "r01.1", "other", "The state of affairs of p. 71 (A(a) and (x)A(x) derivable from each other, the implication not derivable) hangs on the free variable.",
       "not valid: A(a) -> all x. A(x); valid: C -> all x. C, where nothing is free",
       note="The formula stands on p. 71; checked here because r01 speaks of it.")
def _():
    m = valid_upto("A(a) -> all x. A(x)", 2)
    return m is not None and decide(P("C -> all x. C"))[0], f"countermodel with {m[0]} elements; without the free variable it is valid"


@claim(72, "r01.4", "other", "The connection with free variables is essential in general.", "-", status="not checkable",
       note="General statement about derivations (deduction theorem for premises without free variables); no single formula decides it.")
def _(): return None, "informal"


@claim(72, "r05–r07", "count", "In the propositional calculus there are only two classes of deductively equal formulas: the identical ones and the rest.",
       "for all 2+4+16+256 truth functions of 0 to 3 variables: not identical => some substitution of A->A, ~(A->A) for the variables gives a contradiction",
       note="Done for up to three variables; the substitution is read off any falsifying row, so the argument is general (with p. 30).")
def _():
    n = bad = 0
    for k in range(4):
        vs = ["V1", "V2", "V3"][:k]; rows = list(itertools.product((True, False), repeat=k))
        for bits in itertools.product((True, False), repeat=len(rows)):
            if all(bits): continue
            n += 1; row = rows[bits.index(False)]
            terms = ["(" + " & ".join(["(A -> A)"] + [v if b else "~" + v for v, b in zip(vs, r)]) + ")" for r, t in zip(rows, bits) if t]
            s = " | ".join(terms) or "A & ~A"
            bad += not contradiction(subst(s, {v: "A -> A" if b else "~(A -> A)" for v, b in zip(vs, row)}))
    return bad == 0, f"{n} functions that are not identical, each gives a contradiction; the identical ones form the other class"


@claim(72, "r08–r09", "equivalence", "The identical formulas are not only deductively equal but replaceable by one another.",
       "tautologies: A -> (B -> (A <-> B)); (A <-> B) -> (S(A) <-> S(B)) for S = ~., .&C, .|C, .->C, C->., .<->C")
def _():
    ctx = ["~{}", "{} & C", "{} | C", "{} -> C", "C -> {}", "{} <-> C"]
    return taut("A -> (B -> (A <-> B))") and all(taut(f"(A <-> B) -> (({c.format('A')}) <-> ({c.format('B')}))") for c in ctx), "all 7 tautologies"


@claim(72, "r10–r11", "equivalence", "Any two derivable formulas are convertible into one another.", "from A and B follows A <-> B (propositional calculus)")
def _(): return logic.follows(["A", "B"], "A <-> B"), "follows"


@claim(72, "r10.1", "reading", "The inserted word (derivable) belongs in the sentence of r11.", "without it: for any two formulas A <-> B, e.g. A and ~A; must fail",
       dec="required", note="first: keep. Without the inserted word the sentence is false: A and ~A are deductively equal, not convertible.")
def _(): return counter("A <-> B") is not None and contradiction("A <-> ~A"), "sentence without the word is refuted, with it L05 holds"


a14 = fm(72, "r14.1", "axiom", "Instance of the first axiom of the conjunction.", "instance of A & B -> A", one("instance", lambda f: pc([], f)))
a15 = fm(72, "r15.1", "step", "From r14 by putting (x) before both sides.", "r14, (x) before both sides (p. 69)", one("both sides", lambda f: r_both(a14, f, "a")))
a17 = fm(72, "r17.1", "axiom", "Instance of the second axiom of the conjunction.", "instance of A & B -> B", one("instance", lambda f: pc([], f)))
_l = P("(all x. (A(x) & B)) -> A(a) & B")
a19 = fm(72, "r19.1", "step", "From r17: the same consequent holds with (x) before the antecedent.", "(x)C(x) -> C(a), r17, chain",
         lambda f: [("axiom (x)", ax_all(_l)), ("chain", pc([_l, a17], f))])
a21 = fm(72, "r21.1", "step", "From r15 and r19 by the schema of the conjunction (bar below r19).", "r15, r19, propositional calculus", one("conjunction", lambda f: pc([a15, a19], f)))
_e15, _e19, _e21 = P("(ex x. (A(x) & B)) -> ex x. A(x)"), P("(ex x. (A(x) & B)) -> B"), P("(ex x. (A(x) & B)) -> (ex x. A(x)) & B")


@claim(72, "r16.1–r18.3", "step", "The transitions r14–r21 all go through for (Ex) as well.", "r15, r19, r21 with (Ex) for (x): both sides (p. 69); schema of (Ex) on r17; conjunction")
def _():
    t = [r_both(a14, _e15, "a"), r_ex(a17, _e19, "a"), pc([_e15, _e19], _e21), all(decide(x)[0] for x in (_e15, _e19, _e21))]
    return all(t), "all three steps in order; the three formulas valid (decided)"


a22 = fm(72, "r22.1", "axiom", "Instance of the third axiom of the conjunction.", "instance of A -> (B -> A & B)", one("instance", lambda f: pc([], f)))
_x = P("A(a) & B -> ex x. (A(x) & B)")
e22 = fm(72, "r22.2", "step", "For (Ex): from r22 with (Ex) in the last member.", "C(a) -> (Ex)C(x) with A(.)&B for C, exportation",
         lambda f: [("axiom (Ex)", ax_ex(_x)), ("exportation", pc([_x], f))])


@claim(72, "r22.2", "reading", "The scope of (Ex) in the squeezed end of r22 takes in the last member.", "rival: A(a) -> (B -> (ex x. A(x)) & B)", dec="allowed",
       note="first: keep, with the closing brackets not visible. Both scopes give a valid formula; r23.2, which follows from r22.2, has the wide one, and the opening bracket before A(x) is in the ink.")
def _():
    r = P("A(a) -> (B -> (ex x. A(x)) & B)"); k = P("(ex x. A(x)) & B -> ex x. (A(x) & B)")
    return decide(e22)[0] and decide(r)[0] and r_ex(e22, P("(ex x. A(x)) -> (B -> ex x. (A(x) & B))"), "a"), "both valid; only the wide scope gives r23.2 by the schema of (Ex)"


a23 = fm(72, "r23.1", "axiom", "The axiom for (x).", "axiom (x)A(x) -> A(a)", one("axiom", ax_all))
_i = P("(ex x. A(x)) -> (B -> ex x. (A(x) & B))")
e23 = fm(72, "r23.2", "step", "For (Ex): from r22.2.", "schema of (Ex) on r22.2, importation", lambda f: [("schema (Ex)", r_ex(e22, _i, "a")), ("importation", pc([_i], f))])
_nb = "The row has no bracket after the first arrow; the chain is taken as grouped to the right. "
a25 = fm(72, "r25.1", "step", "From r22 and r23 by the chain inference (bar above r25).", "r23, r22, chain; arrows grouped to the right", one("chain", lambda f: pc([a22, a23], f)), note=_nb + "See the next line.")


def slip(page, tok, right, note=""):
    f = F(page, tok, "(x) B(x)" if page == 74 else "")
    l = ("imp", ("imp", f[1], f[2][1]), f[2][2])
    @claim(page, tok, "reading", "The same row taken literally from left to right, since it carries no bracket.", show(l), rep=f"{tok}: no bracket after the first arrow → {right}",
           ink="not shown 95", status="fails on the paper", dec="contradicted",
           note="first: keep, with the remark that a bracket is missing. Slip or abbreviation of the pen: brackets left out, the row meant with nested antecedents. " + note, f=None)
    def _(): ok, w = decide(l); return ok, w


slip(72, "r25.1", "bracket before B and at the end", "r22 has the bracket.")
a26 = fm(72, "r26.1", "step", "From r25 by the schema of (x) with two antecedents.", "schema of (x) on r25, antecedents (x)A(x) and B (p. 67)", one("schema (x)", lambda f: r_all(a25, f, "a")), note=_nb + "See the next line.")
slip(72, "r26.1", "bracket before B and at the end")
a27 = fm(72, "r27.1", "step", "From r26 by importation.", "r26, propositional calculus", one("importation", lambda f: pc([a26], f)))
a28 = fm(72, "r28.3", "equivalence", "The equivalence, from r21 and r27.", "r21, r27, propositional calculus", one("both halves", lambda f: pc([a21, a27], f)))
K2 = P("(ex x. (A(x) & B)) <-> (ex x. A(x)) & B")

# ---------------------------------------------------------------- p. 73
b02 = fm(73, "r02.1", "axiom", "Instance of the axiom for (x).", "(x)C(x) -> C(a) with B->A(.) for C", one("axiom", ax_all))
b03 = fm(73, "r03.1", "step", "From r02 by the schema of (x).", "schema of (x) on r02, two antecedents", one("schema (x)", lambda f: r_all(b02, f, "a")))
b04 = fm(73, "r04.1", "axiom", "The axiom for (x).", "axiom", one("axiom", ax_all))
b05 = fm(73, "r05.1", "step", "From r04 by prefixing B on both sides.", "r04, propositional calculus", one("prefixing", lambda f: pc([b04], f)))
b06 = fm(73, "r06.1", "step", "From r05 by the schema of (x).", "schema of (x) on r05; left side from r05", one("schema (x)", lambda f: r_all(b05, f, "a")), left=r"(B \to (x) A(x))")
b07 = fm(73, "r07.1", "equivalence", "From r03 and r06.", "r03, r06, propositional calculus", one("both halves", lambda f: pc([b03, b06], f)))


def neg_swap(src, q, to_or):
    """from (q x)(B op A(x)) ~ (B op (q x)A(x)) with ~B for B to the same with the other of ->, v"""
    s = sub(src, {"B": NOT(("var", "B"))}); o, i = ("or", "imp") if to_or else ("imp", "or")
    m = lambda b, x: (o, ("var", "B"), x), 
    Aa, Ax = ("pred", "A", ("a",)), ("pred", "A", ("x",)); nb = NOT(("var", "B"))
    e = ("iff", (i, nb, Aa), (o, ("var", "B"), Aa)); E = ("iff", (q, "x", (i, nb, Ax)), (q, "x", (o, ("var", "B"), Ax)))
    return s, e, E


def swapped(src, q, to_or):
    s, e, E = neg_swap(src, q, to_or)
    return lambda f: [("propositional", pc([], e)), ("behind the quantifier", r_both(e, E, "a")), ("substitution", pc([s, E], f))]


b08 = fm(73, "r08.1", "equivalence", "The same with v for ->; no step is given.", "r07 with ~B for B; ~B->A(a) ~ B v A(a) behind (x) (p. 70)", swapped(b07, "all", True))


def ex_or(f):
    g = [P("A(a) -> ex x. A(x)"), P("B | A(a) -> ex x. (B | A(x))")]; h1 = P("B | A(a) -> B | ex x. A(x)"); H1 = P("(ex x. (B | A(x))) -> B | ex x. A(x)")
    h2 = P("A(a) -> ex x. (B | A(x))"); H2 = P("(ex x. A(x)) -> ex x. (B | A(x))"); h3 = P("B -> ex x. (B | A(x))")
    return [("axioms (Ex)", all(map(ax_ex, g))), ("->", pc([g[0]], h1) and r_ex(h1, H1, "a")), ("<-", pc([g[1]], h2) and r_ex(h2, H2, "a") and pc([g[1]], h3)), ("union", pc([H1, H2, h3], f))]


b11 = fm(73, "r11.1", "equivalence", "For (Ex) one proves the disjunction first; the proof is left as an exercise.", "own proof: axiom and schema of (Ex), schema of the disjunction", ex_or,
         note="The proof is mine (exercise). It uses A(a)->(Ex)A(x) for a thing a; L{E} shows that the domain must not be empty.")
b13 = fm(73, "r13.1", "step", "From r11, the other way round than for (x).", "r11 with ~B for B; ~B v A(a) ~ B->A(a) behind (Ex)", swapped(b11, "ex", False), place="r12.1–r13.1")


@claim(73, "r11.1, r13.1", "domain", "Both rules for (Ex) rest on the domain not being empty (lecture account, p. 68; not said on the page).", "r11, r13 evaluated in the empty domain: must fail; r07, r08 there: must hold",
       note="No claim of the page itself; it checks the lecture account, line on the non-empty domain, which is confirmed.")
def _():
    e = lambda f: all(holds(f, [], {"A": set(), "B": b}, {}) for b in (True, False))
    return not e(b11) and not e(b13) and e(b07) and e(b08), "r11 and r13 fail in the empty domain, r07 and r08 hold"


C[[c["place"] for c in C].index("r11.1")]["note"] = C[[c["place"] for c in C].index("r11.1")]["note"].replace("L{E}", C[-1]["id"])


@claim(73, "r14.4–r14.9", "equivalence", "Instead of x another bound variable may stand.", "(all x. A(x)) <-> all z. A(z); (ex x. A(x)) <-> ex z. A(z)")
def _(): return all(decide(P(s))[0] for s in ("(all x. A(x)) <-> all z. A(z)", "(ex x. A(x)) <-> ex z. A(z)")), "both valid (decided)"


def chain(op, lz, ly, lx, zz, yy, xx):
    """(z), then (Ey), then (x) moved to the one member that contains the variable.  lz.. = the four one-sided rules, form (Q)(A(x) op B) ~ .."""
    M = lambda *p: (op, (op, p[0], p[1]), p[2]); v = lambda n, *a: ("pred", n, a); c = ("var", "C")
    def move(rule, q, A, B, goal, var):                         # rule instance, members reordered behind the quantifier
        r = sub(rule, {"A": ("t", A), "B": B}); body = lambda t: (op, inst(A, "t", t), B)
        e = ("iff", inst(goal[1][2], goal[1][1], "c"), body("c")); E = ("iff", goal[1], (q, "x", body("x")))
        return pc([], e) and r_both(e, E, "c") and pc([E, r], goal)
    out = []
    Bz = ("all", "z", v("B", "t", "z"))
    if zz: out.append(("rule for (z)", move(lz, "all", v("B", "b", "t"), (op, v("A", "a"), c), zz, "z")))
    if yy: out += [("(Ey) before both sides", r_both(zz, yy[0], "b")), ("rule for (Ey)", move(ly, "ex", Bz, (op, v("A", "a"), c), ("iff", yy[0][2], yy[1][2]), "y")), ("transitivity", pc([yy[0], ("iff", yy[0][2], yy[1][2])], yy[1]))]
    if xx: out += [("(x) before both sides", r_both(yy[1], xx[0], "a")), ("rule for (x)", move(lx, "all", v("A", "t"), (op, ("ex", "y", ("all", "z", v("B", "y", "z"))), c), ("iff", xx[0][2], xx[1][2]), "x")), ("transitivity", pc([xx[0], ("iff", xx[0][2], xx[1][2])], xx[1]))]
    return out


t = lambda k: tex(73, k)
AND = lambda **k: dict(chain("and", a28, K2, a28, k.get("z"), k.get("y"), k.get("x")))
ck = lambda n, d: [(x, d[x]) for x in n]
b17 = fm(73, "r17.1", "step", "(z) goes to the one member that contains z.", "p. 72 r28 with B(b,.) for A and A(a)&C for B", lambda f: ck(["rule for (z)"], AND(z=f)), left=t("r16.1"), place="r16.1–r17.1")
b19 = fm(73, "r19.1", "step", "From r16, r17 by putting (Ey) before both sides.", "(Ey) before both sides of r16~r17 (p. 70)", lambda f: [("both sides", r_both(b17, f, "b"))], left=t("r18.1"), place="r18.1–r19.1")
b20 = fm(73, "r20.1", "step", "(Ey) goes to the one member that contains y.", "p. 72 rule for (Ex) and & with (z)B(.,z) for A, A(a)&C for B; transitivity", lambda f: ck(["rule for (Ey)", "transitivity"], AND(z=b17, y=(b19, f))), left=t("r18.1"))
b21 = fm(73, "r21.1", "step", "From r18~r20 by putting (x) before both sides.", "(x) before both sides of r18~r20 (p. 70)", lambda f: [("both sides", r_both(b20, f, "a"))], place="r15.1, r21.1")
b22 = fm(73, "r22.1", "step", "(x) goes to the one member that contains x.", "p. 72 r28 with A(.) for A, (Ey)(z)B(y,z)&C for B; transitivity", lambda f: ck(["rule for (x)", "transitivity"], AND(z=b17, y=(b19, b20), x=(b21, f))), left=t("r15.1"))

# ---------------------------------------------------------------- p. 74
_o = [P(s) for s in ("(all z. (A(a) | B(b,z) | C)) <-> A(a) | (all z. B(b,z)) | C",
      "(ex y. all z. (A(a) | B(y,z) | C)) <-> ex y. (A(a) | (all z. B(y,z)) | C)", "(ex y. all z. (A(a) | B(y,z) | C)) <-> A(a) | (ex y. all z. B(y,z)) | C",
      "(all x. ex y. all z. (A(x) | B(y,z) | C)) <-> all x. (A(x) | (ex y. all z. B(y,z)) | C)", "(all x. ex y. all z. (A(x) | B(y,z) | C)) <-> (all x. A(x)) | (ex y. all z. B(y,z)) | C")]


@claim(74, "r03.1–r04.6", "equivalence", "Quantifiers are distributed over the single members, likewise with the disjunction; and conversely they can be brought to the front.",
       "the example of p. 73 with v for &: (all x. ex y. all z. (A(x)|B(y,z)|C)) <-> (all x. A(x)) | (ex y. all z. B(y,z)) | C, by the chain r16–r22 with the rules of p. 73 r08, r11",
       note="Holds where each variable occurs in one member only; r34 states the limit.")
def _():
    allor, exor = P("(all x. (A(x) | B)) <-> (all x. A(x)) | B"), P("(ex x. (A(x) | B)) <-> (ex x. A(x)) | B")
    d = chain("or", allor, exor, allor, _o[0], (_o[1], _o[2]), (_o[3], _o[4]))
    ok, w = decide(_o[4]); return all(x[1] for x in d) and ok and decide(allor)[0] and decide(exor)[0], f"{len(d)} steps in order; {w}"


c07 = fm(74, "r07.1", "axiom", "Instance of the first axiom of the conjunction.", "instance of A & B -> A", one("instance", lambda f: pc([], f)))
c09 = fm(74, "r09.1", "step", "From r07 by (x) before both sides.", "r07, (x) before both sides", one("both sides", lambda f: r_both(c07, f, "a")))
_b = P("A(a) & B(a) -> B(a)")
c10 = fm(74, "r10.2", "step", "Likewise for the second member.", "A(a)&B(a) -> B(a), (x) before both sides", lambda f: [("axiom", pc([], _b)), ("both sides", r_both(_b, f, "a"))])
c11 = fm(74, "r11.1", "step", "From r09 and r10 by the schema of the conjunction (bar below r10).", "r09, r10, propositional calculus", one("conjunction", lambda f: pc([c09, c10], f)))
c13 = fm(74, "r13.1", "axiom", "Instance of the third axiom of the conjunction.", "instance of A -> (B -> A & B)", one("instance", lambda f: pc([], f)))
c14 = fm(74, "r14.1", "axiom", "The axiom for (x), first line of the simpler proof.", "axiom", one("axiom", ax_all))
c15 = fm(74, "r15.1", "axiom", "The axiom for (x).", "axiom", one("axiom", ax_all))
c16 = fm(74, "r16.1", "step", "From r13 and r15 by the chain inference.", "r15, r13, chain", one("chain", lambda f: pc([c13, c15], f)))
c16b = fm(74, "r16.2", "axiom", "The axiom for (x) with B, second line of the simpler proof.", "axiom", one("axiom", ax_all))
c17 = fm(74, "r17.1", "step", "From r16 by exchanging the antecedents.", "r16, propositional calculus", one("exchange", lambda f: pc([c16], f)))
c18 = fm(74, "r18.1", "step", "Simpler proof: from r14 and r16.2, the two consequents joined.", "r14, r16.2, propositional calculus; left side from r17.2", one("conjunction", lambda f: pc([c14, c16b], f)), left=tex(74, "r17.2"), place="r17.2–r18.1")
c19 = fm(74, "r19.1", "axiom", "The axiom for (x) with B.", "axiom", one("axiom", ax_all))
c20 = fm(74, "r20.1", "step", "Simpler proof: from r18 by the schema of (x).", "schema of (x) on r18; left side from r17.2", one("schema (x)", lambda f: r_all(c18, f, "a")), left=tex(74, "r17.2"))
c22 = fm(74, "r22.1", "step", "From r17 and r19 by the chain inference (bar above r22).", "r19, r17, chain", one("chain", lambda f: pc([c17, c19], f)))
c23 = fm(74, "r23.1", "step", "From r22 by the schema of (x) with two antecedents.", "schema of (x) on r22; left side from r22; arrows grouped to the right", one("schema (x)", lambda f: r_all(c22, f, "a")), left="(x) B(x)", note=_nb + "See the next line.")
slip(74, "r23.1", "bracket before (x)A(x) and at the end", "r22 has the bracket.")
c24 = fm(74, "r24.1", "step", "From r23 by importation and exchange of the members.", "r23, propositional calculus", one("importation", lambda f: pc([c23], f)), note="Also the last line of the simpler proof (the same formula as r20).")
c06 = fm(74, "r06.1", "equivalence", "The rule for (x) and &, from r11 and r24.", "r11, r24, propositional calculus", one("both halves", lambda f: pc([c11, c24], f)))
_ea, _eb = P("A(a) -> ex x. A(x)"), P("B(a) -> ex x. B(x)")
c25 = fm(74, "r25.1", "step", "For (Ex) and v: from the axioms for (Ex).", "A(a)->(Ex)A(x), B(a)->(Ex)B(x), propositional calculus", lambda f: [("axioms", ax_ex(_ea) and ax_ex(_eb)), ("disjunction", pc([_ea, _eb], f))])
c26 = fm(74, "r26.1", "step", "From r25 by the schema of (Ex).", "schema of (Ex) on r25", one("schema (Ex)", lambda f: r_ex(c25, f, "a")))
c27 = fm(74, "r27.1", "axiom", "Instance of the first axiom of the disjunction.", "instance of A -> A v B", one("instance", lambda f: pc([], f)))
c28 = fm(74, "r28.1", "step", "From r27 by (Ex) before both sides.", "r27, (Ex) before both sides", one("both sides", lambda f: r_both(c27, f, "a")))
_d = P("B(a) -> A(a) | B(a)")
c29 = fm(74, "r29.1", "step", "The same for B.", "B(a) -> A(a) v B(a), (Ex) before both sides", lambda f: [("axiom", pc([], _d)), ("both sides", r_both(_d, f, "a"))])
c30 = fm(74, "r30.1", "step", "From r28 and r29 by the schema of the disjunction.", "r28, r29, propositional calculus", one("disjunction", lambda f: pc([c28, c29], f)))
K8 = ("iff", c26[1], c26[2])


@claim(74, "r08.1–r08.4", "other", "The derivation r07–r11 can be turned dually.", "dual (sides exchanged, (x)/(Ex), &/v) of r07, r09, r10, r11 = r27, r28, r29, r30, sign for sign",
       note="first: keep of the words; the calculation supports them, and the change at r11.3 (the derivation further down is not needed).")
def _():
    return all(same(dual(x), y) for x, y in ((c07, c27), (c09, c28), (c10, c29), (c11, c30))), "all four lines agree"


@claim(74, "r23.2–r23.4", "other", "The simpler proof r14–r20 can be dualised (word as the first reader has it).", "dual of r14, r16.2, r18, r20 = axioms for (Ex), r25, r26; the longer proof r13, r16, r17, r22, r23 has no dual (nested implication)",
       rep="r23.4: [ableitbar.?] → dualisierbar.", ink="unclear 75", status="open", dec="allowed",
       note="first: change of a word. The proof is derivable as well as dualisable, so the calculation does not require the change; it shows that the new word is true and fits this proof only.")
def _():
    return (same(dual(c14), _ea) and same(dual(c16b), _eb) and same(dual(c18), c25) and same(dual(c20), c26)
            and all(dual(x) is None for x in (c13, c16, c17, c22, c23))), "simpler proof dualises line by line, the longer one does not"


@claim(74, "r31.1–r33.2", "equivalence", "Meaning of the rules: extension of the associative and commutative law.", "for n = 2, 3, 4: (A1&B1)&..&(An&Bn) <-> (A1&..&An)&(B1&..&Bn), and the same with v")
def _():
    ok = True
    for n in (2, 3, 4):
        for o in "&|":
            j = lambda l: f" {o} ".join(l); A = [f"A{i}" for i in range(n)]; B = [f"B{i}" for i in range(n)]
            ok &= taut(f"({j([f'({x} {o} {y})' for x, y in zip(A, B)])}) <-> (({j(A)}) {o} ({j(B)}))")
    return ok, "tautologies for n = 2, 3, 4"


_g = ["(all x. (A(x) | B(x))) <-> (all x. A(x)) | (all x. B(x))", "(ex x. (A(x) & B(x))) <-> (ex x. A(x)) & (ex x. B(x))"]


@claim(74, "r34.1–r34.13", "domain", "The formulas do not hold if (x) is taken with v and (Ex) with &.", "; ".join(_g) + ": both must fail",
       note="One direction holds in each case ((x)A v (x)B -> (x)(A v B); (Ex)(A & B) -> (Ex)A & (Ex)B); the page does not say so.")
def _():
    m = [valid_upto(s, 2) for s in _g]
    h = decide(P("(all x. A(x)) | (all x. B(x)) -> all x. (A(x) | B(x))"))[0] and decide(P("(ex x. (A(x) & B(x))) -> (ex x. A(x)) & (ex x. B(x))"))[0]
    return all(m) and h, f"countermodels with {m[0][0]} and {m[1][0]} elements; one direction of each valid"


@claim(74, "r34.8, r34.11", "reading", "The connectives in r34 are v (after a blotted sign) and & in this order.", "exchanged: r06 and (Ex)(A v B) <-> (Ex)A v (Ex)B, which hold, so the sentence would be false",
       dec="required", note="first: keep of both signs.")
def _(): return decide(c06)[0] and decide(K8)[0], "with the signs exchanged both formulas are valid, so 'nicht' would be wrong"


# ---------------------------------------------------------------- p. 75
S4 = r"(Ex)(Ey)(\mathfrak{A}(x,y) \vee \mathfrak{B}(x,y))"; S23 = r"\overline{(x)}(Ey) \mathfrak{A}(x,y) \sim (Ex)\overline{(Ey)} \mathfrak{A}(x,y)"
D = lambda *a: ("pred", "A", a); E_ = lambda *a: ("pred", "B", a)


@claim(75, "r04.1+", "reading", "The formula after the colon is the one converted in r05–r07.", show(rd(S4)) + "  IS the left side of r06", rep="r04.1+: no token → $" + S4 + "$", ink="shown 95",
       status="holds with a change the ink shows", dec="allowed", note="asked (both readers) and first: the same formula. Row of the transcription, so a doubt. r06 repeats the formula, so the chain does not depend on it.")
def _(): return same(rd(S4), F(75, "r06.1")[1]), "sign for sign the left side of r06"


d05 = fm(75, "r05.1", "step", "The rule for (Ex) and v applied behind the free variable a.", "p. 74 r26, r30 with A(a,.), B(a,.) for A, B", lambda f: [("p. 74", pc([c26, c30], K8)), ("substitution", same(sub(K8, {"A": ("t", D("a", "t")), "B": ("t", E_("a", "t"))}), f))])
d06 = fm(75, "r06.1", "step", "From r05 by (Ex) before both sides.", "(Ex) before both sides of r05 (p. 70)", one("both sides", lambda f: r_both(d05, f, "a")))
_7 = sub(K8, {"A": ("t", ("ex", "y", D("t", "y"))), "B": ("t", ("ex", "y", E_("t", "y")))})
d07 = fm(75, "r07.1", "step", "The rule once more, for x.", "p. 74 rule with (Ey)A(.,y), (Ey)B(.,y) for A, B; transitivity with r06", one("rule and transitivity", lambda f: pc([d06, _7], f)), left=S4)
d11 = fm(75, "r11.1", "axiom", "The axiom for (Ex).", "axiom", one("axiom", ax_ex))
d12 = fm(75, "r12.2", "step", "Contraposition of r11.", "r11.1, propositional calculus", one("contraposition", lambda f: pc([d11], f)))
d13 = fm(75, "r13.1", "step", "From r12 by the schema of (x); this is (1a).", "schema of (x) on r12.2; left side from r12.2", one("schema (x)", lambda f: r_all(d12, f, "a")), left=r"\overline{(Ex)} A(x)")
d10 = fm(75, "r10.1", "step", "From (1a) by contraposition (arrow from r13).", "r13, propositional calculus", one("contraposition", lambda f: pc([d13], f)))
NA = {"A": ("t", NOT(("pred", "A", ("t",))))}
d11b = fm(75, "r11.2", "step", "r10 with the negation of A for A.", "substitution of ~A(.) for A(.) in r10", one("substitution", lambda f: same(sub(d10, NA), f)))
_n, _N = P("A(a) <-> ~~A(a)"), P("(all x. A(x)) <-> all x. ~~A(x)")
d12b = fm(75, "r12.4", "step", "(2b), from r11.2 by removing the double negation behind (x).", "r11.2; A(a) ~ ~~A(a), (x) before both sides", lambda f: [("double negation", pc([], _n) and r_both(_n, _N, "a")), ("replacement", pc([d11b, _N], f))])
d14 = fm(75, "r14.1", "axiom", "The axiom for (x).", "axiom", one("axiom", ax_all))
d15 = fm(75, "r15.1", "step", "Contraposition of r14.", "r14.1, propositional calculus", one("contraposition", lambda f: pc([d14], f)))
d16 = fm(75, "r16.2", "step", "(2a), from r15 by the schema of (Ex).", "schema of (Ex) on r15.1", one("schema (Ex)", lambda f: r_ex(d15, f, "a")))
d17 = fm(75, "r17.2", "step", "Contraposition of (2a).", "r16.2, propositional calculus", one("contraposition", lambda f: pc([d16], f)), place="r17.1–r17.2")
d18 = fm(75, "r18.1", "step", "r17 with the negation of A for A.", "substitution of ~A(.) for A(.) in r17.2", one("substitution", lambda f: same(sub(d17, NA), f)))
d20 = fm(75, "r20.2", "provable", "Double negation, identical in the propositional calculus.", "instance of a tautology", one("instance", lambda f: pc([], f)))
d21 = fm(75, "r21.1", "step", "From r20 by (Ex) before both sides.", "(Ex) before both sides of r20", one("both sides", lambda f: r_both(d20, f, "a")))
d22 = fm(75, "r22.1", "step", "From r21 by negating both sides.", "r21, propositional calculus", one("negation", lambda f: pc([d21], f)))
d19 = fm(75, "r19.2", "step", "(1b), from r18 and the remark r20–r22.", "r18, r22, propositional calculus; left side from r18", one("replacement", lambda f: pc([d18, d22], f)), left=r"(x) \overline{A(x)}", place="r19.1–r19.2")
d15b = fm(75, "r15.2", "equivalence", "(1a) and (1b) together give the equivalence.", "r13 as (1a), r19 as (1b), propositional calculus", lambda f: [("both halves", pc([d13, d19], f)), ("r12.2 as (1a) must not do", not pc([d12, d19], f))], place="r14.2–r15.2",
          note="First formalisation took (1a) for the formula in whose row the label is boxed (r12.2): fails. The label stands beside the pair r12, r13 and means its result r13; with that it passes.")
d17b = fm(75, "r17.3", "equivalence", "(2a) and (2b) together give the equivalence.", "r16.2 as (2a), r12.4 as (2b), propositional calculus", lambda f: [("both halves", pc([d16, d12b], f)), ("r10 or r11.2 as (2b) must not do", not pc([d16, d10], f) and not pc([d16, d11b], f))], place="r16.3–r17.3",
          note="first: keep of the blotted label (2b). Of the three formulas in the right margin only r12.4 serves as (2b).")
_23 = sub(d17b, {"A": ("t", ("ex", "y", D("t", "y")))})


@claim(75, "r23.6+", "reading", "The formula after the colon: negation taken through the first of two quantifiers.", show(rd(S23)) + "  BY  r17.3 with (Ey)A(.,y) for A", rep="r23.6+: no token → $" + S23 + "$", ink="shown 95",
       status="holds with a change the ink shows", dec="required", note="asked (both readers) and first: the same formula. Row of the transcription, so a doubt. Without it r24, which begins with the sign of equivalence, has no left side.")
def _(): ok, w = decide(rd(S23)); return ok and same(rd(S23), _23), "exactly the substitution instance; " + w


_yb = sub(d15b, {"A": ("t", D("a", "t"))}); _yB = ("iff", ("ex", "x", NOT(("ex", "y", D("x", "y")))), ("ex", "x", ("all", "y", NOT(D("x", "y")))))
d24 = fm(75, "r24.1", "step", "Negation taken through the second quantifier.", "r15.2 with A(a,.) for A, (Ex) before both sides, transitivity with r23.6+; left side from r23.6+",
         lambda f: [("behind (Ex)", r_both(_yb, _yB, "a")), ("transitivity", pc([_23, _yB], f))], left=r"\overline{(x)}(Ey) \mathfrak{A}(x,y)")
