"""writes ledger.tsv from the lines below and the results of run_all.py"""
import os, sys, io, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_all
R = {i: f()[0] for i, f in run_all.C}
# id|page|place|kind|assertion|claim given|repair|ink|status|note      (~ in repair/ink: none)
H, S, F, N = "holds as read", "holds with a change the ink shows", "fails on the paper", "not checkable"
L = [
("L01",119,"r03.2","equivalence","deduction equality of A(a) and (x)A(x), written with bound formula variables","(X)(x)X(x) <-> (X)(x)X(x)","-","-",H,"both sides are the same formula, which is why the page calls it self-evident"),
("L02",119,"r03.1","provable","(X)X implies A","(X)X -> A","-","-",H,"X over the two truth values: complete check"),
("L03",119,"r05.2","step","substitution in r03.1 gives (X)X -> A & B","instance_of and validity","-","-",H,"complete check"),
("L04",119,"r06.1","step","from r05.2 by generalisation of A and B: (X)X -> (X)(Y)(X & Y)","validity of the formula","-","-",H,"A and B do not occur in the premise"),
("L05",119,"r07.1","provable","(X)(Y)(X & Y) -> A & B","validity","-","-",H,"complete check"),
("L06",119,"r08.1","provable","the formula of r08 is an identical formula used as premise of the chain","taut(B & B -> A)",r"r08.1: $B\,\&\,B \seq A$ → $A\,\&\,B \seq A$","shown 97",S,"single-letter repairs that are tautologies: A&B->A, B&B->B; only the first fits the chain (L07)"),
("L07",119,"r07.1–r09","step","chain rule: r07.1 and r08.1 give r09.1","premise of r08.1 is the consequent of r07.1",r"r08.1: $B\,\&\,B \seq A$ → $A\,\&\,B \seq A$","shown 97",S,"the program finds A & B as the only fitting premise"),
("L08",119,"r09.1","step","the conclusion of the chain, with a bar over the whole formula","validity of ~((X)(Y)(X & Y) -> A)",r"r09.1: $\overline{(X)(Y)(X\,\&\,Y) \seq A}$ → $(X)(Y)(X\,\&\,Y) \seq A$","shown 97",S,"with a bar it is the negation of a valid formula; the line in the ink is the inference rule under r08"),
("L09",119,"r09.1","step","the conclusion of the chain without the bar","validity of (X)(Y)(X & Y) -> A","-","-",S,"passes; candidate for L08"),
("L10",119,"r10.1","step","from r09 by generalisation of A: (X)(Y)(X & Y) -> (X)X","validity","-","-",H,"r10.1 has only the right-hand side; left side carried over from r09"),
("L11",119,"r03–r10","equivalence","A and A & B are deduction-equal: (X)X ~ (X)(Y)(X & Y)","validity of the equivalence","-","-",H,"the example announced on page 118; complete check"),
("L12",119,"r07.2","equivalence","deduction equality of (x)A(x) and (Ex)A(x): (X)(x)X(x) ~ (X)(Ex)X(x)","validity up to 4 elements","-","-",H,"no countermodel up to 4; both sides are false in every domain (X empty)"),
("L13",119,"r08.6, r15.7","provable","(X)(Ex)X(x) -> (X)(x)X(x) is derivable","validity up to 4 elements","-","-",H,"no countermodel up to 4; proof in proofs.md"),
("L14",119,"r10.2","step","(X)(Ex)X(x) -> (Ex)A(x)","validity up to 4 elements","-","-",H,"instance of the axiom for the all-sign"),
("L15",119,"r11.1","step","the same with a compound put for A(x), as read with 'or'","(X)(Ex)X(x) -> (Ex)(A(x) | ~A(x))","-","-",H,"true by itself but useless for the chain: see L21"),
("L16",119,"r11.1","step","the same with '&'","(X)(Ex)X(x) -> (Ex)(A(x) & ~A(x))","-","-",S,"candidate reading, passes"),
("L17",119,"r13.1","provable","(x)(~A(x) or A(x)) or (X)(x)X(x)","validity up to 4 elements","-","-",H,"no countermodel up to 4; first member valid by itself"),
("L18",119,"r14.2","provable","the rewritten r13, as read with 'or'","(Ex)(A(x) | ~A(x)) -> (X)(x)X(x)",r"r14.2: $(Ex)(A(x) \lor \overline{A(x)}) \seq (X)(x)X(x)$ → $(Ex)(A(x) \,\&\, \overline{A(x)}) \seq (X)(x)X(x)$","shown 97",S,"refuted already on one element"),
("L19",119,"r14.2","provable","the rewritten r13 with '&'","(Ex)(A(x) & ~A(x)) -> (X)(x)X(x)","-","-",S,"no countermodel up to 4"),
("L20",119,"r13.1–r14.2","step","r14 is r13 rewritten ('bzw')","r13.1 <-> r14.2","r14.2: as in L18","shown 97",S,"with '&' equivalent up to 3 elements, as read not"),
("L21",119,"r10.2–r15.7","step","chain rule: r10–r11 and r14 give r15","both links valid and the middle formulas the same",r"r11.1: $\seq (Ex)(A(x) \lor \overline{A(x)})$ → $\seq (Ex)(A(x) \,\&\, \overline{A(x)})$; r14.2: as in L18","shown 97",S,"of the four pairs of connectives only (&,&) passes"),
("L22",119,"r19.1","equivalence","negated (X)(Y) is (EX)(EY) with negated matrix","~(X)(Y)F(X,Y) <-> (EX)(EY)~F(X,Y), F any truth function","-","-",H,"bar over the prefix taken as negation of the whole"),
("L23",119,"r20.1","equivalence","negated (EX)(EY) is (X)(Y) with negated matrix","~(EX)(EY)F(X,Y) <-> (X)(Y)~F(X,Y), F any truth function","-","-",H,"as L22"),
("L24",119,"r19–r20","equivalence","the same for formulas with predicate variables X(x), Y(x)","both equivalences for a sample of matrices and prefixes on 2 elements","-","-",H,"evidence only; the law itself is general"),
("L25",119,"r21","other","relation between satisfiability and validity","unsatisfiable iff the negation is valid, and dually, all tables","-","-",H,"case by case for each formula, as the page says"),
("L26",120,"r03.1","provable","example of a formula with quantified formula variables: every X has a complement Y","((X)(EY)(x)(~X(x) | ~Y(x))) & (X(a) | Y(a))",r"r03.1: $(X)(EY)(x)(\overline{X(x)} \lor \overline{Y(x)}) \,\&\,(X(a) \o9r Y(a))$ → $(X)(EY)(x)((\overline{X(x)} \lor \overline{Y(x)}) \,\&\,(X(x) \lor Y(x)))$","shown 96",S,"brackets as they stand leave X, Y, a free at the end; \\o9r is a typing slip for \\lor"),
("L27",120,"r03.1","provable","the same, scope of the prefix taken to the end, a kept","(X)(EY)(x)((~X(x) | ~Y(x)) & (X(a) | Y(a)))","-","-",S,"second formalisation of L26; the bracket alone makes it valid, so x for a is allowed by calculation, shown by the ink"),
("L28",120,"r03.1","provable","the same with x throughout","(X)(EY)(x)((~X(x) | ~Y(x)) & (X(x) | Y(x)))","-","-",S,"no countermodel up to 4; Y is the complement of X"),
("L29",120,"r04–r08","other","a first-order formula provable on the second level is provable on the first","-","-","-",N,"posed as a question; informal (about provability in two calculi)"),
("L30",120,"r10–r12","domain","the formula holds only in infinite domains","no model on 1 to n elements","-","-",H,"no model up to 4; r11 repeats the end of r10 and the round bracket before ']' in r12 is one too many, both ignored"),
("L31",120,"r10–r12","domain","the formula holds in the domain of the numbers","Y(x,y): x < y, arguments below 25","-","-",H,"also: each of the three conditions is needed"),
("L32",120,"r13–r15","domain","second presentation of infinity (one-one mapping on a proper part), as read","no model of (Ex)(y)~Y(y,x) & transitive & (x)(Ey)Y(x,y)",r"r14.1 and r15.1: transitivity → $(x)(y)(u)(v)[Y(x,u)\,\&\,Y(y,u)\,\&\,Y(v,x) \seq Y(v,y)]$","shown 97",S,"model on two elements; adding irreflexivity would only give r10–r12 again, not another presentation, and is not in the ink"),
("L33",120,"r13–r15","domain","the same with the formula of the ink","no model with Y(x,u) & Y(y,u) & Y(v,x) -> Y(v,y)","-","-",S,"no model up to 4; proof in proofs.md"),
("L34",120,"r13–r15","step","the formula presents the one-one mapping of r13","one-one Y satisfies the middle condition","-","-",S,"up to 3; transitivity (as read) is not implied by one-one"),
("L35",120,"r14–r15","step","the condition says Y is one-one up to things with the same originals","middle condition -> same image, same originals","-","-",S,"up to 3; this replaces identity in the formula"),
("L36",120,"r16–r17","domain","the formula for countability has no finite model","one-one, a first element, total, induction: no model on 1 to n","-","-",H,"abbreviations spelled out after page 123 and 121.r21–r22; up to 4"),
("L37",120,"r16–r17","domain","the formula for countability holds for the numbers with successor","the conditions on 0..29","-","-",H,"formalisation corrected once: the first version also demanded that (Ex)(y)~Y(y,x) be independent, which the page does not say (it follows from induction and totality as spelled out)"),
("L38",120,"r09–r15","domain","the two formulas hold in every infinite domain","-","-","-",N,"infinite domain; r10–r12 on arbitrary sets and r14–r15 as Dedekind's definition need a principle of choice"),
("L39",121,"r02","equivalence","equivalence of the various definitions","-","-","-",N,"named as a question; infinite domains, principle of choice"),
("L40",121,"r05","provable","struck: every relation X is contained in a transitive Y","(X)(EY)[X in Y & Trans(Y)]","-","-",H,"no countermodel up to 3; Y the total relation"),
("L41",121,"r04–r05","provable","struck: the same with the insertion that Y is irreflexive","(X)(EY)[X in Y & Trans(Y) & irreflexive Y]","-","-",F,"no change of reading helps; he struck it out: false for X reflexive"),
("L42",121,"r04–r06","provable","struck: the same with the premise that X is irreflexive","(X)[irreflexive X -> (EY)(X in Y & Trans(Y) & irreflexive Y)]","-","-",F,"false for a cycle of two; the reading is plain in the ink, he struck it out: presumably the reason"),
("L43",121,"r07–r11","domain","F(Y) says that Y is a function","count of Y with F(Y) on 1, 2, 3 elements","-","-",H,"n to the n-th"),
("L44",121,"r13–r16","arithmetic","existence of the sum in number theory","Y(y,z): z = x + y satisfies the three conditions","-","-",H,"below 40; supports the doubt already on record at r13 (Summe)"),
("L45",121,"r14–r16","domain","the formula as a whole, 0 and Sq interpreted","truth on cycles of 1, 2, 3 elements, and number of Y for each x","-","-",H,"exactly one Y for each x: the addition"),
("L46",121,"r18–r19","provable","struck: a condition on X that forces (x)X(x)","validity","-","-",H,"valid in every domain (take X itself for Y), so it cannot define a special kind of domain; struck out"),
("L47",121,"r20–r22","domain","the formula of countability written out has no finite model","no model on 1 to n","-","-",H,"up to 4; brackets opened in r21 are not closed in r22, taken as closing at the end"),
("L48",121,"r20–r22","equivalence","r20–r22 spells out 120.r16–r17","same models up to 3 elements; successor on 0..29","-","-",H,"both have no finite model, so the equivalence itself is tested only without the condition of totality and in one direction"),
("L49",121,"r21","other","struck beginning under r20: F for Y and for its converse, with an element without original","no model","-","-",F,"no tokens in text.md; struck in the ink and replaced by r20: the calculation shows why, F of the converse gives every element an original"),
("L50",122,"r02–r06","domain","in a finite order every cut is a jump, so the condition r04–r06 is met","order -> r04–r06","-","-",H,"no countermodel up to 4"),
("L51",122,"r07","domain","with (x)(Ey)Y(x,y) added the domain is infinite","no model on 1 to n","-","-",H,"up to 4"),
("L52",122,"r07","domain","… and countable","order types put together from blocks 1, omega, omega*","-","-",H,"evidence for the types omega and omega*+omega; proof in proofs.md"),
("L53",122,"r09–r10","domain","with a last and a first element added the domain is finite","models of every size 1..4; block sums with both ends","-","-",H,"both directions: every finite size occurs, no infinite block sum; proof in proofs.md"),
("L54",122,"r08","other","condition first written in r08 and struck: (x)(Ey) not Y(x,y)","irreflexive Y -> (x)(Ey)~Y(x,y)","-","-",H,"no token; the note in text.md leaves out the bar that the ink shows; the condition is empty, hence replaced by r09"),
("L55",122,"r05","step","the condition V(x) & Y(x,y) -> V(y) beside the others","follows from the order and the rest","-","-",H,"superfluous, harmless; not claimed by the page"),
("L56",122,"r11–r15","domain","struck: function both ways and connected","number of models on 1..4 elements","-","-",H,"single cycles, but also the integers: does not separate finite from infinite, presumably why it was struck; r14 and r15 are the same formula"),
]
assert {r[0] for r in L} >= set(R)
c = {"PASS": 0, "FAIL": 0, "not checkable": 0}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ledger.tsv"), "w") as o:
    for i, pg, pl, k, a, g, rep, ink, st, note in L:
        v = "not checkable" if i not in R else "PASS" if R[i] else "FAIL"; c[v] += 1
        row = [i, str(pg), pl, k, a, g, v, rep, ink, st, "-", note]
        assert len(row) == 12 and not any("\t" in x for x in row); o.write("\t".join(row) + "\n")
        if (v == "FAIL") != (rep != "-" or st == F and i != "L49"): print("look at", i, v, st)
print(len(L), c)
