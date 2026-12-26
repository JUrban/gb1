"""Joins the description of each claim with the result of its check: writes ledger.tsv."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from claims import C
H="holds as read"; W="holds with a change the ink shows"; P="fails on the paper"
# kind | page asserts | claim given to the program | repair | ink | status | note
M=r"""provable|a formula at disposal for deriving A -> nnA|(A -> nA) -> nA)|r02.1: opening bracket missing -> $(A \seq \overline{A}) \seq \overline{A}$|shown 99|W|transcribed row, so a doubt; the paper has the bracket, only the typed formula lacks it
provable|A -> nnA is derivable from contraposition and (A -> nA) -> nA|the whole chain r05, r07, r09, r10, r12, r14 with I 1|-|-|W|r12 taken with the bracket of L06; I 1 and the chain rule are used besides the two formulas named
step|derived rule: from A->B and B->C follows A->C|premisses and conclusion, reduced to I 4 and detachment|-|-|H|r08 is only the inference stroke
step|B -> (nB -> nA) follows from the two formulas above it|chain(B->(A->B), (A->B)->(nB->nA))|-|-|H|-
step|A -> (nA -> nnA) follows by substitution|substitution B:=A, A:=nA in r09|-|-|H|-
axiom|instance of (A -> nA) -> nA|nA -> nnA) -> nnA|r12.1: opening bracket missing -> $\underline{(\overline{A} \seq \overline{\overline{A}}) \seq \overline{\overline{A}}}$|shown 99|W|transcribed row, so a doubt; bracket plain on the paper
step|A -> nnA follows from r10 and r12|chain(r10, r12)|-|-|W|r12 with the bracket of L06
axiom|starting formula of the second derivation|(nA -> nB) -> (B -> A)|-|-|H|row r15 is the right half of this formula, nothing missing
provable|nB -> (B -> A) is derived first|chain(nB -> (nA -> nB), r16)|-|-|H|the page does not write the I 1 instance down
step|follows from r17 by substitution|substitution B:=nA, A:=nnnA in r17|-|-|H|-
axiom|instance of r16|substitution B:=nnA in r16|-|-|H|-
step|follows from r19 and r20|chain(r19, r20)|-|-|H|-
axiom|instance of the contraction formula|instance of (A->(A->B))->(A->B)|-|-|H|-
step|nnA -> A follows from r22 and r23|detachment|-|-|H|-
step|nnnA -> nA by substitution from r25|substitution A:=nA|-|-|H|-
axiom|instance of r16|substitution A:=nnA, B:=A in r16|-|-|H|-
step|A -> nnA follows from r26 and r27|detachment|-|-|H|-
step|(A->B) -> (nnA->nnB) is obtained with the help of a numbered formula of group I|derivation from r25, r29 with I 4|r30.5: i -> $I$|shown 98|H|the numeral is a longhand I with bars and the 4 is right: the step needs the fourth formula of group I (I 3 only to permute it)
axiom|instance of r16|substitution A:=nA, B:=nB in r16|-|-|H|-
step|contraposition follows from r30 and r31|chain(r30, r31)|-|-|H|-
provable|(A -> nA) -> nA is derivable from A -> nnA|the whole derivation r03-r20|r05.1: inner $B$ -> $\overline{B}$|not shown 97|P|every step goes through once the pen slip of r05 (L24) is mended; the struck versions r07, r11, r13 are left out
step|nA -> (A -> nB) is available|I 3 on page 26 r09 renamed|-|-|H|also r17 of page 26 with I 3 and a double negation
step|follows from r03|prefix A to both sides of r03|-|-|H|-
axiom|instance of the contraction formula, the middle premiss|(A -> (A -> B)) -> (A -> nB)|r05.1: inner $B$ -> $\overline{B}$|not shown 97|P|first formalisation A -> ((A->B) -> (A->nB)), grouped to the right, was wrong (it fails as well): the outer bracket is left out on the paper. The first B has no bar in the ink, the last one has: slip of the pen, meant is nB
step|follows from r04 and r05|chain(r04, r05)|r05.1: inner $B$ -> $\overline{B}$|not shown 97|P|consequence of L24; with nB in r05 the step is in order, r06 itself is right
axiom|instance of contraposition|instance of (A->B)->(nB->nA)|-|-|H|-
step|follows from r06 and r08|chain(r06, r08)|-|-|H|-
axiom|instance of a formula of group I|instance of (B->C)->((A->B)->(A->C))|-|-|H|evidence for the damaged fourth formula of group I on page 22: a direct instance if that formula is (B->C)->((A->B)->(A->C)), as the machine-read row there has it; with the order of page 29 r22 one use of I 3 more
step|follows from r09 and r10|chain(r09, r10)|-|-|H|belongs to the version he crossed out
step|follows from r12|I 3 on r12, then B -> nnB detached|-|-|H|belongs to the version he crossed out
step|application of a numbered formula of group I and detachment give nnB -> ((A->nA)->nA)|I 3 on r09, detachment|r15.3: i -> $I$|shown 98|H|only the third formula of I gives the step; longhand I with bars, then 3)
step|follows from r16 and B -> nnB|chain(r17, r16)|-|-|H|-
step|putting A -> nnA for B gives the result|substitution in r19, detachment with A -> nnA|-|-|H|-
provable|this formula can replace the third formula under II|II 3 derivable after replacing it by A -> (B -> A v B)|r03.1: $\lor$ -> $\&$: $A \seq (B \seq A \& B)$|shown 99|W|transcribed row, so a doubt; the sign is his & and not v. Refuted by a two-valued table in which A & B is always false
provable|the formula of group I that becomes dispensable|B -> (B -> A)|r04.6: first $B$ -> $A$: $A \seq (B \seq A)$|shown 99|W|transcribed row, so a doubt; the first letter is a plain A
step|after the replacement A -> (B -> A) is dispensable|derivation from A->(B->A&B), A&B->A by I 3, I 4|-|-|W|uses the changes of L34 and L35; I 1 and I 2 are not used
other|the dual relation to III would be lost by the replacement|structural dual of II 1-3 against III 1-3|-|-|H|r03 taken with &; first word of r05 uncertain, the claim does not depend on it
equivalence|follows from III 1 when nA v B is replaced by A -> B|nB -> (A -> B)|r08.1: $\overline{B}$ -> $\overline{A}$: $\overline{A} \to (A \to B)$|shown 99|W|letter under the bar is A, the same A as in the bracket
equivalence|follows from III 2 by the same replacement|B -> (A -> B)|-|-|H|-
equivalence|follows from III 3 by the same replacement|(nA -> C) -> ((B -> B) -> ((A -> B) -> C))|r10.1: $(B \to B)$ -> $(B \to C)$|shown 99|W|second letter in the bracket is the same C as in the first and last bracket
provable|formula belonging to the system S I|((A -> B) -> C) -> (nA -> C)|-|-|H|I 4 applied to r08 (with nA)
provable|formula belonging to the system S I|((A -> B) -> C) -> (B -> C)|-|-|H|I 4 applied to r09
equivalence|relation of III to a system considered before|r11, r12, r10 = the three formulas of S I on page 21|r06.9: unread -> $I$|shown 96|W|r10 with the change of L40; ink S and a longhand I with bars: S I, the name used on page 21
table|the three formulas for o correspond to those for v|all 16 truth functions against the three formulas|-|-|H|in r16 a sign before the second arrow is overwritten; grouping to the right
step|A v B -> A o B results|III 3 with A o B for C, two detachments|-|-|H|-
step|A o B -> A v B results|r16 with A v B for C, two detachments|-|-|H|-
step|whoever has A o (A->B) gets A v (A->B)|r19 with A->B for B, detachment|-|-|H|A v (A->B) is the formula page 24 shows not to follow from I-IV
step|two or-connectives that satisfy the formulas are equivalent|from the formulas for O and P: O -> P and P -> O|-|-|H|words of r21-r22 partly doubtful; the claim is taken from what is legible
table|value of A -> B|Max(B - A, B)|r09.1: second place $B$ -> $0$: $A \seq B = {\rm Max}((B - A), 0)$|shown 99|W|transcribed row, so a doubt; ink a plain 0, like the 0 of r08
provable|contraction is independent of the other formulas of I-IV|value 0 of 13 formulas, value not 0 of r02|-|-|W|r09 with the 0 of L49; no countermodel at values k/12, a proof for all values of [0,1] is in proofs.md; IV 3 with A ~ B at the end (page 22 is typed with C); I 4 taken in both orders
step|0 is the distinguished value|detachment keeps the value 0|-|-|W|r09 with the 0 of L49; with r09 as transcribed it also keeps it, but I 1 is not 0
table|the example has the value 0|A -> (B -> A)|-|-|W|r09 with the 0 of L49; fails with r09 as transcribed
arithmetic|the value is the maximum of the three lines after the brace, which is 0|Max((A-B)-A, 0-A, 0) = 0|-|-|W|r13, r14, r16, r17 read as one brace; r09 with the 0 of L49
table|the formula always has the value 0|(A->B)->((B->C)->(A->C))|-|-|W|r09 with the 0 of L49. The ink of r18 plainly shows another formula, III 3: (A->C)->((B->C)->(AvB->C)); it is also always 0, so the calculation does not require the change and no doubt is entered
arithmetic|value of the contraction formula at A = 1/2, B = 1|((A->(A->B))->(A->B)) = (1-1/2)-((1-1/2)-1/2)|-|-|W|r09 with the 0 of L49; with r09 as transcribed the value would be 1
arithmetic|the value is 1/2 and not 0|1/2 - 0 = 1/2|-|-|H|-
arithmetic|difference of the two values|(C-A)-(C-B) = B-A|-|-|H|-
table|(B->C)->(A->C) is B-A, or 0, or C-A with B >= C >= A|all orders of A, B, C on the grid|-|-|W|r09 with the 0 of L49
table|the whole expression is 0 since B-A >= C-A|(A->B)->((B->C)->(A->C))|-|-|W|r09 with the 0 of L49; the first bracket of r22 opens the remark that closes in r26""".split("\n")
if __name__=="__main__":
    assert len(M)==len(C),(len(M),len(C))
    S={"H":H,"W":W,"P":P}; out=[]; n={}
    for i,((p,r,f),m) in enumerate(zip(C,M),1):
        k,a,c,rep,ink,st,note=m.split("|") if m.count("|")==6 else (_ for _ in ()).throw(ValueError(m))
        res="PASS" if f()[0] else "FAIL"; n[res]=n.get(res,0)+1
        out.append("\t".join([f"L{i:02d}",p,r,k,a,c,res,rep,ink,S[st],"-",note]))
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","ledger.tsv"),"w",encoding="utf-8").write("\n".join(out)+"\n"); print(n)
