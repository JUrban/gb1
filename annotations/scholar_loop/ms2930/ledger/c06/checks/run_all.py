"""python -I -B checks/run_all.py : one line a claim.  With --ledger it also rewrites ledger.tsv."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aux import *
CL = []
def claim(page, place, kind, says, given, repair="-", ink="-", status=None, earlier="-", note="-"):
    def deco(fn): CL.append((fn, page, place, kind, says, given, repair, ink, status, earlier, note)); return fn
    return deco
def nc(page, place, says, why, note="-"):
    CL.append((None, page, place, "other", says, why, "-", "-", "not checkable", "-", note))
ALL = [a for a in AX if a != "V2b"]; ALLb = [a for a in AX if a != "V2"]
G14 = [a for a in AX if a[0] != "V"]
PEI, AAB = "((A->B)->A)->A", "A|(A->B)"
S1 = {"s1": "((A->B)->C)->(~A->C)", "s2": "((A->B)->C)->(B->C)", "s3": "(~A->C)->((B->C)->((A->B)->C))"}
def allt(*fs):
    bad = [f for f in fs if not taut(f)]; return not bad, "two-valued tables: " + ("all identical" if not bad else "not identical: " + "; ".join(bad))
def demo(T, conn, size, names, cap=60):
    F = [f for n, l in forms(conn, size, names).items() for f in l if taut(f)]; step = max(1, len(F) // cap); F = F[::step]
    return all(prove_taut(T, f) for f in F), len(F)
def sys_S1():
    T = System(**S1); goal = {}
    want = {"a": "(A->B)->(A->(C->B))", "b": "(A->(B->C))->((B->A)->(B->C))", "W": W, "efq": "A->(~A->B)", "cm": "(~A->A)->A", "mpp": "A->((A->B)->B)", "Kk": K}
    for l in open(os.path.join(HERE, "s1_steps.txt")):
        n, x, y = l.split()
        if n == "goal": T.prove(x, want[x], y)
        else: T.th[n] = T.principal("%s %s" % (x, y))
    T.prove("K", K, "Kk"); T.prove("pre", B, "b (a b) a"); c = lambda f, g: "(b (a (%s)) (%s))" % (f, g)
    T.prove("h", "B->((A->(B->C))->(A->C))", c("pre", "mpp"))
    T.prove("q", "A->((B->(A->C))->(B->C))", c("pre", "mpp")); T.prove("C", C, c("mpp h", "q"))
    T.prove("B", B, "pre"); T.prove("S", S, "B (B (B W) C) (B B)")
    T.prove("l1", SYL, "C B"); T.prove("con", CON, r"\n b. cm (\m. efq b (n m))"); return T
def sys_full():
    return classical_neg(ks_from_I(ax(*ALL)), "V")
def indep(X, omit): return independent(X, [a for a in (ALL if omit == "V2b" else ALLb) if a != X])

# ---------------- page 21
@claim(21, "r01.1", "reading", "read as 'every system of the formulas with ->, bar suffices as initial formulas' (first word as transcribed)", "the system {A->A}: is K = A->(B->A) derivable from it?  valuation: x->y = w only for x = y", "r01.1: jedes → für das", "shown 90", "holds with a change the ink shows", "required", "first: a counterexample decides against the literal sentence. The repair is a word; the ligature is the one of r16.2-3 with another article. L02-L07 prove what the repaired sentence announces.")
def f():
    T = {"imp": {(x, y): int(x != y) for x in (0, 1) for y in (0, 1)}}
    ok = matrix_taut("A->A", T, {0}, (0, 1)) is None and matrix_taut(K, T, {0}, (0, 1)) is not None and mp_closed(T, 2, {0})
    return not ok, "K fails in a table that validates A->A and keeps detachment: not every system suffices"
@claim(21, "r02-r04", "axiom", "the three formulas of S I are identical formulas", "; ".join(S1.values()))
def f(): return allt(*S1.values())
@claim(21, "r01-r04", "provable", "S I suffices for all identical formulas in -> and bar", "derive K, S, contraposition from S I by detachment; then the completeness lemmas (kalmar) with -> and bar", note="proof, not a sample: 49 detachments (s1_steps.txt) give K, contraction, A->((A->B)->B) etc.; the step lemmas then give every identical formula by induction. Not on the page.")
def f():
    T = kalmar(classical_neg(sys_S1(), "con"), "~"); ok, n = demo(T, "~-", 4, "AB"); return ok, "K, S, contraposition and all step lemmas derived from S I; %d identical formulas derived as a test" % n
@claim(21, "r06-r08", "axiom", "the three formulas of S II are identical formulas", SYL + "; A->(~A->B); (~A->A)->A")
def f(): return allt(SYL, "A->(~A->B)", "(~A->A)->A")
@claim(21, "r05-r08", "provable", "S II likewise suffices for all identical formulas in -> and bar", "derive K, S, contraposition from S II by detachment; then the completeness lemmas", note="the derivation follows Lukasiewicz's order of lemmas; not on the page")
def f():
    T = kalmar(classical_neg(S2(System(l1=SYL, l2="A->(~A->B)", l3="(~A->A)->A")), "con"), "~"); ok, n = demo(T, "~-", 4, "AB")
    return ok, "K, contraction, exchange, S, contraposition derived from S II; %d identical formulas derived as a test" % n
@claim(21, "r13-r15", "provable", "S III is given as a further system for -> and bar", K + "; " + S + "; " + CON)
def f():
    a, w = allt(K, S, CON); T = kalmar(classical_neg(System(K=K, S=S, con=CON), "con"), "~"); ok, n = demo(T, "~-", 4, "AB"); return a and ok, "identical; completeness lemmas derived; %d identical formulas derived as a test" % n
@claim(21, "r16-r19", "provable", "the three formulas are a system for the identical formulas expressible with -> alone", K + "; " + SYL + "; " + PEI, note="proof by the step lemmas; exchange and contraction derived on the way")
def f():
    T = System(K=K, l1=SYL, Pe=PE); T.prove("W", W, "l1 l1 Pe"); T = kalmar(chain(T), ""); a, w = allt(K, SYL, PEI); ok, n = demo(T, "-", 5, "AB")
    return a and ok, "identical; contraction, exchange, S and the step lemmas derived; %d identical formulas derived as a test" % n
@claim(21, "r17-r19", "other", "for -> alone Peirce's formula cannot be dropped from the system (implied by listing it; used again on page 24)", "table of page 24: " + K + ", " + SYL + " always w, " + PEI + " not")
def f():
    T = tab3(); return matrix_taut(K, T, "w", V3) is None and matrix_taut(SYL, T, "w", V3) is None and matrix_taut(PEI, T, "w", V3) is not None, "first two valid, third fails in the table w,u,f"
@claim(21, "r02, r04, r07, r08", "reading", "the machine-read rows r02, r04, r07, r08 repeat lines of the arrays r03 and r06", "compare the formulas sign for sign after from_tex", note="the two sources agree")
def f():
    import re
    rows = {}
    for l in open(os.path.join(HERE, "..", "page021", "text.md")):
        m = re.match(r"(r\d\d) \| [TM] \| (.*)", l)
        if m: rows[m.group(1)] = m.group(2)
    from logic import from_tex
    def norm(x):
        x = x.replace("[", "(").replace("]", ")").replace("\\to", "\\seq"); return x
    def g(x):
        r = from_tex("$" + norm(x).replace("\\seq", "\\to").strip() + "$"); return parse(r)
    a3 = rows["r03"].split("{lr}")[1].split("\\end")[0].split("\\\\"); a6 = rows["r06"].split("{lr}")[1].split("\\end")[0].split("\\\\")
    q = lambda r: g(re.search(r"\$(.*)\$", rows[r]).group(1))
    return q("r02") == g(a3[0]) and q("r04") == g(a3[2]) and q("r07") == g(a6[1]) and q("r08") == g(a6[2]), "four rows equal to the array lines"
nc(21, "r09-r12", "it is not obvious that finitely many of the identical formulas suffice; the proof goes by the same principle, with more labour", "informal; the finite basis itself is proved by L03, L05, L06")

# ---------------- page 22
@claim(22, "r02-r05", "axiom", "group I, the first three formulas are identical formulas", "; ".join(AX[k] for k in ("I1", "I2", "I3")))
def f(): return allt(AX["I1"], AX["I2"], AX["I3"])
BAD = "(B->C)->((A->C)->(B->C))"
@claim(22, "r05.1", "axiom", "the fourth formula of group I as transcribed is an axiom that belongs to the group: not a consequence of the others (r18-r19)", BAD, "r05.1: (A→C)→(B→C) → (A→B)→(A→C)", "shown 99", "holds with a change the ink shows", "required", "the formula is identical, but a mere instance of the first; r06 (machine-read, same line of ink) has the right form")
def f():
    i = instance_of(parse(BAD), parse(AX["I1"])); return i is None, "instance of I 1 with A := %s, B := %s" % (i["A"], i["B"])
@claim(22, "r06", "axiom", "the fourth formula of group I in the machine-read row is an axiom of the group, not a consequence of the first three", AX["I4"])
def f(): return taut(AX["I4"]) and bool(independent("I4", ["I1", "I2", "I3"])), "identical; a table with %s values validates I 1-3 and refutes it" % independent("I4", ["I1", "I2", "I3"])
@claim(22, "r07-r09", "axiom", "groups II and III are identical formulas", "; ".join(AX[k] for k in AX if k.startswith("II")))
def f(): return allt(*[AX[k] for k in AX if k.startswith("II")])
@claim(22, "r07-r09", "other", "III stands beside II as its dual", "reverse every arrow between parts, & for |: II1, II2, II3 become III1, III2, III3")
def f():
    def d(f, top=True):
        if f[0] == "var": return f
        if f[0] in ("and", "or"): return ({"and": "or", "or": "and"}[f[0]],) + tuple(d(x) for x in f[1:])
        return ("imp", d(f[2]), d(f[1]))
    q = [parse(AX["II%d" % i]) for i in (1, 2, 3)]
    r3 = ("imp", d(q[2][1]), ("imp", d(q[2][2][1]), d(q[2][2][2])))
    return [d(q[0]), d(q[1]), r3] == [parse(AX["III%d" % i]) for i in (1, 2, 3)], "duals agree sign for sign"
@claim(22, "r10-r11", "axiom", "the first two formulas of group IV are identical", AX["IV1"] + "; " + AX["IV2"])
def f(): return allt(AX["IV1"], AX["IV2"])
@claim(22, "r12.1", "axiom", "the third formula of group IV as transcribed is an axiom", "(A->B)->((B->A)->(A<->C))", "r12.1: last letter C → B", "shown 99", "holds with a change the ink shows", "required", "search over the last letter: only B passes")
def f():
    s = "(A->B)->((B->A)->(A<->%s))"; ok = [x for x in "ABC" if taut(s % x)]
    return taut(s % "C"), "false for A = B = w, C = f; identical with last letter: " + ",".join(ok) + " (with A it says only A~A)"
@claim(22, "r13-r15", "axiom", "the formulas of group V are identical, in both forms of the second", "; ".join(AX[k] for k in ("V1", "V2", "V2b", "V3")))
def f(): return allt(*[AX[k] for k in ("V1", "V2", "V2b", "V3")])
@claim(22, "r14", "equivalence", "'or also': A->~~A may take the place of (A->~A)->~A", "derive each from I, V1, V3 and the other", note="both directions derived; the passage to the first form uses I 2. The set of derivable formulas is the same, the dependences are not: L21-L24")
def f():
    T = ks_from_I(ax("I1", "I2", "I3", "I4", "V1", "V2", "V3")); T.prove("x", AX["V2b"], r"\x. V2 (V1 (K x))")
    T = ks_from_I(ax("I1", "I2", "I3", "I4", "V1", "V2b", "V3")); T.prove("e", "~A->(A->B)", r"\n x. V3 (V1 (K n) (V2b x))")
    T.prove("y", AX["V2"], r"\h. V1 (\x. e (h x) x) (V2b (\z. z))"); return True, "both derived"
@claim(22, "r18-r19", "other", "each axiom is independent of the others of its group and of those of the preceding groups", "for each of the 16 formulas (and the second form of V 2) a finite table: the others of its group and the earlier groups valid, the formula not", note="tables.txt; found by search, 2 to 4 values suffice (I 2: 3, I 3 and I 4: 4)")
def f():
    order = ["I", "II", "III", "IV", "V"]; r = []; g = lambda a: a.rstrip("1234b")
    for v in (ALL, ALLb):
        for X in v:
            r.append((X, independent(X, [a for a in v if a != X and order.index(g(a)) <= order.index(g(X))])))
    return all(n for _, n in r), "all independent; largest table %d values" % max(n for _, n in r if n)
@claim(22, "r20-r21", "provable", "the second formula of I can be proved from the others", "I2 from I1, I3, I4, V1, V2, V3 by substitution and detachment", note="V 2 in the first form. Derivation in proofs.md; II-IV are not needed")
def f():
    T = Rec(**{k: AX[k] for k in ("I1", "I3", "I4", "V1", "V2", "V3")}); I2_from_rest(T)
    L = linear({k: AX[k] for k in ("I1", "I3", "I4", "V1", "V2", "V3")}, T.src, "I2x"); ok = check_linear(L, AX) and instance_of(parse(AX["I2"]), L[-1][0]) is not None
    return ok, "derived; written out: %d lines, each an instance of an axiom or a detachment (checked with logic.py)" % len(L)
@claim(22, "r20.8-r20.11", "count", "on the whole there is only one dependence, that of the second formula of I", "for every axiom except I2: is it independent of all the others (V 2 in the first form)?", "none in the ink (the mathematics would want: two, the second and the third formula of I)", "not shown 90 (nur eine is what stands there)", "fails on the paper", "contradicted", "first (keep nur) and lecture C2 take the count as true. I 3 follows from I 1, I 4, V 1-3, without I 2; with it I 2 follows too, so both could go at once. An oversight of the lecture, not a misreading: the long stroke before nur is curved and flatter than the short straight nicht of page 24 r18 and carries the inserted auch, and the next sentence names one formula only. The other 14 axioms are independent of all the rest.")
def f():
    dep = [X for X in ALL if X != "I2" and not indep(X, "V2b")]
    base = {k: AX[k] for k in ("I1", "I4", "V1", "V2", "V3")}; T = Rec(**base); I3_from_rest(T); L = linear(base, T.src, "I3x")
    ok = check_linear(L, AX) and instance_of(parse(AX["I3"]), L[-1][0]) is not None; assert ok and dep == ["I3"]
    return False, "I 3 is derivable from I 1, I 4, V 1-3 (%d lines written out, all checked); the other 14 independent of all the rest by tables" % len(L)
@claim(22, "r20-r21", "other", "(not said on the page, bears on r14 and r20) with the second form of V 2 the second formula of I is no longer provable from the others", "a table with I1, I3, I4, II-IV, V1, V2b, V3 valid, I2 not", note="confirms first (S7) and lecture C2: the sentence of r20-r21 belongs to the first form of V 2")
def f(): return bool(indep("I2", "V2")), "I 2 fails in a table with %s values that validates all the others" % indep("I2", "V2")
@claim(22, "r14, r20", "count", "with the second form of V 2: which dependences are there?", "I3 from I1, I2, I4, V1, V2b, V3", note="my own claim, added to L22: also here the third formula is dependent (now with the help of I 2), so 'only one' could hold, but of I 3. Whether I 1 is independent of all the rest in this form is not settled (no table with 3 values or, one designated, 4; search with 5 timed out)")
def f():
    T = ax("I1", "I2", "I4", "V1", "V2b", "V3"); T.prove("cm", "(~A->A)->A", "I4 (I4 V3 (((I4 I2) (I4 V1)) (((I4 (I4 V3)) ((I4 V1) V1)) ((I4 (I4 V3)) ((I4 I2) (I4 ((I4 V1) I1))))))) V2b")
    cm = T.prove; T.prove = lambda n, f, s: cm(n, f, {"d": "V2b", "cm": "cm"}.get(n, s)); I3_from_rest(T)
    ind = [X for X in ALLb if indep(X, "V2")]; return True, "I 3 derived; independent of all the rest by tables: " + " ".join(ind)

# ---------------- page 23
@claim(23, "r15", "step", "the formulas I are genuine implication formulas", "for each: premises = antecedents, of the forms r06-r08; is the end formula reached by detachment and repetition?")
def f(): return all(genuine(AX[k]) for k in ("I1", "I2", "I3", "I4")), "I 1-4 are of the form; premises nested to the right, end formula reached"
@claim(23, "r16.1", "reading", "as transcribed: from I one derives P1->(P2->...->(Pt->Pk))", "P1..Pt distinct premises, last member Pk with k the number of all premises (r12): t = 1, k = 2 gives A->B", "r16.1: 𝔓_t→𝔓_k → 𝔓_k→𝔓_h", "shown 95", "holds with a change the ink shows", "required", "first and asked (both readers): t is introduced nowhere; as it stands it holds only if one adds t >= k")
def f(): return taut("A->B"), "A->B is not identical, hence not derivable"
@claim(23, "r16-r18", "provable", "(repaired) each P1->(...->(Pk->Ph)), h = 1..k, is derivable from I", "k = 1..5, all h, P's arbitrary: lambda term compiled to I 1-4, checked", note="for the decision of the earlier readers see L49")
def f():
    T = ks_from_I(ax("I1", "I2", "I3", "I4")); n = 0
    for k in range(1, 6):
        for h in range(1, k + 1):
            v = ["x%d" % i for i in range(1, k + 1)]; T.prove("p", "->(".join("P%d" % i for i in range(1, k + 1)) + "->P%d" % h + ")" * (k - 1), "\\%s. x%d" % (" ".join(v), h)); n += 1
    return True, "%d cases derived from group I alone" % n
@claim(23, "r16.1", "count", "the brackets of the formula in r16 are balanced", "count of ( and ) in the ink: before P1, P2, Pk against the end", "one or two closing brackets more", "not shown 90", "fails on the paper", "-", "three open, one closes in the ink (the transcription has two and one); slip of the pen, the grouping is clear from r13")
def f():
    l = [x for x in open(os.path.join(HERE, "..", "page023", "text.md")) if x.startswith("r16")][0].split("$")[1]
    return l.count("(") == l.count(")"), "transcription %d opening, %d closing; ink 3 and 1" % (l.count("("), l.count(")"))
@claim(23, "r18.1", "step", "P_h->(P_k->P_h) is had from I by the rules", "instance of I1: A := P_h, B := P_k")
def f(): return instance_of("Ph->(Pk->Ph)", AX["I1"]) == {"A": "Ph", "B": "Pk"}, "instance of I 1"
@claim(23, "r16.2-r20.9", "provable", "from I all genuine implication formulas are derivable by substitution and detachment", "general: S = distribution from I2, I3, I4 and K, hence the deduction theorem; test: all sets of up to 3 premises from 14 right-nested formulas, every end formula reached", "r16.2: und → aus", "shown 93", "holds with a change the ink shows", "required", "first: the word is needed for a sentence; the calculation shows the claim so read is true. The step for detachment is not on the page (gap)")
def f():
    T = ks_from_I(ax("I1", "I2", "I3", "I4")); v = "ABC"; P = [parse(x) for x in v] + [parse("%s->%s" % (x, y)) for x in v for y in v if x != y] + [parse(x) for x in ("A->(A->B)", "A->(B->C)", "B->(A->C)", "C->(A->B)", "A->(B->(C->D))")]
    n = 0
    for k in (1, 2, 3):
        for ps in itertools.combinations(P, k):
            for e in sorted(closure(ps), key=str):
                f = e
                for p in reversed(ps): f = ("imp", p, f)
                t = inhabit(f); assert t; n += 1
                if n % 9 == 0: assert instance_of(f, T.principal(t)) is not None
    return True, "S derived from I 2-4; %d end formulas all derivable (every ninth term also run through the kernel)" % n
@claim(23, "r20", "other", "but other formulas too are derivable from I", "((A->A)->B)->B: derivable from I, not of the form r05-r14")
def f():
    s = "((A->A)->B)->B"; T = ks_from_I(ax("I1", "I2", "I3", "I4")); T.prove("x", s, r"\h. h (\z. z)"); return not genuine(s) and not genuine("((A->A)->B)->(C->((A->A)->B))"), "derived; the premise (A->A)->B is not of the admitted form"
@claim(23, "r22, last line (not in text.md)", "other", "the extensions are: 1) arbitrary premises in ->, 2) premises that are implication formulas in the sense of 1) may be dropped", "all formulas in ->, A, B with up to 4 arrows: derivable from I = reached by 1) and 2)?", earlier="required", note="first (r22.17+): with 1) alone the class is too small; the calculation needs a second extension like the one read there. No formula in the line")
def f():
    F = [x for n, l in forms("-", 4).items() for x in l if inhabit(x)]; one = [x for x in F if genuine(x, False)]
    ext = [parse(x) for x in ("A->A", "B->B")]; sub = [parse(x) for n in (0, 1, 2, 3) for x in forms("-", 3)[n] if inhabit(x)]; two_ = [x for x in F if x not in one and genuine(x, False, sub)]
    s = "((A->A)->B)->B"; ok = len(two_) == len(F) - len(one) and any(parse(x) == parse(s) for x in F) and not genuine(s, False) and genuine(s, False, ext)
    return ok, "%d derivable; %d by 1) alone, all others with 2) and dropped premises X->X, I 1, I 4; ((A->A)->B)->B needs 2), dropped premise A->A" % (len(F), len(one))
nc(23, "r05-r14", "premises, normal proof, end formula, genuine implication formula", "definitions; used in L25, L30, L34")

# ---------------- page 24
@claim(24, "r02-r04", "step", "the range of formulas derivable from I is the smallest range closed under the rules that contains all genuine implication formulas", "both inclusions: I 1-4 are genuine (L25); every genuine formula is derivable from I (L30)")
def f():
    T = ks_from_I(ax("I1", "I2", "I3", "I4")); return all(genuine(AX[k]) for k in ("I1", "I2", "I3", "I4")) and "S" in T.th, "follows from the two inclusions"
@claim(24, "r05-r11", "other", "adding II, III, IV makes no further formula in -> alone derivable", "all formulas in ->, A, B with up to 4 arrows: either derivable from I, or refuted in a small Kripke table in which I-IV are valid", note="evidence, not a proof; a general proof (rec. in first/, S2) is sound but not on the page. Page 25 is held back")
def f():
    for fr in FR:
        T, E, D = heyting(fr); assert all(matrix_taut(AX[a], T, D, E) is None for a in G14)
    d = r = 0
    for n, l in forms("-", 4).items():
        for x in l:
            if inhabit(x): d += 1
            else:
                if not refuting_frame(x): return False, "undecided: " + x
                r += 1
    return True, "%d derivable from I, %d refuted in I-IV, none left over; no counterexample up to 4 arrows in A, B" % (d, r)
@claim(24, "r11-r12", "provable", "by adding V new formulas in -> alone are obtained", "((A->B)->A)->A derivable from I, V; not from I-IV (L44)")
def f(): sys_full(); return matrix_taut(PEI, tab3(), "w", V3) is not None, "Peirce's formula derived from I and V, refuted for I-IV"
@claim(24, "r13-r15", "provable", "with I-V all identical formulas in ->, &, v, ~, bar can be derived", "derive the completeness lemmas for the five signs from I-V; test on identical formulas", note="a proof by induction whose lemmas are checked; not on the page")
def f():
    T = kalmar(sys_full(), "~&|<"); ok, n = demo(T, "~-&|<", 3, "AB", 80); return ok, "all step lemmas derived from I-V; %d identical formulas derived as a test" % n
@claim(24, "r16-r17", "axiom", "((A->B)->A)->A is one of these identical formulas", PEI)
def f(): return allt(PEI)
@claim(24, "r20-r22", "table", "the equations A->w=w, w->A=A, A->A=w, f->A=w, u->f=f give the table of ->", "enter each for A = w, u, f; clash? cells left over?")
def f(): T, c = imp3(); return not c and len(T) == 9, "no clash, all 9 entries fixed; only u->f = f is not already fixed by the four schemata"
@claim(24, "r22", "step", "with w as distinguished value the valuation is one for derivations: detachment and substitution keep the value w", "x = w and x->y = w give y = w")
def f(): T, _ = imp3(); return all(y == "w" for y in V3 if T["w", y] == "w"), "holds, by w->A = A"
@claim(24, "r23-r25", "table", "A&A=AvA=A, A&w=Avf=A, A&f=f, Avw=w define & and v", "enter each, the two arguments exchangeable; clash? cells left over?", note="commutativity is understood; without it the entries with w or f on the left would be missing")
def f():
    a, o, c = andor3(); R = "fuw"; return not c and len(a) == len(o) == 9 and all(a[x, y] == min(x, y, key=R.index) and o[x, y] == max(x, y, key=R.index) for x in V3 for y in V3), "no clash, 9 entries each: minimum and maximum for f < u < w"
@claim(24, "r26.8-r26.10", "table", "a definition of ~ is announced; there is one with which IV holds", "all 3^9 tables of ~: which give IV always the value w?", note="so nothing is missing for the proof: the table is forced")
def f():
    T = tab3(); I = T["imp"]; good = {}
    for x in V3:
        for y in V3: good[x, y] = [z for z in V3 if I[z, I[x, y]] == "w" and I[z, I[y, x]] == "w" and I[I[x, y], I[I[y, x], z]] == "w"]
    return all(g == [T["iff"][k]] for k, g in good.items()), "exactly one table: (A->B)&(B->A)"
@claim(24, "r25-r26", "table", "the formulas derivable from I, II, III, IV all have the value w", "the 13 axioms of I-IV under all assignments of w, u, f")
def f(): T = tab3(); return all(matrix_taut(AX[a], T, "w", V3) is None for a in G14), "all %d axioms always w; detachment keeps w (L40)" % len(G14)
@claim(24, "r18, r27", "table", "((A->B)->A)->A is not derivable from I: ((u->f)->u)->u = (f->u)->u = w->u = u", "each member of the chain of equations computed")
def f():
    I = imp3()[0]; a = I[I[I["u", "f"], "u"], "u"]; b = I[I["f", "u"], "u"]; c = I["w", "u"]; return a == b == c == "u" and I["u", "f"] == "f" and I["f", "u"] == "w", "all members have the value u"
@claim(24, "r28", "table", "likewise A v (A->B) is not derivable: u v (u->f) = u v f = u", AAB + " (identical) at A = u, B = f")
def f():
    T = tab3(); return taut(AAB) and T["or"]["u", T["imp"]["u", "f"]] == T["or"]["u", "f"] == "u", "all members u; the formula is identical, so it needs V"
@claim(24, "r11-r12, r20-r28", "other", "the table cannot be extended to V (else V would add nothing)", "all 27 tables of bar: V1, V2 (or V2b), V3 all w?", note="confirms the remark of first/ page 24")
def f():
    T = tab3(); n = 0
    for q in itertools.product(V3, repeat=3):
        T["not"] = dict(zip(V3, q)); n += any(all(matrix_taut(AX[a], T, "w", V3) is None for a in s) for s in (("V1", "V2", "V3"), ("V1", "V2b", "V3")))
    return n == 0, "none of 27"
# ---------------- decisions of asked/ and first/
def rd(page, place, given, note, earlier="required", first=True):
    return claim(page, place, "reading", "the proposal for the formula at " + place, given, earlier=earlier, note=note)
@rd(22, "r05.1", AX["I4"], "asked and first: both readers of asked/ and first/ propose the same; standing reading fails (L12), proposal passes")
def f(): return bool(independent("I4", ["I1", "I2", "I3"])) and instance_of(BAD, AX["I4"]) is None, "identical and independent of I 1-3; the standing reading is not an instance of it and does not yield it"
@rd(22, "r12.1", AX["IV3"], "asked and first: both readers propose the same; standing reading fails (L17), proposal passes")
def f(): return allt(AX["IV3"])
@rd(23, "r16.1", "P1->(P2->...->(Pk->Ph)), h <= k", "asked and first: both readers propose the same; standing reading fails (L26), proposal passes (L27). The two differ from first/ only in the opening bracket")
def f():
    T = ks_from_I(ax("I1", "I2", "I3", "I4")); T.prove("p", "P1->(P2->(P3->P2))", r"\x y z. y"); return True, "derivable from I for every h <= k (L27)"

if __name__ == "__main__":
    out = []
    for i, (fn, page, place, kind, says, given, rep, ink, status, ear, note) in enumerate(CL, 1):
        L = "L%02d" % i
        if fn is None: res_, what = "not checkable", given
        else:
            try: ok, what = fn()
            except Exception as e: ok, what = None, "ERROR %r" % e
            res_ = "PASS" if ok else "FAIL" if ok is False else "ERROR"
            print("%s\t%s\t%s" % (L, res_, what), flush=True)
        out.append("\t".join([L, "page%03d" % page, place, kind, says, given if fn else "-", res_, rep, ink, status or "holds as read", ear, note if fn else given]))
    if "--ledger" in sys.argv: open(os.path.join(HERE, "..", "ledger.tsv"), "w").write("\n".join(out) + "\n")
