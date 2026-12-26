"""Every claim: C(id, page, place, kind, assertion, formal, fn, repair, ink, status, earlier, note).
fn returns (True/False, what was computed) for the text AS IT STANDS; fn None = not checkable (reason in the note)."""
import itertools, random
from base import *
CL = []
H, HC, FP, OP, NC = "holds as read", "holds with a change the ink shows", "fails on the paper", "open", "not checkable"
def C(page, place, kind, says, formal, fn, repair="-", ink="-", status=H, earlier="-", note="-"):
    CL.append((f"L{len(CL)+1:02d}", page, place, kind, says, formal, fn, repair, ink, status, earlier, note))
v = lambda x: ("var", x)
def s_is(src, m, dst): return subst(src, m) == dst
a, b, U, V, F, gC = map(v, ("gA", "gB", "gU", "gV", "gF", "gC"))
A, B, Cc, D = map(v, "ABCD")

# ---------------- page 17
def sound():
    forms = [A, B]
    for _ in range(2): forms = list(dict.fromkeys(forms + [("not", x) for x in forms] + [imp(x, y) for x in forms for y in forms]))[:400]
    T = [f for f in forms if taut(f)]; small = forms[:14]; n = bad = 0
    for f in T:
        for x, y in itertools.product(small, repeat=2):
            n += 1; bad += not taut(subst(f, {"A": x, "B": y}))
    for f in T:
        for g in forms:
            if taut(imp(f, g)): n += 1; bad += not taut(g)
    return not bad, f"{len(T)} identical formulas, {n} substitutions and detachments, {bad} leave the identical formulas"
C(17, "r01–r06", "step", "Substitution and detachment, starting from identical formulas, give only identical formulas.",
  "taut(f) => taut(subst(f)); taut(f), taut(f->g) => taut(g), over all small f, g in A, B", sound,
  note="finite sample; the general proof is two lines (proofs.md, P1)")
C(17, "r06", "other", "Question which formulas suffice as starting formulas.", "-", None, status=NC, note="a question; answered in part by page 20, see the line for page 20 r08")
bar = lambda x, y: ("not", ("and", x, y))
M = P("A -> B & C")
def bars():
    flat = ("not", ("and", ("and", A, B), Cc)); left = bar(bar(A, B), Cc); right = bar(A, bar(B, Cc))
    r = [equiv(x, M) for x in (flat, left, right)]
    return r[0], f"three equal strokes as 'not all three': {r[0]}; grouped to the left (A|B)|C: {r[1]}; grouped to the right A|(B|C): {r[2]}"
C(17, "r14.4–r14.6", "equivalence", "The lower premise with the strokes as transcribed (two equal strokes) means A -> B & C.",
  "equiv(~(A & B & C), A -> B & C); no grouping is visible in the transcription", bars,
  r"r14.4: $A \ \vert \ B \ \vert \ C$ → $A \,\Big\vert\, B \,\vert\, C$", "shown 95", HC, "required",
  "first: larger first stroke. Of the three ways to take the strokes only the one with the first stroke principal gives his meaning")
C(17, "r14.4–r15.6", "step", "The scheme: from A and the stroke formula C is inferred.", "follows([A, A|(B|C)], C); also with the other groupings",
  lambda: (lambda r, l, f: (r and not l and not f, f"A|(B|C): {r}; (A|B)|C: {l}; not all three: {f}"))(
      follows([A, bar(A, bar(B, Cc))], Cc), follows([A, bar(bar(A, B), Cc)], Cc), follows([A, ("not", ("and", ("and", A, B), Cc))], Cc)),
  note="formalised with the long first stroke of the line above; with any other grouping the rule is unsound")
C(17, "r15.3–r15.7", "step", "Read as transcribed: A and B and C are eliminated, i.e. none of the three letters is in the conclusion.",
  "conclusion C contains none of {A, B, C}", lambda: (not atoms(Cc) & {"A", "B", "C"}, "the conclusion is C itself; only A and B disappear"),
  "r15.6: C → moves to row 14 as conclusion of the scheme", "shown 95", HC, "required",
  "first: C belongs under the rule of the scheme. 'at once': two detachments of the ordinary scheme become one step")
C(17, "r14.6", "reading", "The meaning of the stroke formula is A -> B & C.", "as read against A -> B | C, B -> A & C",
  lambda: (equiv(bar(A, bar(B, Cc)), M), f"as read True; A -> B|C {equiv(bar(A, bar(B, Cc)), P('A -> B|C'))}; B -> A&C {equiv(bar(A, bar(B, Cc)), P('B -> A&C'))}"),
  earlier="allowed", note="first: kept")
def among():
    a1 = P("gU -> p"); b1 = P("p -> p"); f = subst(Fr, {"gA": a1, "gB": b1})
    return not (taut(f) and not taut(a1)), "gA := gU -> p (contains gU, is not gU), gB := p -> p: the formula F is identical, gA is not, so gA cannot be derived"
C(17, "r17.6–r18.6", "reading", "Condition as transcribed: the variable U is not AMONG the two expressions (it could still occur inside them); then the theorem of page 18 holds.",
  "for all gA, gB different from gU: F, K |- gA, gB", among, "r17.6: darunter → darin", "shown 92", HC, "required",
  "first: Darin. Already in the list of doubts on record, so not repeated in changes.tsv. New: a true countermodel, not only a step that breaks. The outline agrees with the cutting of darin and not with that of dabei")
C(17, "r19.3", "reading", "The formula F built from any two expressions.", "page 17 r19.3 = [gA -> (gB -> gU)] -> gU; equivalent to (gA & gB) | gU",
  lambda: (tok(17, 19, 3) == Fr and equiv(Fr, P("(gA & gB) | gU")), "token parses to the F that page 18 uses; F is equivalent to (gA & gB) | gU"),
  earlier="allowed", note="first: kept. The equivalence shows why U must not occur in the two expressions")
C(17, "r18–r19", "other", "(not said, needed) F is identical exactly if both expressions are identical.", "taut(F) iff taut(gA) and taut(gB), tried over all pairs of 30 small expressions without gU",
  lambda: (lambda X: (all(taut(subst(Fr, {"gA": x, "gB": y})) == (taut(x) and taut(y)) for x in X for y in X), f"{len(X)**2} pairs, no exception"))(
      [P(s) for s in "p,q,~p,p->p,p->q,q->p,~p->p,p&q,p|q,p|~p,p&~p,q|~q,p->(q->p),(p->q)->p,((p->q)->p)->p,p<->q,p<->p,~~p,~q,p->~p,q&p,q|p,(p&q)->p,p->(p|q),p->(p&q),~(p&~p),~(p|q),p->~q,~p->~q,(p->q)->(~q->~p)".split(",")]))
# ---------------- page 18
Ex = [(P("p -> p"), P("~(q & ~q)")), (P("A -> (B -> A)"), P("(A -> (B -> C)) -> ((A -> B) -> (A -> C))")), (P("p & ~q"), P("C -> D"))]
C(18, "r01–r18", "provable", "From F and A -> (B -> A) both expressions can be derived.", "the nine steps of the page with letters gA, gB and with three pairs of actual expressions (also ones containing A, B, C, and ones not identical)",
  lambda: (pair(Fr, K, a, b) is None and all(pair(subst(Fr, {"gA": x, "gB": y}), K, x, y) is None for x, y in Ex), "every substitution and every detachment fits, in 4 instances"))
C(18, "r03–r04", "step", "U := gA in F gives r04.", "subst(17 r19.3, U:=gA) = 18 r04.1", lambda: (s_is(tok(17, 19, 3), {"gU": a}, tok(18, 4, 1)), "literal match of the two tokens"))
C(18, "r05–r06", "step", "The formula of r05 comes by substitution from A -> (B -> A).", "instance_of(18 r05.5, 18 r06.3)",
  lambda: (instance_of(tok(18, 5, 5), tok(18, 6, 3)) is not None, str(instance_of(tok(18, 5, 5), tok(18, 6, 3)))), note="first kept the word und in r06.2: no formula depends on it")
C(18, "r07", "step", "The scheme gives gA.", "mp(r05.5, r04.1, gA)", lambda: (mp(tok(18, 5, 5), tok(18, 4, 1), tok(18, 7, 6)), "literal match"))
C(18, "r10–r11", "step", "A := A -> (B -> A) and B := C in A -> (B -> A) gives r11.", "subst(18 r08.4, A:=r10.6, B:=r10.11) = r11.3",
  lambda: (s_is(tok(18, 8, 4), {"A": tok(18, 10, 6), "B": tok(18, 10, 11)}, tok(18, 11, 3)), "literal match of the four tokens"), earlier="allowed", note="first: four kept formulas (r09.1, r10.6, r10.11, r11.3)")
C(18, "r12", "step", "One application of the scheme now gives r09.", "mp(r08.4, r11.3, r09.1)", lambda: (mp(tok(18, 8, 4), tok(18, 11, 3), tok(18, 9, 1)), "one detachment, literal match"))
def sub15():
    L = {"C": Cc, "B": B, "A": A}; good = []
    for x in itertools.product((a, b), repeat=3):
        if s_is(tok(18, 13, 7), dict(zip("CBA", x)), tok(18, 15, 1)): good.append("".join(y[1][1] for y in x))
    return good == ["AAB"], f"of the 8 ways to put gA, gB for C, B, A only C, B, A := {good} gives r15"
C(18, "r13–r15", "step", "C and B := gA, A := gB in C -> (A -> (B -> A)) gives r15.", "subst(18 r13.7, C:=gA, B:=gA, A:=gB) = 18 r15.1; all other choices", sub15, earlier="allowed", note="first: kept formulas r13.7, r14.6, r14.13, r15.1; the words of r14 are the only ones that fit")
def gap16():
    cand = {"F": Fr, "K": K, "C -> K": tok(18, 9, 1), "r11": tok(18, 11, 3), "r04": tok(18, 4, 1), "r05": tok(18, 5, 5), "r15": tok(18, 15, 1), "gA": a, "gB": b, "gU": U}
    ok = [n for n, f in cand.items() if s_is(f, {"gU": imp(a, b)}, tok(18, 17, 1))]
    return False, f"no formula stands in r16.10; of {len(cand)} formulas at hand only {ok} gives r17 with gU := gA -> gB"
C(18, "r16.6–r17", "step", "gA -> gB put for U in an unread formula gives r17.", "subst(?, U := gA -> gB) = 18 r17.1; search over the formulas at hand", gap16,
  r"r16.10: ¤ → $\mathfrak{F}$", "shown 97", HC, "required", "first: German F. The search excludes every other formula of the page")
C(18, "r18.4", "step", "The scheme gives gA -> gB.", "mp(r15.1, r17.1, r18.4)", lambda: (mp(tok(18, 15, 1), tok(18, 17, 1), tok(18, 18, 4)), "literal match"))
C(18, "r18.7–r18.12", "step", "Since gA is already derived, also gB.", "mp(r18.7, r18.4, r18.12)", lambda: (mp(tok(18, 18, 7), tok(18, 18, 4), tok(18, 18, 12)), "literal match"), earlier="allowed", note="first: kept r18.12")
C(18, "r01.4, r06.3, r08.4", "axiom", "A -> (B -> A) is an identical formula, admitted as starting formula.", "taut(A -> (B -> A)), at the three places", lambda: (all(tok(18, r, n) == K and taut(K) for r, n in ((1, 4), (6, 3), (8, 4))), "tautology, same formula at the three places"))
# ---------------- page 19
g6 = tok(19, 6, 3)
C(19, "r01–r04", "step", "The task for the two expressions is reduced to that for F and A -> (B -> A).", "chain: G |- F, K (pages 19–20) and F, K |- gA, gB (page 18), run as one derivation on 3 pairs of actual expressions",
  lambda: (all(single(subst(P("(gA -> (gB -> w)) -> w"), {"gA": x, "gB": y})) is None and pair(subst(P("(gA -> (gB -> w)) -> w"), {"gA": x, "gB": y}), K, x, y, "w") is None
               for x, y in [Ex[0], (P("A -> (B -> A)"), P("(~B -> ~A) -> (A -> B)")), (P("p & ~q"), P("p -> q"))]), "3 pairs, all steps fit; the variable of F is called w"),
  note="needs the variable of F renamed, see the lines for r05")
def samevar():
    g = subst(g6, {"gF": Fr}); st = single(Fr)
    return st is None and not taut(g), f"step {st} no longer fits; G is identical for arbitrary gA, gB ({taut(g)}), hence yields only identical formulas and cannot yield, say, gA := p"
C(19, "r05–r06", "other", "Condition: C, D, U, V do not occur in F; taken literally with the F of page 17, whose variable is written U too.", "G with gF := [gA -> (gB -> gU)] -> gU and the same gU: derivation and taut(G)", samevar,
  "r05.5 and all U of page 19: U → another variable", "not shown 95", FP, "-",
  "slip of notation, not of argument: the ink has the same letter on both pages; he means a new variable, and the condition of r05 says so. New: with one letter the theorem is false, not only the proof")
C(19, "r05", "other", "The condition is needed for V as well.", "gF := gV -> p with the gV of G: taut(G) and not taut(gF)",
  lambda: (taut(subst(g6, {"gF": P("gV -> p")})) and not taut("gV -> p"), "gF := gV -> p is not identical, yet G is: G cannot yield this F, so the condition cannot be dropped"),
  note="formalisation corrected once: the first version, gF := [p -> (q -> gV)] -> gV and taut(G), FAILED because G is then not identical; that F was a badly chosen example")
C(19, "r05", "other", "The condition is needed for C and D in the steps as written.", "single(f) with f containing C, or D: first step that fails",
  lambda: (single(P("C -> p")) is not None and single(P("D -> p")) is not None, f"with C in F step {single(P('C -> p'))} fails, with D step {single(P('D -> p'))}"), note="only the steps as written; the theorem itself could be saved by a detour")
C(19, "r05.3–r05.6", "reading", "The four variables are C, D, U, V.", "variables of 19 r06.3 other than gF", lambda: (atoms(g6) - {"gF"} == {"C", "D", "gU", "gV"}, "exactly the variables of r06"), earlier="allowed", note="first: C, D, U, V without the marks of doubt; same letters as the standing text")
C(19, "r06.3", "reading", "The formula G.", "19 r06.3; equivalent to gF | gV | ~gU", lambda: (g6 == G and equiv(G, P("gF | gV | ~gU")), "G is equivalent to gF | gV | ~gU, so G is identical exactly if F is (U, V not in F)"), earlier="allowed", note="first: kept. Independent of C and D")
C(19, "r07", "reading", "Struck-out start of a formula with A -> (B -> A).", "-", None, status=NC, earlier="allowed", note="first: one struck-out piece instead of six tokens; an unfinished formula, no claim depends on it")
def sub9():
    g9 = tok(19, 9, 1); c = {"C": Cc, "D": D, "F": F, "U": U, "V": V, "CC": CC}
    ok = [f"D:={x}, V:={y}" for x in c for y in c if s_is(g6, {"D": c[x], "gV": c[y]}, g9)]
    return ok == ["D:=F, V:=C"], f"of 36 pairs of values for D and V only {ok} gives r09"
C(19, "r08–r09", "step", "F for D and C for V in G gives r09.", "subst(19 r06.3, D:=gF, V:=C) = 19 r09.1; 36 alternatives", sub9, earlier="allowed", note="first: r08.4 D, r08.5 C, as in the bracketed standing text; the search shows that nothing else fits. Ink agrees")
C(19, "r08 (struck out)", "reading", "The struck-out words of r08: C -> (D -> C) for V, and F for U.", "subst(G, D:=gF, V:=CC, U:=gF) = r09.1",
  lambda: (not s_is(g6, {"D": F, "gV": CC, "gU": F}, tok(19, 9, 1)) and not s_is(g6, {"D": F, "gV": Cc, "gU": F}, tok(19, 9, 1)), "with either struck-out piece kept r09 does not result: rightly struck out"),
  earlier="allowed", note="first: additions r08.4+, r08.7+ as struck out; they do not count")
C(19, "r10–r11", "step", "CC for C in r09 gives r11.", "subst(19 r09.1, C := 19 r10.11) = 19 r11.1 with gC written out", lambda: (s_is(tok(19, 9, 1), {"C": tok(19, 10, 11)}, subst(tok(19, 11, 1), {"gC": CC})), "literal match after writing out the abbreviation"), earlier="allowed", note="first: kept r09.1, r10.4, r10.11, r11.1")
def src14():
    d = subst(tok(19, 14, 1), {"gC": CC}); m = {"gV": CC, "gU": F}
    ok = [n for n, f in {"F": Fr, "K": K, "G": G, "r09": tok(19, 9, 1), "r11": subst(tok(19, 11, 1), {"gC": CC})}.items() if s_is(f, m, d)]
    return False, f"no formula stands in r12.3; of F, K, G, r09, r11 only {ok} gives r14 with V := CC, U := gF"
C(19, "r12–r14", "step", "CC for V and F for U in an unread formula gives r14.", "subst(?, V:=CC, U:=gF) = 19 r14.1 written out", src14, r"r12.3: ¤ → $\mathfrak{G}$", "shown 97", HC, "required", "first: German G in the insertion above row 13, before the word durch")
C(19, "r13.3", "reading", "A second G on the line of r13.", "-", None, status=NC, earlier="allowed", note="first: to be deleted, the only G is the one of the insertion. The photograph has no G on the line itself; the calculation needs one G only")
C(19, "r14.1", "reading", "The antecedent of the right member is F, not the cancelled U.", "19 r14.1 against the same with gU: detachment with r11",
  lambda: (mp(tok(19, 14, 1), tok(19, 11, 1), tok(19, 15, 7)) and not mp(P("(gC -> (gF -> gC)) -> (gU -> gC)"), tok(19, 11, 1), tok(19, 15, 7)), "with F the detachment fits, with the cancelled U it does not"), earlier="allowed", note="first: kept")
C(19, "r15", "step", "The scheme gives U -> CC.", "mp(r14.1, r11.1, r15.7)", lambda: (mp(tok(19, 14, 1), tok(19, 11, 1), tok(19, 15, 7)), "literal match"))
C(19, "r16–r17.1", "step", "G for U: one gets CC, that is C -> (D -> C).", "subst(U -> CC, U:=G) = G -> CC; mp(G, G -> CC, CC)", lambda: (s_is(imp(U, CC), {"gU": G}, imp(G, CC)) and mp(G, imp(G, CC), tok(19, 17, 1)), "substitution and one detachment (the page does not name the detachment)"))
C(19, "r17.4", "step", "And with it A -> (B -> A).", "subst(r17.1, C:=A, D:=B) = r17.4", lambda: (s_is(tok(19, 17, 1), {"C": A, "D": B}, tok(19, 17, 4)), "literal match"))
C(19, "r18", "step", "Moreover U -> (A -> (B -> A)).", "subst(r15.7 written out, C:=A, D:=B) = r18.3", lambda: (s_is(imp(U, CC), {"C": A, "D": B}, tok(19, 18, 3)), "literal match"), earlier="allowed", note="first: kept r18.3")
C(19, "r19", "step", "By substitution in it: r19.4.", "instance_of(19 r19.4, 19 r18.3)", lambda: (instance_of(tok(19, 19, 4), tok(19, 18, 3)) is not None, str(instance_of(tok(19, 19, 4), tok(19, 18, 3)))), earlier="allowed", note="first: kept r19.4")
# ---------------- page 20
C(20, "19 r20–20 r00", "step", "V -> F for V in G gives the formula of r00.", "subst(19 r06.3, V := 19 r20.7) = 20 r00.1", lambda: (s_is(g6, {"gV": tok(19, 20, 7)}, tok(20, 0, 1)), "literal match"), earlier="allowed", note="first: kept 19 r20.7, 20 r00.1")
C(20, "r01", "step", "The scheme gives U -> (V -> F).", "mp(19 r19.4, 20 r00.1, 20 r01.5)", lambda: (mp(tok(19, 19, 4), tok(20, 0, 1), tok(20, 1, 5)), "literal match"), earlier="allowed", note="first: kept r01.5")
r3 = P("gC -> (gC -> gF)")
def r03():
    ok = []
    for x, y, z in itertools.product((gC, F, U, V), repeat=3):
        f = imp(x, imp(y, z))
        if instance_of(f, tok(20, 1, 5)) and x == gC and y == gC and z == F: ok.append(show(f))
    return ok == [show(r3)], "only gC -> (gC -> gF) is an instance of r01 whose two antecedents are derived (gC) and whose end is F"
C(20, "r02–r03.5", "reading", "Substitution in r01 gives gC -> (gC -> gF).", "instance_of(gC -> (gC -> gF), 20 r01.5); 64 alternatives x -> (y -> z)", r03, earlier="allowed", note="first: the formula in one piece without marks of doubt; same signs as the standing text. Ink agrees")
C(20, "r03.8–r04", "count", "Two applications of the scheme then give F.", "mp twice with gC; one is not enough", lambda: (mp(gC, r3, imp(gC, F)) and mp(gC, imp(gC, F), tok(20, 4, 3)) and r3[2] != F, "exactly two detachments"))
C(20, "19 r05–20 r05", "provable", "From G follow F and A -> (B -> A).", "the fourteen steps with the letter gF and with 3 actual expressions", lambda: (all(single(f) is None for f in (F, P("p -> p"), P("(p -> (q -> w)) -> w"), P("(A -> (B -> A)) & (~~A -> A)"))), "every substitution and detachment fits, in 4 instances"), earlier="allowed", note="first: kept r04.3, r05.11")
C(20, "r06", "provable", "And with it the two expressions.", "as for 19 r01–r04", lambda: (single(P("(gA -> (gB -> w)) -> w")) is None and pair(P("(gA -> (gB -> w)) -> w"), K, a, b, "w") is None, "both derivations in one chain"), earlier="allowed", note="first: kept r06.9")
def several():
    def one(x, y, n):
        f = subst(P(f"(gA -> (gB -> w{n})) -> w{n}"), {"gA": x, "gB": y}); g = subst(G, {"gF": f, "gU": v(f"u{n}"), "gV": v(f"v{n}"), "C": v(f"c{n}"), "D": v(f"d{n}")})
        return f, g
    fs = [K, P("(A -> (B -> E)) -> ((A -> B) -> (A -> E))"), P("(~B -> ~A) -> (A -> B)"), P("(A <-> B) -> (A -> B)"), P("((A -> B) & (B -> A)) -> (A <-> B)")]
    g = fs[0]; chain = []
    for n, x in enumerate(fs[1:]):
        f, g2 = one(g, x, n); g2r = subst(g2, {f"u{n}": U, f"v{n}": V, f"c{n}": Cc, f"d{n}": D})
        chain.append(single(f) is None and pair(f, K, g, x, f"w{n}") is None and g2r == subst(G, {"gF": f}))
        if n < 2: chain.append(taut(g2))
        g = g2
    return all(chain), "five identical formulas packed one after another into one; at each stage the last formula gives back its two parts"
C(20, "r07", "provable", "Extension to finitely many formulas (announced, not carried out).", "iterate the construction on five formulas and derive the parts back at each stage", several, note="fresh variables are needed at each stage; the page has no proof. Formalisation corrected once: the first version FAILED because one of the five formulas contained the letter C of G, against the condition of page 19 r05; the letter is now E")
L = lambda r, n: (lambda: (taut(tok(20, r, n)), "tautology"))
for r, n, t in ((9, 1, "An equivalence gives the one implication."), (10, 1, "An equivalence gives the other implication.")): C(20, f"r{r:02d}", "axiom", t, f"taut(20 r{r:02d}.{n})", L(r, n))
C(20, "r11–r12", "axiom", "Laws of calculation for conjunction, disjunction and negation (only named).", "taut of the seven laws supplied: " + "; ".join(LAWS), lambda: (all(taut(x) for x in LAWS.values()), "all seven are identical"), note="the choice of the laws is mine; associativity and commutativity of disjunction, one distributive law, idempotence, double negation, both De Morgan laws")
C(20, "r13.1", "axiom", "Implication expressed by negation and disjunction.", "taut(20 r13.1); bar over B, or over both, instead", lambda: (taut(tok(20, 13, 1)) and not taut("(A -> B) <-> (A | ~B)") and not taut("(A -> B) <-> ~(A | B)"), "tautology; the other places of the bar fail"), earlier="allowed", note="first: kept")
C(20, "r13.4–r13.6 (struck out)", "reading", "Replacement of A ~ B by A.", "equiv(20 r13.4, 20 r13.6)", lambda: (equiv("A <-> B", "A"), f"no equivalence; counter-assignment {counter('(A <-> B) <-> A')}"),
  "r13.6: A → a longer expression", "not shown 90", FP, "allowed", "first: kept as a line that breaks off. The ink has only the one letter and the line is struck out: an unfinished trial, not an error")
C(20, "r14.4–r14.8 (struck out)", "reading", "Replacement of A -> B by the disjunction with negated first member.", "equiv(A -> B, ~A | B)", lambda: (equiv("A -> B", "~A | B"), "equivalent"), earlier="allowed", note="first: the formula in one piece, same signs as the standing text")
C(20, "r14.1", "axiom", "Equivalence passes to the negations.", "taut(20 r14.1)", L(14, 1), earlier="allowed", note="first: kept")
C(20, "r15.1", "axiom", "Equivalence passes to conjunctions with a second member.", "taut(20 r15.1)", L(15, 1), earlier="allowed", note="first: kept")
C(20, "r16.1", "axiom", "The same with a first member; the antecedent is to be carried down from r15.", "taut((A <-> B) -> ((C & A) <-> (C & B)))", lambda: (taut("(A <-> B) -> ((C & A) <-> (C & B))") and not taut("(C & A) <-> (C & B)"), "tautology with the antecedent, not without it"), earlier="allowed", note="first: kept; the row begins with the arrow")
C(20, "r17", "axiom", "Likewise for disjunction and for implication.", "taut of the four formulas got from r15, r16 with | and -> for &", lambda: (all(taut(LIST[k]) for k in LIST if k.startswith("r17")), "all four are identical"))
C(20, "r18", "axiom", "Two implications give the equivalence.", "taut(20 r18.1)", L(18, 1), earlier="allowed", note="first: kept")
C(20, "r15.2", "axiom", "Behind the line: the form of a conjunct with opposite members.", "taut(20 r15.2)", L(15, 2), earlier="allowed", note="first: kept")
C(20, "r16.2", "axiom", "Behind the line: joining of two derived formulas.", "taut(20 r16.2)", L(16, 2), earlier="allowed", note="first: kept")
def enough():
    rnd = random.Random(5); done = 0; steps = 0
    named = ["A -> (B -> A)", "(A -> (B -> C)) -> ((A -> B) -> (A -> C))", "(A -> (B -> C)) -> (B -> (A -> C))", "(A -> B) -> (~B -> ~A)", "A -> ~~A", "~~A -> A",
             "(~B -> ~A) -> (A -> B)", "((A -> B) -> A) -> A", "A | ~A", "(A & B) -> A", "A -> (A | B)", "(A -> C) -> ((B -> C) -> ((A | B) -> C))", "A <-> A", "(A <-> B) -> (B <-> A)", "(A <-> B) -> (~A <-> ~B)", "(A <-> ~~A)"]
    def rf(d):
        if d == 0 or rnd.random() < .15: return v(rnd.choice("ABC"))
        k = rnd.choice(("not", "and", "or", "imp", "imp")); return (k, rf(d - 1)) if k == "not" else (k, rf(d - 1), rf(d - 1))
    todo = [P(s) for s in named]
    while len(todo) < 116:
        f = rf(4)
        if len(show(f)) < 60 and f[0] != "var" and taut(f): todo.append(f)
    for f in todo:
        c = Calc(); prove_any(c, f); done += 1; steps += c.n
    return done == 116, f"{done} identical formulas (16 named, 100 random) derived from the list and the seven laws, {steps} checked steps in all"
C(20, "r08–r18", "provable", "Finitely many formulas are enough to derive all identical formulas (the page gives only the list).", "derive T from the list with the seven laws by substitution and detachment alone: equivalences to a normal form, conjuncts by r15.2, joining by r16.2, back by r10", enough,
  note="the programmed procedure is the general proof (proofs.md, P5); the 116 runs test it. The laws of r11–r12 are supplied by me")
def without():
    todo = [P(s) for s in ("A -> (B -> A)", "(A -> (B -> C)) -> ((A -> B) -> (A -> C))", "((A -> B) -> A) -> A", "(A <-> B) -> (B <-> A)")]
    out = []
    for k in LIST:
        try:
            for t in todo: prove_any(Calc(without=(k,)), t)
            out.append(k)
        except LookupError: pass
    return True, f"the procedure never uses {out}; every other formula of the list is used"
C(20, "r09–r18", "other", "(not said) Which formulas of the list the argument uses.", "run the procedure with one formula of the list taken away", without, note="with the implications replaced from the outside inwards, the two formulas for implication in r17 are not needed. This is about this procedure, not a proof of independence")
def converse():
    f = subst(Fr, {"gA": K, "gB": K}); g = subst(G, {"gF": P("(p -> (q -> w)) -> w")}); g = subst(g, {"p": K, "q": K})
    for t in itertools.product(range(3), repeat=9):
        T = {"imp": {(x, y): t[3 * x + y] for x in range(3) for y in range(3)}}
        if any(T["imp"][0, y] == 0 for y in (1, 2)): continue            # detachment must keep the value 0
        if matrix_taut(show(K), T, {0}, range(3)) is None and matrix_taut(show(f), T, {0}, range(3)) and matrix_taut(show(g), T, {0}, range(3)):
            return True, f"table (rows of ->, value 0 distinguished) {t[:3]} {t[3:6]} {t[6:]}: A -> (B -> A) always 0, detachment keeps 0, F and G built from it do not"
    return False, "no table with 3 values"
C(20, "r05–r07", "other", "(not said) The page claims one direction only, G yields the given formulas; the given formulas need not yield G, even if A -> (B -> A) is among them.", "three-valued table in which A -> (B -> A) holds and detachment is safe, but F and G with gA = gB = A -> (B -> A) fail", converse,
  note="against lecture.md, which says that any finite system containing A -> (B -> A) can be replaced by one axiom: it can if the system is strong enough to derive G (every complete one is), not in general")
