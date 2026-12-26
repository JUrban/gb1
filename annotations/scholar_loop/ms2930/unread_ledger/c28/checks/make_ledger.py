"""One-time writer of ledger.tsv and the changes.tsv files; PASS/FAIL come from run_all.py, not from here."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run_all import R
res = {k: ("PASS" if f()[0] else "FAIL") for k, f in R}
txt = {k: f()[1] for k, f in R}
L = []
def a(id, pg, place, kind, says, given, note="-", rep="-", ink="-", st=None, r=None):
    r = r or res[id]
    st = st or ("holds as read" if r == "PASS" else "?")
    L.append([id, pg, place, kind, says, given, r, rep, ink, st, "-", note])
up = lambda n: f"no countermodel up to {n}; schematic letters as arbitrary properties of predicates (or of truth values)"
NC = "not checkable"
a("L00", "115", "r01", "other", "The rules for bound formula variables are the same as in the calculus with individual variables.", "-", "a summary; its instances are L01-L11", st=NC, r=NC)
a("L01", "115", "r02", "step", "A free formula variable may be bound by an all-sign in the consequent or by a there-is sign in the antecedent.", "(all A.(P->FB(A))) -> (P->all X.FB(X)); (all A.(FB(A)->P)) -> ((ex X.FB(X))->P)", up(3))
a("L02", "115", "r03", "step", "Conversely the all-sign may be left off.", "(P->all X.FB(X)) -> (P->FB(A))", up(3))
a("L03", "115", "r03–r04", "step", "All-signs and there-is signs may be put before both sides of an implication.", "all X.(FA(X)->FB(X)) -> (all X.FA(X) -> all X.FB(X)); the same with ex", up(2))
a("L04", "115", "r03–r04", "step", "The same for an equivalence.", "all X.(FA(X)<->FB(X)) -> (all X.FA(X) <-> all X.FB(X)); the same with ex", up(2))
a("L05", "115", "r05", "equivalence", "The all-sign distributes over the members of a conjunction.", "all X.(FA(X)&FB(X)) <-> (all X.FA(X) & all X.FB(X))", up(2) + "; the law announced in words, not the formula of r06 (that is L06)")
a("L06", "115", "r06.1", "equivalence", "The distribution law written as a formula.", "all X.(FA(X)&FB(X)) <-> all X.(FA(X) & X FB(X))",
  "not well formed: a bare X before the last member; the paper has just that. A slip of the pen: the all-sign's brackets are missing and one pair of brackets round the right side is misplaced; L05 is what he means (see L19)",
  "r06.1: X before the last member → (X)", "not shown 5", "fails on the paper")
a("L07", "115", "r07.1–r07.7", "equivalence", "The corresponding law holds for the there-is sign with the disjunction.", "ex X.(FA(X)|FB(X)) <-> (ex X.FA(X) | ex X.FB(X))", up(2) + "; with the conjunction it fails by countermodel, so the word for disjunction is required")
a("L08", "115", "r07.8–r07.10", "equivalence", "Formation of the negation: all-sign and there-is sign change places.", "~all X.FA(X) <-> ex X.~FA(X); ~ex X.FA(X) <-> all X.~FA(X)", up(3) + "; the page names the rule without writing it")
a("L09", "115", "r08.1", "equivalence", "There is a normal form with the signs in front.", "(Q X.FA(X) c P) <-> Q X.(FA(X) c P), Q = all, ex, c = and, or", up(3) + "; taken as the prenex form, the page only names it")
a("L10", "115", "r08.2–r08.6", "equivalence", "Successive all-signs commute, and so do successive there-is signs.", "all X.all Y.H(X,Y) <-> all Y.all X.H(X,Y); the same with ex", "decided for formula variables; for predicate variables only over 1 thing (more is too large); mixed signs do not commute")
a("L11", "115", "r10.1–r10.5", "step", "From the formula with bound X one obtains the one with free A.", "all X.FA(X) -> FA(A)", up(3))
a("L12", "115", "r10.6–r11.1", "step", "By substitution of A(a) for A.", "subst FA(A), A := A(a) = FA(A(a))", "syntactic, exact")
a("L13", "115", "r11.2–r11.3", "step", "From it the formula with a bound.", "bind a in FA(A(a)) = all x.FA(A(x))", "syntactic, exact")
a("L14", "115", "r11.4–r12.1", "step", "From it the formula with A bound too.", "all X.all x.FA(X(x)); also (all B.FA(B)) -> all X.all x.FA(X(x))", up(3))
a("L15", "115", "r13", "step", "Example: the closed formula obtained from A→A.", "A->A, A := A(a), bind a, bind A = all X.all x.(X(x)->X(x))", "syntactic, exact; the result is valid, no countermodel up to 3")
a("L16", "115", "r14", "step", "One may also bind A first.", "bind A in FA(A(a)) = all X.FA(X(a))", "syntactic, exact; r14.5 is written without the outer brackets round the argument, also on the paper")
a("L17", "115", "r15.1–r15.4", "step", "And then a.", "bind a in all X.FA(X(a)) = all x.all X.FA(X(x))", "syntactic, exact")
a("L18", "115", "r15.5–r16", "equivalence", "All-signs of an individual variable and of a formula variable commute.", "all X.all x.G(X,x) <-> all x.all X.G(X,x)", "no countermodel up to 2, G an arbitrary relation of predicate and thing")
a("L19", "115", "r06.1", "reading", "Which small repairs make the formula of r06 a law?", "last member with X deleted, with (X), with (EX); brackets as written or moved", txt["L19"] + "; the first is empty (both sides identical), so the sentence before it leaves (X). Not entered: the ink has no brackets round this X", "r06.1: see L06", "not shown 5", "holds as read")
L[-1][9] = "fails on the paper"
a("L34", "115", "r17", "other", "An earlier lemma holds again.", "-", "which lemma is not said on these pages", st=NC, r=NC)
E = lambda x, y: f"all X.(X({x})->X({y}))"
a("L20", "116", "r02–r03", "provable", "From a=b every property of a belongs to b.", "a=b -> " + E("a", "b"), "no countermodel up to 4; r02 is the end of r03, written over a blotted sign")
a("L21", "116", "r05", "axiom", "The equality axiom.", "a=b -> (A(a)->A(b))", "no countermodel up to 4")
a("L22", "116", "r05–r06", "step", "By contraposition.", "(A(a)->A(b)) -> (~A(b)->~A(a)); a=b -> (~A(b)->~A(a))", "the step is a tautology")
a("L23", "116", "r07", "step", "The negation of A(c) is put for A(c).", "subst A(c) := ~A(c) in r05 and in r06", "gives, up to double negation, a=b → (A(b)→A(a)), what r08 needs; syntactic plus finite check")
a("L24", "116", "r08", "provable", "The converse direction with bound X.", "a=b -> " + E("b", "a"), "no countermodel up to 4")
a("L25", "116", "r09", "provable", "Hence the equivalence for every X.", "a=b -> all X.(X(a)<->X(b)); (" + E("a", "b") + " & " + E("b", "a") + ") -> all X.(X(a)<->X(b))", "no countermodel up to 4")
a("L26", "116", "r10", "provable", "The all-sign may be left off in the consequent.", E("a", "b") + " -> (A(a)->A(b))", "no countermodel up to 4")
a("L27", "116", "r12–r13", "step", "a=c is put for A(c).", "subst A(c) := (a=c) in r10 = r13", "syntactic, exact; this also confirms the letters of r12.4")
a("L28", "116", "r14", "step", "From this, with a=a, the simpler implication.", "(P->(Q->S)) & Q -> (P->S); " + E("a", "b") + " -> a=b", "tautology; uses a=a, not said in the row")
a("L29", "116", "r15", "equivalence", "Equality is equivalent to the bound formula.", "a=b <-> " + E("a", "b"), "no countermodel up to 4; from L20 and L28")
a("L30", "116", "r16–r17.1", "provable", "With r15 as definition a=a is derivable.", E("a", "a"), "no countermodel up to 4")
a("L31", "116", "r16–r17.1", "provable", "With r15 as definition the second equality formula is derivable.", f"({E('a','b')} & {E('a','c')}) -> {E('b','c')}", "no countermodel up to 4; needs one instance with a negated formula, as in r07")
a("L32", "116", "r18–r19", "other", "It is essential that the consequent can serve as a premise once A is bound.", f"{E('a','b')} -> a=b against (A(a)->A(b)) -> a=b", "bound: no countermodel up to 3; free: countermodel with 2 things")
SQ = "all x.ex y.Sq(x,y); Sq one-valued in both directions; all x.~Sq(x,0)"
a("L35", "117", "r05–r06", "domain", "The axioms for the successor relation.", SQ, "supports the three axioms as read: no model with 1 to 3 things, but models without r06; the page itself does not state the infinity of the domain")
a("L36", "117", "r07", "step", "Form without a proper name.", "all x.~Sq(x,0) -> ex y.all x.~Sq(x,y)", "no countermodel up to 3; the converse only by a choice of 0")
a("L37", "117", "r09", "axiom", "Complete induction.", "(A(0) & all x.all y.((A(x)&Sq(x,y))->A(y))) -> A(a)", "holds for all A, a in a structure of up to 3 things exactly when every thing is reached from 0: what the axiom is for")
a("L38", "117", "r11–r16", "equivalence", "The induction formula with A bound defines the numbers.", "right side of r16 against 'reached from 0 by Sq'", "agrees in every structure of up to 3 things, for every relation Sq")
a("L39", "117", "r15", "other", "For the definition A must be bound.", "Z(a) <-> induction formula with A free, against r16", "first version of the formula bracketed the implication wrongly (the equivalence sign binds weakest), corrected once; the free form has no Z in 16 of 32 structures of 2 things")
a("L40", "117", "r17", "provable", "0 is a number.", "r16 with 0 for a", "no countermodel up to 3")
a("L41", "117", "r18", "provable", "What follows a number is a number.", "all x.all y.((Z(x)&Sq(x,y))->Z(y)), Z replaced by the right side of r16", "no countermodel up to 3; uses neither axiom of r05–r06")
a("L42", "117", "r19", "provable", "The same with free variables.", "(Z(a)&Sq(a,b)) -> Z(b), Z replaced as in L41", "no countermodel up to 3; checked without the surplus bracket, see L43")
a("L43", "117", "r19.2", "other", "The formula is well formed.", "(Z(a) & Sq(a,b)) -> Z(b))", "typing error of the transcription", "r19.2: one closing bracket too many → without it", "shown 97", "holds with a change the ink shows")
a("L50", "118", "r02–r03, r05", "provable", "The first formula is provable.", "all X.all x.(X(x)|~X(x))", "no countermodel up to 4; closing bracket supplied, see L62")
a("L51", "118", "r02.5", "reading", "Unread formula whose general validity the formula of r03 expresses.", "binding the free letters of the candidate must give r03; 48 candidates", "two of 48 pass: the open form with a free individual variable and the form with the all-sign; the ink shows the second", "r02.5: ¤ → $(x)(A(x) \\lor \\overline{A(x)})$", "shown 97", "holds with a change the ink shows")
a("L52", "118", "r04–r05", "provable", "The second formula is provable.", "ex X.all x.X(x)", "no countermodel up to 4")
a("L53", "118", "r04.5", "reading", "Unread formula that expresses the satisfiability of the formula before it.", "ex-binding of A in all x.A(x), and equal to the consequent of r08; 20 candidates", "one of 20 passes, up to the bound letter; the ink has y, and so has the ink in the consequent of r08, where the text has x", "r04.5: ¤ → $(EX)(y)X(y)$", "shown 97", "holds with a change the ink shows")
a("L54", "118", "r08", "provable", "The formula from which the second is proved.", "all y.A(y) -> ex X.all x.X(x)", "no countermodel up to 4; the ink writes the consequent with y, only another bound letter: nothing fails, so no doubt is entered")
a("L55", "118", "r09.7", "reading", "Unread formula that is put for A(c).", "subst A(c) := candidate in all y.A(y) must give r10; 68 candidates", "one of 68 passes and the ink shows it", "r09.7: ¤ → $A(c) \\lor \\overline{A(c)}$", "shown 98", "holds with a change the ink shows")
a("L56", "118", "r10", "provable", "The antecedent is derivable.", "all y.(A(y)|~A(y))", "no countermodel up to 4; closing bracket supplied, see L63")
a("L57", "118", "r08–r11", "step", "Substitution and leaving off the antecedent give the second formula.", "subst A(c) := A(c)|~A(c) in r08, then detachment of r10 = r04.5", "syntactic, exact")
a("L58", "118", "r16.4", "reading", "Unread formula whose binding gives the left side of r18.", "FA(arguments), free letters bound by all-signs = all X.all Y.all x.FA(X,Y,x); 780 argument lists", "one candidate up to the names of the letters (6 lists of 780); the order of the letters in r17 leaves A, B, a. First version did not keep formula variables and individual variables apart, corrected once", "r16.4: ¤ → $\\frA(A,B,a)$", "shown 97", "holds with a change the ink shows")
a("L59", "118", "r17–r18", "step", "Binding the letters of the second formula gives the right side of r18.", "bind A,B,C,a,e in FB(A,B,C,a,e) = all X.all Y.all Z.all x.all y.FB(X,Y,Z,x,y)", "syntactic, exact; not sensitive to the last letter of r17.1, which in the ink looks like his b, not e; nothing fails, so no doubt is entered. The equivalence itself is general talk about two schematic formulas")
a("L60", "118", "r19", "step", "The two formulas are deductively equal.", "subst A := A&B in A; A&B -> A", "both directions exact")
a("L61", "118", "r20", "equivalence", "The equivalence that expresses it.", "all X.X <-> all X.all Y.(X&Y)", "decided by truth table; both sides are false")
a("L62", "118", "r03.6", "other", "The formula is well formed.", "all X.all x.(X(x)|~X(x)", "typing error of the transcription", "r03.6: closing bracket missing → with it", "shown 98", "holds with a change the ink shows")
a("L63", "118", "r10.1", "other", "The formula is well formed.", "all y.(A(y)|~A(y)", "typing error of the transcription", "r10.1: closing bracket missing → with it", "shown 98", "holds with a change the ink shows")
a("L64", "118", "r12–r14", "other", "Provability of the formula with bound variables now stands in place of general validity or satisfiability.", "-", "a statement about the calculus with bound formula variables, not about finite tables", st=NC, r=NC)
assert all(len(x) == 12 and all(x) and "\t" not in "".join(x) for x in L); assert set(res) <= {x[0] for x in L}, set(res) - {x[0] for x in L}
open("ledger.tsv", "w").write("".join("\t".join(x) + "\n" for x in L))
def ch(p, rows): open(f"page{p}/changes.tsv", "w").write("".join("\t".join(x) + "\n" for x in rows))
ch(117, [["r19.2", "doubt", "$Z(a)\\,\\&\\, Sq(a,b) \\seq Z(b)$", "97", "after the last Z one small bracket pair round b, then a full stop low on the line; no second closing bracket", "L43"]])
ch(118, [
 ["r02.5", "change", "$(x)(A(x) \\lor \\overline{A(x)})$", "97", "small (x), tall opening bracket, A with an overwritten argument x, v, A(x) under a long bar, tall closing bracket", "L51"],
 ["r03.6", "doubt", "$(X)(x)(X(x) \\lor \\overline{X(x)})$", "98", "tall closing bracket after the barred member, clear of its small bracket; the X written over an earlier A both times", "L62"],
 ["r04.5", "change", "$(EX)(y)X(y)$", "97", "after a struck-out first attempt: (EX) large, small (y) with descender, X with small (y)", "L53"],
 ["r09.7", "change", "$A(c) \\lor \\overline{A(c)}$", "98", "A(c), v, A(c) under a short bar, comma; no outer brackets", "L55"],
 ["r10.1", "doubt", "$(y)(A(y) \\lor \\overline{A(y)})$", "98", "tall closing bracket after the barred A(y), then a full stop", "L63"],
 ["r16.4", "change", "$\\frA(A,B,a)$", "97", "the round capital he uses for the German A, bracket, A, comma, B, comma at the fold, small a, closing bracket", "L58"]])
from collections import Counter
c = Counter(x[6] for x in L)
s = sum(x[9] == "holds with a change the ink shows" for x in L)
open("done.txt", "w").write(f"claims listed {len(L)}, PASS {c['PASS']}, FAIL {c['FAIL']}, not checkable {c[NC]}, repairs shown in the ink {s}\nunread formulas 4, read 4, left unread 0\n")
print(open("done.txt").read())
print([(x[0]) for x in L if x[6] == "FAIL"], [x[0] for x in L if x[9] == "?"])
