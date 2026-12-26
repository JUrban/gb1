from common import *
import random
C = []
def claim(f): C.append((f.__name__, f)); return f
def r(ok, txt): return ("PASS" if ok else "FAIL"), txt

# ===== page 42
@claim
def L01():
    fs = {"A->w": all(T5["imp"][x, "w"] == "w" for x in V5), "f->A": all(T5["imp"]["f", x] == "w" for x in V5),
          "w->Av-A": all(mv("w -> A | ~A", T5, A=x) == "w" for x in V5), "A&-A->f": all(mv("A & ~A -> f", T5, A=x) == "w" for x in V5)}
    return r(all(fs.values()), "the four added formulas take w for all 5 values: " + str(all(fs.values())))
@claim
def L02():
    # first version had group IV in the list as well: the page does not name IV here, and IV fails (see L50)
    b = bad(I + II12 + III, T5, V5); d = [matrix_taut(f, T5, {"w"}, V5) for f in DIST]
    return r(not b and rules_ok(T5, V5) and all(d), f"I, II1-2, III and the rules keep w; the two distributive formulas take {[x[1] if x else 'w' for x in d]}")
@claim
def L03():
    b = bad(Vgr, T5, V5)
    return r(bool(b), f"formulas of V not always w under the table: {len(b)} of {len(Vgr)}: {b}")
v = lambda n: ("v", n)
ax = lambda s: ("ax", s)
app = lambda *a: ("app",) + a
lam = lambda n, b: ("lam", n, b)
V1, _, V2, V3 = map(ax, Vgr)
exf = lam("a", lam("n", app(V3, app(V1, lam("z", v("a")), v("n")))))
d1 = lam("d", app(V3, app(V1, ax(III[0]), v("d")))); d2 = lam("d", app(V3, app(V1, ax(III[1]), v("d"))))
e = lam("a", lam("b", app(V1, app(ax(III[2]), app(exf, v("a")), app(exf, v("b"))), app(V2, lam("p", v("p"))))))
@claim
def L04():
    D = "~(~A | ~B)"
    parts = [proves(exf, "A -> (~A -> B)"), proves(d1, D + " -> A"), proves(d2, D + " -> B"), proves(("RC", d1, d2), D + " -> A & B"),
             proves(e, "A -> (B -> " + D + ")")]
    t = lam("f", lam("g", lam("x", app(("RC", d1, d2), app(e, app(v("f"), v("x")), app(v("g"), v("x")))))))
    return r(all(parts) and proves(t, II3) and not proves(t, "(A -> B) -> ((A -> C) -> (A -> C & B))"),
             "derivation of II 3) from I, III, V and the schema checked step by step (II 3) not used)")
@claim
def L05():
    # first version had group IV in the list as well: the page does not name IV here, and IV fails (see L50)
    b = bad(I + II12 + III, T4, V4); cl = all(z in V4 for t in T4.values() for z in t.values())
    return r(not b and cl and rules_ok(T4, V4), "4 values w,f,a,b: tables closed, I, II1-2, III always w, detachment and schema keep w")
@claim
def L06():
    return r(not bad(DIST, T4, V4), f"distributive formulas: {len(bad(DIST, T4, V4))} of 2 fail without c; with c {len(bad(DIST, T5, V5))} of 2 fail")
@claim
def L07():
    c = matrix_taut(II3, T4, {"w"}, V4)
    return r(c is not None, f"II 3) first non-w value: {c}")
@claim
def L08():
    slots = list("AAACABC"); mk = lambda s: "({}->{})->(({}->{})->({}->{}&{}))".format(*s)
    c = counter(mk(slots)); rep = []
    for i in range(7):
        for x in "ABC":
            if x != slots[i]:
                t = mk(slots[:i] + [x] + slots[i + 1:])
                if taut(t): rep.append((i + 1, x, parse(t) == parse(II3)))
    return r(c is None and mk(slots) == II3, f"as read refuted by {c}; one-letter repairs that are identical (letter no., new, is II 3)?): {rep}")
def inst(schema, m, row): return subst(schema, m) == parse(row)
@claim
def L09():
    m = {"A": "w", "B": "a", "C": "b"}
    q = "(w->a)->((w->b)->(w | a & b))"; ok = inst(II3, m, q); q2 = "(w->a)->((w->b)->(w -> a & b))"
    return r(ok, f"as read not the instance (and value {mv(q, T4)}); with -> for v: instance {inst(II3, m, q2)}, value {mv(q2, T4)}")
@claim
def L10():
    ok = all(T4["imp"]["w", x] == x for x in V4)
    return r(ok and mv("(w->a)->((w->b)->(w->a&b))", T4) == mv("a->(b->a&b)", T4), "w->x = x, so the row above becomes a->(b->a&b); same value " + mv("a->(b->a&b)", T4))
@claim
def L11():
    x = [mv(s, T4) for s in ("a&b", "a->(b->a&b)", "a->(b->f)", "a->f", "f")]
    return r(x[0] == "f" and set(x[1:]) == {"f"}, f"a&b, and the four members: {x}")
@claim
def L12():
    return r(parse("(B -> A) -> ((C -> A) -> (B | C -> A))") == parse(III[2]) and taut(III[2]) and not bad([III[2]], T4, V4), "is III 3), identical, always w in the table")
@claim
def L13():
    m = {"A": "f", "B": "a", "C": "b"}
    q = "(a->f)->((b->f) | (a | b -> f))"; q2 = "(a->f)->((b->f)->(a | b -> f))"
    return r(inst(III[2], m, q), f"as read not the instance (value {mv(q, T4)}); with -> for the first v: instance {inst(III[2], m, q2)}, value {mv(q2, T4)}")
@claim
def L14():
    x = [mv(s, T4) for s in ("a->f", "b->f", "a|b", "(a->f)->((b->f)->(a|b->f))", "f->(f->(w->f))", "f->(f->f)", "f->w")]
    return r(x == ["f", "f", "w", "w", "w", "w", "w"], f"a->f, b->f, avb; then the members: {x}")
@claim
def L15():
    return r(bool(bad([II3], T4, V4)) and not bad([III[2]], T4, V4), "with I, II1-2, III1-2, schemata and distributive laws w: II 3) fails, its dual III 3) does not")
A_ = ("~", ("&", "p", ("~", "q"))); B_ = ("~", ("&", "p", ("-", "q"))); M_ = ("-", ("&", "p", ("-", "q")))
def detach(f): return next((M for M in models("pq") if lew(f, 0, M) and lew("p", 0, M) and not lew("q", 0, M)), None)
def neceq(f):  # p->q true in every open world
    return next((M for M in models("pq") if lew(f, 0, M) != all(not lew("p", u, M) or lew("q", u, M) for u in range(M[0]) if (0, u) in M[1])), None)
@claim
def L16():
    a, b = detach(A_), neceq(A_)
    return r(a is None and b is None, f"~(p&~q): detachment fails with {a[0] if a else 0} worlds, differs from 'p->q necessary'; ~(p&-q): detachment {'ok' if detach(B_) is None else 'fails'}, equals it: {neceq(B_) is None} (reflexive models up to 3 worlds)")
@claim
def L17(): return r(equiv("~(p & ~q)", "p -> q"), "-(p&-q) has the table of p->q")
@claim
def L18():
    f = [M for M in models("p") if lew(("~", "p"), 0, M) and not lew(("-", "p"), 0, M)]
    g = next((M for M in models("p") if lew(("-", "p"), 0, M) and not lew(("~", "p"), 0, M)), None)
    return r(not f and g is not None, f"impossible gives not in all models up to 3 worlds; the converse fails with {g[0]} worlds")

# ===== page 43
@claim
def L19():
    X, h = GOAL; have = {(X, x) for x in X}; todo = list(AX43); steps = 0
    while todo:
        b = next((s for s in todo if all((X, x) in have for x in s[0])), None)
        if b is None: break
        c = cut([(X, x) for x in b[0]], b); assert c == (X, b[1]); have.add(c); todo.remove(b); steps += 1
    ex = (X, h) in have
    rnd = random.Random(1); n = m = 0
    for _ in range(300):
        axs = [(frozenset(rnd.sample(range(5), rnd.choice((1, 2, 3)))), rnd.randrange(5)) for _ in range(4)]
        for k in range(1, 32):
            X = frozenset(i for i in range(5) if k >> i & 1); cl = closure(X, axs)
            sem = {h for h in range(5) if all(h in Y for Y in models5(axs) if X <= Y)}
            n += 1; m += cl == sem
    return r(ex and n == m, f"example: {steps} syllogisms, every minor has the antecedent of the goal; random systems: {m} of {n} complexes complete")
def models5(axs):
    return [Y for k in range(32) for Y in [frozenset(i for i in range(5) if k >> i & 1)] if all(not b <= Y or h in Y for b, h in axs)]
@claim
def L20(): return r(all(M[1] == GOAL[1] for _, M, _ in PROOF44), "the 4 majors of p. 44 all end in s, as the goal does")
@claim
def L21(): return r(all(M[1] == K[1] for _, M, K in PROOF44) and all(cut(m, M)[1] == M[1] for m, M, _ in PROOF44), "major and conclusion end alike in the 4 syllogisms of p. 44")
@claim
def L22(): return r(all(x in AX43 for m, _, _ in PROOF44 for x in m) and all(PROOF44[i + 1][1] == PROOF44[i][2] for i in range(3)), "p. 44: every minor is an axiom, each later major is the conclusion just derived")
@claim
def L23():
    triv = PROOF44[0][1][1] in PROOF44[0][1][0]
    rnd = random.Random(2); n = m = 0
    for _ in range(200):
        axs = [(frozenset(rnd.sample(range(5), rnd.choice((1, 2, 3)))), rnd.randrange(5)) for _ in range(4)]
        for h in range(5):
            reach = {frozenset(i for i in range(5) if k >> i & 1) for k in range(32) if k >> h & 1}; todo = list(reach)
            while todo:
                K = todo.pop()
                for b, x in axs:
                    if x in K:
                        c = cut([(b, x)], (K, h))[0]
                        if c not in reach: reach.add(c); todo.append(c)
            for k in range(1, 32):
                X = frozenset(i for i in range(5) if k >> i & 1); d = h in closure(X, axs)
                n += 1; m += d == (X in reach)
    return r(triv and n == m, f"p. 44 starts from a trivial major; 200 random systems on 5 elements: the special form reaches what follows in {m} of {n} cases")
@claim
def L24():
    heads = sorted({h for _, h in AX43}); els = set("abcdfghikrsuvw"); front = set()
    for k in range(1, 2 ** len(heads)):
        K = frozenset(h for i, h in enumerate(heads) if k >> i & 1)
        for h in K: front.add((K, h))
    seen = set(front); todo = list(front)          # majors without accessory element: every element of the antecedent delivered by a minor
    while todo:
        K, h = todo.pop()
        for ch in itertools.product(*[[a for a in AX43 if a[1] == x] for x in K]):
            c = cut(list(ch), (K, h))
            if c not in seen: seen.add(c); todo.append(c)
    without = GOAL in seen
    acc = [len(M[0]) - len(m) for m, M, _ in PROOF44]
    return r(not without and min(acc) > 0, f"without accessory elements the goal is {'reached' if without else 'not reached'}; the majors of p. 44 carry {acc} accessory elements")
@claim
def L25(): return r("s" in closure("abcdghi", AX43), "closure of abcdghi under the 7 axioms contains s")
@claim
def L26():
    K, h = S("uvwrfks->s"); return r(K == {x for _, x in AX43} and h in K, f"consequents of the axioms {''.join(sorted({x for _, x in AX43}))} = antecedent; trivial since s stands in it")
@claim
def L27():
    els = {x for b, _ in AX43 for x in b} | {h for _, h in AX43}
    return r(els - {h for _, h in AX43} == set("abcdghi"), "elements that are no consequent: " + "".join(sorted(els - {h for _, h in AX43})))

# ===== page 44
@claim
def L28():
    rows = ["kuvw->r", "guvr->s", "kuvw->r", "abc->u", "cd->v", "df->w", "gi->k", "gh->f"]
    return r(all(S(x) in AX43 for x in rows) and set(map(S, rows)) == set(AX43), "8 rows, each an axiom of p. 43; all 7 axioms occur")
def stp(i):
    m, M, K = PROOF44[i]; c = cut(m, M); return r(c == K, "computed " + "".join(sorted(c[0])) + " -> " + c[1])
@claim
def L29(): return stp(0)
@claim
def L30(): return stp(1)
@claim
def L31(): return stp(2)
@claim
def L32(): return stp(3)
def rule(names, prem, concl): return next((D for D in domains(names) if all(p(D) for p in prem) and not concl(D)), None)
G = lambda f: (lambda D: All(f, D))
@claim
def L33():
    a = rule("ABCD", [G("A & B -> C")], G("A & B & D -> C")); b = rule("ABCD", [G("A -> B"), G("B & C -> D")], G("A & C -> D"))
    return r(a is None and b is None, "immediate inference and syllogism lead from true to true for predicates (full decision)")
@claim
def L34(): return r(rule("ABC", [G("A -> B"), G("B -> C")], G("A -> C")) is None, "chain inference valid (full decision)")
@claim
def L35():
    f = rule("AB", [G("A -> B")], G("~(~B -> ~A)")); g = rule("AB", [G("A -> B")], G("~B -> ~A"))
    return r(f is None, f"with the long bar as negation: countermodel with {len(f) if f else 0} thing(s); without it: {'valid' if g is None else 'fails'}")
@claim
def L36():
    f = rule("ABC", [G("A -> B")], G("~(A & C -> B & C)")); g = rule("ABC", [G("A -> B")], G("A & C -> B & C"))
    return r(f is None, f"with the long bar as negation: countermodel with {len(f) if f else 0} thing(s); without it: {'valid' if g is None else 'fails'}")
@claim
def L37(): return r(valid_upto("(all x. A(x) -> B(x)) & (all x. B(x) -> C(x)) -> (all x. A(x) -> C(x))", 3) is None and L34()[0] == "PASS", "the sentence in words = the figure of r23-r27; no countermodel up to 3, and full decision")

# ===== page 46
@claim
def L38(): return r(all(Ex("A", D) == (not All("~A", D)) for D in domains("A")), "some A = not (all things non-A), all 3 cases")
@claim
def L39(): return r(all(Ex("~A", D) == (not All("A", D)) for D in domains("A")), "some non-A = not (all things A), all 3 cases")
@claim
def L40(): return r(rule("AB", [G("A -> B"), lambda D: Ex("A", D)], lambda D: Ex("B", D)) is None, "valid (full decision); without the premise +(A): " + ("fails" if rule("AB", [G("A -> B")], lambda D: Ex("B", D)) else "valid"))
SQ = {"a": G("A -> B"), "e": G("A -> ~B"), "i": lambda D: Ex("A & B", D), "o": lambda D: Ex("A & ~B", D)}
@claim
def L41():
    c = lambda x, y: all(SQ[x](D) != SQ[y](D) for D in domains("AB"))
    return r(c("a", "o") and c("e", "i") and not c("a", "i") and not c("e", "o"), "upper left/lower right and upper right/lower left are contradictories, the columns are not")
@claim
def L42():
    cand = []
    for p in itertools.permutations("aeio"):   # which vowels at upper left, upper right, lower left, lower right
        n = {x: SQ[y] for x, y in zip(p, "aeio")}
        used = {k: n[k] for k in "aeio"}
        ok = True
        for f, names in LIST46.items():
            for nm in names:
                if (f, nm) in BRACKET: continue
                x = vow(nm); sch = FIG[f]
                def sent(q, t, D): return used[q]([{"A": c[t[0]], "B": c[t[1]]} for c in D])
                ok = ok and not any(sent(x[0], sch[0], D) and sent(x[1], sch[1], D) and not sent(x[2], "SP", D) for D in DOM3)
        if ok: cand.append("".join(p))
    return r(cand == ["aeio"], f"placings of a, e, i, o over the four formulas that make the 15 modes valid: {cand}")
def fig(k):
    out = [(n, mode(vow(n), FIG[k], False), mode(vow(n), FIG[k], True)) for n in LIST46[k]]
    return r(all(e for _, _, e in out), f"{sum(a for _, a, _ in out)} of {len(out)} valid outright, {sum(e for _, _, e in out)} if S, M, P are not empty")
@claim
def L43(): return fig(1)
@claim
def L44(): return fig(2)
@claim
def L45(): return fig(3)
@claim
def L46(): return fig(4)
@claim
def L47():
    w = {(k, n) for k in LIST46 for n in LIST46[k] if not mode(vow(n), FIG[k], False)}
    return r(w == BRACKET, f"named modes that need non-empty terms: {sorted(n for _, n in w)}")
@claim
def L48():
    al = [(k, "".join(v)) for k in FIG for v in itertools.product("aeio", repeat=3)]
    nm = {(k, vow(n)) for k in LIST46 for n in LIST46[k]}
    a = {x for x in al if mode(x[1], FIG[x[0]], False)}; b = {x for x in al if mode(x[1], FIG[x[0]], True)}
    weak = {(k, v[:2] + {"a": "i", "e": "o"}[v[2]]) for k, v in b if v[2] in "ae"}
    return r(a <= nm and nm == b - (weak - a) and len(nm) == 19 and len(a) == 15, f"of {len(al)}: {len(a)} valid outright, {len(b)} with non-empty terms, {len(b - weak)} without the weakened ones; named {len(nm)}")
@claim
def L49():
    good = []
    for p in itertools.permutations(FIG.values()):
        if all(mode(vow(n), p[k - 1], True) for k in LIST46 for n in LIST46[k]): good.append(p)
    return r(good == [tuple(FIG.values())], f"of 24 assignments of the four schemes to I-IV, {len(good)} makes every named mode valid: the one read")
@claim
def L50():
    # IV with the sign ~ as a connective of its own, written E(A,B) = "iff"
    P = ["(A <-> B) -> (A -> B)", "(A <-> B) -> (B -> A)", "(A -> B) -> ((B -> A) -> (A <-> B))"]
    # D = (A->B) ~ A.  D and A give A->B, so D gives A->B, then A, then B
    f = lam("x", app(ax(P[1]), v("d"), v("x"), v("x")))
    p1 = lam("d", app(ax(P[0]), v("d"), f)); p2 = lam("d", app(f, app(ax(P[0]), v("d"), f)))
    k = lam("a", lam("b", app(ax(P[2]), lam("i", v("a")), lam("x", lam("y", v("b"))))))
    D = "((A -> B) <-> A)"
    parts = [proves(p1, D + " -> A"), proves(p2, D + " -> B"), proves(k, "A -> (B -> " + D + ")")]
    t = lam("f", lam("g", lam("x", app(("RC", p1, p2), app(k, app(v("f"), v("x")), app(v("g"), v("x")))))))
    tab = 0
    for z in V4:                                # is there any value a~b that satisfies IV?
        i = T4["imp"]
        tab += i[z, i["a", "b"]] == i[z, i["b", "a"]] == i[i["a", "b"], i[i["b", "a"], z]] == "w"
    return r(all(parts) and proves(t, II3), f"II 3) derived from I, IV and the schema {parts}; values possible for a~b under IV in the table: {tab}")
