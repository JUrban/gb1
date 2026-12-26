# Proofs of pages 59–62

Rules used: propositional consequence, detachment, substitution, renaming, (∀) ∀xA(x)→A(a), (∃) A(a)→∃xA(x),
schemata 𝔄→𝔅(a) / 𝔄→∀x𝔅(x) and 𝔅(a)→𝔄 / ∃x𝔅(x)→𝔄, with a only at the argument place.

## 1. Derived generalisation (59, r02–r03)
Statement: from 𝔄(a) follows ∀x𝔄(x). Steps: 𝔄(a); (A∨¬A)→𝔄(a); (A∨¬A)→∀x𝔄(x) by the schema; A∨¬A; ∀x𝔄(x). L01.
Verdict: *complete as read* (the lines are filled in; the page names only the prefixed formula and its removal). Tacit: x not in 𝔄(a).

## 2. Why bound letters must differ (59, r06–r21, r27)
* Double sum as model, r06–r09: L02. One letter for both sums determines no value, r10: L03; example, r11–r15: L04.
* Same for ∀, r16–r21: three pairwise inequivalent formulas become the same one-letter formula: L05, L06, L08.
* 𝔄(x) is no formula, r22–r24: L07. Symbol Π(𝔄), r24–r27: L60 (not checkable), L09.
Verdict: *complete as read* (examples, not theorems).

## 3. Statements with several subjects (60, r01–r05)
r03–r04: L10. r05: the example of a mixed prefix, L11, L12. Verdict: *complete with the change of L11*.

## 4. The rule for ∃ and the necessity of its condition (60, r06–r19)
Formula and rule: L13, L15 (r06 calls them those of the all-sign: slip, L14).
Theorem: without the condition on a, 0=1 is derivable.
1. a=b→b=a, r10: L17.
2. Forbidden step to ∃x(x=b)→b=a, r12: L18.
3. Substitution, r13–r15: ∃x(x=0)→0=1. As noted (1 for b, 0 for a) it gives ∃x(x=1)→1=0: L19. Needed: 0 for b, 1 for a: L20.
4. a=0→∃x(x=0), r17: L21, L27; 0=0→∃x(x=0), r18: L22; 0=0, r19: L23.
5. Detachment ∃x(x=0), r19: L24, L26, L58, L59. 6. 0=1, r16 and r18: L25, L26, L28.
Verdict: *complete with the changes of L24/L25*, and with the slip of L19 put right in step 3 (it is on the paper).
The example shows that a must not stand in 𝔄; that a must not remain in 𝔅 is not shown on the page, but is true: L16.

## 5. Barbara (61, r03–r09, formula r20)
r05–r06: L29; r08: L30; r09: L31. Verdict: *complete as read*.
Formula r20, asserted only: with P, Q the premises, P→(A(a)→B(a)); Q→(B(a)→C(a)); P&Q→(A(a)→C(a)); schema. L39, L41.
Verdict: *gap on the page* (no proof written); true, the proof is in L39.

## 6. Darii (61, r10–r17, formula r21)
r13: L32; r14: L33; r15: L34; r16: L36; r17: L37; second premise with ℭ: L38. Verdict: *complete as read*, but for one
opening bracket not written in r16 (L35).
Formula r21, asserted only. With P the first premise and G the conclusion: A(a)&C(a)→(P→G); schema for ∃;
exchange of antecedents. L40, L41. Verdict: *gap on the page*; true, the proof is in L40.

## 7. Exchange of all-signs (62, r02–r12)
Statement: ∀x∀yA(x,y)→∀y∀xA(x,y). r02: L42; r03: L43; r05: L44; r06: L45; r07: L46; r08: L47; r09: L48; r10: L49; r12: L50.
Whole: L51. Verdict: *complete as read*. The order of the three renamings is the only one of six that works.
Only this direction is stated; the converse is the same formula with other letters (L57).

## 8. The letters a and x are not special (62, r13–r20)
Statement: from 𝔄→𝔅(b), b only at its place, y not in 𝔅(b), follows 𝔄→∀y𝔅(y); likewise for ∃.
Beginning on page 66 (a new c for a; a for b; x and y exchanged; schema); then r15: a for c again, L53; r15–r16: x and y
exchanged; r17: L52, L56. Other letters, r18–r19: L54. For ∃, r20: L55.
Verdict: *gap at the first step* on this page alone; *complete* with page 66. Checked on a sample formula, not for arbitrary ones.

## The lecture account
`lecture/lecture.md` agrees with the calculation on all these points (inference stroke, both slips on 60, the link of 62 with 66).
To add: its reference for the necessity of the condition covers only the case that a stands in the other member (L16).
