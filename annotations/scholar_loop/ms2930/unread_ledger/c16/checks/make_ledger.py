"""Writes ledger.tsv from the claims below and the verdicts of run_all.py."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from run_all import C
H, INK, OPEN, NC = "holds as read", "holds with a change the ink shows", "open", "not checkable"
FR = "A formula left unread. "
# n: page, place, kind, assertion, claim for the program, repair, ink, status, note
R = {
1: (63, "r07.1", "axiom", "The two initial formulas for the quantifiers", "(all x. A(x)) -> A(a) ; A(a) -> ex x. A(x)", "-", "-", H, "no countermodel up to 3 (a proof here, one unary predicate)"),
2: (63, "r04.1–r05.2", "step", "Schema of inference: from the first two formulas the third", "from A and A -> B the formula under the line", r"r05.2: $\underline{\frA \seq \frB}$ → $\frac{\frA \seq \frB}{\frB}$", "shown 95", INK, "the transcription has the two premises and the rule but no conclusion; B is the only letter (barred or not) that needs both premises; it stands under the line in the row photograph"),
3: (63, "r08.2", "step", "Upper formulas of the two quantifier schemata; r10 speaks of the letter a in them", "D -> B(x) and B(x) -> D as upper formulas: does a occur, is the formula well formed by r21", r"r08.2: $\frA \seq \frB(x) \frB(x) \seq \frA$ → $\frA \seq \frB(a) \quad \frB(a) \seq \frA$", "shown 97", INK, "with x the condition of r10 speaks of a letter that is not there and x stands free; page 60 has the schema with a"),
4: (63, "r08–r09", "step", "Under the condition of r10 the lower formula follows from the upper", "(all a. (D -> B(a))) -> (D -> all x. B(x)) ; (all a. (B(a) -> D)) -> ((ex x. B(x)) -> D)", "-", "-", H, "computed with the reading of L03; the rule is written as an implication from the premise for every a; no countermodel up to 3"),
5: (63, "r10", "step", "The condition on a is needed", "from B(a) -> B(a): B(a) -> all x. B(x) and (ex x. B(x)) -> B(a) are refutable", "-", "-", H, "countermodels with 2 elements"),
6: (63, "r21", "other", "From a formula without x one gets formulas by the two quantifiers", "formation: x, y only bound, a, b only free, no quantifier over a letter already bound inside", "-", "-", H, "the condition is needed: all x. all x. R(x,x) from all x. R(x,a)"),
7: (63, "r20.3", "reading", "Formulas are put together by the signs listed", "the set of connectives occurring on pages 63 to 67", r"r20.3: ¤ → $\seq, \&, \lor, \overline{\phantom{A}}, \sim$", "shown 93", INK, FR + "The calculation gives one set of five signs, not their order (120 orders); ink: arrow, and, or, a raised bar over nothing, tilde, with commas"),
8: (65, "r04.4–r04.9", "equivalence", "Laws of reckoning for the two connectives, for example idempotence", "eight laws, A & A <-> A among them", "-", "-", H, "only idempotence is written out; the others are my list of the laws meant"),
9: (65, "r05.2–r05.8", "equivalence", "Negation of a conjunction and a disjunction; double negation may be dropped", "~(A & B) <-> ~A | ~B ; ~(A | B) <-> ~A & ~B ; ~~A <-> A", "-", "-", H, "the results of the first two are not written out"),
10: (65, "r06", "equivalence", "Exchange of antecedents, importation, exportation", "A -> (B -> C) <-> B -> (A -> C) ; A -> (B -> C) <-> (A & B) -> C", "-", "-", H, "only named on the page"),
11: (65, "r07.3–r07.5", "equivalence", "A repeated antecedent may be dropped", "A -> (A -> B) <-> A -> B", "-", "-", H, "-"),
12: (65, "r08.3–r08.5", "equivalence", "Implication distributes over a conjunction in the consequent", "A -> (B & C) <-> (A -> B) & (A -> C)", "-", "-", H, "-"),
13: (65, "r09.2–r09.4", "equivalence", "Implication distributes over a disjunction in the consequent", "A -> (B | C) <-> (A -> B) | (A -> C)", "-", "-", H, "-"),
14: (65, "r10.2", "reading", "The unread formula may be replaced by the conjunction of two implications beside it", "all X o Y p Z with A, B, C once each, equivalent to (A -> C) & (B -> C)", r"r10.2: ¤ → $\frA \lor \frB \seq \frC$", "shown 97", INK, FR + "2 of 192 forms pass, the same up to the order of A and B; ink: A or B arrow C, without brackets"),
15: (65, "r11.4–r11.6", "equivalence", "Implication replaced by negation and disjunction", "A -> B <-> ~A | B", "-", "-", H, "-"),
16: (65, "r13.4", "reading", "Equivalence replaced by the unread formula", "all (. o .) p (. q .) in A, B equivalent to A <-> B", r"r13.4: ¤ → $(\frA \seq \frB) \& (\frB \seq \frA)$", "shown 97", INK, FR + "6 of 108 forms pass, two of them a conjunction of implications (the order of the members); the next row, its transform by L15, fixes the order; ink shows that one"),
17: (65, "r14.3", "equivalence", "Equivalence replaced by a conjunction of two disjunctions", "A <-> B against (~A | B) & (~B | A", r"r14.3: $…(\overline{\frB} \lor \frA$ → $…(\overline{\frB} \lor \frA)$", "shown 96", INK, "as transcribed no formula: the last bracket is missing; with it equivalent"),
18: (65, "r15.1", "equivalence", "Equivalence as a disjunction of two conjunctions", "A <-> B against (A & B) | (~A & ~B)", "-", "-", H, "-"),
19: (65, "r16.3–r16.5", "equivalence", "The sides of an equivalence may be exchanged", "(A <-> B) <-> (B <-> A)", "-", "-", H, "-"),
20: (65, "r16.8–r16.12", "equivalence", "An equivalence with one side negated is the negated equivalence", "A <-> ~B against ~(A <-> B) and ~A <-> B", "-", "-", H, "the bar of r16.10 spans the whole equivalence in the ink"),
21: (65, "r17–r18", "equivalence", "Contraposition", "A -> B <-> ~B -> ~A", "-", "-", H, "-"),
22: (65, "r18.2–r19.14", "equivalence", "An identically true conjunct or an identically false disjunct may be added or dropped", "B & (A | ~A) <-> B ; B | (A & ~A) <-> B", "-", "-", H, "with conjunct and disjunct exchanged both fail"),
23: (65, "r20", "step", "Adding of antecedents and of disjuncts to a formula", "A yields B -> A and A | B", "-", "-", H, "the last three words of the row belong to r19 (see the note in text.md)"),
24: (65, "r21–r24", "step", "The same conjunct, disjunct or antecedent may be added on both sides of an implication", "A -> B yields (A & C) -> (B & C), (A | C) -> (B | C), (C -> A) -> (C -> B)", "-", "-", H, "-"),
25: (65, "r25", "step", "Conjuncts may be dropped in a whole formula or in a consequent", "A & B yields A ; A -> (B & C) yields A -> B", "-", "-", H, "in an antecedent it fails, so the restriction is needed"),
26: (66, "r03–r04", "step", "Schema of conjunction, also with several members", "A1,…,An yield A1 & … & An, n = 2 to 5", "-", "-", H, "-"),
27: (66, "r03.7", "step", "Schema of disjunction", "-", "-", "-", NC, "only named; its form is not on the page"),
28: (66, "r05", "step", "Chain inference for the implication", "A -> B, B -> C yield A -> C", "-", "-", H, "-"),
29: (66, "r06.2", "step", "Chain inference for the equivalence", "A <-> B, B <-> C yield A <-> C", "-", "-", H, "see L30 for the order in the ink"),
30: (66, "r06.2", "reading", "The same row in the order the ink has", "A <-> B, A <-> C yield B <-> C", "-", "-", H, r"the ink has $\frA \sim \frB, \frA \sim \frC; \frB \sim \frC$ (certainty 93), the transcription has the second and third exchanged; both hold, so the calculation does not decide and no doubt is entered"),
31: (66, "r12.1", "reading", "The formula from which the next is got by substitution", "(Q x. A(x)) -> A(v) and A(v) -> Q x. A(x) for v = a, b, c: valid, and b for v gives r13.1", r"r12.1: ¤ → $(x)A(x) \seq A(a)$", "shown 97", INK, FR + "2 of 12 pass (letter a or c); only a gives the formula of page 63 r07"),
32: (66, "r11–r13.1", "step", "Substitution gives the formula for b", "b for a in (all x. A(x)) -> A(a)", "-", "-", H, "uses L31"),
33: (66, "r14.1", "step", "Renaming of the bound variable gives the next formula", "y for x in (all x. A(x)) -> A(b) is (all y. A(y)) -> A(c)", r"r14.1: $(y)A(y) \seq A(c)$ → $(y)A(y) \seq A(b)$", "shown 96", INK, "the formula with c is valid, but renaming the bound letter does not touch the free one; of a, b, c only b passes; the letter has the tall loop of the b in the row above"),
34: (66, "r15, after token 1", "reading", "The untranscribed rest of the row gives the start of the procedure", "(all b. (D -> B(b))) -> (D -> all y. B(y))", "-", "-", H, r"no token to enter it under; the ink has $\frA \seq \frB(b)$ after some words, then the condition that b stands only at the argument place"),
35: (66, "r16–r20", "step", "A new letter for a, then a for b gives the starred formula", "P(a) -> all x. (P(a) | S(b,x)); c for a, a for b", "-", "-", H, "run on one instance in which a stands in both members and x is bound"),
36: (66, "r24.2", "reading", "The expression inside which x and y are exchanged", "which of A*, B*(a), B**(a) contains x bound and a free, so that the schema is barred", r"r24.2: ¤ → $\mathfrak{B}^*(a)$", "shown 94", INK, FR + "One of three passes, up to writing it with or without the argument; this small calculation was run after the ink had been seen; ink: German B, star, (a), in the loop of an insertion"),
37: (66, "r25.1", "step", "The schema then gives the formula with two stars", "schema on P(c) -> all y. (P(c) | S(a,y))", "-", "-", H, "valid up to 2 elements"),
38: (66, "r24.7–r24.11", "step", "After the exchange x occurs in the formula", "x is bound in B** after the exchange", r"r24.11: $\mathfrak{B}^*$ → $\mathfrak{B}^{**}$ with a negation, or r24.7: dann → denn", "unclear 40", OPEN, "false as the result of the exchange, true of B* before it; the sentence breaks off without its verb particle; one star only, no stroke for the negation; the outline of token 7 serves for both words"),
39: (66, "r25.2–r25.4", "step", "The rest as on page 62: from there to the schema for b and y", "a for c, then x and y exchanged, gives A -> all y. B(y) sign for sign", "-", "-", H, "the end of page 62 supplies the two steps"),
40: (66, "r22", "other", "The struck formula was not yet allowed", "schema on P(c) -> all x. (P(c) | S(a,x)) is barred", "-", "-", H, "explains the deletion: x may still be bound in B*(a)"),
41: (67, "r01–r03", "step", "In the schema for the universal quantifier several antecedents may stand", "(all a. (D -> (E -> B(a)))) -> (D -> (E -> all x. B(x)))", "-", "-", H, "no countermodel up to 3"),
42: (67, "r03–r05", "step", "No antecedent is needed", "(all a. B(a)) -> all x. B(x), also through D | ~D", "-", "-", H, "-"),
43: (67, "r05.7–r06", "step", "The two conditions on a and x are needed", "valid premises whose conclusions are refutable when one condition is broken", "-", "-", H, "2 elements"),
44: (67, "r07", "step", "The same with b and y", "(all b. B(b)) -> all y. B(y)", "-", "-", H, "-"),
45: (67, "r08–r10", "step", "From the universal formula to the free variable without condition, by substitution and detachment", "mp of all x. A(x) and (all x. A(x)) -> A(a); the same with y; with a elsewhere", "-", "-", H, "x may of course not be bound again inside, which his rule of formation excludes"),
46: (67, "r11–r12", "step", "From A(a) to the existential formula, no condition on a", "A(a) -> ex x. A(x) ; R(a,a) -> ex x. R(x,a)", "-", "-", H, "-"),
47: (67, "r11.6–r12.1", "step", "The condition that x does not occur is needed", "(all x. R(x,a)) -> ex x. all x. R(x,x) is refutable", "-", "-", H, "2 elements"),
48: (67, "r13–r14", "step", "The same behind an antecedent, by the chain inference", "(D -> A(a)) -> (D -> ex x. A(x)), also with a in D", "-", "-", H, "-"),
49: (67, "r15–r17", "step", "The step in the antecedent needs the sharper condition", "sound with a only at the argument place; (A(a) -> A(a)) -> ((ex x. A(x)) -> A(a)) refutable", "-", "-", H, "-"),
50: (67, "r18, after token 1", "reading", "The untranscribed rest of the row names the starting formula of the example", "A(a) -> A(a)", "-", "-", H, r"no token to enter it under; the ink has $\frA(a) \seq \frA(a)$ (certainty 96)"),
51: (67, "r19", "provable", "Two formulas got from it", "A(a) -> ex x. A(x) ; (all x. A(x)) -> A(a)", "-", "-", H, "the second changes the antecedent to the universal formula, which is allowed without condition"),
52: (67, "r20", "provable", "Two formulas that are not got", "(ex x. A(x)) -> A(a) ; A(a) -> all x. A(x)", "-", "-", H, "both refuted with 2 elements; the strokes through them in the ink mark them as wrong steps"),
}
with open(os.path.join(HERE, "..", "ledger.tsv"), "w", encoding="utf-8") as f:
    for n, (p, pl, k, a, c, r, i, s, note) in sorted(R.items()):
        v = "not checkable" if s == NC else ("PASS" if C[n]()[0] else "FAIL")
        row = [f"L{n:02d}", str(p), pl, k, a, c, v, r, i, s, "-", note]
        assert all(x and "\t" not in x for x in row) and (v != "FAIL" or s != H), n
        f.write("\t".join(row) + "\n")
print(len(R))
