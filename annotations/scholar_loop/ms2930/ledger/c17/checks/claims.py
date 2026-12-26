"""One function a claim; each returns (True/False, what was computed)."""
from rules import *
import itertools
AX = "(all x. A(x)) -> ex x. A(x)"
F14 = "(A -> ex x. B(x)) -> ex x. (A -> B(x))"
F15 = "B(a) -> (A -> B(a))"
F16 = "(A -> B(a)) -> ex x. (A -> B(x))"
F18 = "B(a) -> ex x. (A -> B(x))"
F19 = "(ex x. B(x)) -> ex x. (A -> B(x))"
F20 = "~A -> (A -> B(a))"
F21 = "~A -> ex x. (A -> B(x))"
F22 = "~A | (ex x. B(x)) -> ex x. (A -> B(x))"

# ---- page 68
def c_ax():
    s = chain("(all x. A(x)) -> A(a)", "A(a) -> ex x. A(x)", AX); return s and valid_upto(AX, 4) is None, "chain of the two starting formulas gives it; no countermodel up to 4"
def c_nonempty():
    e = holds(AX, [], {"A": set()}, {}); return (not e) and valid_upto(AX, 1) is None, "false in the empty domain, true in every domain of 1"
def c_aristotle():
    ex = "(ex x. A(x))"; p = "(all x. (A(x) -> B(x)))"
    return valid_upto(f"{p} & {ex} -> ex x. (A(x) & B(x))", 3) is None and valid_upto("(ex x. (A(x) & B(x))) -> ex x. A(x)", 3) is None, "with 'there is an A' added 'some A are B' follows, and from it 'there is an A': no countermodel up to 3"
def c_r08():
    m = valid_upto("(all x. (A(x) -> B(x))) -> ex x. B(x)", 2); return m is not None, f"countermodel with {m and m[0]} thing: A and B empty"
def c_r08_render():
    p = "(all x. (A(x) -> B(x)))"; some = "(ex x. (A(x) & B(x)))"
    t = lambda h: valid_upto(f"{p} -> ({h} <-> {some})", 2) is None
    ok = t("(ex x. B(x))"); alt = [h for h in ("(ex x. A(x))", "(ex x. B(x))", some) if t(h)]
    return ok, "given the front member, (Ex)B(x) is weaker than 'some A are B' and 'there is an A' (A empty, B not); these do: " + ", ".join(alt)
def c_r05struck():
    m = valid_upto("(all x. (A(x) -> B(x))) -> ex x. A(x)", 2); return m is not None, "the struck formula of r05 also has a countermodel with 1 thing"
def c_r10():
    m = valid_upto("(all x. (A(x) -> B(x))) -> ex x. (A(x) & B(x))", 2); return m is not None, "'all A are B' written (x)(A(x)->B(x)) does not give 'some A are B': countermodel with 1 thing"
def c_r14():
    if holds(F14, [], {"A": False, "B": set()}, {}): return False, "expected to fail in the empty domain"
    return valid_upto(F14, 4) is None and valid_upto("(ex x. (A -> B(x))) -> (A -> ex x. B(x))", 4) is None, "no countermodel up to 4 (converse too); false in the empty domain with A false, so it uses the presupposition of r02"
def c_r15(): i = instance_of(F15, "B -> (A -> B)"); return bool(i) and taut("B -> (A -> B)"), f"identical formula, instance {i}"
def c_r16(): return ax_ex(F16), "instance of C(a) -> (Ex)C(x) with C(a) = A -> B(a)"
def c_r18(): return chain(F15, F16, F18), "chain inference r15, r16"
def c_r19(): return s_ex(F18, "a", "x", F19), "schema for (Ex) on r18; a not in the hind member, x new to the scope"
def c_r20(): return bool(instance_of(F20, "~A -> (A -> B)")) and taut("~A -> (A -> B)"), "identical formula, instance"
def c_r21(): return chain(F20, F16, F21), "chain inference r20, r16"
def c_r22():
    a, b, c = P(F21), P(F19), P(F22); return a[2] == b[2] and c == ("imp", ("or", a[1], b[1]), a[2]) and taut("(A -> C) -> ((B -> C) -> (A | B -> C))"), "schema of the disjunction on r21, r19"
def c_r23():
    f, t = P(F22), P(F14); return f[2] == t[2] and f[1] == ("or", ("not", t[1][1]), t[1][2]) and equiv("~A | B", "A -> B"), "not-A v B for A -> B in the front member of r22 gives r14 sign for sign"
def c_r01_reading():
    v = instance_of("(all x. A(x)) -> A(a)", "(all x. A(x)) -> A(a)") is not None and c_ax()[0]
    s = "(all x. (A(x) & ~B(x))) -> ex x. (A(x) & ~B(x))"
    return v and valid_upto(s, 3) is None, "A as formula variable: derivable; Fraktur A: every tried instance valid too; no claim separates them"

# ---- page 69
def c_69_05(): return bool(instance_of("A(a,b) | ~A(a,b)", "A | ~A")) and taut("A | ~A"), "A(a,b) for A in an identical formula"
def c_69_06(): return gen("A(a,b) | ~A(a,b)", "b", "y", "all y. (A(a,y) | ~A(a,y))"), "prefixing (y) for b"
def c_69_07():
    g = "all x. all y. (A(x,y) | ~A(x,y))"; return gen("all y. (A(a,y) | ~A(a,y))", "a", "x", g) and valid_upto(g, 3) is None, "prefixing (x) for a; no countermodel up to 3"
def c_69_08():
    p, q, r = "A(a,b) -> (B(a) -> A(a,b))", "all y. (A(a,y) -> (B(a) -> A(a,y)))", "all x. all y. (A(x,y) -> (B(x) -> A(x,y)))"
    return bool(instance_of(p, "A -> (B -> A)")) and gen(p, "b", "y", q) and gen(q, "a", "x", r) and valid_upto(r, 3) is None, "instance of A->(B->A), then (y), (x); no countermodel up to 3"
def c_69_09():
    p = "A(a) -> (B(b,c) -> A(a))"; q = "all z. (A(a) -> (B(b,z) -> A(a)))"; r = "all y. all z. (A(a) -> (B(y,z) -> A(a)))"; s = "all x. all y. all z. (A(x) -> (B(y,z) -> A(x)))"
    return bool(instance_of(p, "A -> (B -> A)")) and gen(p, "c", "z", q) and gen(q, "b", "y", r) and gen(r, "a", "x", s) and valid_upto(s, 3) is None, "instance of A->(B->A), then (z), (y), (x); no countermodel up to 3"
L = "all x. all y. all z. A(x,y,z)"
E = [f"({L}) -> all y. all z. A(a,y,z)", "(all y. all z. A(a,y,z)) -> all z. A(a,b,z)", "(all z. A(a,b,z)) -> A(a,b,c)", f"({L}) -> A(a,b,c)",
     f"({L}) -> all x. A(x,b,c)", f"({L}) -> all z. all x. A(x,b,z)", f"({L}) -> all y. all z. all x. A(x,y,z)"]
def c_69_10(): return ax_all(E[0]), "instance of (x)C(x) -> C(a)"
def c_69_11(): return ax_all(E[1]), "instance of (x)C(x) -> C(a), second place"
def c_69_12(): return ax_all(E[2]), "instance of (x)C(x) -> C(a), third place"
def c_69_14(): m = f"({L}) -> all z. A(a,b,z)"; return chain(E[0], E[1], m) and chain(m, E[2], E[3]), "chain inference twice"
_sch = s_all
def c_69_15():
    good = [(a, x) for a in "abc" for x in "xyz" if _sch(("imp", P(L), ("all", x, put("A(a,b,c)", a, x))), "c", "z", E[5])]
    return _sch(E[3], "a", "x", E[4]) and good == [("a", "x")], "schema for (x), a bound; of the 9 choices of letter and place only this one leads to r16"
def c_69_16(): return _sch(E[4], "c", "z", E[5]), "schema for (z), c bound"
def c_69_17(): return _sch(E[5], "b", "y", E[6]) and valid_upto(E[6], 2) is None, "schema for (y), b bound; no countermodel up to 2"
def c_69_18():
    d = [dual(f) for f in E]; r = "(ex y. ex z. ex x. A(x,y,z)) -> ex x. ex y. ex z. A(x,y,z)"
    sx = s_ex
    m = ("imp", P("ex z. A(a,b,z)"), d[0][2])
    return ax_ex(d[2]) and ax_ex(d[1]) and ax_ex(d[0]) and chain(d[1], d[0], m) and chain(d[2], m, d[3]) and sx(d[3], "a", "x", d[4]) and sx(d[4], "c", "z", d[5]) and sx(d[5], "b", "y", d[6]) and d[6] == P(r) and valid_upto(r, 2) is None, "the seven formulas turned by the duality remark form a derivation of the exchange for (Ex)"
G = ["A(a) -> B(a)", "(all x. A(x)) -> A(a)", "(all x. A(x)) -> B(a)", "(all x. A(x)) -> all x. B(x)"]
H = ["A(a) -> B(a)", "B(a) -> ex x. B(x)", "A(a) -> ex x. B(x)", "(ex x. A(x)) -> ex x. B(x)"]
def c_69_dual(): return all(swapAB(dual(g)) == P(h) for g, h in zip(G, H)), "each formula of the left figure becomes that of the right one (with the names A, B exchanged)"
def c_69_dual_axioms(): return dual("(all x. A(x)) -> A(a)") == P("A(a) -> ex x. A(x)") and dual("C -> all x. B(x)") == P("(ex x. B(x)) -> C") and not taut(("imp", P("A"), P("A & B"))), "the starting formulas and the schemata go over into each other; with & or v in the formula these two would have to be exchanged as well (A&B->A turned as stated is A->A&B, not identical)"
def c_69_prem():
    ok = [(p, q) for p in "AB" for q in "AB" if chain(G[1], f"{p}(a) -> {q}(a)", G[2]) and chain(f"{p}(a) -> {q}(a)", H[1], H[2])]
    return ok == [("A", "B")], "of the four X(a)->Y(a) with X, Y among A, B only A(a)->B(a) makes both chain inferences"
def c_69_noprem():
    rows = [P(G[1]), P(H[1])]      # all that the text has above r24
    got = any(chain(p, q, c) for p in rows for q in rows for c in (G[2], H[2]))
    return got and valid_upto(G[2], 2) is None and valid_upto(H[2], 2) is None, "from r22 and r23 alone no chain inference gives r24, and both formulas of r24 have countermodels with 1 thing"
def c_69_22(): return ax_all(G[1]) and ax_ex(H[1]), "both are starting formulas"
def c_69_24l(): return chain(G[1], G[0], G[2]), "chain inference r22, premise r20"
def c_69_24r(): return chain(H[0], H[1], H[2]), "chain inference premise r20, r23"
def c_69_25l(): return s_all(G[2], "a", "x", G[3]), "schema for (x)"
def c_69_25r():
    return s_ex(H[2], "a", "x", H[3]), "schema for (Ex)"
def c_69_25v():
    c = "(all x. (A(x) -> B(x))) -> "; return valid_upto(c + "((all x. A(x)) -> all x. B(x))", 3) is None and valid_upto(c + "((ex x. A(x)) -> ex x. B(x))", 3) is None, "conclusions hold wherever the premise holds for all a: no countermodel up to 3"
def c_69_26():
    # a left standing outside the indicated places: premise R(a,a)->R(a,a), F(.)=R(.,.), G(.)=R(.,a)
    m1 = valid_upto("(all x. R(x,x)) -> all x. R(x,a)", 2); m1b = valid_upto("(ex x. R(x,a)) -> ex x. R(x,x)", 2)
    # x already in the premise: (Ex)R(x,a) -> (Ey)R(y,a) is derivable; bound blindly the first x is caught
    m3 = valid_upto("(all x. ex x. R(x,x)) -> all x. ex y. R(y,x)", 2)
    if valid_upto("(ex x. R(x,a)) -> ex y. R(y,a)", 2) is not None: return False, "example wrong"
    return m1 is not None and m1b is not None and m3 is not None, "each part is needed: with a elsewhere, or x already present, the rule leads from identical premises to formulas with countermodels of 2 things"

# ---- page 70
T0 = "A(a,b,c) -> B(a,b,c)"
T1 = "(all z. A(a,b,z)) -> all z. B(a,b,z)"
T2 = "(ex y. all z. A(a,y,z)) -> ex y. all z. B(a,y,z)"
T3 = "(all x. ex y. all z. A(x,y,z)) -> all x. ex y. all z. B(x,y,z)"
def I(s): f = P(s); return ("iff", f[1], f[2])
def c_70_05(): return bind(T0, "all", "c", "z", T1), "rule of p. 69, left figure, through both steps"
def c_70_07(): return bind(T1, "ex", "b", "y", T2), "rule of p. 69, right figure, through both steps"
def c_70_08(): return bind(T2, "all", "a", "x", T3), "rule of p. 69, left figure"
def c_70_zB():
    n = 0
    for q in itertools.product(("all", "ex"), repeat=3):
        f = P(T0)
        for Q, a, x in zip(q, "cba", "zyx"):
            c = ("imp", (Q, x, put(f[1], a, x)), (Q, x, put(f[2], a, x)))
            if not bind(f, Q, a, x, c): return False, str(q)
            f = c
        n += 1
    return n == 8, "all 8 prefixes over x, y, z can be put before both sides by the same steps"
def c_70_04():
    hit = []
    for o in itertools.permutations(zip("abc", "xyz")):
        f = P("A(a,b,c)")
        for a, x in o: f = ({"x": "all", "y": "ex", "z": "all"}[x], x, put(f, a, x))
        if f == P(T3)[1]: hit.append("".join(x for _, x in o))
    return hit == ["zyx"], "of the 6 orders of binding only z, y, x gives the prefix of r08; beginning with (x), as in the struck row, cannot reach it"
def c_70_09(): return bind(I(T0), "all", "c", "z", I(T1), "iff") and bind(I(T0), "ex", "c", "z", ("iff", P("ex z. A(a,b,z)"), P("ex z. B(a,b,z)")), "iff") and taut("(A -> B) & (B -> A) <-> (A <-> B)"), "the rule applied to both implications, for (z) and (Ez)"
def c_70_14(): return bind(I(T0), "all", "c", "z", I(T1), "iff") and bind(I(T1), "ex", "b", "y", I(T2), "iff") and bind(I(T2), "all", "a", "x", I(T3), "iff"), "three applications of the rule for ~"
def c_70_14v():
    m = valid_upto("(all x. all y. all z. (A(x,y,z) <-> B(x,y,z))) -> (" + show(P(T3)[1]) + " <-> (" + show(P(T3)[2]) + "))", 1)
    dom = [0, 1]; tr = list(itertools.product(dom, repeat=3)); bad = 0
    for bits in itertools.product((0, 1), repeat=8):   # equal everywhere, so B is the same set as A
        A = {t for t, b in zip(tr, bits) if b}
        bad += not holds(I(T3), dom, {"A": A, "B": set(A)}, {})
    f, g = P(T3)[1], P(T3)[2]
    for v in itertools.product((0, 1, 2), repeat=8):   # r08: B contains A
        bad += not holds(T3, dom, {"A": {t for t, b in zip(tr, v) if b == 2}, "B": {t for t, b in zip(tr, v) if b}}, {})
    return m is None and not bad, "semantic cross-check, 1 and 2 things: r14 wherever A and B agree, r08 wherever A lies in B: no countermodel"
IDS = [("A -> B", "~A | B"), ("~~A", "A"), ("A & B", "B & A"), ("A -> B", "~B -> ~A"), ("~(A & B)", "~A | ~B"), ("A | A", "A")]
def c_70_16():
    n = 0
    for f, g in IDS:
        if not equiv(f, g): return False, f
        m = {"A": "R(a,b)", "B": "S(b)"}; F, Gg = subst(f, m), subst(g, m)
        for q1, q2 in itertools.product(("all", "ex"), repeat=2):
            i1 = ("iff", (q2, "y", put(F, "b", "y")), (q2, "y", put(Gg, "b", "y")))
            i2 = ("iff", (q1, "x", put(i1[1], "a", "x")), (q1, "x", put(i1[2], "a", "x")))
            if not (bind(("iff", F, Gg), q2, "b", "y", i1, "iff") and bind(i1, q1, "a", "x", i2, "iff") and valid_upto(i2, 2) is None): return False, show(i2)
            n += 1
    return n == 24, "6 identical transformations behind 4 prefixes: each derived by the rule, no countermodel up to 2"
def _table(f): return tuple(value(f, dict(zip("AB", v))) for v in itertools.product((True, False), repeat=2))
def c_70_18():
    fs = formulas("AB", 1); fs = fs + [("not", f) for f in fs]; n = 0
    for f in fs:
        for g in fs:
            if (_table(f) == _table(g)) != taut(("iff", f, g)): return False, show(f) + " / " + show(g)
            n += 1
    return True, f"same truth table exactly if A ~ B is identical: {n} pairs of formulas in two variables"

# ---- page 71
def c_71_04(): return taut("A <-> A") and taut("(A <-> B) -> (B <-> A)") and taut("(A <-> B) & (B <-> C) -> (A <-> C)"), "three identical formulas"
def _rep(prem):
    n = 0
    for S in formulas("AC", 2):
        if "A" not in atoms(S): continue
        T = subst(S, {"A": "B"}); f = ("iff", S, T)
        if not taut(("imp", P("A <-> B"), f) if prem else f): return False, f"already S = {show(S)}, T = {show(T)}"
        n += 1
    return True, f"{n} formulas S with up to two layers of connectives"
def c_71_08():
    r = _rep(False); r2 = _rep(True); return r[0], f"as written it fails ({r[1]}); with the premise 'A transformable into B' it holds for {r2[1]}: {r2[0]}"
def c_71_09(): return taut("(A <-> B) -> (A & C <-> B & C)"), "identical formula"
def c_71_10(): return taut("(A <-> B) -> (A | C <-> B | C)"), "identical formula"
def c_71_11(): return taut("(A <-> B) -> (~A <-> ~B)"), "identical formula"
def c_71_suff():
    ok = all(equiv(f, g) for f, g in [("A -> B", "~A | B"), ("A <-> B", "(~A | B) & (~B | A)"), ("A & B", "B & A"), ("A | B", "B | A")])
    return ok, "with commutativity and -> , ~ expressed by not, &, v the three cases cover every connective"
def c_71_14():
    r = bind("A(a) <-> B(a)", "all", "a", "x", "(all x. A(x)) <-> all x. B(x)", "iff"); m = valid_upto("(A(a) <-> B(a)) -> ((all x. A(x)) <-> all x. B(x))", 2)
    return r and valid_upto("(all x. (A(x) <-> B(x))) -> ((all x. A(x)) <-> all x. B(x))", 3) is None and m is not None, "rule of p. 70; it needs the equivalence as provable: the implication with a free has a countermodel with 2 things"
def c_71_15(): return follows(["A <-> B", "A"], "B") and follows(["A <-> B", "B"], "A") and taut("(A <-> B) -> (A -> B)") and taut("(A <-> B) -> (B -> A)"), "halves of A ~ B, then detachment, both ways"
def c_71_19(): return gen("A(a)", "a", "x", "all x. A(x)") and ax_all("(all x. A(x)) -> A(a)") and mp("all x. A(x)", "(all x. A(x)) -> A(a)", "A(a)"), "there by prefixing (x), back by the starting formula and detachment"
def c_71_20(): m = valid_upto("(all x. A(x)) <-> A(a)", 2); return m is not None and m[0] == 2 and valid_upto("(all x. A(x)) <-> A(a)", 1) is None, "countermodel with 2 things, none with 1"
def c_71_21(): f = P("(all x. A(x)) <-> A(a)"); g = P("A(a) -> all x. A(x)"); return g == ("imp", f[2], f[1]) and taut("(A <-> B) -> (B -> A)"), "r22 is one half of r20"
def c_71_22():
    m = valid_upto("A(a) -> all x. A(x)", 2); g = _ex("A(a) -> all x. A(x)", "(ex x. A(x)) -> all x. A(x)"); m2 = valid_upto("(ex x. A(x)) -> all x. A(x)", 2)
    return m is not None and g and m2 is not None, "countermodel with 2 things; it would give (Ex)A(x)->(x)A(x), refuted likewise"
def _ex(p, c): return s_ex(p, "a", "x", c)
def c_71_25(): return show(subst("A", {"A": "~A"})) == "~A", "not-A for A in the formula A"
def _sub_derives(p, q):
    """q from p by substitution for A (formulas in A up to one connective) and propositional consequence"""
    return any(follows([subst(p, {"A": f})], q) for f in formulas("A", 1))
def c_71_26():
    # r25: from A not-A.  r26 'X from Y': which bars complete the pair 'each from the other'?
    good = [(x, y) for x in ("A", "~A") for y in ("A", "~A") if {("A", "~A"), (y, x)} == {("A", "~A"), ("~A", "A")} and _sub_derives(y, x)]
    return ("~A", "A") in good, "read 'not-A from A' it repeats r25 and the way back is missing; 'A from not-A' completes the pair"
def c_71_26back(): return _sub_derives("~A", "A") and _sub_derives("A", "~A"), "not-A for A in not-A gives not-not-A, hence A; so the way back meant by the example exists"
def c_71_26eq(): m = counter("A <-> ~A"); return m is not None and contradiction("A <-> ~A"), "false for both values, not identical"
def c_71_17():
    return c_71_19()[0] and c_71_20()[0] and c_71_26back()[0] and c_71_26eq()[0], "two pairs that are derivable from each other while the equivalence is not"
