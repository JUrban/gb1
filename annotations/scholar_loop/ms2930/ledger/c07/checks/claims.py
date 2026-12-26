"""One function a claim.  claim(page, place, kind, assertion, formal, repair, ink, status, earlier, note)"""
from common import *
C = []
def claim(*meta):
    def d(f): C.append((f"L{len(C)+1:02d}", meta, f)); return f
    return d
HOLD, INK, PAPER, OPEN = "holds as read", "holds with a change the ink shows", "fails on the paper", "open"
def c(page, place, kind, says, formal, repair="-", ink="-", status=HOLD, earlier="-", note="-"):
    return claim(page, place, kind, says, formal, repair, ink, status, earlier, note)
f26 = lambda p: F(26, p)
f27 = lambda p: F(27, p)
f28 = lambda p: F(28, p)
f29 = lambda p: F(29, p)
eq = lambda a, b: (a is not None and a == b, "same formula" if a == b else "different formulas")
def ins(f, k):
    s = inst(f, AX[k] if isinstance(k, str) else k)
    return s is not None, f"instance, {s}" if s is not None else "no instance"
E_ = ap("I4", "N", "I1"); DNE = ap("I2", ap("I4", "N", E_)); DNI = ap("N", DNE)       # page 26, r17, r25, r29
R30 = lam("f x", ap(DNI, ap(V("f"), ap(DNE, V("x"))))); R33 = ap("I4", "N", R30)
def V2from(v1, dni):                                                                 # page 27, r03 ... r20
    r03 = lam("n a", ap(ap(v1, ap("I1", V("n"))), ap(dni, V("a"))))
    r06 = ap("I4", "I2", ap("I4", r03)); r09 = ap("I4", v1, r06)
    r19 = ap("I4", ap("I3", r09), dni); return r03, r06, r09, r19, ap(r19, dni)
T = V2from("V1", "V2'")
FULL = P("(A -> ~A) -> ~A"); FULL12 = P("(~A -> ~~A) -> ~~A")

# ---------------- page 26
@c(26, "r01.3", "provable", "A→¬¬A is derived from the formulas of r01 and r02 (with group I)", "term I4 V2 (I4 V1 I1) proves A->~~A; tautology")
def _():
    ok, m = proves(ap("I4", "V2", ap("I4", "V1", "I1")), f26("r01.3")); return ok and taut(f26("r01.3")), m
@c(26, "r01.7", "axiom", "contraposition is one of the two premises, the first formula of V", "(A->B)->(~B->~A) equals V1, tautology")
def _(): return eq(f26("r01.7"), AX["V1"])[0] and taut(f26("r01.7")), "is V1, tautology"
@c(26, "r02.1", "axiom", "the other premise, the second formula of V, is a formula", "(A->~A)->~A) as transcribed", "r02.1: (A→¬A)→¬A) → (A→¬A)→¬A", "shown 97", INK, "required", "one closing bracket too many; without it the token is V 2 and a tautology")
def _():
    f = f26("r02.1"); return f is not None and f == FULL, "not well formed: one bracket too many" if f is None else "is V2"
@c(26, "r02.1", "reading", "first reader: the last bracket is not on the paper", "(A->~A)->~A equals V2, tautology", "-", "shown 97", INK, "required", "first; standing reading L03 fails, proposal passes")
def _(): return FULL == AX["V2"] and taut(FULL), "proposal is V2 and a tautology"
@c(26, "r05.2–r07.2", "step", "derived rule: from 𝔄→𝔅 and 𝔅→ℭ follows 𝔄→ℭ", "I4 with two detachments on fA->fB, fB->fC gives fA->fC")
def _(): return proves(ap("I4", H(f26("r06.1")), H(f26("r05.2"))), f26("r07.2"), "I4")
@c(26, "r05.1", "axiom", "first line is a formula of group I", "B->(A->B) instance of I1")
def _(): return ins(f26("r05.1"), "I1")
@c(26, "r07.1", "axiom", "second line is contraposition", "(A->B)->(~B->~A) equals V1")
def _(): return eq(f26("r07.1"), AX["V1"])
@c(26, "r09.1", "step", "follows from r05, r07 by the derived rule", "chain(r05,r07)=r09")
def _(): return eq(chain(f26("r05.1"), f26("r07.1")), f26("r09.1"))
@c(26, "r10.1", "step", "r09 with other letters put in", "r10 instance of r09")
def _(): return ins(f26("r10.1"), f26("r09.1"))
@c(26, "r12.1", "step", "the premise r02 with ¬A for A", "¬A -> ¬¬A) -> ¬¬A as transcribed, instance of V2", "r12.1: ¬A→¬¬A)→¬¬A → (¬A→¬¬A)→¬¬A", "shown 98", INK, "required", "opening bracket missing in the transcription; with it an instance of V 2 (A := ¬A)")
def _():
    f = f26("r12.1"); return (False, "not well formed: opening bracket missing") if f is None else ins(f, "V2")
@c(26, "r12.1", "reading", "first reader: the opening bracket is on the paper", "(~A->~~A)->~~A instance of V2", "-", "shown 98", INK, "required", "first; standing reading L10 fails, proposal passes")
def _(): return ins(FULL12, "V2")
@c(26, "r14.1", "step", "end of the derivation: from r10 and r12 by the derived rule", "chain(r10, r12 repaired)=r14", "-", "-", INK, "-", "uses the bracket of L10")
def _(): return eq(chain(f26("r10.1"), FULL12), f26("r14.1"))
@c(26, "r15.1–r15.4", "reading", "first reader: this row is the right half (B→A) of the formula of r16", "B->A is the right side of r16", "-", "-", HOLD, "allowed", "first; an editor's remark stands in the row, no formula of its own; I did not look")
def _(): return eq(f26("r16.2")[2], P("B -> A"))
@c(26, "r16.2", "axiom", "converse contraposition is taken as sole premise on negation", "(~A->~B)->(B->A) equals N, tautology")
def _(): return eq(f26("r16.2"), AX["N"])[0] and taut(AX["N"]), "is N (third formula of S III), tautology"
@c(26, "r17.5", "step", "derived first from r16", "I4 r16 I1 proves ~B->(B->A)")
def _(): return proves(E_, f26("r17.5"), "I1 I4 N")
@c(26, "r19.4", "step", "from r17 by substitution", "r19 instance of r17")
def _(): return ins(f26("r19.4"), f26("r17.5"))
@c(26, "r20.1", "step", "instance of the premise r16", "r20 instance of N")
def _(): return ins(f26("r20.1"), "N")
@c(26, "r22.1", "step", "from r19, r20 by the derived rule", "chain(r19,r20)=r22")
def _(): return eq(chain(f26("r19.4"), f26("r20.1")), f26("r22.1"))
@c(26, "r23.1", "step", "instance of the second formula of I", "r23 instance of I2")
def _(): return ins(f26("r23.1"), "I2")
@c(26, "r25.1", "step", "from r22, r23 by detachment", "mp(r22,r23,r25)")
def _(): return logic.mp(f26("r22.1"), f26("r23.1"), f26("r25.1")), "detachment, sign for sign"
@c(26, "r26.4", "step", "from r25 by substitution", "r26 instance of r25")
def _(): return ins(f26("r26.4"), f26("r25.1"))
@c(26, "r27.1", "step", "instance of the premise r16", "r27 instance of N")
def _(): return ins(f26("r27.1"), "N")
@c(26, "r29.1", "step", "from r26, r27 by detachment", "mp(r26,r27,r29)")
def _(): return logic.mp(f26("r26.4"), f26("r27.1"), f26("r29.1")), "detachment, sign for sign"
@c(26, "r30.1", "step", "derivable with the help of I 4) from r25 and r29", "(A->B)->(~~A->~~B) from r25, r29 by I3, I4", note="the derivation found uses I 3 besides I 4; whether I 3 can be spared is not decided")
def _(): return proves(lam("f x", ap("V2'", ap(V("f"), ap("V3", V("x"))))), f26("r30.1"), "I3 I4 V2' V3")
@c(26, "r30.5–r30.6", "reading", "first reader: the reference is to I 4)", "an axiom of I of the form prefixing serves r30: I4 used by the derivation", "-", "shown 96", INK, "allowed", "first; my look: capital I with head and foot stroke, 4, bracket, full stop; that no other axiom of I would do is not proved")
def _():
    r, u = derive(lam("f x", ap("V2'", ap(V("f"), ap("V3", V("x")))))); return "I4" in u, "I4 is used"
@c(26, "r31.1", "step", "instance of the premise r16", "r31 instance of N")
def _(): return ins(f26("r31.1"), "N")
@c(26, "r33.1", "step", "from r30, r31 by the derived rule; it is V 1", "chain(r30,r31)=r33=V1")
def _(): return eq(chain(f26("r30.1"), f26("r31.1")), f26("r33.1"))[0] and f26("r33.1") == AX["V1"], "chain, equals V1"
@c(26, "r16–r33", "provable", "from I and r16 alone: ¬¬A→A, A→¬¬A and contraposition", "closed terms over I1-I4, N for r25, r29, r33", note="with page 27 also V 2, so all of V; computed here too (the page does not say it)")
def _():
    a = "I1 I2 I3 I4 N"
    ok = all(proves(t, f, a)[0] for t, f in ((DNE, f26("r25.1")), (DNI, f26("r29.1")), (R33, f26("r33.1")), (V2from(R33, DNI)[4], FULL)))
    return ok, "four closed derivations over I, N (V1, V2, V3, A->~~A)"
@c(26, "r17.5+", "reading", "first reader: a struck beginning of a formula after the comma", "-", "-", "-", "not checkable", "-", "first; struck fragment, nothing asserted")
def _(): return None, "struck fragment"

# ---------------- page 27
@c(27, "r02 with r01.1", "provable", "heading: (A→¬A)→¬A is derived from A→¬¬A", "closed term over I, V1, A->~~A proves V2", note="the end of the derivation (detaching A→¬¬A) is not written out")
def _(): return proves(T[4], FULL, "I1 I2 I3 I4 V1 V2'")
@c(27, "r03.1", "step", "first line, derivable from the premises", "~A->(A->~B) from I1, I3, I4, V1, A->~~A")
def _(): return proves(T[0], f27("r03.1"), "I1 I3 I4 V1 V2'")
@c(27, "r04.1", "step", "from r03 by prefixing A (I 4)", "I4 r03 = r04")
def _(): return proves(ap("I4", H(f27("r03.1"))), f27("r04.1"), "I4")
@c(27, "r05.1", "step", "instance of I 2 which leads from r04 to r06", "A->((A->B)->(A->~B)); corrected: (A->(A->B))->(A->~B)", "r05.1: A→(A→B)→(A→¬B) → (A→(A→¬B))→(A→¬B)", "not shown 96", PAPER, "-", "first version took the missing bracket as grouping to the right; second version puts the outer bracket; both fail. Of 16 distributions of single bars only bars over both B are an instance of I 2 that joins r04 to r06. Ink: no bar over the first B, no outer bracket: slip of the pen")
def _():
    f = f27("r05.1"); g = P("(A -> (A -> B)) -> (A -> ~B)")
    ok = any(inst(x, AX["I2"]) is not None and chain(f27("r04.1"), x) == f27("r06.1") for x in (f, g))
    n = [b for b in itertools.product(("", "~"), repeat=4) if (lambda x: inst(x, AX["I2"]) is not None and chain(f27("r04.1"), x) == f27("r06.1"))(P("(%sA -> (%sA -> %sB)) -> (A -> %sB)" % b))]
    return ok, f"no instance of I2, refuted by {counter(g)}; repairs that work: {len(n)} of 16 ({n[0]})"
@c(27, "r05.1", "reading", "first reader: letters kept, a rule of inference drawn below", "same letters, only underlined", "-", "-", PAPER, "allowed", "first; the underline changes no formula, r05 to r06 is a step either way")
def _(): return eq(tex("$\\underline{A \\to (A \\to B) \\to (A \\to \\overline{B})}$"), f27("r05.1"))
@c(27, "r06.1", "step", "from r04 and the instance of I 2 meant in r05", "chain(r04, I2-instance)=r06", note="with r05 as meant, see L33")
def _(): return eq(chain(f27("r04.1"), P("(A -> (A -> ~B)) -> (A -> ~B)")), f27("r06.1"))
@c(27, "r07.1–r07.4", "reading", "first reader: struck beginning of a formula", "-", "-", "unclear 40", "not checkable", "-", "first; cancelled, last letter overwritten; no step leads through it (r06, r08 give r09)")
def _(): return None, "cancelled"
@c(27, "r08.1", "step", "instance of contraposition", "(A->~B)->(~~B->~A) instance of V1")
def _(): return ins(f27("r08.1"), "V1")
@c(27, "r08.1, r17.1", "reading", "first reader: rules of inference drawn below", "underlined formulas equal the standing ones", "-", "-", HOLD, "allowed", "first; two lines, no formula changed; r08 and r17 are last premises before a conclusion (L39, L48)")
def _(): return chain(f27("r06.1"), f27("r08.1")) == f27("r09.1") and chain(f27("r17.1"), f27("r16.1")) == f27("r19.1"), "both stand directly above a conclusion"
@c(27, "r09.1", "step", "from r06, r08 by the derived rule", "chain(r06,r08)=r09")
def _(): return eq(chain(f27("r06.1"), f27("r08.1")), f27("r09.1"))
@c(27, "r10.1", "step", "instance of I 4", "r10 instance of I4", note="(cancelled part)")
def _(): return ins(f27("r10.1"), "I4")
@c(27, "r12.1", "step", "from r09, r10 by the derived rule", "chain(r09,r10)=r12", note="(cancelled part)")
def _(): return eq(chain(f27("r09.1"), f27("r10.1")), f27("r12.1"))
@c(27, "r14.1", "step", "from r12 by I 3 and detaching r17", "I3 r12 r17 = r14", note="(cancelled part)")
def _(): return proves(ap("I3", H(f27("r12.1")), H(f27("r17.1"))), f27("r14.1"), "I3")
@c(27, "r10.1, r12.1, r14.1", "reading", "first reader: r10 to r14 are struck out", "I3 r09 = r16 without r10-r14", "-", "-", HOLD, "allowed", "first; the detour is correct (L40-L42) and not needed: r16 comes from r09 directly")
def _(): return proves(ap("I3", H(f27("r09.1"))), f27("r16.1"), "I3")
@c(27, "r11.1–r11.3", "reading", "first reader: struck B→¬¬B", "B->~~B is the antecedent brought in by r10", "-", "-", HOLD, "allowed", "first; fits, no claim depends on it")
def _(): return eq(f27("r10.1")[2][1], f27("r17.1"))
@c(27, "r15 with r16.1", "step", "application of I 3) and the inference scheme gives r16", "I3 detached with r09 = r16")
def _(): return proves(ap("I3", H(f27("r09.1"))), f27("r16.1"), "I3")
@c(27, "r15.3–r15.4", "reading", "first reader: the reference is to I 3)", "for k=1..4: does one detachment of r09 from I k give r16?", "-", "shown 95", INK, "required", "first; only I 3 does it; ink: capital I with head and foot stroke, 3, bracket")
def _():
    ok = [k for k in ("I1", "I2", "I3", "I4") if proves(ap(k, H(f27("r09.1"))), f27("r16.1"))[0]]; return ok == ["I3"], f"only {ok}"
@c(27, "r17.1", "axiom", "the premise A→¬¬A with B", "B->~~B instance of A->~~A")
def _(): return ins(f27("r17.1"), "V2'")
@c(27, "r19.1", "step", "from r17, r16 by the derived rule", "chain(r17,r16)=r19")
def _(): return eq(chain(f27("r17.1"), f27("r16.1")), f27("r19.1"))
@c(27, "r20.2–r20.4", "step", "putting A→¬¬A for B leads to the end", "subst(r19, B:=A->~~A), detach A->~~A = (A->~A)->~A")
def _():
    g = f27("r20.4"); s = subst(f27("r19.1"), {"B": g}); return logic.mp(AX["V2'"], s, FULL), "substitution, then detachment of the premise"
@c(27, "r21", "provable", "importation follows from I and II", "(A->(B->C))->(A&B->C), closed term over I, II", note="heading only, the page gives no formula; formulas supplied by me")
def _(): return proves(lam("f x", ap(V("f"), ap("II1", V("x")), ap("II2", V("x")))), P("(A -> (B -> C)) -> (A & B -> C)"), "I1 I2 I3 I4 II1 II2 II3")
PAIR = lam("a b", ap("II3", ap("I1", V("a")), ap("I1", V("b")), "I1"))
@c(27, "r21", "provable", "exportation follows from I and II", "(A&B->C)->(A->(B->C)), closed term over I, II", note="as L50")
def _(): return proves(lam("f a b", ap(V("f"), ap(PAIR, V("a"), V("b")))), P("(A & B -> C) -> (A -> (B -> C))"), "I1 I2 I3 I4 II1 II2 II3")

# ---------------- page 28
B2 = {(a, b): max(1 - a, b) for a in (0, 1) for b in (0, 1)}
CONST = {"imp": B2, "and": {k: 0 for k in B2}, "or": {k: max(k) for k in B2}, "iff": {k: int(k[0] == k[1]) for k in B2}, "not": {0: 1, 1: 0}}
def rm3():
    v = (-1, 0, 1); pr = [(a, b) for a in v for b in v]
    return {"imp": {(a, b): max(-a, b) if a <= b else min(-a, b) for a, b in pr}, "and": {p: min(p) for p in pr}, "or": {p: max(p) for p in pr}, "not": {a: -a for a in v}}
def models(t, d, v, names): return all(matrix_taut(AX[k], t, d, v) is None for k in names)
FORM3 = lam("f g a", ap("P&", ap(V("f"), V("a")), ap(V("g"), V("a"))))
@c(28, "r03.1", "provable", "this formula can take the place of the third formula under II", "from I, II1, II2 and A->(B->A|B) as transcribed follows II3", "r03.1: A→(B→A∨B) → A→(B→A&B)", "shown 98", INK, "required", "with ∨ refuted by two values with & constantly false; with & it is equivalent to II 3 on the basis of I")
def _():
    f = f28("r03.1"); ok = matrix_taut(f, CONST, {1}, (0, 1)) is None and models(CONST, {1}, (0, 1), "I1 I2 I3 I4 II1 II2 III1 III2 III3 IV1 IV2 IV3 V1 V2 V3".split())
    bad = matrix_taut(AX["II3"], CONST, {1}, (0, 1)); return not (ok and bad), f"model with & always false satisfies all but II3: {bad}"
@c(28, "r03.1", "reading", "both later readers and the first reader: A→(B→A&B)", "II3 from I and P&; P& from I and II3", "-", "shown 98", INK, "required", "asked (both propose the same) and first; ink: looped & as in the other formulas, no v")
def _():
    a = proves(FORM3, AX["II3"], "I1 I2 I3 I4 P&"); b = proves(PAIR, AX["P&"], "I1 I2 I3 I4 II1 II2 II3"); return a[0] and b[0], "both derivations computed"
@c(28, "r04.6", "provable", "then A→(B→A) can be dispensed with", "K from I2, I3, I4, II1, II2 and r03 as transcribed", "r03.1: as L52", "shown 98", INK, "-", "with ∨ refuted by a three-valued table (Sugihara) in which I 2, I 3, I 4, II 1, II 2, III 1, III 2 and r03 hold, detachment keeps, and I 1 fails; III 3 does not hold in the table, and the claim about II does not use it. A first run wrongly kept II 3, which r03 replaces, among the premises; it was taken out; with & see L55")
def _():
    t = rm3(); D = {0, 1}; v = (-1, 0, 1); ok = models(t, D, v, "I2 I3 I4 II1 II2 III1 III2 Pv".split())
    ok = ok and all(b in D for a in D for b in v if t["imp"][a, b] in D); bad = matrix_taut(AX["I1"], t, D, v)
    return not (ok and bad), f"3-valued model of the premises: I1 has {bad}"
@c(28, "r04.6", "provable", "the same with r03 read with &", "I4 (I4 II1) P& proves A->(B->A)", "-", "-", INK, "-", "I 1 not used, only I 4 and II 1")
def _(): return proves(ap("I4", ap("I4", "II1"), "P&"), f28("r04.6"), "I4 II1 P&")
def dual(f):
    if f[0] == "imp":
        a, b = f[1], f[2]
        return ("imp", dual(b), dual(a)) if "imp" not in repr((a, b)) else ("imp", dual(a), dual(b))
    return f if f[0] == "var" else ({"and": "or", "or": "and"}[f[0]], dual(f[1]), dual(f[2]))
@c(28, "r05", "other", "the dual relation to III would be lost", "dual (sides of -> exchanged, & with |) of II1-3 is III1-3; dual of P& is no formula of III and not identical")
def _():
    ok = all(dual(AX["II" + i]) == AX["III" + i] or inst(dual(AX["II" + i]), AX["III" + i]) for i in "123"); d = dual(AX["P&"])
    return ok and not taut(d), f"II1-3 dual to III1-3; dual of the substitute: {sh(d)}, not identical"
def repl(f):
    if f[0] == "or" and f[1][0] == "not": return ("imp", repl(f[1][1]), repl(f[2]))
    return f if f[0] == "var" else (f[0],) + tuple(repl(x) for x in f[1:])
def fromIII(k, m): return repl(subst(AX[k], m))
@c(28, "r07.3–r07.5", "equivalence", "¬A∨B may be replaced by A→B", "equiv(~A|B, A->B)")
def _(): return logic.equiv(f28("r07.3"), f28("r07.5")), "same truth table"
@c(28, "r08.1", "step", "first formula of III, with ¬A for A and → put in", "III1(A:=~A), ~A|B => A->B")
def _(): return eq(fromIII("III1", {"A": "~A"}), f28("r08.1"))
@c(28, "r09.1", "step", "second formula of III likewise", "III2(A:=~A), ~A|B => A->B")
def _(): return eq(fromIII("III2", {"A": "~A"}), f28("r09.1"))
@c(28, "r10.1", "step", "third formula of III likewise", "III3(B:=~A,C:=B,A:=C), ~A|B => A->B")
def _(): return eq(fromIII("III3", {"B": "~A", "C": "B", "A": "C"}), f28("r10.1"))
SUF = ap("I3", "I4")
@c(28, "r11.1", "step", "follows from r08 (rule not named)", "I3 I4 detached with r08 = r11")
def _(): return proves(ap(SUF, H(f28("r08.1"))), f28("r11.1"), "I3 I4")
@c(28, "r12.1", "step", "follows from r09 (rule not named)", "I3 I4 detached with r09 = r12")
def _(): return proves(ap(SUF, H(f28("r09.1"))), f28("r12.1"), "I3 I4")
SYS = {"S I": ["((A -> B) -> C) -> (~A -> C)", "((A -> B) -> C) -> (B -> C)", "(~A -> C) -> ((B -> C) -> ((A -> B) -> C))"],
       "S II": ["(A -> B) -> ((B -> C) -> (A -> C))", "A -> (~A -> B)", "(~A -> A) -> A"],
       "S III": ["A -> (B -> A)", "(A -> (B -> C)) -> ((A -> B) -> (A -> C))", "(~A -> ~B) -> (B -> A)"]}
@c(28, "r06.9", "reading", "first reader: the system considered before is S I", "which system of page 21 consists of r11, r12, r10?", "r06.9: ¤ → S I.", "shown 97", INK, "required", "first; unread sign in the text; only S I fits, S II and S III do not; ink: longhand S, I with head and foot stroke, full stop")
def _():
    s = [f28("r11.1"), f28("r12.1"), f28("r10.1")]; ok = [k for k, v in SYS.items() if [P(x) for x in v] == s]; return ok == ["S I"], f"only {ok}"
@c(28, "r14.1–r16.1", "axiom", "the three formulas for ∨ with ∘ in place of ∨", "III1-3 with o for |, letters renamed", note="r16 has no bracket after the first arrow; read grouping to the right (as the checker does) it is the formula meant; grouped to the left it would not be. Ink: a blotted sign, no bracket")
def _():
    m = lambda f: _walk_or(f); g = [m(AX["III1"]), m(AX["III2"]), m(P("(A -> C) -> ((B -> C) -> (A | B -> C))"))]
    left = m(P("((A -> C) -> (B -> C)) -> (A | B -> C)"))
    return g == [AX["o1"], AX["o2"], AX["o3"]] and left != AX["o3"], "same as III with o for |"
def _walk_or(f): return f if f[0] == "var" else ("circ" if f[0] == "or" else f[0],) + tuple(_walk_or(x) for x in f[1:])
@c(28, "r16.2–r16.5", "count", "three formulas for ∨", "number of formulas of group III")
def _(): return len([k for k in AX if k.startswith("III")]) == 3, "3"
@c(28, "r18.4", "provable", "A∨B→A∘B results", "III3 o1 o2 proves A|B->AoB")
def _(): return proves(ap("III3", "o1", "o2"), f28("r18.4"), "III3 o1 o2")
@c(28, "r19.1", "provable", "A∘B→A∨B results", "o3 III1 III2 proves AoB->A|B")
def _(): return proves(ap("o3", "III1", "III2"), f28("r19.1"), "III1 III2 o3")
@c(28, "r20.3–r20.7", "step", "from A∘(A→B) one gets A∨(A→B)", "detach r20.3 from r19(B:=A->B) = r20.7")
def _(): return proves(ap(ap("o3", "III1", "III2"), H(f28("r20.3"))), f28("r20.7"), "III1 III2 o3")
H3 = {"imp": {(a, b): 2 if a <= b else b for a in range(3) for b in range(3)}, "and": {(a, b): min(a, b) for a in range(3) for b in range(3)}, "or": {(a, b): max(a, b) for a in range(3) for b in range(3)}}
H3["iff"] = {(a, b): min(H3["imp"][a, b], H3["imp"][b, a]) for a in range(3) for b in range(3)}
@c(28, "r20.7", "other", "(point of the example) A∨(A→B) is not derivable from I to IV, so such a ∘ cannot stand beside ∨", "table f<u<w of page 24: I-IV always w, A|(A->B) not", note="said on page 24, not here; two-valued it is identical")
def _():
    bad = matrix_taut(f28("r20.7"), H3, {2}, (0, 1, 2)); ok = models(H3, {2}, (0, 1, 2), [k for k in AX if k[0] == "I"])
    return ok and bad is not None and taut(f28("r20.7")), f"I-IV hold, countervalue {bad}"
@c(28, "r21", "provable", "two or-connectives satisfying these formulas stand in mutual implication", "IV3 r18 r19 proves (A|B)<->(AoB)", "r21.9: in? → gleich…", "unclear 45", OPEN, "-", "first left the predicate open. The calculation gives equivalence. Ink: the outline begins like the gallery's 'gleichbedeutend' and the end of 'deduktionsgleich' (wave, tall stroke), not like 'äquivalenz'; the rest, a loop below the line and a short downstroke, is not 'bedeutend' and not clearly 'wert'")
def _():
    r, u = derive(ap("IV3", ap("III3", "o1", "o2"), ap("o3", "III1", "III2"))); return r[0] == "iff" and r[1][0] == "or" and r[2][0] == "circ" and r[1][1:] == r[2][1:], "equivalence derived with IV3"
@c(28, "r17.1, r19, r22", "other", "the result presupposes both connectives in one calculus", "-", "-", "-", "not checkable", "-", "a statement on the language: L66 and L67 put a ∘-formula for C in III 3 and conversely; that the result fails without this would need a definition of the separate calculi. r17.1 (first: open, B or a mark) depends on the ink only")
def _(): return None, "statement on the language"

# ---------------- page 29
IA = [k for k in AX if k[0] == "I"]; OTH = [k for k in IA if k != "I2"]
@c(29, "r02.1", "axiom", "the formula whose independence is proved is the second of I", "equals I2")
def _(): return eq(f29("r02.1"), AX["I2"])
@c(29, "r05–r07", "domain", "A, B, C have values from 0 to 1, ends included", "tables of r09 (repaired) to r12 stay in [0,1]", note="exact maximum and minimum over the cube")
def _():
    ok = all(maximum(val(P(s)))[0] <= 1 and maximum(("sub", ZERO, val(P(s))))[0] <= 0 for s in ("A -> B", "A & B", "A | B", "A <-> B")); return ok, "closed under the four operations"
@c(29, "r07.3", "reading", "first reader: the lower end is 0", "distinguished value 0 (r08) lies in the interval; 0 -> 0 is 0", "-", "-", HOLD, "allowed", "first; r08 needs it, I did not look")
def _(): return at(val(P("A -> A")), {"A": Q(0)}) == 0, "0 is in the range and is the value of A->A"
CAND = {"B": ("var", "B"), "A": ("var", "A"), "1": ("num", Q(1)), "0": ZERO}
def with2(x): return lambda a, b: ("max", ("sub", b, a), b if x == "B" else a if x == "A" else CAND[x])
def implied(x): return [k for k in OTH if maximum(val(AX[k], with2(x)))[0] > 0] if x == "0" else [k for k in OTH if any(at(val(AX[k], with2(x)), dict(zip(VARS, p))) != 0 for p in itertools.product((Q(0), Q(1, 2), Q(1)), repeat=3))]
@c(29, "r09.1", "table", "with this value for → the other formulas always have the value 0", "A->B = Max(B-A,B) as transcribed; I1, I3, I4, II-IV = 0?", "r09.1: Max((B−A),B) → Max((B−A),0)", "shown 98", INK, "required", "as transcribed even A→A has the value A; of A, B, 0, 1 as second member only 0 works")
def _():
    b = implied("B"); aa = at(val(P("A -> A"), with2("B")), {"A": Q(1)}); return not b, f"A->A has value {aa} at A=1; not always 0: {len(b)} of {len(OTH)} formulas"
@c(29, "r09.1", "reading", "both later readers and the first reader: Max((B−A),0)", "second member in {A,B,0,1}: for which are all other formulas always 0?", "-", "shown 98", INK, "required", "asked (both propose the same) and first; ink: the round 0 of the other rows, no B")
def _():
    ok = [x for x in CAND if not implied(x)]; return ok == ["0"], f"only {ok}"
@c(29, "r10.1", "table", "Max for & makes the formulas II always 0", "exact maximum of II1-3 over [0,1]^3", note="with r09 repaired")
def _(): return all(maximum(val(AX[k]))[0] == 0 for k in ("II1", "II2", "II3")), "maximum 0 (exact)"
@c(29, "r11.1", "table", "Min for ∨ makes the formulas III always 0", "exact maximum of III1-3", note="with r09 repaired")
def _(): return all(maximum(val(AX[k]))[0] == 0 for k in ("III1", "III2", "III3")), "maximum 0 (exact)"
@c(29, "r12.1", "table", "|A−B| for ~ makes the formulas IV always 0", "exact maximum of IV1-3", note="with r09 repaired")
def _(): return all(maximum(val(AX[k]))[0] == 0 for k in ("IV1", "IV2", "IV3")), "maximum 0 (exact)"
@c(29, "r01–r08", "provable", "I 2 is independent of the other formulas I to IV", "all others always 0 (exact), detachment keeps 0, I2 not", note="with r09 repaired. V is rightly left out: for no function on 0, 1/2, 1 as negation are V 1, V 2, V 3 all always 0")
def _():
    a = all(maximum(val(AX[k]))[0] == 0 for k in OTH); m = maximum(("var", "B"), ((-1, 0, 0, 0), (1, -1, 0, 0)))[0] == 0; b = maximum(val(AX["I2"]))
    vs = (Q(0), Q(1, 2), Q(1)); im = {(x, y): max(y - x, Q(0)) for x in vs for y in vs}
    neg = [n for n in itertools.product(vs, repeat=3) if all(matrix_taut(AX[k], {"imp": im, "not": dict(zip(vs, n))}, {Q(0)}, vs) is None for k in ("V1", "V2", "V3"))]
    return a and m and b[0] > 0 and not neg, f"{len(OTH)} formulas have maximum 0; I2 maximum {b[0]} at A={b[1]['A']}, B={b[1]['B']}; negations for V: {len(neg)}"
V_ = lambda s: ("var", s)
BR = ("max", ("sub", ("sub", V_("A"), V_("B")), V_("A")), ("max", ("sub", ZERO, V_("A")), ZERO))
def same(e, g): return maximum(("sub", e, g))[0] <= 0 and maximum(("sub", g, e))[0] <= 0
@c(29, "r15.2", "table", "A→(B→A) always has the value 0", "exact maximum of A->(B->A) = 0")
def _(): return maximum(val(P("A -> (B -> A)")))[0] == 0, "maximum 0 (exact)"
@c(29, "r13–r17", "arithmetic", "the value is the greatest of (A−B)−A, 0−A, 0, and this is 0", "r16 alone as equation 0-A=0; corrected: Max of the three lines = value of A->(B->A) = 0", note="first version took r16 as an equation (fails for A>0); it is the middle line of a brace, '= 0' belongs to the whole: seen in the ink")
def _(): return same(BR, val(P("A -> (B -> A)"))) and maximum(BR)[0] == 0, "both sides equal on the whole cube, value 0"
@c(29, "r15.2, r16.1–r16.7", "reading", "first reader: the calculation with a brace of three lines, = 0", "as L82", "-", "shown 95", INK, "allowed", "first; the shorter transcription is true too (L81)")
def _(): return same(BR, val(P("A -> (B -> A)"))) and maximum(BR)[0] == 0, "proposal true"
@c(29, "r18.1", "table", "this formula too is always 0", "exact maximum of (A->B)->((B->C)->(A->C)) = 0")
def _(): return maximum(val(f29("r18.1")))[0] == 0, "maximum 0 (exact)"
@c(29, "r18.1", "reading", "both later readers and the first reader: (A→C)→((B→C)→(A∨B→C))", "exact maximum = 0; instance of III3", "-", "shown 98", INK, "allowed", "asked (both propose the same) and first; calculation cannot choose, both are always 0. For the proposal: the standing formula is proved separately in r22-r26, so r18 would say it twice, and III 3 would never be tested. Ink opened although nothing fails: the last bracket has A, a small v, B, arrow, C; the first C where the transcription has B")
def _():
    f = P("(A -> C) -> ((B -> C) -> (A | B -> C))"); return maximum(val(f))[0] == 0 and inst(f, AX["III3"]) is not None, "maximum 0 (exact); is III3"
HALF = {"A": Q(1, 2), "B": Q(1)}
def num(s):
    s = re.sub(r"\\frac\{(\d)\}\{(\d)\}", r"Q(\1,\2)", s.strip("$. ")); s = re.sub(r"(?<![\w(,])(\d)(?![\w,)])|(?<=\()(\d)(?= )", lambda m: f"Q({m.group(0)})", s)
    return eval(s, {"Q": Q})
@c(29, "r19.4, r20.1", "arithmetic", "for A = 1/2, B = 1 the formula I 2 has the value (1−1/2)−((1−1/2)−1/2)", "value of I2 at (1/2, 1) = right side", note="19.4 gives the values")
def _():
    l, r = tok(29, "r20.1").split(" = "); f = tex(l + "$"); v = at(val(f), HALF); return f == AX["I2"] and v == num(r), f"{v} = {num(r)}"
@c(29, "r21.1", "arithmetic", "this is 1/2 − 0 = 1/2, not 0", "chain of equations")
def _():
    a = re.split(r"=|\\neq", tok(29, "r21.1").strip("$ ").lstrip("= ")); v = [num(x) for x in a]; return v[0] == v[1] == at(val(AX["I2"]), HALF) and v[1] != v[2] == 0, " , ".join(map(str, v))
@c(29, "r22.1", "table", "(remark) the chain formula is always 0", "as read: one opening bracket too many; corrected: the bracket opens the remark that closes in r26.10", note="first version (formula alone) is not well formed; brackets of r22.1 to r26.10 taken together balance; seen in the ink: a large bracket stands before the formula")
def _():
    s = tok(29, "r22.1"); alone = tex(s); rest = "".join(tok(29, p) for p in ("r22.1", "r23.3", "r24.3", "r25.8", "r26.1", "r26.10")); f = tex("$" + s.strip("$")[1:] + "$")
    return alone is None and rest.count("(") == rest.count(")") and maximum(val(f))[0] == 0, "brackets balance over the remark; maximum 0 (exact)"
CH = val(P("(B -> C) -> (A -> C)"))
@c(29, "r24.3", "arithmetic", "(C−A)−(C−B) = B−A", "difference of both sides is 0")
def _():
    a, b = tok(29, "r24.3").strip("$").split(" = "); e = eval(f"lambda A,B,C: ({a})-({b})"); return all(e(*p) == 0 for p in ((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1))), "linear, 0 at four independent points"
def L(e): return pieces(e)[0][0]
@c(29, "r23–r26.1", "table", "(B→C)→(A→C) has the value (C−A)−(C−B), or 0, or, if B≥C≥A, the value C−A", "on every linear piece the value is B-A, or 0, or C-A with B>=C>=A", note="the case (C−A)−(C−B) presupposes C≥A, C≥B, B≥A; the page does not say so")
def _():
    n = 0; A, B, C_ = V_("A"), V_("B"), V_("C")
    for l, c in pieces(CH):
        if len(vertices(c)) < 4: continue
        e = lambda x: max((sum(x[i] * p[i] for i in range(3)) + x[3]) for p in vertices(c)); neg = tuple(-x for x in l); n += 1
        if e(l) <= 0 and e(neg) <= 0: continue
        if l == L(("sub", B, A)): continue
        if l == L(("sub", C_, A)) and e(L(("sub", C_, B))) <= 0 and e(L(("sub", A, C_))) <= 0: continue
        return False, f"other piece {l}"
    return True, f"{n} full pieces, each one of the three cases"
@c(29, "r26.2–r26.10", "arithmetic", "in the last case the whole is 0, because B−A ≥ C−A", "for B>=C>=A: max(C-A-(B-A)) <= 0 and value of the whole = 0", note="the same bound B−A settles the first case")
def _():
    k = ((0, 1, -1, 0), (-1, 0, 1, 0)); return maximum(("sub", V_("C"), V_("B")), k)[0] == 0 and maximum(val(P("(A -> B) -> ((B -> C) -> (A -> C))")), k)[0] == 0, "maximum 0 on B>=C>=A (exact)"
@c(29, "r26.8", "reading", "first reader: the value is 0", "as L91", "-", "-", HOLD, "allowed", "first; only the mark of doubt is removed; the calculation gives 0")
def _(): return maximum(val(P("(A -> B) -> ((B -> C) -> (A -> C))")))[0] == 0, "0"
