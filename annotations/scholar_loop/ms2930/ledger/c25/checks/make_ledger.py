import sys, os
h = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, h)
import run_all as r
H, C, F, O, N = "holds as read", "holds with a change the ink shows", "fails on the paper", "open", "not checkable"
U3 = "no countermodel up to 3"
IFORM = "A(o) & (all x. all y. (A(x) & Z(x) & S(x,y) -> A(y))) -> (Z(a) -> A(a)); S(x,y) for (z)(z e y ~ z = x), Z = intersection of all sets with o closed under S"
L = [
("102","r04.1","axiom","The first condition on I holds when I is identity (half of 'if satisfiable with =, then also with I')",r.eq_for_I(r.REF),H,"-","-","-","pure logic; "+U3),
("102","r05.1","axiom","The congruence condition for A holds when I is identity",r.eq_for_I(r.CA),H,"-","-","-",U3),
("102","r06.1","axiom","The congruence condition for the second place of B holds when I is identity",r.eq_for_I(r.CB2),H,"-","-","-",U3),
("102","r07.1","axiom","The congruence condition for the first place of B holds when I is identity",r.eq_for_I(r.CB1),H,"-","-","-",U3),
("102","r04.1","axiom","The condition abbreviated by dots makes I, with reflexivity, an equivalence relation",f"({r.REF}) & ({r.EUC}) -> symmetry & transitivity; the same with transitivity in place of the dots",H,"-","-","-","the dots are on the paper; the form of p. 103 r12 does it, I(x,y) & I(y,z) -> I(x,z) would not (no symmetry)"),
("102","r08–r10","step","If the formula with I and the conditions is satisfiable, division into classes by I gives a model of the formula with =","all models of the five conditions with up to 3 elements; quotient by I; 60 random closed sentences in A, B, =",H,"-","-","-","evidence by sample; the general proof is an induction on the formula (proofs.md)"),
("102","r11–r13","other","The question presupposes that reflexivity with one formula in a predicate variable P is not enough for satisfiability","(all x. all y. x=y) & (ex x. A(x)) & (ex x. ~A(x)): with =, and with I plus "+r.PP,H,"-","-","-","as read P is not bound; P always true fulfils the condition; no answer stands on the page"),
("102","r12–r13","step","The formula with P contains the conditions of r05-r07 as substitution instances","substitute A(v), B(x,v), B(v,z), I(v,z) for P(v) in P(x) & I(x,y) -> P(y)",H,"-","-","-","also gives the condition behind the dots; so for derivations the one formula is enough"),
("102","r21.6","equivalence","The definition of categorical as the row stands (only the first half) agrees with p. 103 r04","for all sets A, F of structures: A&F empty <-> (A->F valid or A->~F valid)",C,"r21.6: first half only → second half with the negated formula added","shown 96","-","the row was cut off, not the paper; see L10"),
("102","r21.6+","reading","With the second half added the definition is equivalent to p. 103 r04","for all sets A, F of structures: (A&F empty or A&~F empty) <-> (A->F valid or A->~F valid)",C,"r21.6+: nothing → the second half","shown 96","required","asked, first: both proposals of asked are the same formula; seen in the picture of r20"),
("102","r19.10","reading","The definition says something only if the basic predicates are left variable","one structure (predicates fixed): condition always true; two structures: not",H,"-","-","allowed","first: a word, so the calculation supports only the sense"),
("103","r04","equivalence","Unsatisfiability of the two conjunctions is validity of the two implications","~(A & ~F) <-> (A -> F); ~(A & F) <-> (A -> ~F); and over all sets of structures",H,"-","-","-","tautologies, so valid in general"),
("103","r10.1","axiom","a = a is valid for identity","a = a",H,"-","-","-","logic"),
("103","r12.1","axiom","First equality axiom is valid for identity","a = b & a = c -> b = c",H,"-","-","-",U3),
("103","r12.2","axiom","Equality axiom for the element place","a = b & E(a,c) -> E(b,c)",H,"-","-","-",U3+"; condition p. 102 r07 with e for B"),
("103","r13.1","axiom","Equality axiom for the set place","b = c & E(a,b) -> E(a,c)",H,"-","-","-",U3+"; condition p. 102 r06 with e for B"),
("103","r11.3","other","The example is a predicate that nothing fulfils and so belongs to the null set","ex a. ~(a = a) unsatisfiable; separation with it gives an x without elements",H,"-","-","-","the use for the null set is a reconstruction"),
("103","r15.3","reading","Adjoining an element to a set: with M = 0 it gives the set (a)","M+(a) as union with {a}, all M, a of rank up to 3",H,"-","-","allowed","first: agrees with p. 108-109; no claim on the page depends on it"),
("103","r18.1+","reading","The struck formula is separation, first without and then with the restriction to a","ex x. all y. (~E(y,y) <-> E(y,x)) contradictory; (A(y) & E(y,a) <-> E(y,x)) equivalent to r20",H,"-","-","allowed","first: struck text; the calculation shows why the insertion was necessary"),
("103","r19.1","reading","The struck expression (x,(x,y)) defines an ordered pair","{x,{x,y}} = {u,{u,v}} -> x = u & y = v over the 256 pairs of rank up to 3; test structure x={u,v}, u={x,y}",H,"-","-","allowed","first: right for well-founded sets only; without an axiom of foundation it can fail, a possible reason for striking it (conjecture)"),
("103","r20.1","axiom","Separation axiom","ex x. all y. (E(y,x) <-> E(y,a) & A(y))",H,"-","-","-","holds in the sets of rank up to 2 for every A; consistent, not a proof for infinite domains"),
("103","r22.1","provable","The intersection of the elements of a non-empty set exists",r.G22,H,"-","-","-","from separation; "+U3),
("103","r22.1","other","The premise that a is not empty is needed","the same without the premise",H,"-","-","-","countermodel exists without it, so the premise belongs there"),
("103","r23–r24","step","The formula of r24 is a generalisation of r22","put E(v,a) for A(v) in r24, compare with r22",H,"-","-","-","identical after substitution"),
("104","r01","provable","The formula p. 103 r24 is derivable from separation","(all a. separation for (u)(A(u) -> y e u)) -> "+r.G24,H,"-","-","-",U3+"; proof by L26-L28"),
("104","r02–r05","step","Putting (u)(A(u) -> y e u) for A(y) in separation gives r04-r05","substitution in ex x. all y. (E(y,x) <-> E(y,a) & C(y))",H,"-","-","-","no variable is captured"),
("104","r06–r07","provable","The auxiliary formula is valid","A(a) -> (E(b,a) & Q(b) <-> Q(b)), Q(b) = all u. (A(u) -> E(b,u))",H,"-","-","-","tautology from the instance u := a"),
("104","r02–r07","step","The two formulas together give p. 103 r24","(A -> (P&Q <-> Q)) -> ((X <-> P&Q) -> (A -> (X <-> Q))); then the schema for (Ex)",H,"-","-","-","last step not written on the page; a occurs only in A(a)"),
("104","r08","other","What has been set up so far does not lead beyond the finite","adjunction, union, power set on the 16 sets of rank up to 3 give finite sets",H,"-","-","-","evidence only: the full claim is about the infinite domain of hereditarily finite sets"),
("104","r10.1","axiom","The axiom of infinity demands a thing y in no set z and yet in x","ex x. ("+r.INF1+" & "+r.INF2+")",F,"r10.1: y ε z → z ε y under the bar","not shown 93","-","slip of the pen: refuted by z := x; the ink has y, epsilon, z under the bar; pp. 108-109 have the right order"),
("104","r10.1","axiom","Repair check for L30: with z e y negated the axiom says that x contains the null set, and has no finite model","all nine atoms from x, y, z under the bar; then repaired r10 with r11",F,"-","-","-","result is that of the repair, which the ink does not show; only this atom passes"),
("104","r11.1","axiom","With y the set (y) also belongs to x","z in "+r.INF2+" is unique, y -> (y) one-to-one",H,"-","-","-","right as read; brackets balance with r10"),
("104","r12","other","The axioms are of first order: only individual variables are bound","quantified variables of separation, intersection, infinity",H,"-","-","-","A is a free formula variable; whether that belongs to the first stage is a matter of definition"),
("104","r14.7+","reading","D, the intersection of all sets with the property E, exists and has the property itself","r24 with N(v) for A(v); all relations S on up to 3 elements with a start element",H,"-","-","allowed","first: the inserted letter gives the property of r23 its name; calculation confirms the sense, not the letter"),
("104","r17.1","provable","(a) is not 0","z = {a} & o empty -> z # o",H,"-","-","-",U3),
("104","r17.2","provable","(a) = (b) -> a = b","z = {a} & w = {b} & z = w -> a = b",H,"-","-","-",U3),
("104","r18–r20","provable","Complete induction, bracket by bracket as read","A(o) & (all x. all y. (A(x) & Z(x) & S(x,y) -> A(y)) -> (Z(a) -> A(a))",F,"r18.15: A(y) → A(y))","not shown 90","-","the closing bracket after A(y) is not on the paper; meaning not in doubt (L38)"),
("104","r18–r20","provable","Repair check for L37: with the bracket closed after A(y) induction holds",IFORM,F,"-","-","-","result is that of the repair; "+U3+"; the sentence is that of Dedekind's chain; closing the bracket earlier gives only trivial formulas"),
("104","r18.3","reading","Induction with no bracket at all before A(x)","((A(o) & (all x. all y. A(x)) & Z(x) & S(x,y)) -> A(y)) -> (Z(a) -> A(a))",O,"r18.3: with opening bracket | without","unclear 50","contradicted","first: taken literally the formula fails; the slanting stroke can be bracket or insertion mark; the sense needs the bracket either way"),
("104","r21–r23","reading","The set of the elements of D with the property A has the property E, so it contains D","all S, start element, A on up to 3 elements that fulfil the premises of induction",H,"-","-","allowed","first (r23.3, a word on a transcribed row): the statement made by the proposed word is true and is the step the proof needs; the transcribed word states nothing that can be computed"),
("105","r03","provable","Every number differs from the next one","o # (o); ((a)) = (a) -> (a) = a",H,"-","-","-","base and step; "+U3+"; the induction itself is L38"),
("105","r05","provable","Every number has a predecessor","for the numbers 0, (0), ((0)), ...: some p with m = (p)",F,"r05: nothing → an exception for 0","not shown 90","-","omission: false for 0, contradicts p. 104 r17; no sign of an exception in the ink"),
("105","r05","provable","Repair check for L42: every number other than 0 has a predecessor","Z(a) -> a = o | ex x. (Z(x) & S(x,a))",F,"-","-","-","result is that of the repair; "+U3),
("105","r09–r10","axiom","Any two things have exactly one pair",r.P1+" <-> exactly one z",H,"-","-","-","2 elements; together with repaired r12 it has no finite model of more than one thing, which counting shows"),
("105","r12.1","axiom","The pair determines its members","F(a,b,c) & F(d,e,c) -> a = d & b = c",F,"r12.1: b = c → b = e","not shown 95","-","slip of the pen: e was put above a struck b in the premise and the conclusion left; last letter is plainly c; p. 109 has b = b'"),
("105","r12.1","axiom","Repair check for L45: which conclusions of the form letter = letter are true","all equations of two of a..e, tested on a one-to-one numbering of integer pairs",F,"-","-","-","result is that of the repair; exactly a = d and b = e"),
("105","r13","step","The struck formula is contained in r12 (with b = e)","F(a,b,c) & F(a,d,c) -> b = d",H,"-","-","-","a reason for striking it"),
("105","r14–r15","equivalence","The formula of r14 says: the set of the pairs formed from the elements of a","x = {pairs (u,v), u, v in a} for all a of up to 3 elements",H,"-","-","-","pairs taken after Kuratowski for the test"),
("105","r18.1","other","Second condition of the definition of a function in b",r.D2asread,F,"r18.1: (Ev)(Ey) Φ(u,v,y) & y ε b → (Ev)(Ey)(Φ(u,v,y) & y ε b)","not shown 92","-","slip: a bracket after (Ey) and one after b are missing on the paper; y is unbound as written"),
("105","r16–r21","equivalence","Repair check for L49: the definition fits exactly the functions in a set","all 512 sets of pairs of 3 things: definition <-> map of a set x into itself",F,"-","-","-","result is that of the repair of r18; the values lie in the same set x as the arguments"),
("105","r17.1","other","The arrow in r17 is right, not the struck equivalence","the same with <-> in r17",H,"-","-","-","first (kept there): with the equivalence only 4 of 512 sets would be functions"),
("105","r20–r21","step","Equality of the pairs gives equality of the values","r20-r21 with repaired r12 -> v = w",H,"-","-","-","not said on the page; needs b = e in r12; 2 elements"),
]
X = [("102","r15–r16","other","Consistency is the same as satisfiability","-","depends on what consistency means; for derivability it is the completeness theorem, over infinite domains"),
("103","r05–r06","other","Whether every valid formula is derivable","-","a question on the page, no claim"),
("105","r11.1","reading","The struck beginning of a formula","-","first: breaks off, no complete formula")]
ks = sorted(r.R); assert len(ks) == len(L), (len(ks), len(L))
out = []; 
for k, (p, pl, kind, s, f, st, rep, ink, e, n) in zip(ks, L):
    ok, w = r.R[k](); assert ok or st != H, k
    out.append([k, p, pl, kind, s, f, "PASS" if ok else "FAIL", rep, ink, st, e, n])
for i, (p, pl, kind, s, f, n) in enumerate(X):
    out.append([f"L{len(ks)+1+i}", p, pl, kind, s, f, N, "-", "-", N, "-", n])
assert all(len(o) == 12 and not any("\t" in c or not c for c in o) for o in out)
open(os.path.join(h, "..", "ledger.tsv"), "w").write("".join("\t".join(o) + "\n" for o in out))
from collections import Counter
print(len(out), Counter(o[6] for o in out), Counter(o[9] for o in out), [o[0] for o in out if o[6] == "FAIL"])
