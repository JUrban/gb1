"""Writes ledger.tsv from the table below and the results of run_all.py."""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from run_all import results
R = results()
h, c = "holds as read", "holds with a change the ink shows"
T = [
("38","r02, r06–r08","equivalence","The sentences a_0→a_k and a_{k+1}→a_k generate the closed system: 1) a_0→a_k and a_{k+n}→a_k, 2) the trivial sentences and those got from 1) by the immediate inference","for every left side S ⊆ {0..9}: closure of S under r02 = S ∪ {right members of 1) with left member in S}","The formula right of the words of r06 is only in the row note of text.md, not in the tokens; it was used."),
("38","r04–r05","count","The drawing shows the sentences of r02 for the points 0 to 4","arcs {0→1,0→2,0→3,0→4,4→3,3→2,2→1} = start(4)+down(4)","Arrows entered from the photograph, so this checks my view of the drawing too."),
("38","r12–r13","step","Every sentence a_0→a_k depends on the others, namely on a_0→a_{k+l} and a_{k+l}→a_k","s({0},k) from [s({0},k+l), s({k+l},k)], k,l = 1..8","The l is plain in the ink here (tall loop), twice; the second is written over something."),
("38","r14.8","step","After striking out, only the sentences a_{k+l}→a_k, k = 1,2,…, are left (none of them depends on the rest)","full(12) = all a_{k+l}→a_k, l ≥ 1: is each independent of the others?","With l = 2 the sentence is itself struck out by the same method. Row r02 and p. 39 r12 have k+1 too.",
   r"r14.8: $a_{k+l} \seq a_k$ → $a_{k+1} \seq a_k$","shown 97",c),
("38","r15–r16","step","The remaining sentences are not a complete axiom system: a_0→a_1 cannot be derived from them","1 not in the closure of {0} under a_{k+1}→a_k","Holds with k+l as well."),
("38","r17–r22","equivalence","a_0→a_1, a_0a_1→a_2, …, a_0…a_{k-1}→a_k together with a_{k+1}→a_k is an axiom system of the same closed system","initial(12)+down(12) and start(12)+down(12) derive each other","Indices up to 12; the induction is evident and the same for every k."),
("38","r17–r22","provable","The sentences of this system are independent","no sentence of initial(12)+down(12) lies in the closure of its left side under the others","Up to 12 by program; for all k by the models {0..k-1} (p. 39) and {k+1}, the latter not on the page."),
("38","r16","other","The new system has to admit sentences that arise from others by adding members on the left (the word before Sätze)","each a_0…a_{k-1}→a_k, k ≥ 2, is a_0→a_k with members added","Supports what the doubt on record says of r16.12 (the definition is on p. 37); not repeated as a doubt."),
("39","r04.7","other","The meaning of a_0…a_{k-1}→a_k: if a_0…a_{k-1} belong to the set, then [r04.7] must belong to it too","what belongs to the set is a name a_i: is '→ a_k' such a name?","The calculation is slight: a check of form, not of truth.",
   r"r04.7: $\seq a_k$ → $a_k$","shown 97",c),
("39","r05–r06, r12","provable","a_0a_1a_2a_3a_4→a_5 is independent of all the others","5 not in the closure of {0..4} under the other sentences (indices 0..12)","For all indices by the model {0..4}: L11 (repaired), L13, L14."),
("39","r09.1","step","The first axioms are true in {0,1,2,3,4}: r09 as transcribed, k = 1,2,3,4","s(range(5),5) true in {0..4}?","As transcribed the formula has no k and contradicts r12.4 on the same page.",
   r"r09.1: $a_0 a_1 a_2 a_3 a_4 \seq a_5, k = 1, 2, 3 ,4$ → $a_0 \dots a_{k-1} \seq a_k , \ k = 1, \dots , 4$","shown 98",c),
("39","r09–r10","step","… because the a_k in question belong to the set","k in {0..4} for k = 1..4","The words r10.1 and r10.4 are doubts on record; the reason given is right."),
("39","r10–r11","step","The sentences for k ≥ 6 are true too, because they demand something only if 5 belongs to the set","s(range(k),k) true in {0..4}, 5 among the left members, k = 6..40","The bound 6 is exact: k = 5 fails."),
("39","r11–r12","step","The axioms a_{k+1}→a_k are true in {0..4}","down(40) true in {0..4}","-"),
("39","r12","step","But a_0a_1a_2a_3a_4→a_5 is not true","s(range(5),5) false in {0..4}","-"),
("39","r05","provable","The case k = 5 stands for every k","{0..k-1} makes only the k-th sentence false, k = 1..20","-"),
("39","r13–r18","axiom","a_{3/4}→a_{7/8} is one of the sentences a_{p/q}→a_{p'/q'} with p/q < p'/q', q = 2^n, p = 0..q","3/4 < 7/8 and both in dy(3)","The tokens of r17 and r18 repeat the 7/8 (its fraction has a box of its own)."),
("39","r19","provable","By the method of striking out nothing at all is left of this system","each a_x→a_y (x<y, denominators ≤ 8) follows from sentences in which a denominator 16 or 32 occurs","For all: between x and y lies a point z of larger denominator, a_x→a_z, a_z→a_y; so any finite number can be struck."),
("40","r02–r07","count","The rows go by denominators (the bracket at r02 names denominator 1)","largest denominator in each row = 1; 2; 4; 8; 8","Supports the bracketed word r02.2."),
("40","r02–r07","other","The formulas follow one rule: from neighbours l, r with middle m the two sentences a_l a_r→a_m and a_m→a_r","15 sentences of r02–r07 = bisect(3)","All fractions of the machine reading confirmed, one by one."),
("40","r01–r08","equivalence","This is an axiom system for the system of p. 39","rows up to denominator 8 derive exactly the a_x→a_y, x<y, of denominators 1, 2, 4, 8","Checked level by level up to 8."),
("40","r01–r08","provable","The axiom system is independent","bisect(5): no sentence in the closure of its left side under the other 62","Models {l} and {l}∪[r,1] do it for every level. No proof on the page."),
("40","r11","count","The drawing shows the bisection of the line from 0 to 1","1+4 arcs above, 2+8 below = 1+2+4+8","The arcs are counted by eye; the sum is all the program adds."),
("40","r18–r20","step","Schema for the conjunction: from A→B and A→C to A→B&C (German letters)","follows([A->B, A->C], A->B&C)","-"),
("40","r18–r20","step","Schema for the disjunction: from B→A and C→A to B∨C→A (German letters)","follows([B->A, C->A], B|C->A)","-"),
("40","r24.1","axiom","The formula III 3) reads as in r24","taut((B -> A) -> ((B -> A) -> (B | C -> A)))","III 3) stands with C on p. 22, on p. 42 and in row N5 of the notation sheet.",
   r"r24.1: $(B \seq A) \seq ((B \seq A) \seq (B \lor C \seq A))$ → $(B \seq A) \seq ((C \seq A) \seq (B \lor C \seq A))$","shown 98",c),
("40","r25","provable","B∨C→{(B→A)→((…→A)→A)} is provable","taut(B | C -> ((B -> A) -> ((C | C -> A) -> A))), one closing bracket left out; and the form with a single C derived from I and the schema","The surplus bracket had to be dropped: it is on the paper (4 opening, 5 closing). C∨C→A and C→A are equivalent, so the calculation does not decide; the row image shows one C, as the doubt on record says."),
("40","r25","step","To get III 3) it is enough to prove r25","r25 (single C) -> r24 (with C), proved from group I alone","Permutation of premisses. Uses L26."),
("40","r21; p. 41 r02","provable","The schema for the disjunction can replace III 3): r25 comes by the schema and the formulas I","III 3) derived from I 1–4 and the disjunction schema, each step checked","I 4 taken as (B→C)→((A→B)→(A→C)), the machine row of p. 22; the T row there, (B→C)→((A→C)→(B→C)), is only an instance of I 1 (see method.md)."),
("41","r04–r06","step","Two-premiss schema for the conjunction: from A→(A'→B) and A→(A'→C) to A→(A'→B&C) (German letters)","follows([A->(A1->B), A->(A1->C)], A->(A1->B&C))","-"),
("41","r04–r05","provable","One has A→(B→A) and A→(B→B), the two premisses of the schema","both derived from I; instance_of the premisses with A'=B, B=A, C=B","-"),
("41","r07.1","step","From them the schema gives the formula r07","schema applied to r04.5, r05.2 = 'A | (B -> A & B)' ?","As transcribed it is false for A false, B true.",
   r"r07.1: $A \lor (B \seq A\& B)$ → $A \seq (B \seq A\& B)$","shown 98",c),
("41","r08","provable","From this formula and I one gets II 3)","(A->B)->((A->C)->(A->B&C)) derived from I and A->(B->A&B)","Uses the arrow of L32."),
("41","r09","provable","The schema of p. 40 is not enough in place of II 3)","table r15–r22: w for I, II 1–2, III 1–3, kept by both schemata and detachment; II 3) for A=w, B=a, C=b gives f","Holds for groups I–III. With group IV added the schema does give II 3) (line X1 of run_all: B∼(B→C) does the work of B&C), and no table entry for a∼b satisfies IV (X2). The page does not mention IV."),
("41","r10–r12, r14","provable","With the schema in place of II 3) the formula p&(q∨r)→(p&q)∨(p&r) is no longer derivable","derived from I–III with II 3); in the table f for p=a, q=b, r=c","Same limit as L34."),
("41","r13.5","provable","The dual formula r13 is derivable with II 3) and no longer derivable with the schema","taut((p|q)&(p|r) -> p&(q&r)) and = dual of r12","Repaired: derived from I–III with II 3); in the table a for p=a, q=b, r=c. Page 42 speaks of the formulas of the distributive law.",
   r"r13.5: $(p\lor q) \& (p \lor r) \seq p \& (q\& r)$ → $(p\lor q) \& (p \lor r) \seq p \lor (q\& r)$","shown 97",c),
("41","r17–r18","table","x→x = f→x = w; for x≠y, x≠f: x→y = y","each of the 25 pairs gets exactly one value","-"),
("41","r19","table","In particular always x→w = w and w→x = x","all five values","-"),
("41","r20–r22","table","w&x = x∨f = x&x = x∨x = x; f&x = f, w∨x = w; commutative; for different x, y among a, b, c: x&y = f, x∨y = w","each of the 25 pairs gets exactly one value for & and for ∨","The marked word r21.2 is needed: without commutativity entries stay empty."),
("41","r23–r24","provable","The independence still holds if w, f are added with A→w, f→A, w→A∨Ā, A&Ā→f","the four formulas have the value w for all five values, negation as in the first row of p. 42; II 3) still f","r24 alone does not fix the negation, p. 42 does (f, w exchanged; a, b, c turned round)."),
("40","r09–r13","provable","The question whether an independent system can always be made","-","A question about all infinite systems; the page leaves it open."),
]
out = []
for i, t in enumerate(T, 1):
    k = f"L{i:02d}"; pg, pl, kind, says, given, note = t[:6]; rep, ink, st = t[6:] if len(t) > 6 else ("-", "-", h)
    res = R[k][0] if k in R else "not checkable"
    if res == "not checkable": st = res
    assert (res == "FAIL") == (len(t) > 6), k
    row = [k, pg, pl, kind, says, given, res, rep, ink, st, "-", note]
    assert len(row) == 12 and not any("\t" in x or "\n" in x for x in row); out.append("\t".join(row))
open(os.path.join(H, "..", "ledger.tsv"), "w", encoding="utf-8").write("\n".join(out) + "\n")
print(len(out), {x: sum(r.split("\t")[6] == x for r in out) for x in ("PASS", "FAIL", "not checkable")})
