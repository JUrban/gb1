"""The claims of pages 55-58.  Each entry: page, place, kind, assertion, claim as given to the program, function,
repair, ink, status, earlier decision, note.  The function returns (bool, what was computed)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
L = []
def add(page, place, kind, says, claim, fn, note="-", repair="-", ink="-", status="holds as read", earlier="-"):
    L.append(dict(page=page, place=place, kind=kind, says=says, claim=claim, fn=fn, note=note, repair=repair,
                  ink=ink, status=status, earlier=earlier))
OLD = ax("A", "B", "C", "D", "9"); NEW = ax("A", "B'", "C'", "D'", "9'")
def ent(a, c, w): 
    r = entails(a, c); return r is True, w if r is True else "countermodel: " + ", ".join(r)[:120]
def eqv(x, y, n):  # sentences; n large enough for the one-place letters in them
    r = valid_upto(f"({x}) <-> ({y})", n); return r is None
def valid(x, n): return valid_upto(x, n) is None
MON = "one-place letters only, so domains up to 2^k (k letters) decide it: a proof, not only evidence"

# ---------------------------------------------------------------- page 55
def six():
    import re
    ts = re.findall(r"Zw\((.),(.),(.)\)", AX["B"]); s = {tuple(t) for t in ts}
    return len(ts) == 6 and s == set(itertools.permutations("abc")), f"{len(ts)} terms, {len(s)} different orders"
add(55, "r03", "domain", "Zw(a,b,c) is read as b between a and c; under this reading all axioms r04-r11 and r18-r26 are true",
    "(A) (B) (C) (D) (9) (B') (C') (D') (9') with Zw(x,y,z) := y strictly between x and z on a line of 1 to 5 points",
    lambda: (all(on_line(AX[k]) for k in AX) and all(on_line(e) for e in EQ), "13 formulas true for all assignments on 1 to 5 points"),
    "five points suffice, since each formula has at most four variables; with the first or last argument as the middle one (A) already fails")
add(55, "r05.2-r06.1", "count", "The disjunction of (B) runs through the six orders of a, b, c", "the six triples of (B) = the permutations of abc", six,
    "first: the first term is written over other letters; with a,b,c there, b,a,c would be missing and a,b,c would stand twice", earlier="required", )
def indep(names):
    bad = [k for k in names if entails(ax(*[x for x in names if x != k]), AX[k]) is True]
    return not bad, "each is refuted by a countermodel of the others" if not bad else "dependent: " + " ".join(bad)
add(55, "r04-r11", "axiom", "(A), (B), (C), (D), (9) are set up as axioms: none is superfluous", "for each axiom: the others with the equality axioms do not entail it",
    lambda: indep(["A", "B", "C", "D", "9"]), "independence is what one expects of an axiom system; the page does not say it")
def eqtest():
    e = EQ[:2]
    r = [entails(e, "a=b -> b=a"), entails(e, "a=b & b=c -> a=c"), entails(EQ + [AX["A"]], "a=b -> (Zw(c,d,a) -> Zw(c,d,b))")]
    return all(x is True for x in r), "symmetry, transitivity, replacement in the third place follow"
add(55, "r12-r15", "axiom", "The four formulas are the axioms of equality needed for Zw", "a=a, a=b->(a=c->b=c) entail symmetry and transitivity; with (A) and r14, r15 replacement in the third place of Zw follows",
    eqtest, "so nothing is missing though the third place is not mentioned; without (A) it does not follow (computed by the program of the next line)")
add(55, "r14-r15", "axiom", "Replacement is stated for two places of Zw only, the third being supplied by (A)", "without (A): a=b -> (Zw(c,d,a) -> Zw(c,d,b)) does not follow from r12-r15",
    lambda: (entails(EQ, "a=b -> (Zw(c,d,a) -> Zw(c,d,b))") is not True, "countermodel without (A)"), "my addition: shows that (A) is really used")
for k, pl, o in (("B'", "r18-r19", "B"), ("C'", "r22.2", "C"), ("D'", "r24.2", "D"), ("9'", "r25-r26", "9")):
    add(55, pl, "equivalence", f"({k}) is a simplification that may stand for ({o})", f"(A),(B),(C),(D),(9), equality entail ({k})",
        lambda k=k: ent(OLD, AX[k], "entailed (Herbrand, complete)"), "one half of the equivalence of the two systems")
for k, pl in (("B", "r18-r19"), ("C", "r22.2"), ("D", "r24.2"), ("9", "r25-r26")):
    add(55, pl, "equivalence", f"Nothing is lost by the simplification: ({k}) comes back from the simplified system", f"(A),(B'),(C'),(D'),(9'), equality entail ({k})",
        lambda k=k: ent(NEW, AX[k], "entailed (Herbrand, complete)"), "other half" + ("; (D) from (A),(C'),(D') and the equality axioms" if k == "D" else ""))
add(55, "r16-r26", "equivalence", "The simplified system is again free of superfluous axioms", "independence of (A),(B'),(C'),(D'),(9')",
    lambda: indep(["A", "B'", "C'", "D'", "9'"]), "not said on the page")
A9b = "~(a=b) & ~(b=c) & ~(a=c) & ~(c=d) & ~(a=d) & ~(b=d) -> (Zw(a,b,c) -> (Zw(a,b,d) | Zw(d,b,c)))"
add(55, "r10.2", "reading", "First reader: a loop exchanges c≠d and a≠c in the premisses of (9)", "both orders of the conjuncts are the same set of premisses and equivalent",
    lambda: (as_set(AX["9"]) == as_set(A9b) and pfollows([AX["9"]], A9b) and pfollows([A9b], AX["9"]), "same premisses, equivalent"),
    "first: no claim is sensitive to the order; the six inequalities are all pairs of a, b, c, d in both", earlier="allowed")
def nobar():
    c = "Zw(a,b,c) -> Zw(a,c,b)"; d = "Zw(a,b,a)"
    return (on_line(AX["C'"]) and on_line(AX["D'"]) and not on_line(c) and not on_line(d)), "without the bars both are false on a line"
add(55, "r21, r23", "reading", "First reader: the unread fragments are the negation bars of (C') and (D')", "(C'), (D') with the bar are true on a line, without it false",
    nobar, "first: the bars are needed; they are already typed in r22.2 and r24.2, so no token changes", earlier="required")

# ---------------------------------------------------------------- page 56
TH = "Zw(a,b,c) & Zw(b,a,d) -> Zw(c,a,d)"
r = {2: "Zw(a,b,c) -> Zw(c,b,a)", 3: "Zw(b,a,d) -> Zw(d,a,b)", 5: "Zw(c,b,a) & Zw(d,a,b) -> ~(c=d)",
     7: "Zw(a,b,c) & Zw(b,a,d) -> ~(c=d)", 10: "c=d -> (Zw(c,b,a) -> Zw(d,b,a))", 12: "Zw(d,b,a) -> ~Zw(d,a,b)",
     13: "c=d & Zw(c,b,a) -> Zw(d,b,a)", 15: "c=d & Zw(c,b,a) -> ~Zw(d,a,b)", 16: "Zw(d,a,b) -> ~(c=d) | ~Zw(c,b,a)",
     17: "Zw(d,a,b) -> (Zw(c,b,a) -> ~(c=d))", 18: "Zw(c,b,a) & Zw(d,a,b) -> ~(c=d)",
     20: "Zw(a,b,c) & Zw(b,a,d) -> ~(a=b) & ~(a=c) & ~(b=c) & ~(a=d) & ~(b=d) & ~(c=d)", 22: "Zw(a,b,c) -> ~Zw(b,a,c)"}
def theorem():
    a = entails(OLD, TH) is True; b = entails(NEW, TH) is True; c = entails(ax("A", "C", "D", "9"), TH) is True
    need = [k for k in ("A", "C", "D", "9") if entails(ax(*[x for x in "ABCD9" if x != k]), TH) is not True]
    return a and b and c, f"entailed by either system; (B) not needed; indispensable: {' '.join(need)}"
add(56, "r01.1", "provable", "The theorem is provable from the axioms of page 55", TH + " from (A)-(9), equality", theorem, "stated again as p. 57 r04.1; complete decision by Herbrand's theorem")
def is_ren(schema, m, f): return ren(schema, m) == P(f), "instance " + ", ".join(f"{a}:={b}" for a, b in m.items())
add(56, "r02.1", "step", "Symmetry of betweenness for the first premiss: axiom (A) itself", r[2], lambda: (P(r[2]) == P(AX["A"]), "sign for sign (A)"))
add(56, "r03.1", "step", "(A) with other letters", r[3], lambda: is_ren(AX["A"], {"a": "b", "b": "a", "c": "d"}, r[3]))
add(56, "r05.2, r07.1", "step", "If r05 is derivable, r07 is obtained (with r02 and r03)", "r02, r03, r05 give r07 by propositional logic",
    lambda: (pfollows([r[2], r[3], r[5]], r[7]), "propositional consequence"))
add(56, "r10.1", "step", "Equality axiom for the first place of Zw", r[10] + " from 55.r14", lambda: is_ren(EQ[2], dict(a="c", b="d", c="b", d="a"), r[10]))
add(56, "r12.1", "step", "(C') with other letters", r[12] + " from 55.r22", lambda: is_ren(AX["C'"], dict(a="d", b="b", c="a"), r[12]))
add(56, "r13.1", "step", "r10 with the premisses drawn together", "r10 gives r13", lambda: (pfollows([r[10]], r[13]), "propositional consequence"))
add(56, "r14-r15", "step", "Under the inference stroke: r15 from r12 and r13", "r13, r12 give r15; neither alone does",
    lambda: (pfollows([r[13], r[12]], r[15]) and not pfollows([r[13]], r[15]) and not pfollows([r[12]], r[15]), "chain inference, both premisses used"))
add(56, "r16.1", "step", "Contraposition of r15", "r15 and r16 equivalent", lambda: (pfollows([r[15]], r[16]) and pfollows([r[16]], r[15]), "equivalent"))
add(56, "r17.1", "step", "The disjunction written as implication", "r16 and r17 equivalent", lambda: (pfollows([r[16]], r[17]) and pfollows([r[17]], r[16]), "equivalent"))
add(56, "r18.1", "step", "Premisses drawn together: this is r05, whose derivation was wanted", "r17 and r18 equivalent, r18 = r05 sign for sign",
    lambda: (pfollows([r[17]], r[18]) and pfollows([r[18]], r[17]) and P(r[18]) == P(r[5]), "equivalent; identical with r05"))
D2 = "Zw(b,a,d) -> ~(b=a) & ~(a=d) & ~(d=b)"
add(56, "r20-r21", "step", "The two premisses give all six inequalities", "(D), (D) with a:=b,b:=a,c:=d, r07 and symmetry of = give r20-r21; without r07 c≠d is missing",
    lambda: (pfollows([AX["D"], D2, r[7], "a=b->b=a", "a=c->c=a", "b=d->d=b"], r[20]) and P(D2) == ren(AX["D"], dict(a="b", b="a", c="d"))
             and not pfollows([AX["D"], D2, "a=b->b=a", "a=c->c=a", "b=d->d=b"], r[20]), "consequence; r07 is used for c≠d only"), "(D) is not named on the page")
I1 = "~(a=b) & ~(a=c) & ~(b=c) & ~(a=d) & ~(b=d) & ~(c=d) & Zw(b,a,d) -> (Zw(b,a,c) | Zw(c,a,d))"
NINE = AX["9"]
def perms():
    ok = []
    for p in itertools.permutations("abcd"):
        if as_set(ren(NINE, dict(zip("abcd", p)))) == as_set(I1): ok.append("".join(p))
    return ok
def ex19():
    one = as_set(ren(NINE, dict(c="d", d="c"))) == as_set(I1)
    inst = ren(NINE, dict(c="d", d="c"))
    helps = entails(ax("A", "B", "C", "D"), TH, extra=[inst]) is True
    twin = entails(ax("A", "B", "C", "D"), "Zw(a,b,c) & Zw(b,a,d) -> Zw(d,b,c)", extra=[NINE]) is True
    return one, f"exchange of c, d alone does not give p. 57 r01-r02 and that instance does not yield the theorem ({helps}); of 24 renamings only abcd -> {','.join(perms())} does; (9) without any exchange gives Zw(d,b,c) instead ({twin})"
add(56, "r19.4-r19.11", "step", "The formula used next is got from (9) by exchanging c and d", "(9) with c and d exchanged = p. 57 r01-r02 (order of conjuncts and importation free)", ex19,
    "slip or abbreviation: he names one of the two exchanges; a and b are exchanged as well. The one word Vertauschung and the letters c, d are plain in the ink; nothing about a, b is written",
    "r19.7-r19.9: c und d → a und b sowie c und d", "not shown, 95", "fails on the paper")
def nine_vs():
    a = as_set(ren(NINE, dict(a="b", b="a", c="d", d="c"))) == as_set(I1)
    b = any(as_set(ren(AX["9'"], dict(zip("abcd", p)))) == as_set(I1) for p in itertools.permutations("abcd"))
    s = conj(ren(AX["9'"], dict(a="b", b="a", c="d", d="c"))[1]); hasab = any(set(x[1][1:]) == {"a", "b"} for x in s)
    return a and not b and not hasab, "the used formula is an instance of (9), of no renaming of (9'), whose premisses lack a≠b"
add(56, "r19.11", "reading", "First reader: (9), not (9')", "p. 57 r01-r02 (all six inequalities, beginning with a≠b) is a renaming of (9), not of (9')", nine_vs,
    "first: the calculation supports (9); the proof would also go through with (9'), so the theorem alone does not force it. Ink checked: the stroke after 9 is a full-height closing bracket, not the short raised prime of p. 55 r25", earlier="required")
def chain22():
    s = [AX["A"], ren(AX["C'"], dict(a="c", c="a")), ren(AX["A"], dict(a="b", b="a"))]
    return pfollows(s, r[22]) and pfollows(s[1:], r[22]) is False, "follows from (A), (C') with c,b,a, (A) with b,a,c"
add(56, "r22.1, r24", "step", "By chain inference: if b is between a and c, then a is not between b and c", "(A); (C') with a:=c, c:=a; (A) with a:=b, b:=a give r22", chain22, "three links; the page names only the rule")
add(56, "r22.1", "reading", "First reader: one bar over Zw(b,a,c), the wavy line above is only a separator", "with one bar true and entailed; with two bars false",
    lambda: (entails(OLD, r[22]) is True and entails(OLD, "Zw(a,b,c) -> ~(~Zw(b,a,c))") is not True and not on_line("Zw(a,b,c) -> ~(~Zw(b,a,c))"), "one bar entailed, two bars refuted on a line of three points"),
    "first: the standing reading is the one required", earlier="required")
add(56, "r09.1", "reading", "First reader: struck beginning of r10", "a struck formula, broken off after the arrow", None,
    "first: no claim depends on it; its middle term is the one of r10", status="not checkable", earlier="allowed")
add(56, "r23.1", "reading", "First reader: struck beginning of p. 57 r01-r02", "a struck formula, broken off in the conclusion", None,
    "first: no claim depends on it; its letters agree with p. 57 r01-r02", status="not checkable", earlier="allowed")

# ---------------------------------------------------------------- page 57
I3 = "~(a=b) & ~(a=c) & ~(b=c) & ~(a=d) & ~(b=d) & ~(c=d) & Zw(b,a,d) & ~Zw(b,a,c) -> Zw(c,a,d)"
def inst():
    s = ren(NINE, dict(a="b", b="a", c="d", d="c"))
    return as_set(s) == as_set(I1) and set(as_set(I1)[0]) - {P("Zw(b,a,d)")} == set(as_set("Zw(a,b,c) -> (" + r[20].split("->")[1] + "-> Zw(a,a,a))")[0]) - {P("Zw(a,b,c)")}, "(9) with a:=b, b:=a, c:=d, d:=c; its six inequalities are those of p. 56 r20-r21"
add(57, "r01-r02", "step", "Axiom (9), renamed, with the premisses drawn together", I1, inst, "the points stand for the five other inequalities of p. 56 r20-r21")
add(57, "r03", "step", "One term of the disjunction goes over, negated, to the premisses", "r01-r02 and r03 equivalent", lambda: (pfollows([I1], I3) and pfollows([I3], I1), "equivalent"))
def syll():
    p = [r[20], r[22], I3]
    return pfollows(p, TH) and not any(pfollows([x for x in p if x is not y], TH) for y in p), "consequence of the three, of no two of them"
add(57, "r04-r05", "step", "By the syllogism the theorem follows", "56.r20-r21, 56.r22, 57.r03 give r04 by propositional logic", syll, "several lower sentences are cut into one upper sentence at once; end of the proof")
import re as _re
def whole(page):
    t = open(os.path.join(ROOT, "whole.md"), encoding="utf8").read(); m = _re.search(rf"^## Page {page}\n(.*?)(?=^## Page |\Z)", t, _re.S | _re.M)
    return m.group(1) if m else ""
add(57, "r11.7", "other", "The distinction of A, A( ), A( , ) is to be found on page 52", "page 52 of whole.md has the three variables side by side",
    lambda: ("$A( )$" in whole(52) and "$A( , )$" in whole(52), "both signs stand on page 52"))
SCH = "a=b -> (A(a) -> A(b))"
add(57, "r13-r14", "axiom", "a=a and a=b→(A(a)→A(b)) are valid for equality", "both under every one-place A and = as identity",
    lambda: (valid("a=a", 3) and valid(SCH, 3), "no countermodel up to 3; two individuals occur, so 2 elements already decide it"))
add(57, "r16.1", "reading", "What is put for A(r) in the first substitution", "the sign string before the colon is a formula A(r)",
    lambda: (_ok("A)r)"), "A)r) is no formula; A(r) is") , "first: slip of the typed text, not of the pen; the bracket before r opens to the right in the ink, like those of r18 and r20",
    "r16.1: A)r) : r = c → A(r) : r = c", "shown, 99", "holds with a change the ink shows", "required")
def _ok(s):
    try: parse(s); return True
    except ValueError: return False
for pl, g, t, w in (("r16-r17", "r=c", EQ[1], "55.r13"), ("r18-r19", "Zw(r,c,d)", EQ[2], "55.r14"), ("r20-r21", "Zw(c,r,d)", EQ[3], "55.r15")):
    add(57, pl, "step", f"Putting the formula {g} for A(r) gives the special equality axiom", f"r14 with A(r) := {g} is {t}",
        lambda g=g, t=t: (putpred(SCH, "A", "r", g) == P(t), "sign for sign"), f"the result is the axiom of {w} letter for letter" + ("; computed with A(r) read as in the line before" if pl == "r16-r17" else ""))
add(57, "r12-r14", "other", "The two axioms make the special ones superfluous", "the three results of r17, r19, r21 with a=a are all the equality axioms of p. 55 r12-r15",
    lambda: ({show(putpred(SCH, "A", "r", g)) for g in ("r=c", "Zw(r,c,d)", "Zw(c,r,d)")} | {"a = a"} == {show(e) for e in EQ}, "the same four formulas"), "this is the gain announced in r12")

# ---------------------------------------------------------------- page 58
def preserved(s, n=3):
    """preserved under subdomains?  what a formula with free variables only says of a domain is"""
    f = P(s); 
    for k in range(1, n + 1):
        for bits in itertools.product((0, 1), repeat=k):
            for b in (False, True):
                ext = {i for i in range(k) if bits[i]}; I = {"A": {(i,) for i in ext}, "B": b}
                if not holds(f, range(k), I, {}): continue
                for q in range(1, k):
                    for d in itertools.combinations(range(k), q):
                        if not holds(f, list(d), {"A": {(i,) for i in ext if i in d}, "B": b}, {}): return False
    return True
PART, ALL, ANTE, NEG = "ex x. A(x)", "all x. A(x)", "(all x. A(x)) -> B", "~(all x. A(x))"
def missing(l): 
    bad = [x for x in l if preserved(x)]
    return not bad, "none of them is expressible with free variables" if not bad else "already expressible: " + "; ".join(bad)
add(58, "r02-r03", "reading", "With free variables only we still lack the particular judgment, the universal judgment … antecedent, and the … universal judgment", "as transcribed: ∃xA(x), ∀xA(x), ∀xA(x) are none of them expressible by a formula with free variables (test: truth is not kept in subdomains)",
    lambda: missing([PART, ALL, ALL]), "first: the universal judgment itself is expressed by A(a), as r07-r08 presuppose. The program tried im and negierte singly and together: only both together pass (next line). Ink: two outlines between Urteil and Vorderglied and between das and allgemeine have no word in the transcription; the first equals the cuttings of im (um is alike but gives no sense), the second begins as Negation and ends as definierte",
    "r03: insert im before Vorderglied, negierte before the second allgemeine", "shown, 88", "holds with a change the ink shows", "required")
add(58, "r02-r03", "reading", "The same sentence with the two words of the ink", "∃xA(x); ∀xA(x) → B; ¬∀xA(x) are none of them expressible; with only one of the two words the sentence still fails",
    lambda: (missing([PART, ANTE, NEG])[0] and not missing([PART, ANTE, ALL])[0] and not missing([PART, ALL, NEG])[0], "all three inexpressible; either word alone is not enough"),
    "first: as proposed there. Formulas with free variables stay true in subdomains, each of the three can become false (refuted within 2 elements)", status="holds with a change the ink shows", earlier="required")
add(58, "r04-r06", "equivalence", "A(a)→B, a not in B, says: if for any one a A(a), then B", "∀x(A(x)→B) equivalent to ∃xA(x)→B and not to ∀xA(x)→B",
    lambda: (eqv("all x. (A(x) -> B)", "(ex x. A(x)) -> B", 2) and not eqv("all x. (A(x) -> B)", ANTE, 2), "equivalent to the first, not to the second"), MON + "; irgend ein has the sense of the existence sign here")
add(58, "r05", "equivalence", "The condition that a does not occur in B is needed", "for B(a) the equivalence with ∃xA(x)→B(a) fails",
    lambda: (valid_upto("(all x. (A(x) -> B(x))) -> ((ex x. A(x)) -> B(a))", 2) is not None, "countermodel with two elements"), "why r07 is set beside r04")
add(58, "r07-r09", "equivalence", "A(a)→B(a) says: if A(a) for an a, then for the same a also B(a)", "∀x(A(x)→B(x)) is not equivalent to ∃xA(x)→∃xB(x) nor to ∀xA(x)→∀xB(x), nor to ∃xA(x)→∀xB(x)",
    lambda: (not any(eqv("all x. (A(x) -> B(x))", y, 2) for y in ("(ex x. A(x)) -> (ex x. B(x))", "(all x. A(x)) -> (all x. B(x))", "(ex x. A(x)) -> (all x. B(x))")), "three countermodels with two elements"), "so the inserted, underlined words for the same are essential")
add(58, "r08.5", "reading", "First reader: brackets round a omitted by him", "Aa read as A(a) or as a name of its own", None, "first: a way of writing; the program has no notion of it. The sentence of r08 needs the same formula as r07", status="not checkable", earlier="allowed")
add(58, "r10", "equivalence", "The barred A(a) says: for no a is A(a)", "∀x¬A(x) equivalent to ¬∃xA(x), not to ¬∀xA(x)",
    lambda: (eqv("all x. (~A(x))", "~(ex x. A(x))", 2) and not eqv("all x. (~A(x))", NEG, 2), "equivalent to the first, not to the second"), MON + "; this is why the negated universal judgment is missing")
def fuersich():
    a = valid("(all y. A(y)) <-> (all x. A(x))", 2); b = valid_upto("A(a) -> (all x. A(x))", 2) is not None
    c = valid_upto("(all y. (A(y) -> B)) <-> ((all x. A(x)) -> B)", 2) is not None; return a and b and c, "alone: true in the same domains; inside an implication not interchangeable"
add(58, "r14, r17-r18", "step", "A(a) may be replaced by (x)A(x) and conversely when it stands by itself", "A(a) holds for every a iff (x)A(x) holds; but A(a)→(x)A(x) and the exchange inside A(a)→B are refuted",
    fuersich, MON + "; the proviso is necessary")
add(58, "r20-r21", "step", "From A(a)→B(a) one derives (x)A(x)→(x)B(x)", "∀x(A(x)→B(x)) implies ∀xA(x)→∀xB(x); not conversely",
    lambda: (valid("(all x. (A(x) -> B(x))) -> ((all x. A(x)) -> (all x. B(x)))", 4) and valid_upto("((all x. A(x)) -> (all x. B(x))) -> (all x. (A(x) -> B(x)))", 2) is not None, "valid; converse refuted with two elements"), MON)
def deriv():
    s0 = "A(a) -> B(a)"; s1 = "(all x. A(x)) -> A(a)"; s2 = "(all x. A(x)) -> B(a)"; s3 = "(all x. A(x)) -> (all x. B(x))"
    return pfollows([s1, s0], s2) and "a" not in free("all x. A(x)") and P(s3) == ("imp", P(s2)[1], ("all", "x", ren(P(s2)[2], {"a": "x"}))), "axiom r23, chain with r20, schema r24/r25; a not in (x)A(x)"
add(58, "r21, r23-r25", "step", "The derivation of r21 with what stands below it", "r23, r20 give (x)A(x)→B(a); schema r24/r25 gives r21", deriv, "the page gives no steps; reconstruction")
add(58, "r22.4", "provable", "A&B→A is the propositional formula taken as model", "tautology", lambda: (taut("A & B -> A"), "tautology"))
def ana():
    ok = all(taut(" & ".join(f"A{i}" for i in range(1, n + 1)) + f" -> A{j}") for n in range(2, 6) for j in range(1, n + 1))
    return ok and valid("(all x. A(x)) -> A(a)", 2), "valid; for 2 to 5 individuals it is A1&…&An→Aj"
add(58, "r23.1", "axiom", "(x)A(x)→A(a), in analogy to r22", "valid in all domains; in a domain of n things the conjunction A1&…&An implies each member", ana, MON)
def schema():
    good = valid("(all y. (A -> B(y))) -> (A -> (all x. B(x)))", 2); bad = valid_upto("(all y. (A(y) -> B(y))) -> (all y. (A(y) -> (all x. B(x))))", 2)
    return good and bad is not None, "leads from valid to valid if a is not in A; countermodel with 2 elements otherwise"
add(58, "r24.1-r25.3", "step", "From A→B(a) to A→(x)B(x)", "∀y(A→B(y)) implies A→∀xB(x)", schema, MON + "; the condition on a does not stand on this page. For B(a) with x bound inside or a left over see pp. 60, 63 (not checked)")
U1, U2, U3, U4 = "U -> (V -> B(a))", "U & V -> B(a)", "U & V -> (all x. B(x))", "U -> (V -> (all x. B(x)))"
add(58, "r24.5-r25.9", "step", "The two premisses are drawn together", "U→V→B(a), arrows grouped to the right, equivalent to U&V→B(a)", lambda: (pfollows([U1], U2) and pfollows([U2], U1), "equivalent"), "without brackets on the paper; see the reading line")
add(58, "r25.5-r26.1", "step", "The schema applied with U&V for A", "∀y(U&V→B(y)) implies U&V→∀xB(x)", lambda: (valid("(all y. (U & V -> B(y))) -> (U & V -> (all x. B(x)))", 2), "valid"), MON)
add(58, "r26.1-r27.1", "step", "The premisses are separated again", "r26 and r27 equivalent", lambda: (pfollows([U3], U4) and pfollows([U4], U3), "equivalent"))
def brack():
    l = "(U -> V) -> B(a)"
    return pfollows([U1], U2) and pfollows([U2], U1) and pfollows([l], U2) and not pfollows([U2], l) and pfollows([l], U1) and not pfollows([U1], l), "to the right: equivalent to r25; to the left: implies r25 (and the right grouping), the way back fails"
add(58, "r24.5-r24.9", "reading", "First reader: brackets omitted, meant is U→(V→B(a))", "compare U→(V→B(a)) and (U→V)→B(a) with r25 and r27", brack,
    "first: the downward step r24 to r25 is correct under either grouping, so the calculation alone does not force the bracket; r27, which has it, and the equivalence speak for the grouping to the right", earlier="allowed")
add(58, "r06.3", "reading", "First reader: irgend (kept), not jedes", "∀x(A(x)→B) is ∃xA(x)→B (irgend ein); with every a it would be ∀xA(x)→B",
    lambda: (eqv("all x. (A(x) -> B)", "(ex x. A(x)) -> B", 2) and not eqv("all x. (A(x) -> B)", ANTE, 2), "irgend passes, jedes fails"), "first: the calculation supports the reading irgend", earlier="required")
add(58, "r18.1-r19.1", "other", "On page 59 there are collisions of bound variables", "page 59 of whole.md has the double sum with the same letter twice",
    lambda: (r"\sum_{n} \sum_{n}" in whole(59) and "(x)(x)" in whole(59), "double sum and double all-sign with one letter stand there"), "first: supports S. 59 as the reference; the row itself has no such token", earlier="allowed")
