"""Every claim of pages 119-122: C(page, place, kind, assertion, claim-as-computed, test, repair, ink, status, earlier, note).
test() returns (bool, what was computed)."""
from so import *
import itertools
L = []
def C(*a): L.append(a)
H, INK, PAP, OP, NC = "holds as read", "holds with a change the ink shows", "fails on the paper", "open", "not checkable"
def valid(s, n):
    def t():
        c = counter(s, n); return (c is None, f"no countermodel up to {n}" if c is None else f"countermodel with {c[0]}: {c[1]}")
    return t
def unsat(s, n):
    def t():
        m = model(s, n); return (m is None, f"no model with 1 to {n} things" if m is None else f"model with {m[0]}: {m[1]}")
    return t
def spec(s, n, want):
    def t():
        r = spectrum(s, n); return (r == want, "satisfiable with 1.." + str(n) + " things: " + " ".join("yes" if x else "no" for x in r))
    return t
def both(*ts):
    def t():
        r = [x() for x in ts]; return all(x[0] for x in r), "; ".join(x[1] for x in r)
    return t
def syn(b, txt): return lambda: (bool(b()), txt)
def br(tex):
    def t():
        b = brackets(tex); return b == "", b or "all brackets match"
    return t
NCK = None
def counts(s):
    "how many two-place Y satisfy s, in domains of 1 to 4 things"
    g = fn(s)[2]; return [sum(g(range(n), rels(n), Y) for Y in rels(n)[2]) for n in range(1, 5)]
P = parse
# ------------------------------------------------------------------ page 119
XX, XY = "all X. X", "all X. all Y. (X & Y)"
AX, EXX = "all X. all x. X(x)", "all X. ex x. X(x)"
C(119, "r01 (left column, struck, no token)", "provable", "first line of the derivation, struck by him: a sentence implies its conjunction with any other", "A -> A & B", syn(lambda: taut("A -> A & B"), "truth table: false for A true, B false"), "-", "-", PAP, "-", "he struck it himself; it is the deduction-equality misput as an implication, r02-r06 do it with the bound variable")
C(119, "r03.1", "axiom", "the conjunction of all sentences implies A (rule of p. 114 in the form (X)F(X) -> F(A))", f"({XX}) -> A", both(syn(lambda: put(P("X"), "X", (), P("A")) == P("A"), "instance of the scheme"), valid(f"({XX}) -> A", 3)), "-", "-", H, "-", "-")
C(119, "r05.2", "step", "from r03 by substituting A&B for A", f"subst(({XX}) -> A; A := A & B) = ({XX}) -> A & B", syn(lambda: put(P(f"({XX}) -> A"), "A", (), P("A & B")) == P(f"({XX}) -> A & B"), "substitution gives exactly the row"), "-", "-", H, "-", "-")
C(119, "r06.1", "step", "from r05 by binding A and B", f"bind(({XX}) -> A & B) = ({XX}) -> {XY}", syn(lambda: bind(f"({XX}) -> A & B", f"({XX}) -> {XY}", [("A", "X"), ("B", "Y")]), "binding rule gives exactly the row; A, B not free in the antecedent"), "-", "-", H, "-", "the rule used twice, one line written")
C(119, "r07.1", "axiom", "the second conjunction of all pairs implies A&B", f"({XY}) -> A & B", valid(f"({XY}) -> A & B", 3), "-", "-", H, "-", "exact: sentences have two values")
C(119, "r08.1", "axiom", "A&B implies A", "A & B -> A", syn(lambda: taut("A & B -> A"), "truth table"), "-", "-", H, "-", "-")
C(119, "r09.1", "step", "as transcribed: the negation of (X)(Y)(X&Y) -> A, concluded from r07 and r08", f"~(({XY}) -> A)", valid(f"~(({XY}) -> A)", 1), r"r09.1: bar over the whole formula -> no bar (the stroke is the inference line under r07 and r08)", "shown 98", INK, "-", "the negated formula is a contradiction, since the formula itself is valid; without the bar see the next line; a new repair, not in first/")
C(119, "r09.1", "step", "repaired: chain inference from r07 and r08", f"chain({XY} -> A & B, A & B -> A) = ({XY}) -> A", both(syn(lambda: chain(f"({XY}) -> A & B", "A & B -> A", f"({XY}) -> A"), "chain inference gives exactly the row"), valid(f"({XY}) -> A", 2)), "r09.1: bar removed", "shown 98", INK, "-", "-")
C(119, "r10.1", "step", "from r09 by binding A", f"bind(({XY}) -> A) = ({XY}) -> ({XX})", syn(lambda: bind(f"({XY}) -> A", f"({XY}) -> {XX}", [("A", "X")]), "binding rule gives exactly the row"), "-", "-", H, "-", "antecedent of r09 understood, as he writes it")
C(119, "r03-r10 (left column)", "equivalence", "deduction-equality of A and A&B as an equivalence (p. 118)", f"({XX}) <-> ({XY})", valid(f"({XX}) <-> ({XY})", 2), "-", "-", H, "-", "exact (both sides false)")
C(119, "r01-r04", "equivalence", "deduction-equality of A(a) and (x)A(x) becomes a trivial equivalence", f"closure of A(a) = closure of (x)A(x) = {AX}", both(syn(lambda: parse(AX) == ("all", "X", ("all", "x", ren(P("A(a)"), {"A": "X", "a": "x"}))), "both closures are the same formula"), valid(f"({AX}) <-> ({AX})", 3)), "-", "-", H, "-", "-")
C(119, "r05-r07.2", "equivalence", "(x)A(x) and (Ex)A(x) are deduction-equal, as an equivalence", f"({AX}) <-> ({EXX})", valid(f"({AX}) <-> ({EXX})", 4), "-", "-", H, "-", "both sides are false in every domain")
C(119, "r05-r08", "step", "the half he does not write: (x) implies (Ex) under the bound X", "(all X. all x. X(x)) -> (all X. ex x. X(x))", valid(f"({AX}) -> ({EXX})", 4), "-", "-", H, "-", "needs a non-empty domain only")
C(119, "r08.6", "provable", "the formula to be derived", f"({EXX}) -> ({AX})", valid(f"({EXX}) -> ({AX})", 4), "-", "-", H, "-", "-")
C(119, "r10.2", "axiom", "instance: the antecedent implies (Ex)A(x)", f"({EXX}) -> ex x. A(x)", valid(f"({EXX}) -> ex x. A(x)", 4), "-", "-", H, "-", "-")
FV, FA = "(ex x. (A(x) | ~A(x)))", "(ex x. (A(x) & ~A(x)))"
r10 = f"({EXX}) -> ex x. A(x)"
C(119, "r11.1", "step", "from r10 by substitution, as transcribed (with v)", f"subst(r10; A(c) := A(c) | ~A(c)) = ({EXX}) -> {FV}", syn(lambda: put(P(r10), "A", ("c",), P("A(c) | ~A(c)")) == P(f"({EXX}) -> {FV}"), "an instance, but with a provable consequent, useless for r15"), "-", "-", H, "-", "alone the row passes with either sign; only the chain with r14 decides, see the lines on r14 and r15")
C(119, "r11.1", "reading", "proposal: & for v", f"subst(r10; A(c) := A(c) & ~A(c)) = ({EXX}) -> {FA}; chain with r14 repaired", both(syn(lambda: put(P(r10), "A", ("c",), P("A(c) & ~A(c)")) == P(f"({EXX}) -> {FA}"), "an instance of r10"), syn(lambda: chain(f"({EXX}) -> {FA}", f"{FA} -> {AX}", f"({EXX}) -> {AX}") and not chain(f"({EXX}) -> {FV}", f"{FA} -> {AX}", f"({EXX}) -> {AX}"), "chain to r15 goes through with &, not with v")), r"r11.1: \lor -> \&", "shown 97", INK, "required", "first and asked (both readers &); required through r14 and r15")
C(119, "r12.1", "reading", "the struck false start as the first reader reads it: the provable disjunction before an arrow (completed with r13's second member)", f"(all x. (~A(x) | A(x))) -> ({AX})", valid(f"(all x. (~A(x) | A(x))) -> ({AX})", 2), r"r12: \to -> \lor, which is what r13 has", "the arrow is there and is struck", PAP, "allowed", "first; not valid, which is why he struck it and wrote r13 with v")
C(119, "r13.1", "provable", "a provable disjunction with an arbitrary second member", f"(all x. (~A(x) | A(x))) | ({AX})", valid(f"(all x. (~A(x) | A(x))) | ({AX})", 4), "-", "-", H, "-", "-")
C(119, "r14.2", "step", "r13 rewritten as an implication, as transcribed (with v)", f"{FV} -> ({AX})", valid(f"{FV} -> ({AX})", 2), r"r14.2: \lor -> \&", "shown 97", INK, "-", "a provable antecedent and a refutable consequent; it would make the calculus inconsistent")
def r14search():
    ok = [f"{b1}A {op} {b2}A" for op in ("&", "|", "->") for b1 in ("", "~") for b2 in ("", "~") if counter(f"((all x. (~A(x) | A(x))) | ({AX})) <-> ((ex x. ({b1}A(x) {op} {b2}A(x))) -> ({AX}))", 2) is None]
    return "A & ~A" in ok and all("&" in x for x in ok), "candidates equivalent to r13: " + ", ".join(ok)
C(119, "r14.2", "reading", "proposal: & for v", f"r13 <-> ({FA} -> ({AX})), all connectives and bars tried", both(valid(f"{FA} -> ({AX})", 4), r14search), r"r14.2: \lor -> \&", "shown 97", INK, "required", "first and asked (both readers &); only the contradictory conjunction rewrites r13")
C(119, "r15.7", "step", "chain inference from r11 and r14, as transcribed: the premises must both hold", f"({EXX}) -> {FV}, {FV} -> ({AX}) / ({EXX}) -> ({AX})", both(syn(lambda: chain(f"({EXX}) -> {FV}", f"{FV} -> {AX}", f"({EXX}) -> {AX}"), "form of the chain correct"), valid(f"{FV} -> ({AX})", 2)), r"r11.1, r14.2: \lor -> \&", "shown 97", INK, "-", "the form is right with either sign; the second premise is false with v")
C(119, "r15.7", "step", "the same chain with & in both rows", f"({EXX}) -> {FA}, {FA} -> ({AX}) / ({EXX}) -> ({AX})", both(syn(lambda: chain(f"({EXX}) -> {FA}", f"{FA} -> {AX}", f"({EXX}) -> {AX}"), "form correct"), valid(f"({EXX}) -> {FA}", 3), valid(f"{FA} -> ({AX})", 3)), "-", "shown 97", INK, "-", "-")
def schema(neg):
    def t():
        n = 0
        for vals in itertools.product((0, 1), repeat=4):
            rows = [r for r, v in zip(("(X & Y)", "(X & ~Y)", "(~X & Y)", "(~X & ~Y)"), vals) if v]
            f = " | ".join(rows) or "(X & ~X)"
            n += 1
            if counter(neg.replace("F", f"({f})"), 1): return False, f"fails for {f}"
        for f in ("all x. (X(x) -> Y(x))", "ex x. (X(x) & ~Y(x))", "all x. ex y. (X(x) <-> ~Y(y))", "(ex x. X(x)) -> all x. Y(x)", "all x. all y. (X(x) | Y(y) | x = y)", "ex x. all y. (X(y) -> Y(x))"):
            n += 1
            if counter(neg.replace("F", f"({f})"), 3): return False, f"fails for {f}"
        return True, f"holds for {n} choices of the schematic formula (16 truth functions exactly, 6 with quantifiers up to 3 things)"
    return t
C(119, "r19.1", "equivalence", "negation of the universal closure is the existential closure of the negation", "~(all X. all Y. F) <-> ex X. ex Y. ~F, F(X,Y) a scheme", schema("~(all X. all Y. F) <-> ex X. ex Y. ~F"), "-", "-", H, "allowed", "first (kept ~ above a struck arrow): the arrow would pass too; the scheme itself is general logic, 22 instances are evidence")
C(119, "r20.1", "equivalence", "negation of the existential closure is the universal closure of the negation", "~(ex X. ex Y. F) <-> all X. all Y. ~F", schema("~(ex X. ex Y. F) <-> all X. all Y. ~F"), "-", "-", H, "-", "as r19")
C(119, "r21-r22", "other", "these relations cannot be one general formula, only a scheme, from case to case", "-", NCK, "-", "-", NC, "-", "a statement about the means of expression (no variables for functions of predicates)")
# ------------------------------------------------------------------ page 120
u = lambda a: f"(all X. ex Y. all x. (~X(x) | ~Y(x))) & (X({a}) | Y({a}))"
C(120, "r03.1", "provable", "example of a formula with mixed second-stage prefix, brackets exactly as transcribed", "(all X. ex Y. all x. (~X(x) | ~Y(x))) & (X(a) | Y(a))", valid(u("a"), 2), r"r03.1: X(a) \o9r Y(a) -> X(x) \lor Y(x), and the whole in one more pair of brackets", "shown 97", INK, "-", "the page says only that this is the kind of formula one asks about; as transcribed X, Y are not bound in the second member and the prefix has nothing to do there")
C(120, "r03.1", "reading", "variant: outer brackets supplied, a kept", "all X. ex Y. all x. ((~X(x) | ~Y(x)) & (X(a) | Y(a)))", valid("all X. ex Y. all x. ((~X(x) | ~Y(x)) & (X(a) | Y(a)))", 4), "-", "not shown", INK, "allowed", "first, variant of mine: calculation forces the brackets, not the letter; that the letter is x is the ink's evidence alone; status is that of the row, see the next line")
CO = "all X. ex Y. all x. ((~X(x) | ~Y(x)) & (X(x) | Y(x)))"
C(120, "r03.1", "reading", "proposal of the first reader and of the second asked reader: every predicate has a complement", CO, both(valid(CO, 4), br(r"(X)(EY)(x)((\overline{X(x)} \lor \overline{Y(x)}) \,\&\,(X(x) \lor Y(x)))")), r"r03.1: as proposed", "shown 97", INK, "required", "first and asked (second reader); provable with the negation of X for Y")
C(120, "r03.1", "reading", "proposal of the first asked reader: the same without the second opening bracket", r"brackets of (X)(EY)(x)(\overline{X(x)} \lor \overline{Y(x)}) \& (X(x) \lor Y(x)))", br(r"(X)(EY)(x)(\overline{X(x)} \lor \overline{Y(x)}) \,\&\,(X(x) \lor Y(x)))"), "a second opening bracket after (x)", "shown 88", INK, "contradicted", "asked (first reader); the ink has a doubled opening stroke before the barred X")
C(120, "r04-r08", "other", "question: is a first-stage formula provable on the second stage provable on the first", "-", NCK, "-", "-", NC, "-", "a question about derivability; answered yes by the completeness theorem and soundness, not by a finite calculation")
IR, TR, SE = "(all x. ~Y(x,x))", "(all x. all y. all z. (Y(x,y) & Y(y,z) -> Y(x,z)))", "(all x. ex y. Y(x,y))"
D1 = f"ex Y. ({IR} & {TR} & {SE})"
NP = "(ex x. all y. ~Y(y,x))"
W = "(all x. all y. all u. all v. (Y(x,u) & Y(y,u) & Y(v,x) -> Y(v,y)))"
D2 = f"ex Y. ({NP} & {W} & {SE})"; D2T = f"ex Y. ({NP} & {TR} & {SE})"
C(120, "r10-r12", "domain", "definition of infinity: no finite domain satisfies it", D1, unsat(D1, 4), "-", "-", H, "-", "for all finite domains by the usual argument")
def nat(rel, clauses):
    N = range(12); S = range(14)
    d = dict(ir=all(not rel(x, x) for x in N), tr=all(not (rel(x, y) and rel(y, z)) or rel(x, z) for x in N for y in N for z in N),
             se=all(any(rel(x, y) for y in S) for x in N), np=any(all(not rel(y, x) for y in N) for x in N),
             w=all(not (rel(x, a) and rel(y, a) and rel(v, x)) or rel(v, y) for x in N for y in N for a in S for v in N))
    return all(d[c] for c in clauses), "clauses hold on the numbers below 12 (window; the general proof is trivial)"
C(120, "r10-r12", "domain", "the definition is satisfied by an infinite domain (numbers with <)", "clauses for Y(x,y) := x < y", lambda: nat(lambda x, y: x < y, ("ir", "tr", "se")), "-", "-", H, "-", "-")
b10 = r"(EY)[(x)\,\overline{Y(x,x)} \,\&\,(x)(y)(z)(Y(x,y)\,\&\,Y(y,z) \seq Y(x,z))"
C(120, "r10-r12", "other", "brackets of the formula as transcribed", "brackets(r10 + r12)", br(b10 + r"\&\,(x)(Ey)Y(x,y))]"), r"r12.1: Y(x,y))] -> Y(x,y)]", "shown 95", INK, "-", "r11 only repeats the end of r10")
C(120, "r12.1", "reading", "proposal: one round bracket less", "brackets(r10 + r12 as proposed)", br(b10 + r"\&\,(x)(Ey)Y(x,y)]"), "r12.1: as proposed", "shown 95", INK, "required", "first")
C(120, "r13-r15", "domain", "one-to-one mapping on a proper part, as transcribed with the transitivity clause: must exclude finite domains", D2T, unsat(D2T, 4), r"r14.1: (x)(y)(z)[Y(x,y)\&Y(y,z) \seq Y(x,z)] -> (x)(y)(u)(v)[Y(x,u)\&Y(y,u)\&Y(v,x) \seq Y(v,y)]", "shown 97", INK, "-", "satisfied by two things: Y(1,2), Y(2,2); no mapping is described either")
C(120, "r14.1", "reading", "proposal: one-to-one-ness without identity", D2, unsat(D2, 4), "r14.1: as proposed", "shown 97", INK, "required", "first and asked (both readers; they differ only in the arrow sign)")
ID1 = "(all x. all y. all u. (Y(x,u) & Y(y,u) -> x = y))"
C(120, "r13-r15", "equivalence", "the clause follows from one-to-one-ness proper, so every one-to-one mapping on a proper part satisfies the formula", f"{ID1} -> {W}", both(valid(f"{ID1} -> {W}", 3), lambda: nat(lambda x, y: y == x + 1, ("np", "w", "se"))), "-", "shown 97", INK, "-", "with the clause of the ink")
C(120, "r13-r15", "equivalence", "control: the clause alone is weaker than one-to-one-ness", f"{W} -> {ID1} is refutable", lambda: (lambda c: (c is not None, f"countermodel with {c[0]} things" if c else "none"))(counter(f"{W} -> {ID1}", 2)), "-", "-", H, "-", "control of mine; it agrees with the remark of p. 124 that the demand is weakened")
def br15(end): return br(r"(EY)\{(Ex)(y)\,\overline{Y(y,x)} \,\&\,(x)(y)(u)(v)[Y(x,u)\,\&\,Y(y,u) \&\,Y(v,x) \seq Y(v,y)] \&\,(x)(Ey)Y(x,y)" + end)
C(120, "r14-r15", "other", "brackets of the formula as transcribed", "brackets(r14 + r15)", br15(r")\}"), r"r15.1: Y(x,y))\} -> Y(x,y)\}", "shown 95", INK, "-", "-")
C(120, "r15.1", "reading", "proposal: end of the clause, then one closing curly bracket", "brackets(r14 as proposed + r15 as proposed)", br15(r"\}"), "r15.1: as proposed", "shown 95", INK, "required", "first and asked; that the arrow and Y(v,y) open the row is allowed, not required")
C(120, "r09-r15 (121 r02)", "equivalence", "question: are the two definitions of infinity equivalent (all domains)", f"({D1}) <-> ({D2})", NCK, "-", "-", NC, "-", "infinite domains, and one half needs dependent choice; in domains of 1 to 4 things both are false, so they agree there")
UE = "(all x. all y. all z. (Y(x,y) & Y(x,z) -> y = z)) & (all x. all y. all z. (Y(y,x) & Y(z,x) -> y = z))"
IND = lambda x: f"(all Z. (Z({x}) & (all u. all v. (Z(u) & Y(u,v) -> Z(v))) -> all w. Z(w)))"
C(120, "r16-r17", "domain", "countability, induction read as holding from some first thing not tied to the one of the second clause", f"ex Y. ({UE} & {NP} & {SE} & ex x. {IND('x')})", unsat(f"ex Y. ({UE} & {NP} & {SE} & ex x. {IND('x')})", 4), "-", "-", H, "-", "no finite model, as it should be")
C(120, "r16-r17", "equivalence", "the untied formula says the same as the tied one of p. 121", f"(all y. ~Y(y,a)) & {IND('b')} -> a = b", valid(f"(all y. ~Y(y,a)) & {IND('b')} -> a = b", 3), "-", "-", H, "-", "general proof: if a is not b, put for Z everything except a; so the abbreviation is no gap once some start is supplied; against lecture.md J 5 and first/")
C(120, "r16-r17", "domain", "the other way of taking the abbreviation: induction from every thing", f"{NP} & {SE} & all x. {IND('x')}", unsat(f"{NP} & {SE} & all x. {IND('x')}", 4), "-", "-", H, "-", "PASS here means contradictory, in infinite domains too (start from a successor of the first thing): so this cannot be meant and a start must be named, as p. 121 does")
C(120, "r16-r17", "other", "brackets as transcribed", "brackets(r16 + r17)", br(r"(EY)[(Y)\,\&\,(Ex)(y)\overline{Y(y,x)}\,\&\,(x)(Ey)Y(x,y) \,\&(Y)X"), r"r17.6: X -> X]", "shown 92", INK, "-", "-")
C(120, "r17.6", "reading", "proposal: closing square bracket after X", "brackets(r16 + r17 as proposed)", br(r"(EY)[(Y)\,\&\,(Ex)(y)\overline{Y(y,x)}\,\&\,(x)(Ey)Y(x,y) \,\&(Y)X]"), "r17.6: as proposed", "shown 92", INK, "required", "first and asked (both readers)")
# ------------------------------------------------------------------ page 121
YT = TR
L5 = f"all X. ex Y. ((all x. all y. (X(x,y) -> Y(x,y))) & {YT})"
L56 = f"all X. ((all x. ~X(x,x)) -> ex Y. ((all x. all y. (X(x,y) -> Y(x,y))) & {IR} & {YT}))"
C(121, "r05", "provable", "struck: every relation is contained in a transitive one", L5, valid(L5, 3), "-", "-", H, "-", "trivial, the universal relation does it; the struck heading r03 announces provability if the first reader reads it rightly")
C(121, "r04-r06", "provable", "struck, with both insertions: every irreflexive relation is contained in an irreflexive transitive one", L56, valid(L56, 3), "-", "not shown", PAP, "-", "false for a cycle of two; no change of one sign mends it, the hypothesis would have to exclude cycles; he struck it")
FY = "((all x. ex y. Y(x,y)) & all x. all y. all z. (Y(x,y) & Y(x,z) -> y = z))"
C(121, "r08-r11", "provable", "there is a function", f"ex Y. {FY}", valid(f"ex Y. {FY}", 4), "-", "-", H, "-", "for every domain: identity")
C(121, "r07-r11", "count", "F(Y) is satisfied by exactly the n^n mappings of a domain of n things into itself", f"number of Y with {FY}", lambda: (lambda c: (c == [1, 4, 27, 256], f"counts {c}"))(counts(FY)), "-", "-", H, "-", "so the formula says 'function' and nothing else")
C(121, "r11", "other", "brackets of the formula as read", "brackets(r11)", br(r"(EY)[(x)(Ey) Y(x,y) \& (x)(y)(z)(Y(x,y) \& Y(x,z) \to y = z)]"), "-", "-", H, "-", "they match in the text; the photograph ends before them")
SUM = f"all x. ex Y. ({FY.replace('all x. all y. all z. (Y(x,y) & Y(x,z) -> y = z)', 'all p. all y. all z. (Y(p,y) & Y(p,z) -> y = z)').replace('(all x. ex y. Y(x,y))','(all p. ex y. Y(p,y))')} & (all z. (Y(o,z) -> z = x)) & all y. all z. all u. all v. (Y(y,u) & Y(z,v) & Sq(y,z) -> Sq(u,v)))"
SF = "(all p. ex q. Sq(p,q)) & (all p. all q. all r. (Sq(p,q) & Sq(p,r) -> q = r))"
IO = "(all Z. (Z(o) & (all u. all v. (Z(u) & Sq(u,v) -> Z(v))) -> all w. Z(w)))"
C(121, "r14-r16", "provable", "existence of the sum, from: successor total and single-valued, induction from 0", f"{SF} & {IO} -> {SUM}", valid(f"{SF} & {IO} -> {SUM}", 3), "-", "-", H, "-", "no countermodel up to 3; provable by induction (proofs.md); neither 'different numbers have different successors' nor '0 is no successor' is needed")
def nosum():
    c = counter(f"{SF} -> {SUM}", 3); return c is not None, f"without induction a countermodel with {c[0]} things" if c else "none found"
C(121, "r14-r16", "provable", "the sum formula needs induction (control)", f"{SF} -> {SUM} is refutable", nosum, "-", "-", H, "-", "control of mine, not on the page")
def step():
    f = f"{SF} & Sq(x,t) & (all p. ex y. Y(p,y)) & (all p. all y. all z. (Y(p,y) & Y(p,z) -> y = z)) & (all z. (Y(o,z) -> z = x)) & (all y. all z. all u. all v. (Y(y,u) & Y(z,v) & Sq(y,z) -> Sq(u,v)))"
    g = parse("(all p. ex y. Y(p,y)) & (all p. all y. all z. (Y(p,y) & Y(p,z) -> y = z)) & (all z. (Y(o,z) -> z = t)) & (all y. all z. all u. all v. (Y(y,u) & Y(z,v) & Sq(y,z) -> Sq(u,v)))")
    g = put(g, "Y", ("c", "d"), parse("ex h. (Y(c,h) & Sq(h,d))"))
    names, _, F = fn(("imp", parse(f), g)); bad = 0
    for n in (1, 2, 3):
        fs = [frozenset(enumerate(m)) for m in itertools.product(range(n), repeat=n)]; P_ = rels(n); m = {}
        for S in fs:
            for Y in fs:
                for x in range(n):
                    for t in range(n):
                        for o in range(n):
                            m = dict(Sq=S, Y=Y, x=x, t=t, o=o); bad += not F(range(n), P_, *[m[k] for k in names])
    return bad == 0, f"{bad} failures over all functions Y, Sq up to 3 things"
C(121, "r14-r16", "step", "induction step of the first reader's proof: from Y for x the relation 'successor of Y' for the successor of x", "Y'(c,d) := ex h. (Y(c,h) & Sq(h,d)) has the three properties for x'", step, "-", "-", H, "-", "the proof is not on the page (first/page121 S5)")
def plus():
    N = 25; ok = True
    for x in range(N):
        y = {0: x}
        for k in range(N): y[k + 1] = y[k] + 1
        ok &= all(y[k] == x + k for k in y)
    return ok, "Y(0)=x, Y(k+1)=Y(k)+1 gives x+k for x, k up to 25"
C(121, "r13-r16", "arithmetic", "the function described is k -> x+k", "Y(0,z)->z=x; Sq(y,z)->Sq(Y(y),Y(z))", plus, "-", "-", H, "-", "confirms the word 'Summe' of the doubt on record for r13")
C(121, "r14-r16", "other", "brackets as read", "brackets(r14 + r15 + r16)", br(r"(x)(EY)[\mathfrak{F}(Y) \& (z)(Y(0,z) \to z = x)\& (y)(z)(u)(v)(Y(y,u) \& Y(z,v)\& Sq(y,z) \to Sq(u,v))]"), "-", "-", H, "-", "-")
FI = "all X. ((all Y. ((all x. (Y(x) -> X(x))) & (ex x. ~Y(x)) -> ex x. (~Y(x) & X(x)))) -> all x. X(x))"
C(121, "r18-r19", "domain", "struck definition (heading r17 by the first reader: of finiteness): must fail in infinite domains", FI + " is not valid in every domain", lambda: (lambda c: (c is not None, "true in every domain of 1 to 4 things, and everywhere (put X for Y)" if c is None else str(c)))(counter(FI, 4)), "-", "not shown", PAP, "-", "it defines nothing; no change of a sign can help: with one-place bound variables only, a formula cannot tell a large finite domain from an infinite one (game argument, not computed); struck by him")
C1 = f"ex Y. ({UE} & {SE} & ex x. ((all y. ~Y(y,x)) & {IND('x')}))"
C(121, "r20-r22", "domain", "countability: no finite domain satisfies it", C1, unsat(C1, 4), "-", "-", H, "-", "for all finite domains by D2, whose clauses it contains")
C(121, "r20-r22", "equivalence", "the relation is a successor on the chain of its first thing: without the totality clause exactly the finite chains remain", f"number of Y with {UE} & ex x. (no predecessor & induction) on n things is n!", lambda: (lambda c: (c == [1, 2, 6, 24], f"counts {c}"))(counts(f"{UE} & ex x. ((all y. ~Y(y,x)) & {IND('x')})")), "-", "-", H, "-", "evidence that with totality only the order of the natural numbers is left")
C(121, "r21.1+", "reading", "the struck first wording: Y and its converse both functions, with a thing that is no image", f"ex Y. ({FY} & (converse) & {NP})", lambda: (lambda m: (m[0], m[1]))(unsat(f"ex Y. ({FY} & {FY.replace('Y(x,y)','Y(y,x)').replace('Y(x,z)','Y(z,x)')} & {NP})", 4)()), "-", "struck in the ink", H, "allowed", "first; PASS = contradictory in every domain (the converse is total, so everything is an image): this is why he struck it and wrote r20")
b21 = r"(EY)( (Y) \& (x)(Ey) Y(x,y) \& (Ex)\{(y) \overline{Y(y,x)} \& (Z)[Z(x) \& (u)(v)(Z(u) \& Y(u,v) \to Z(v)) \to (w) Z(w)]"
C(121, "r20-r22", "other", "brackets as read", "brackets(r20 inserted into r21 + r22)", br(b21), r"r22.1: Z(w)] -> Z(w)]\})", "unclear 60", OP, "-", "the edge of the photograph cuts the row behind the square bracket; the & at the end of r21 and at the head of r22 is one &")
C(121, "r22.1", "reading", "proposal: a curly bracket after the square one", "brackets(... ]\\})", br(b21 + r"\}"), r"r22.1: still one round bracket for (EY)(", "unclear 60", OP, "allowed", "asked (both readers, one as r22.1, one as r22.1+); the curly bracket is required by (Ex){, but one more round bracket stays open; lecture.md reports the curly one seen from the back of the leaf")
# ------------------------------------------------------------------ page 122
LO = f"{IR} & {TR} & (all x. all y. (x = y | Y(x,y) | Y(y,x)))"
UV = "(all x. (U(x) <-> ~V(x))) & (ex x. U(x)) & (ex x. V(x))"
CUTa = f"{UV} & (all x. all y. (U(x) & V(y) -> Y(x,y)))"
VUP = "(all x. all y. (V(x) & Y(x,y) -> V(y)))"
JUMP = "(ex x. all y. (Y(x,y) <-> V(y))) & (ex y. all x. (Y(x,y) <-> U(x)))"
CUT = f"(all U. all V. ({CUTa} & {VUP} -> {JUMP}))"
C2 = f"ex Y. ({LO} & {CUT})"
C(122, "r02-r06", "domain", "an order in which every cut has a last lower and a first upper element: every finite domain has one", C2, spec(C2, 4, [True] * 4), "-", "-", H, "-", "in finite domains every order is of this kind, next line")
C(122, "r02-r06", "domain", "the cut condition holds for every finite order", f"{LO} -> {CUT}", valid(f"{LO} -> {CUT}", 4), "-", "-", H, "-", "shows that the formulas for U and V have the right sides: (Ex) with V, (Ey) with U")
C(122, "r06.1", "step", "control: with U and V exchanged in r06 the formula fails", f"{LO} -> {CUT} with U, V exchanged after the arrow is refutable", lambda: (lambda c: (c is not None, f"exchanged: countermodel with {c[0]} things" if c else "none"))(counter(f"{LO} -> (all U. all V. ({CUTa} & {VUP} -> (ex x. all y. (Y(x,y) <-> U(y))) & (ex y. all x. (Y(x,y) <-> V(x)))))", 2)), "-", "-", H, "-", "the machine-read letters of r06 are the only ones that work")
C(122, "r05.1", "step", "the clause that V is closed upwards follows from the others", f"{LO} & {CUTa} -> {VUP}", valid(f"{LO} & {CUTa} -> {VUP}", 3), "-", "-", H, "-", "superfluous, not wrong; U before all of V, irreflexive and transitive suffice")
def types(cond):
    def t():
        good = []
        for k in range(1, 5):
            for s in itertools.product(("n", "w", "w*"), repeat=k):
                if all(a != "w" and b != "w*" for a, b in zip(s, s[1:])):       # last element on the left, first on the right
                    first, last = s[0] != "w*", s[-1] != "w"
                    good.append((s, first, last))
        norm = {("w*" if s[0] == "w*" else "") + ("+w" if s[-1] == "w" else "") or "finite" for s, a, b in good if cond(a, b)}
        return norm, "of 120 sums of finite, w, w* pieces the condition leaves the types " + ", ".join(sorted(x.lstrip("+") for x in norm))
    return t
def ty(cond, want):
    def t():
        a, b = types(cond)(); return a == want, b
    return t
C(122, "r02-r06", "domain", "which infinite orders satisfy the formula", "sums of up to 4 pieces of type n, w, w*; a cut between pieces is a jump iff the left has a last and the right a first element", ty(lambda a, b: True, {"finite", "+w", "w*", "w*+w"}), "-", "-", H, "-", "all at most countable; that no other order passes is proved in proofs.md, not computed")
C(122, "r07", "domain", "with 'every thing has a later one' the domain is countably infinite: no finite model", f"ex Y. ({LO} & {CUT} & {SE})", unsat(f"ex Y. ({LO} & {CUT} & {SE})", 4), "-", "-", H, "-", "-")
C(122, "r07", "domain", "and the types left are countably infinite", "the same sums without last element", ty(lambda a, b: not b, {"+w", "w*+w"}), "-", "-", H, "-", "not one type but two; the cardinal is determined, the order is not")
EN = "(ex x. all y. ~Y(x,y)) & (ex x. all y. ~Y(y,x))"
C(122, "r08-r10", "domain", "with a last and a first element: satisfied in every finite domain", f"ex Y. ({LO} & {CUT} & {EN})", spec(f"ex Y. ({LO} & {CUT} & {EN})", 4, [True] * 4), "-", "-", H, "-", "-")
C(122, "r08-r10", "domain", "and only in finite ones", "the same sums with first and last element", ty(lambda a, b: a and b, {"finite"}), "-", "-", H, "-", "general proof in proofs.md")
C(122, "r08.4+", "reading", "the struck formula with the bar: every thing has one not after it; does it separate anything", f"{IR} -> all x. ex y. ~Y(x,y)", valid(f"{IR} -> all x. ex y. ~Y(x,y)", 3), "-", "bar shown 95", H, "allowed", "first (open between the barred formula and nothing); PASS = it follows from irreflexivity, adds nothing, hence struck; the note of the row in text.md leaves out the bar, which the ink has; without the bar it would be the condition of r07 again")
C(122, "r02-r06", "other", "brackets as read", "brackets(r02..r06)", br(r"(EY)[(x) \overline{Y(x,x)} \& Trans_{x,y} Y(x,y)\& (x)(y)(x = y \vee Y(x,y) \vee Y(y,x))\& (U)(V)[(x)(U(x) \sim \overline{V(x)}) \& (Ex) U(x) \& (Ex) V(x)\& (x)(y)(U(x) \& V(y) \to Y(x,y)) \& (x)(y)(V(x) \& Y(x,y) \to V(y))\to (Ex)(y)(Y(x,y) \sim V(y)) \& (Ey)(x)(Y(x,y) \sim U(x))]"), "r06.1: ...U(x))] -> ...U(x))]]", "not shown 85", PAP, "-", "slip: the last bracket, that of (EY)[, is not written; first/ says the same")
PM = "(all x. ex y. Y(x,y)) & (all x. all y. all z. (Y(x,y) & Y(x,z) -> y = z)) & (all x. ex y. Y(y,x)) & (all x. all y. all z. (Y(y,x) & Y(z,x) -> y = z))"
OR = f"(all U. all V. ({UV} -> ex x. ex y. (Y(x,y) & ((U(x) & V(y)) | (V(x) & U(y))))))"
C(122, "r11-r15", "domain", "struck variant: a one-to-one mapping of the domain onto itself that leads across every division; satisfied in every finite domain", f"ex Y. ({PM} & {OR})", spec(f"ex Y. ({PM} & {OR})", 4, [True] * 4), "-", "-", H, "-", "the relations are the full cycles, next line")
C(122, "r11-r15", "count", "in a domain of n things exactly the (n-1)! cycles satisfy it", f"number of Y with {PM} & {OR}", lambda: (lambda c: (c == [1, 1, 2, 6], f"counts {c}"))(counts(f"{PM} & {OR}")), "-", "-", H, "-", "single orbit, as the first reader says; r14 and r15 are one formula written twice")
C(122, "r11.5+", "reading", "the scribbled-over member: no thing goes over into itself", f"ex Y. ({PM} & {IR} & {OR})", spec(f"ex Y. ({PM} & {IR} & {OR})", 4, [False, True, True, True]), "-", "struck in the ink", H, "allowed", "first; PASS = with this member only the domain of one thing is lost: superfluous for more than one, wrong for one; reason enough to strike it")
C(122, "r11-r15", "other", "brackets as read", "brackets(r11 + r12 + r13 + r15)", br(r"(EY)(\mathfrak{F}_{xy} Y(x,y) \& \mathfrak{F}_{(x,y)} Y(y,x) \& (U)(V) [(Ex) U(x) \& (Ex) V(x) \& (x)(U(x) \sim \overline{V(x)}) \to (Ex)(Ey)\{Y(x,y) \& \{(U(x) \& V(y)) \vee (V(x) \& U(y))\}\}])"), "-", "-", H, "-", "the closing bracket after V(x) under the bar in r13 is written")
