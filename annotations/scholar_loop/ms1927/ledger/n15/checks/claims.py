"""One function a claim; each returns (True or False, what was computed).  Metadata for ledger.tsv stand in the decorator."""
from kernel import *
C = []
def claim(page, place, kind, asserts, given, status="holds as read", repair="-", ink="-", first="-", note="-"):
    def d(fn): C.append(dict(id=f"L{len(C) + 1:02d}", page=page, place=place, kind=kind, asserts=asserts, given=given, status=status, repair=repair, ink=ink, first=first, note=note, fn=fn)); return fn
    return d
A = lambda t="a": ("pred", "A", (t,)); B = lambda t="a": ("pred", "B", (t,))
fA = lambda t="a": ("pred", "fA", (t,)); fB = lambda t="a": ("pred", "fB", (t,))
AL = lambda v, f: ("all", v, f); EX = lambda v, f: ("ex", v, f)
AND_ = lambda a, b: ("and", a, b); OR_ = lambda a, b: ("or", a, b); IFF_ = lambda a, b: ("iff", a, b); EQ = lambda a, b: ("eq", a, b)
def steps(*bs):
    """All steps of a derivation; reports the first that fails."""
    for k, b in enumerate(bs, 1):
        if not b: return False, f"step {k} of {len(bs)} fails"
    return True, f"{len(bs)} steps by the rules of pages 76/77"
def both(f, *bs):
    ok, w = steps(*bs); c = decide(f)
    return ok and c is None, w + ("; valid in all domains (exact)" if c is None else f"; countermodel {c}")
def valid(f):
    c = decide(f); return c is None, "valid in all domains (exact)" if c is None else f"countermodel {c}"
def refuted(f):
    c = decide(f); return c is not None, f"countermodel {c}" if c else "no countermodel"
# derived rule of 77 r21 to 78 r12: from F -> G to (a)F -> (a)G and (Ea)F -> (Ea)G, each step checked (w a fresh variable)
def mono_all(F, G, v="a", w="d"):
    Fw, Gw = sub(F, v, w), sub(G, v, w)
    return [ax_all(I(AL(v, F), Fw), w), prop([I(AL(v, F), Fw), I(Fw, Gw)], I(AL(v, F), Gw)),
            rule_all(I(AL(v, F), Gw), I(AL(v, F), AL(w, Gw))), alpha(I(AL(v, F), AL(w, Gw)), I(AL(v, F), AL(v, G)))]
def mono_ex(F, G, v="a", w="d"):
    Fw, Gw = sub(F, v, w), sub(G, v, w)
    return [ax_ex(I(Gw, EX(v, G)), w), prop([I(Gw, EX(v, G)), I(Fw, Gw)], I(Fw, EX(v, G))),
            rule_ex(I(Fw, EX(v, G)), I(EX(w, Fw), EX(v, G))), alpha(I(EX(w, Fw), EX(v, G)), I(EX(v, F), EX(v, G)))]

# ======================================================= page 78 ========================================================
@claim(78, "r02.2-r03.1", "step", "Renaming on the right of the last formula of the page before gives this one.", "(all a fAa) -> (all b fBb)  =>  (all a fAa) -> (all a fBa); with the whole derivation from fAa -> fBa", note="premiss taken from page 77 in whole.md")
def _():
    f = T(78, "r03.1"); p = I(AL("a", fA()), AL("b", fB("b")))
    return steps(alpha(p, f), alpha(f, I(AL("a", fA()), AL("a", fB()))), *mono_all(fA(), fB(), w="b"))
@claim(78, "r02.9", "provable", "The propositional formula to which the rule is applied is provable.", "A(a) & B(a) -> A(a)")
def _(): return prop([], T(78, "r02.9")), "tautology"
@claim(78, "r03.2", "step", "Follows from r02.9 by the derived rule r03.1.", "all a.(A(a) & B(a)) -> all a. A(a)")
def _():
    p, f = T(78, "r02.9"), T(78, "r03.2"); return both(f, f == I(AL("a", p[1]), AL("a", p[2])), *mono_all(p[1], p[2]))
@claim(78, "r05.1", "step", "In the same way one finds the formula for the second member.", "as read: bracket after A not closed", status="holds with a change the ink shows", repair=r"r05.1: $(a)(A(a \& Ba) \to (a)Ba$ → $(a)(A(a) \& Ba) \to (a)Ba$", ink="shown 80", first="required", note="as read not a formula; after a stands a small inked-over sign where the closing bracket belongs")
def _():
    try: T(78, "r05.1")
    except ValueError as e: return False, f"{e}"
    return True, "a formula"
@claim(78, "r05.1", "reading", "The first reader closes the bracket directly after a.", "all a.(A(a) & B(a)) -> all a. B(a)", status="holds with a change the ink shows", repair=r"r05.1: as in the line before", ink="shown 80", first="required", note="first: of all places for one closing bracket only the one after a gives a formula, and it is provable. If the inked-over sign is a cancelled bracket (going over to Aa) the meaning is the same")
def _():
    raw = tex(78, "r05.1").strip("$"); t = toks(raw); good = []
    for i in range(len(t) + 1):
        try: f = R(t[:i] + [")"] + t[i:]); g = f.iff(); assert f.p() is None
        except (ValueError, AssertionError): continue
        good.append((i, g))
    f = I(AL("a", AND_(A(), B())), AL("a", B())); ok, w = both(f, *mono_all(AND_(A(), B()), B()))
    return ok and [g for _, g in good if g == f] != [] and all(decide(g) is None and g == f for _, g in good), f"{len(good)} place for the bracket gives a formula; {w}"
@claim(78, "r07.1", "step", "The two implications together give the distribution of (a) over &.", "all a.(A(a) & B(a)) -> all a. A(a) & all a. B(a)")
def _(): 
    f = T(78, "r07.1"); return both(f, prop([T(78, "r03.2"), I(f[1], AL("a", B()))], f))
@claim(78, "r08.1", "provable", "The converse holds too.", "all a. A(a) & all a. B(a) -> all a.(A(a) & B(a))", note="only stated on the page; the derivation is mine")
def _():
    g = T(78, "r07.1"); f = I(g[2], g[1]); h = I(g[2], AND_(A("b"), B("b")))
    x, y = I(AL("a", A()), A("b")), I(AL("a", B()), B("b"))
    return both(f, ax_all(x, "b"), ax_all(y, "b"), prop([x, y], h), rule_all(h, I(g[2], AL("b", h[2]))), alpha(I(g[2], AL("b", h[2])), f))
@claim(78, "r10.4", "axiom", "Instance of the axiom for (Ea).", "fB(b) -> ex a. fB(a)")
def _(): return ax_ex(T(78, "r10.4"), "b"), "axiom of page 76 with fB for A"
@claim(78, "r10.4", "reading", "The a in (Ea) is written over another letter, probably b.", "fB(b) -> ex a. fB(a) against fB(b) -> ex b. fB(a)", first="required", note="first (keep, letter overwritten): with b in the operator the formula is refutable; a is required")
def _():
    f = T(78, "r10.4"); c = decide(I(fB("b"), EX("b", fB("a")))); return ax_ex(f, "b") and c is not None, f"a: axiom; b: countermodel {c}"
@claim(78, "r11.1", "step", "Follows from r09.3 (b for a) and r10.4.", "fA(b) -> ex a. fB(a)")
def _():
    p = sub(T(78, "r09.3"), "a", "b"); return steps(prop([p, T(78, "r10.4")], T(78, "r11.1")))
@claim(78, "r11.7", "step", "Follows from r11.1 by the rule for (Ea).", "ex b. fA(b) -> ex a. fB(a)")
def _(): return steps(rule_ex(T(78, "r11.1"), T(78, "r11.7")))
@claim(78, "r12.3", "step", "Follows from r11.7 by renaming.", "ex a. fA(a) -> ex a. fB(a)")
def _(): return steps(alpha(T(78, "r11.7"), T(78, "r12.3")))
@claim(78, "r13.1", "equivalence", "(Ea) distributes over or, in both directions.", "ex a.(A(a) | B(a)) <-> ex a. A(a) | ex a. B(a)", note="stated without proof; the derivation is mine")
def _():
    f = T(78, "r13.1"); AB = OR_(A(), B()); X = f[2]; ABb = OR_(A("b"), B("b"))
    x, y, h = I(A("b"), EX("a", A())), I(B("b"), EX("a", B())), I(ABb, X)
    l, r1, r2 = I(EX("b", ABb), X), I(EX("a", A()), EX("a", AB)), I(EX("a", B()), EX("a", AB))
    return both(f, f == IFF_(EX("a", AB), X), ax_ex(x, "b"), ax_ex(y, "b"), prop([x, y], h), rule_ex(h, l), *mono_ex(A(), AB), *mono_ex(B(), AB), alpha(l, I(EX("a", AB), X)), prop([I(EX("a", AB), X), r1, r2], f))
@claim(78, "r14.1, r15.1", "provable", "From A(a) & B(b) each member follows.", "A(a) & B(b) -> A(a);  A(a) & B(b) -> B(b)")
def _():
    f = T(78, "r14.1"); return prop([], f) and prop([], I(f[1], read(tex(78, "r15.1").replace(r"\to", "")))), "tautologies"
def r17():
    l, r = tex(78, "r17.1").strip("$").split(r"\}"); a, b = tex(78, "r18.1").strip("$").split(r"\quad"); r = r.strip()
    return read(l), read(r + a), read(r + b)
@claim(78, "r17.1", "step", "First result of the rule: the member with a under (a).", "all a.(A(a) & B(b)) -> all a. A(a)")
def _(): f = r17()[0]; return both(f, *mono_all(AND_(A(), B("b")), A(), w="c"), f == I(AL("a", AND_(A(), B("b"))), AL("a", A())))
@claim(78, "r17.1-r18.1", "step", "Second result: the member without a.", "all a.(A(a) & B(b)) -> B(b)", note="left arrow of r18 taken with the left formula of r17")
def _():
    f = r17()[1]; x = I(f[1], AND_(A("c"), B("b"))); return both(f, ax_all(x, "c"), prop([x], f))
@claim(78, "r17.1-r18.1", "step", "Both joined: the member without a stands outside (a).", "all a.(A(a) & B(b)) -> (all a. A(a)) & B(b)")
def _(): a, b, f = r17(); return both(f, prop([a, b], f), f[2] == AND_(AL("a", A()), B("b")))
@claim(78, "r19.1", "provable", "The converse holds too.", "(all a. A(a)) & B(b) -> all a.(A(a) & B(b))", note="only stated on the page; the derivation is mine")
def _():
    g = r17()[2]; f = I(g[2], g[1]); h = I(g[2], AND_(A("c"), B("b"))); x = I(AL("a", A()), A("c")); y = I(g[2], AL("c", h[2]))
    return both(f, ax_all(x, "c"), prop([x], h), rule_all(h, y), alpha(y, f))
def qual(Q, op): return IFF_((Q, "a", (op, A(), B("b"))), (op, (Q, "a", A()), B("b")))
@claim(78, "r20.1-r20.7", "equivalence", "The same for (Ea) with &.", "ex a.(A(a) & B(b)) <-> (ex a. A(a)) & B(b)", note="the page names the variants, the formula is written out by me")
def _(): return valid(qual("ex", "and"))
@claim(78, "r20.1-r20.7", "equivalence", "The same for (a) with or.", "all a.(A(a) | B(b)) <-> (all a. A(a)) | B(b)", note="written out by me")
def _(): return valid(qual("all", "or"))
@claim(78, "r20.1-r20.7", "equivalence", "The same for (Ea) with or.", "ex a.(A(a) | B(b)) <-> (ex a. A(a)) | B(b)", note="written out by me; needs a domain that is not empty")
def _(): return valid(qual("ex", "or"))
@claim(78, "r21.1", "equivalence", "A premiss without a may stand inside or outside (a).", "all a.(fA -> fB(a)) <-> (fA -> all a. fB(a))", note="set as an exercise on the page; the derivation is mine")
def _():
    f = T(78, "r21.1"); X = ("var", "fA"); L, Rr = f[1], f[2]; x = I(L, X, fB("b")); h = I(AND_(L, X), fB("b")); y = I(AND_(L, X), AL("b", fB("b")))
    u = I(AL("a", fB()), fB("b")); w = I(Rr, I(X, fB("b"))); z = I(Rr, AL("b", w[2]))
    return both(f, ax_all(x, "b"), prop([x], h), rule_all(h, y), alpha(y, I(AND_(L, X), AL("a", fB()))), prop([I(AND_(L, X), AL("a", fB()))], I(L, Rr)), ax_all(u, "b"), prop([u], w), rule_all(w, z), alpha(z, I(Rr, L)), prop([I(L, Rr), I(Rr, L)], f))
@claim(78, "r22", "domain", "The condition that fA does not contain a is needed.", "all a.(A(a) -> B(a)) <-> (A(a) -> all a. B(a)) is refutable", note="checks the need of the condition, which the page only lays down")
def _(): return refuted(IFF_(AL("a", I(A(), B())), I(A(), AL("a", B()))))
@claim(78, "r23.1", "equivalence", "The corresponding law for a conclusion without a.", "all a.(fB(a) -> fA) <-> ex a.(fB(a) -> fA)", status="fails on the paper", repair=r"r23.1: $(Ea)(\mathfrak{B}a \to \mathfrak{A})$ → $((Ea)\mathfrak{B}a \to \mathfrak{A})$", ink="not shown 95", first="-", note="left to right holds, right to left fails with two things. Slip of the pen: the large bracket stands plainly, though squeezed in, between (Ea) and B; meant is the bracket before (Ea), as in r21 and as the rule for (Ea) requires (L25)")
def _(): return valid(T(78, "r23.1"))
@claim(78, "r23.1", "other", "Search for the smallest repair: one bracket, one operator or one bar changed.", "both operators all/ex, scope whole or premiss, a bar or none on each of the four letters", status="holds as read", note="search belonging to L24; PASS means that the law ((Ea)B -> A) is among the repairs and is derived from the rules. The other law found is the mirror one, with the bracket moved on the left; the rest are identities or bars")
def _():
    X = ("var", "fA"); base = ("all", 0, 0, 0, "ex", 0, 0, 0)
    def side(q, narrow, nb, na):
        b, a = (N(fB()) if nb else fB()), (N(X) if na else X)
        return I((q, "a", b), a) if narrow else (q, "a", I(b, a))
    good = []
    for k in range(8):
        v = list(base); v[k] = {"all": "ex", "ex": "all"}.get(v[k], 1 if v[k] == 0 else v[k])
        if decide(IFF_(side(*v[:4]), side(*v[4:]))) is None: good.append(k)
    f = IFF_(AL("a", I(fB(), X)), I(EX("a", fB()), X)); L, Rr = f[1], f[2]
    x = I(L, fB("b"), X); h = I(fB("b"), I(L, X)); y = I(EX("b", fB("b")), I(L, X)); u = I(fB("b"), EX("a", fB())); w = I(Rr, I(fB("b"), X)); z = I(Rr, AL("b", w[2]))
    ok, t = both(f, ax_all(x, "b"), prop([x], h), rule_ex(h, y), alpha(EX("b", fB("b")), EX("a", fB())), prop([y], I(L, I(y[1], X))), ax_ex(u, "b"), prop([u], w), rule_all(w, z), alpha(z, I(Rr, L)))
    nm = ["left operator", "left bracket", "left bar on B", "left bar on A", "right operator", "right bracket", "right bar on B", "right bar on A"]
    return ok and 5 in good, "one change: " + ", ".join(nm[k] for k in good) + "; right bracket: " + t
@claim(78, "r24.1", "provable", "Not all are A, so there is one that is not A.", "~(all a. A(a)) -> ex a. ~A(a)", note="proof on page 79, L28 and L31-L32; no earlier reading is changed")
def _(): return valid(T(78, "r24.1"))
@claim(78, "r24.1", "reading", "The first reader leaves open whether the last bar covers A or Aa.", "(Ea) with the bar over Aa against (Ea) with the bar over A", status="open", repair=r"r24.1: $\overline{(a)} Aa \to (Ea)\overline{Aa}$ | $\overline{(a)} Aa \to (Ea)\overline{A}a$", ink="unclear 55", first="allowed", note="first: both give one and the same tree, so no calculation can decide; the bar begins over the stem of A and ends over the middle of a")
def _():
    f = T(78, "r24.1"); g = read(r"\overline{(a)} Aa \to (Ea)\overline{A}a"); return f == g and decide(g) is None, "both readings are the same formula for the program, valid"
@claim(78, "r25.2-r25.4", "step", "It is enough to derive this formula.", "~(ex a. ~A(a)) -> all a. A(a)  |-  r24.1")
def _(): return steps(prop([T(78, "r25.4")], T(78, "r24.1")))

# ======================================================= page 79 ========================================================
@claim(79, "r01.1", "axiom", "Instance of the axiom for (Ea) with the negated predicate.", "~A(b) -> ex a. ~A(a)")
def _(): return ax_ex(T(79, "r01.1"), "b"), "axiom of page 76 with ~A for A"
@claim(79, "r01.3, r10.1", "axiom", "The axiom for (a), written twice.", "all a. A(a) -> A(b)")
def _(): return ax_all(T(79, "r01.3"), "b") and T(79, "r01.3") == T(79, "r10.1"), "axiom of page 76"
@claim(79, "r03.1", "step", "Contraposition of r01.1, then removal of the double negation.", "~(ex a. ~A(a)) -> ~~A(b);  ~~A(b) -> A(b)", note="two arrows in a row are taken as a chain F -> G, G -> H, not as F -> (G -> H)")
def _():
    f = T(79, "r03.1"); p, q, r = f[1], f[2][1], f[2][2]
    return steps(prop([T(79, "r01.1")], I(p, q)), prop([], I(q, r)), q == N(N(A("b"))))
@claim(79, "r03.2", "step", "By the rule for (a); this is the formula demanded on the page before.", "~(ex a. ~A(a)) -> all a. A(a)")
def _():
    f = T(79, "r03.1"); g = I(f[1], f[2][2]); h = I(g[1], AL("b", g[2])); e = T(79, "r03.2")
    return both(e, prop([f, I(f[1], f[2][1])], g), rule_all(g, h), alpha(h, e), e == T(78, "r25.4"))
@claim(79, "r08.1", "step", "Comes directly from r10.1.", "~A(b) -> ~(all a. A(a))")
def _(): return steps(prop([T(79, "r10.1")], T(79, "r08.1")))
@claim(79, "r06.2", "step", "The converse; it is enough to derive r08.1.", "ex a. ~A(a) -> ~(all a. A(a))")
def _():
    p, f = T(79, "r08.1"), T(79, "r06.2"); h = I(EX("b", p[1]), p[2]); return both(f, rule_ex(p, h), alpha(h, f))
@claim(79, "r11.1", "equivalence", "Under (a) the predicate may be replaced by its double negation.", "all a. A(a) <-> all a. ~~A(a)")
def _():
    f = T(79, "r11.1"); M = N(N(A())); return both(f, *mono_all(A(), M), *mono_all(M, A()), prop([], IFF_(A(), M)), prop([I(f[1], f[2]), I(f[2], f[1])], f))
@claim(79, "r12.1", "equivalence", "The same under (Ea).", "ex a. A(a) <-> ex a. ~~A(a)")
def _():
    f = T(79, "r12.1"); M = N(N(A())); return both(f, *mono_ex(A(), M), *mono_ex(M, A()), prop([], IFF_(A(), M)), prop([I(f[1], f[2]), I(f[2], f[1])], f))
@claim(79, "r13.1", "step", "From the formula r03.2 with the negated predicate and the two equivalences.", "~(ex a. A(a)) -> all a. ~A(a)", note="the use of r03.2 is implicit in the order of the lines; only r12 is needed, not r11")
def _():
    f = T(79, "r13.1"); g = subp(T(79, "r03.2"), "A", "a", N(A())); return both(f, prop([g, T(79, "r12.1")], f))
@claim(79, "r03.1, r06.2, r13.1", "reading", "The first reader asked the ink which letters carry the bars.", "each of the two bars of each of the three formulas left out, one at a time", first="required", note="first (keep): with any one bar taken away the formula is refutable, so the bars as read are required")
def _():
    X, Y = EX("a", A()), AL("a", A()); XN, YN = EX("a", N(A())), AL("a", N(A()))
    bad = [I(XN, Y), I(N(X), Y), I(X, N(Y)), I(XN, Y), I(X, YN), I(N(X), Y)]
    c = [decide(b) for b in bad]; return all(c) and decide(T(79, "r06.2")) is None and decide(T(79, "r13.1")) is None, f"{sum(x is not None for x in c)} of {len(bad)} variants refuted, the readings valid"
@claim(79, "r02, r04, r05, r12", "other", "The struck formulas: were they cancelled because they are false?", "struck formulas of r02, r04, r05 (two), r12", note="PASS means all five are valid: they were given up for the order of the proof, not for misplaced bars, against the last line of the first reader's argument")
def _():
    fs = [S(79, "r02"), S(79, "r04"), S(79, "r05", 0), S(79, "r05", 1), S(79, "r12")]; c = [decide(f) for f in fs]
    return not any(c), f"{sum(x is None for x in c)} of {len(fs)} valid in all domains (exact)"
Ab = lambda x, y: ("pred", "A", (x, y))
def upto(f, n=3):
    c = logic.valid_upto(f, n); return c is None, f"no countermodel up to {n}" if c is None else f"countermodel with {c[0]} things: {c[1]}"
@claim(79, "r16.2", "axiom", "Instance of the axiom for (b).", "all b. A(a,b) -> A(a,c)")
def _(): return ax_all(T(79, "r16.2"), "c"), "axiom of page 76"
@claim(79, "r17.1", "step", "From r16.2 by the derived rule of page 78.", "all a. all b. A(a,b) -> all a. A(a,c)")
def _():
    p, f = T(79, "r16.2"), T(79, "r17.1"); return steps(f == I(AL("a", p[1]), AL("a", p[2])), *mono_all(p[1], p[2]))
@claim(79, "r18.1", "step", "c does not occur on the left, so (c) may be put in front.", "... -> all c. all a. A(a,c)")
def r18():
    f = T(79, "r17.1"); return steps(rule_all(f, I(f[1], read(tex(79, "r18.1").replace(r"\to", "")))))
@claim(79, "r18.3-r18.9, r15.1", "step", "Renaming c into b on the right gives the interchange of two all-signs.", "all a. all b. A(a,b) -> all b. all a. A(a,b)")
def _():
    f = T(79, "r17.1"); g = I(f[1], read(tex(79, "r18.1").replace(r"\to", ""))); e = T(79, "r15.1"); ok, w = steps(alpha(g, e)); o2, w2 = upto(e); return ok and o2, w + "; " + w2
@claim(79, "r20.1", "provable", "In the same way two there-is-signs may be interchanged.", "ex a. ex b. A(a,b) -> ex b. ex a. A(a,b)", note="the dual derivation is left out on the page; it goes through line by line")
def _():
    e = T(79, "r20.1"); X = EX("b", EX("a", Ab("a", "b"))); x = I(Ab("a", "c"), EX("b", Ab("a", "b"))); y = I(EX("a", Ab("a", "c")), EX("a", EX("b", Ab("a", "b"))))
    z = I(EX("c", y[1]), y[2]); g = subp(I(X, e[1]), "A", None, X)
    ok, w = steps(ax_ex(x, "c"), *mono_ex(x[1], x[2]), rule_ex(y, z), alpha(z, I(X, e[1])))
    # z is the same law with the two places of A exchanged; the page's formula: put A(b,a) for A(a,b) and rename
    sw = lambda f: (f[0], f[1], f[2][::-1]) if f[0] == "pred" else (f[0],) + tuple(sw(h) if isinstance(h, tuple) else h for h in f[1:])
    o2, w2 = upto(e); return ok and alpha(sw(z), e) and o2, w + "; " + w2
@claim(79, "r21-r22", "domain", "All-signs and there-is-signs may not be interchanged.", "all a. ex b. A(a,b) <-> ex b. all a. A(a,b) is refutable", note="the other direction is provable, L46; the announced example is not on the page")
def _():
    P, Q = AL("a", EX("b", Ab("a", "b"))), EX("b", AL("a", Ab("a", "b"))); c = logic.valid_upto(I(P, Q), 2); d = logic.valid_upto(I(AL("a", EX("b", EQ("a", "b"))), EX("b", AL("a", EQ("a", "b")))), 2)
    return c is not None and d is not None, f"all-ex to ex-all: countermodel with {c[0]} things, also for a = b"
@claim(79, "r21-r22", "domain", "One direction of the interchange does hold.", "ex b. all a. A(a,b) -> all a. ex b. A(a,b)", note="not on the page: limits the sentence of L45")
def _():
    x = I(AL("a", Ab("a", "b")), Ab("a", "b")); y = I(Ab("a", "b"), EX("b", Ab("a", "b"))); z = I(x[1], y[2]); u = I(EX("b", x[1]), y[2]); f = I(u[1], AL("a", u[2]))
    ok, w = steps(ax_all(x, "a"), ax_ex(y, "b"), prop([x, y], z), rule_ex(z, u), rule_all(u, f)); o2, w2 = upto(f); return ok and o2, w + "; " + w2
@claim(79, "r23-r24", "provable", "With (Ea) as abbreviation for not-(a)-not the formula for (Ea) is provable.", "fA(b) -> ~(all a. ~fA(a)) from the axiom for (a)", note="derivation mine")
def _():
    D = T(79, "r24.3"); x = I(AL("a", N(fA())), N(fA("b"))); return steps(D == N(AL("a", N(fA()))), ax_all(x, "b"), prop([x], I(fA("b"), D)))
@claim(79, "r23-r24", "provable", "The rule for (Ea) is provable too.", "from fB(a) -> fA to ~(all a. ~fB(a)) -> fA with the rule for (a)", note="derivation mine")
def _():
    X = ("var", "fA"); p = I(fB(), X); q = I(N(X), N(fB())); r = I(N(X), AL("a", N(fB()))); return steps(prop([p], q), rule_all(q, r), prop([r], I(N(AL("a", N(fB()))), X)))
@claim(79, "r24.5-r24.8", "equivalence", "The two expressions are replaceable by one another.", "ex a. fA(a) <-> ~(all a. ~fA(a))")
def _(): return valid(IFF_(T(79, "r23.12"), T(79, "r24.3")))

# ======================================================= page 80 ========================================================
eA, eB = ("eps", "a", A()), ("eps", "a", B()); SA, SB = Sol(A), Sol(B); EQV = AL("a", IFF_(A(), B())); arrow = lambda p, r: read(tex(p, r).replace(r"\to", "", 1))
F0 = lambda t="a": AND_(I(("var", "fA"), EQ(t, "0")), I(N(("var", "fA")), EQ(t, "1"))); ex80 = lambda f: subp(f, "fB", "a", F0())
Xs, Xn = ("var", "fA"), N(("var", "fA")); REF0, REF1 = EQ("0", "0"), EQ("1", "1")
def eqax(s, t, F): return I(EQ(s, t), I(F(s), F(t)))
@claim(80, "r02.1-r03.4", "provable", "Equivalent predicates: if one holds of exactly one thing, so does the other.", "all a.(A(a) <-> B(a)) & Sol(A) -> Sol(B)", note="called easy on the page; Sol as on page 113")
def _(): return valid(I(T(80, "r02.1"), arrow(80, "r03.4")))
@claim(80, "r07.2", "step", "Follows from the premiss of equivalence.", "all a.(A(a) <-> B(a)) |- B(eB) -> A(eB)")
def _():
    x = I(EQV, IFF_(A(eB), B(eB))); return steps(ax_all(x, eB), prop([x], I(EQV, T(80, "r07.2"))))
@claim(80, "r08.1", "step", "Both described things have the property A.", "A(eB) & A(eA), from B(eB) and A(eA)", note="A(eA) and B(eB) by the introduction of the sign on page 113, Sol(B) by L50")
def _(): return steps(prop([A(eA), B(eB), T(80, "r07.2")], T(80, "r08.1")))
@claim(80, "r08.1-r09.1", "step", "Uniqueness gives the equality.", "Sol(A) |- A(eB) & A(eA) -> eA = eB")
def _():
    U = SA[2]; u1 = I(U, sub(U[2], "b", eA)); u2 = I(u1[2], sub(u1[2][2], "c", eB)); e = I(T(80, "r08.1"), arrow(80, "r09.1"))
    return steps(ax_all(u1, eA), ax_all(u2, eB), prop([SA, u1, u2], e))
@claim(80, "r04.1-r06.1", "provable", "Formula (1): equivalent predicates with exactly one thing have the same described thing.", "Sol(A) & all a.(A(a) <-> B(a)) & A(u) & B(v) -> u = v, u, v for the two terms", note="the terms enter through their defining property")
def _():
    f = I(T(80, "r04.1"), arrow(80, "r06.1")); e = I(AND_(f[1], AND_(A("c"), B("d"))), EQ("c", "d")); ok, w = valid(e); return ok and f[2] == EQ(eA, eB), w
@claim(80, "r04.1", "reading", "The letter in Sol( ) is heavily overwritten; the first reader reads A.", "Sol(A) against Sol(B) as premiss of (1)", first="allowed", note="first (keep): both premisses give a valid formula, so the calculation does not decide the letter; r02 with Sol(A) as premiss and the use of Sol(A) in L53 speak for A")
def _():
    g = lambda S_: decide(I(AND_(AND_(S_, EQV), AND_(A("c"), B("d"))), EQ("c", "d"))) is None; return g(SA) and g(SB), "valid with Sol(A) and with Sol(B)"
@claim(80, "r12.1", "provable", "For any statement fA there is exactly one a with (fA -> a = 0) & (not fA -> a = 1).", "Sol of (fA -> a = 0) & (~fA -> a = 1); 0, 1 any two individuals", note="holds even if 0 and 1 were the same thing")
def _(): f = T(80, "r12.1"); ok, w = valid(f); return ok and alpha(f, Sol(lambda t: F0(t))), w
@claim(80, "r15.2, r15.4", "step", "Under fA the thing 0 has the property fB, and so there is one.", "fA -> fB(0);  fB(0) -> ex a. fB(a)", note="uses 0 = 0")
def _(): return steps(prop([REF0], ex80(T(80, "r15.2"))), ax_ex(T(80, "r15.4"), "0"))
@claim(80, "r16.1", "step", "Chain of the two.", "fA -> ex a. fB(a)")
def _(): return steps(prop([T(80, "r15.2"), T(80, "r15.4")], T(80, "r16.1")))
@claim(80, "r16.2, r17.1", "step", "Under not-fA the thing 1 has the property, and so there is one.", "~fA -> fB(1);  ~fA -> ex a. fB(a)", note="uses 1 = 1")
def _():
    x = I(fB("1"), EX("a", fB())); return steps(prop([REF1], ex80(T(80, "r16.2"))), ax_ex(x, "1"), prop([T(80, "r16.2"), x], T(80, "r17.1")))
@claim(80, "r17.2, r17.4", "step", "Both cases together, then the existence itself.", "fA | ~fA -> ex a. fB(a);  ex a. fB(a)")
def _(): return steps(prop([T(80, "r16.1"), T(80, "r17.1")], T(80, "r17.2")), prop([T(80, "r17.2")], T(80, "r17.4")))
@claim(80, "r19.1, r21.1", "step", "Under fA a thing with the property is 0, for b and for c.", "fA -> (fB(b) -> b = 0);  the same with c")
def _(): return steps(prop([], ex80(T(80, "r19.1"))), prop([], ex80(T(80, "r21.1"))))
def eq0(k): return I(EQ("b", k), I(EQ("c", k), EQ("b", "c")))
@claim(80, "r20.1", "step", "From r19 and r21.", "fA -> (fB(b) & fB(c) -> b = c)", note="two things equal to 0 are equal: symmetry and transitivity of page 113")
def _(): return steps(decide(eq0("0")) is None, prop([T(80, "r19.1"), T(80, "r21.1"), eq0("0")], T(80, "r20.1")))
@claim(80, "r22.2", "step", "Likewise under not-fA.", "~fA -> (fB(b) & fB(c) -> b = c)")
def _():
    p, q = I(Xn, I(fB("b"), EQ("b", "1"))), I(Xn, I(fB("c"), EQ("c", "1"))); return steps(prop([], ex80(p)), prop([], ex80(q)), decide(eq0("1")) is None, prop([p, q, eq0("1")], T(80, "r22.2")))
@claim(80, "r23.1", "step", "From both cases, with all-signs in front, the uniqueness.", "all b. all c.(fB(b) & fB(c) -> b = c)", note="the all-signs are put in front as in the example of page 77")
def _():
    f = T(80, "r23.1"); m = f[2][2]; t = OR_(Xs, Xn); return steps(prop([T(80, "r20.1"), T(80, "r22.2")], I(t, m)), rule_all(I(t, m), I(t, AL("c", m))), rule_all(I(t, f[2]), I(t, f)), prop([I(t, f)], f))
@claim(80, "r23.6", "step", "Existence and uniqueness are Sol of fB.", "ex a. fB(a) & all b. all c.(...) = Sol(fB)")
def _(): return steps(T(80, "r23.6") == AND_(T(80, "r17.4"), T(80, "r23.1")))
@claim(80, "r25.4", "step", "The described thing has the property fB.", "fB(e), e = the term for fB", note="rule of page 113 for the sign, allowed by L66")
def _(): return steps(T(80, "r25.4") == sub(fB(), "a", ("eps", "a", fB())))
@claim(80, "r26.1, r27.1", "step", "So the term is 0 if fA and 1 if not.", "fA -> e = 0;  ~fA -> e = 1, from fB(e)")
def _():
    e = ("eps", "a", fB()); p = F0(e); return steps(prop([p], T(80, "r26.1")), prop([p], T(80, "r27.1")))
@claim(80, "r28.2", "other", "The term abbreviated in r29 is the one shown to exist in r12.", "body of the epsilon in r28 = body of Sol in r12", note="comparison sign for sign")
def _():
    r = R(toks(tex(80, "r28.2"))); t = r.term(); return r.p() is None and t == ("eps", "a", F0()) and tex(80, "r12.1")[7:].strip("$ ") == tex(80, "r28.2").strip("$").replace(r"\varepsilon_a", "", 1).strip(), "same formula"

# ======================================================= page 81 ========================================================
def betas(term_tex, value, nmax=4):
    r = R(toks(term_tex)); t = r.term(); cnt = 0; assert r.p() is None
    for n in range(2, nmax + 1):
        ch = lambda s: next(iter(s)) if len(s) == 1 else 1 / 0      # the term may only be used if there is exactly one thing
        for bits in itertools.product((0, 1), repeat=n):
            it = {"fA": {(i,) for i in range(n) if bits[i]}}
            for d in range(n):
                env = {"0": 0, "1": 1, "a": d}; cnt += 1
                if not ev(EQ(t, str(value(it["fA"], n, d))), n, it, env, ch): return False, f"fails: {n}, {it}, a = {d}"
    return True, f"{cnt} cases in domains of 2 to {nmax} things, 0 and 1 distinct"
@claim(81, "r03-r04", "domain", "The function of a is 0 where fA holds of a and 1 where it does not.", "value of beta(fA(a)) for every a")
def _(): return betas(tex(81, "r03.1"), lambda P, n, d: 0 if (d,) in P else 1)
@claim(81, "r05", "domain", "The term is 0 or 1 according as fA always holds or not.", "value of beta(all a. fA(a))")
def _(): return betas(tex(81, "r05.1"), lambda P, n, d: 0 if len(P) == n else 1)
@claim(81, "r06", "domain", "The term is 0 or 1 according as fA holds of some a or of none.", "value of beta(ex a. fA(a))")
def _(): return betas(tex(81, "r06.1"), lambda P, n, d: 0 if P else 1)
Z = ("var", "Z")
@claim(81, "r09", "provable", "From fA and not-fA every statement can be derived, so also 0 unequal 0.", "fA, ~fA |- Z;  fA, ~fA |- ~(0 = 0)")
def _(): p = [T(81, "r09.2"), T(81, "r09.4")]; return steps(prop(p, Z), prop(p, T(81, "r09.13")))
@claim(81, "r10", "step", "0 = 0 comes from a = a by substitution.", "a = a with 0 for a")
def _(): return steps(sub(T(81, "r10.15"), "a", "0") == T(81, "r10.10"))
@claim(81, "r10-r11", "step", "With 0 unequal 0 and 0 = 0 every statement can be derived, so also fA and not-fA.", "~(0 = 0), 0 = 0 |- Z, fA, ~fA")
def _(): p = [T(81, "r10.4"), T(81, "r10.10")]; return steps(p[0] == N(p[1]), prop(p, Z), prop(p, T(81, "r11.9")), prop(p, T(81, "r11.11")))
@claim(81, "r12-r13", "equivalence", "A contradiction occurs exactly if 0 unequal 0 is provable.", "with 0 = 0: fA & ~fA <-> ~(0 = 0)", note="both directions of L72 and L74 joined")
def _(): return steps(prop([REF0], IFF_(AND_(Xs, Xn), T(81, "r13.9"))))
@claim(81, "r15.5", "reading", "The unread sign names the condition that is dropped; the first reader reads Sol.", "premisses of (1) on page 80 less premisses of r28.1", status="holds with a change the ink shows", repair="r15.5: ¤ → $Sol$", ink="shown 96", first="required", note="first: the difference of the two formulas is Sol(A) alone; the three letters S, o, l are clear")
def _():
    one, new = T(80, "r04.1"), T(81, "r28.1"); d = [x for x in one[1:] if not alpha(x, new[1])]; return d == [SA] and new[2] == arrow(80, "r06.1"), "the one premiss that is gone is Sol(A); the conclusion is the same"
@claim(81, "r17", "domain", "Uniqueness is no longer required.", "ex a. A(a) -> A(e) and two things with A together satisfiable")
def _():
    f = AND_(I(EX("a", A()), A("d")), EX("b", EX("c", AND_(AND_(A("b"), A("c")), N(EQ("b", "c")))))); c = decide(N(f)); return c is not None, f"model {c}"
@claim(81, "r19-r20", "domain", "A of the term is required only if some thing has A.", "A(e) without the premiss is refutable, with it satisfiable everywhere")
def _():
    n = 0
    for k in (1, 2, 3):
        for ch in choices(k):
            for bits in itertools.product((0, 1), repeat=k):
                it = {"A": {(i,) for i in range(k) if bits[i]}}; n += 1
                if ev(T(81, "r19.3"), k, it, {}, ch) != bool(it["A"]): return False, f"{k} {it}"
    return True, f"{n} cases to 3 things: A(e) is true exactly when some thing has A"
@claim(81, "r23.1, r23.4", "equivalence", "The two forms of the logical axiom of choice say the same.", "(ex a. A(a)) -> A(eA)  and  A(b) -> A(eA), each from the other")
def _():
    f, g = T(81, "r23.1"), T(81, "r23.4"); x = I(A("b"), EX("a", A())); h = I(EX("b", A("b")), g[2]); return steps(f == I(EX("a", A()), A(eA)), ax_ex(x, "b"), prop([x, f], g), rule_ex(g, h), alpha(h, f))
@claim(81, "r27.3-r28.1", "axiom", "Instead of the provable (1) one now has this axiom: it is no longer provable without Sol.", "all a.(A <-> B) & (ex A -> A(u)) & (ex B -> B(v)) -> u = v is refutable", note="so an axiom is needed here; the last step of the proof of (1), L53, is the one that is lost")
def _(): return refuted(I(AND_(EQV, AND_(I(EX("a", A()), A("c")), I(EX("a", B()), B("d")))), EQ("c", "d")))
@claim(81, "r23.1, r28.1", "axiom", "The two axioms can hold together: the term depends only on the extent of A.", "both axioms under every choice function on the subsets", note="finite domains up to 3 only; no statement about infinite domains")
def _():
    n = 0
    for k in (1, 2, 3):
        for ch in choices(k):
            for bits in itertools.product((0, 1), repeat=2 * k):
                it = {"A": {(i,) for i in range(k) if bits[i]}, "B": {(i,) for i in range(k) if bits[k + i]}}; n += 1
                if not (ev(T(81, "r23.1"), k, it, {}, ch) and ev(T(81, "r28.1"), k, it, {}, ch)): return False, f"{k} {it}"
    return True, f"{n} cases, no countermodel up to 3"
