"""Writes ledger.tsv from the lines below; the results come from run_all.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run_all import CL
R = {n: g() for n, g in CL}
N = """L01|080|r04-r05|arithmetic|a<c is defined by the existence of x with a+x=c|a<c iff ex x. a+x=c, over 1..12|numbers have to begin with 1; with 0 the definition gives a<=c
L02|080|r06-r07|arithmetic|the associative law, written with the relation of sum|P(a,b,c) & P(c,d,r) & P(b,d,s) -> P(a,s,r), P(x,y,z): x+y=z|the third place in the second member is corrected on the paper (r written over it); the corrected letter is the one that works
L03|080|r08|arithmetic|the commutative law|P(a,b,c) -> P(b,a,c), P the sum|-
L04|080|r09|arithmetic|every two things have a sum|all x. all y. ex z. P(x,y,z), P the sum|-
L05|080|r10|arithmetic|the smaller-relation is transitive|a<b & b<c -> a<c|the theorem to be proved
L06|080|r11-r12|step|these rows are r10 with the definition r04 put in|(ex x. P(a,x,b)) & (ex y. P(b,y,c)) -> (ex z. P(a,z,c))|-
L07|080|r13-r14|step|the formula comes from the associative law by substitution|P(a,r,b) & P(b,s,c) & P(r,s,d) -> P(a,d,c)|the page does not name the step; the substitution was found by comparing the two formulas
L08|080|r15-r16|step|r13-r14 transformed by exportation|P(r,s,d) -> (P(a,r,b) & P(b,s,c) -> P(a,d,c))|-
L09|080|r17|step|d may be bound by the existential sign on both sides|(all d. r15-16) -> ((ex z. P(r,s,z)) -> (ex z. (P(a,r,b) & P(b,s,c) -> P(a,z,c))))|finite check, not a proof
L10|080|r18|step|the left side comes from r09|(all x. all y. ex z. P(x,y,z)) -> (ex z. P(r,s,z))|finite check; it is the axiom (x)A(x)->A(a) used twice
L11|080|r19-r20|step|r20 follows by the rule of detachment|mp(r18 left, r18 left -> r20, r20)|-
L12|081|r02-r03|step|r20 of page 80 is transformed: the existential sign goes to the right member|(ex z. (F -> G(z))) <-> (F -> (ex z. G(z)))|finite check
L13|081|r04-r06|step|two uses of the scheme for the existential sign, with exportation and importation, give r06|(all r. all s. (F(r) & G(s) -> H)) -> ((ex x. F(x)) & (ex y. G(y)) -> H)|finite check
L14|081|r06|provable|the theorem follows from the associative law and r09|all relations P on 2 elements, all functional P on 3, with both laws: smaller-relation transitive|evidence; the proof is L07-L13
L15|081|r07|other|the commutative law is not used|models of L14 without the commutative law: smaller-relation transitive|confirms the machine-read words of the remark
L16|081|r13|axiom|incidence holds only between a point and a line|all x. all y. (Inc(x,y) -> Pu(x) & Gr(y))|true in three finite geometries
L17|081|r14.1|axiom|the axiom of the line through two points, as transcribed|all z. all x. all y. (Pu(x) & Gr(y) -> (ex x. (Inc(x,z) & Inc(y,z))))|as transcribed z stays free and a line y would be incident with z, against r13; the first formalisation was kept
L18|081|r15-r17|axiom|two different points have at most one line in common|all x. all y. all z. all u. (~(x=y) & Inc(x,z) & Inc(y,z) & Inc(x,u) & Inc(y,u) -> z=u)|r15 is an insertion belonging to the prefix of r16, already taken up in the transcription of r16
L19|081|r20|provable|question of consistency: a formula and its negation are not both derivable|-|a statement about all derivations; the page only poses the question
L20|081|r21|domain|formulas with quantifiers are replaced by the bare predicate letter|drop variables and quantifiers = truth value on one element|-
L21|082|r01|step|the axiom goes over into A -> A|drop((all x. A(x)) -> A(a)) = A -> A, tautology|-
L22|082|r02-r03|step|the scheme brings no change at all|drop(A -> B(a)) = drop(A -> (all x. B(x)))|-
L23|082|r02.5-r04.2|provable|only identical formulas are obtained|-|a statement about all derivations; the parts are L20-L22
L24|082|r07-r09|domain|the formula is 1-valid|(all x. A(x)) v ~A(a), 1 element|-
L25|082|r07-r09|domain|the formula is not 2-valid|(all x. A(x)) v ~A(a), 2 elements: countermodel|-
L26|082|r10-r11|domain|the formula is 2-valid|(all x. A(x)) v (all x. (~A(x) v B(x))) v (all x. (~A(x) v ~B(x))), 2 elements|-
L27|082|r10-r11|domain|the formula is not 3-valid|the same, 3 elements: countermodel|confirms the doubtful number word r11.5
L28|082|r12-r17|other|application to finite domains must give back formulas of the propositional calculus|-|called heuristic on the page
L29|082|r20|domain|the universal quantifier on two things is a conjunction|all x. A(x) iff A1 & A2|-
L30|082|r21|domain|the existential quantifier on two things is a disjunction|ex x. A(x) iff A1 v A2|-
L31|083|r07|provable|the example formula, which stands on the paper and not in the transcription, is a provable formula|(ex x. all y. A(x,y)) -> (all y. ex x. A(x,y))|the note of the row says it was left out; read in the ink
L32|083|r07-r08|step|the outer quantifiers are replaced on the domain 1, 2|expansion of L31 = ((all y. A(1,y)) v (all y. A(2,y))) -> ((ex x. A(x,1)) & (ex x. A(x,2)))|proves from the other side which formula stands in r07
L33|083|r08-r09|step|the inner quantifiers are replaced|expansion = (A11 & A12) v (A21 & A22) -> (A11 v A21) & (A12 v A22)|-
L34|083|r09-r10|provable|the result is an identical formula|(A11 & A12) v (A21 & A22) -> (A11 v A21) & (A12 v A22)|-
L35|083|r11|equivalence|negation of a universal formula|~(all x. A(x)) <-> (ex x. ~A(x))|-
L36|083|r12.1|equivalence|the two-element form of r11, an identical formula|~(A1 v A2) <-> ~A1 v ~A2|a second single change (& on the right) gives a tautology too, but not the expansion of r11, and is not in the ink
L37|083|r13|equivalence|a member without the variable is drawn out of the universal quantifier|(all x. (A v B(x))) <-> A v (all x. B(x))|-
L38|083|r14.1|equivalence|the two-element form of r13, an identical formula|(A v B1) & (A v B2) <-> A v (B1 & B2)|-
L39|083|r16|axiom|the initial formula for the universal sign|(all x. A(x)) -> A(a)|the struck formulas before r16 and r17 are not in the text and were not checked
L40|083|r17.1|step|r16 on two things with a = 1, an identical formula|A1 v A2 -> A1|-
L41|083|r18.1|step|r16 on two things with a = 2, an identical formula|A1 v A2 -> A2|-
L42|083|r19-r20|step|if both premises are 2-valid so is the conclusion with the conjunction|A -> B1, A -> B2 give A -> B1 & B2|-"""
X = {"L17": (r"r14.1: \frGr-reading Gr(y), (Ex) → Pu(y), (Ez)".replace(r"\frGr-reading ", ""), "shown, 98"),
     "L36": ("r12.1: A1 v A2 under the left bar → A1 & A2", "shown, 98"),
     "L40": ("r17.1: A1 v A2 → A1 & A2", "shown, 97"), "L41": ("r18.1: A1 v A2 → A1 & A2", "shown, 97")}
out = []
for l in N.split("\n"):
    i, pg, pl, k, a, c, note = l.split("|")
    if i not in R: res, st = "not checkable", "not checkable"
    else:
        res = "PASS" if R[i][0] else "FAIL"; st = "holds as read" if R[i][0] else "holds with a change the ink shows"
        note = R[i][1] + ("" if note == "-" else ". " + note)
    rep, ink = X.get(i, ("-", "-"))
    if i == "L31": rep, ink, st = "r07: formula missing after token 2 → formula of this line", "shown, 97", "holds with a change the ink shows"
    assert (res == "FAIL") == (i in X)
    out.append("\t".join([i, pg, pl, k, a, c, res, rep, ink, st, "-", note]))
assert all(x.count("\t") == 11 for x in out)
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ledger.tsv"), "w").write("\n".join(out) + "\n")
from collections import Counter
print(len(out), Counter(x.split("\t")[6] for x in out))
