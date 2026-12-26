# Proofs of pages 38-41

"Page" marks a step of the text, "Rec." one supplied here. L-numbers: `ledger.tsv`. "Computed" ranges are finite; the
general argument is given beside them where there is one.

A sentence K->b (K finite) follows from a system S by trivial sentences, adding premises and syllogism exactly if b lies in
the smallest set that contains K and respects S. Soundness (used on p. 39 without mention): L14.

## 1. Closed system of the first example (p. 38, r01-r10)
S0 = {a_0->a_k, a_{k+1}->a_k : k>=1}. Its closure: 1) a_0->a_k, a_{k+n}->a_k (k,n>=1); 2) the trivial sentences **and** those
got from 1) by adding premises.
1. Page r02-r05: the system and its drawing. L01.
2. 1) is derivable: chains. L02.
3. Nothing else is. Rec.: the smallest set respecting S0 around K is everything if 0 is in K, otherwise K with {1,...,max K}
   (K itself if empty). Hence b is in K, or comes from one element of K by a sentence of 1). L03, L04, L05.

Verdict: *complete with the changes of L03, L04, L05*. As transcribed it fails: a_0->a_1 would not be in the closed system.

## 2. Striking out fails (p. 38, r11-r16)
1. a_0->a_k follows from a_0->a_{k+l}, a_{k+l}->a_k. L06.
2. What cannot be struck is exactly a_{k+1}->a_k. L07, L08.
3. That remainder is incomplete: {0} respects it and violates a_0->a_1. L09.

Verdict: *complete with the change of L07/L08* (index 1). Rec., only argued: no independent system of sentences with ONE
premise exists. It needs infinitely many a_0->a_m (with finitely many, {0,...,max m} is a model that violates a later one);
but a_M->a_m, m<M, is derivable without any sentence from a_0, so each smaller one is superfluous.

## 3. An independent system (p. 38, r16 - p. 39, r12)
S1 = {a_0...a_{k-1}->a_k, a_{k+1}->a_k : k>=1}.
1. Sentences with superfluous premises are used: L12; the first cases: L13.
2. Same closure as S0: L10. Rec.: a_0->a_1 is the case k=1; from a_0->a_1,...,a_0->a_{k-1} and the k-th axiom, a_0->a_k.
   Conversely add premises to a_0->a_k.
3. Independence, page 39, for k=5. Sentences are read as statements about a set (r01-r04, L14, L15). Set: {0,1,2,3,4} (r07-r08).
   a) k=1,...,4 satisfied, conclusion in the set (r08-r10): L16 (fails as transcribed), L17, L18.
   b) k>=6 satisfied, premise 5 is missing (r10-r11): L19.
   c) a_{k+1}->a_k satisfied (r11-r12): L20.
   d) a_0...a_4->a_5 not satisfied (r12): L21. So L22. Any k goes the same way, with {0,...,k-1}: L11.
4. *Gap*: the independence of a_{k+1}->a_k is not treated. Rec.: the set {k+1}; every other axiom has a premise outside
   it. L23, L11.

Verdict: *complete with the change of L16/L17* for the first family; *gap at step 4*, closed by L23.

## 4. Second example (p. 39, r13 - p. 40, r11)
a_x for x = p/2^n in [0,1]; a_x->a_y for x<y.
1. Instance 3/4, 7/8: L24.
2. Page r19: nothing remains, since a_x->a_y is a chain over the midpoint. L25; the argument holds for all x<y.
3. Page 40: a_0->a_1 and, for each interval (l,r) got by repeated halving with midpoint m, a_l a_r->a_m and a_m->a_r. L26, L31, drawing L32, continuation L30.
4. Not proved on the page. Sound: L27. Complete, Rec.: from a_l->a_r and a_l a_r->a_m follows a_l->a_m, and a_m->a_r is an axiom; so by
   induction neighbours of every denominator are joined, then chains. L28, L30.
5. Independent, Rec.: {0} violates only a_0->a_1; {m} only a_m->a_r; {l} with all x>=r only a_l a_r->a_m. For the last: another
   axiom a_{l'} a_{r'}->a_{m'} violated there would have premises l and r'>r, with m' between l and r; but r' > r with the same
   left end gives m' >= r. If l is a midpoint, a_l->a_{r'} has r'>=r. L29, L30.

Verdict: statement right as read; *gap*: completeness and independence are asserted without proof, closed by 4 and 5.
The question of r09-r14 has no answer on the page (L63).

## 5. The schema for v replaces III 3) (p. 40, r15 - p. 41, r02)
Schemata: L33, L34. III 3): L36.
1. It suffices to prove BvC->{(B->A)->((C->A)->A)}: L38, L39, L40. (One bracket too many on the paper: L37.)
2. Rec. of p. 41 r02: B->D and C->D from I, with D = (B->A)->((C->A)->A); the schema gives BvC->D. L41.
3. Exchange of premises gives III 3). L35.

Verdict: *complete as read* for the claim, the details of step 2 being left to the hearer. The single C is what the ink has; with the
transcribed CvC the claim still holds by way of the schema (L39), but not by I alone (L40).

## 6. A stronger schema for & would replace II 3) (p. 41, r03-r08)
1. A->(B->A), A->(B->B): L42. 2. The schema, a right rule (L45), gives A->(B->A&B): L43. 3. With I follows II 3): L44.

Verdict: *complete as read*; step 3 only stated on the page, derivation in L44.

## 7. The simple schema does not (p. 41, r09-r22)
1. The table is complete and without contradiction: L46, L47; commutativity is needed for that: L48.
2. I, II 1), 2), III 1)-3) have the value w; detachment and both schemata keep it: L50, L51, L52. Rec.: the page does not say this.
3. The two distributive formulas, dual to each other (L57), get f and a for p,q,r = a,b,c: L55, L56. II 3) gets f: L53.
4. "No longer": with II 3) both are derivable: L58. The stronger schema of section 6 does not keep w: L54.

Verdict: *complete as read*; the text gives the table and leaves steps 2 and 3 to be computed. Tacit: group IV is left out (L61). With IV
the simple schema yields II 3), so the claim would be false for the whole system of p. 22 less II 3).

## 8. Remark (p. 41, r23-r24)
Adding w, f and the four formulas changes nothing: L59, L60, with the negation of p. 42. Verdict: *complete as read* (table for the
negation on p. 42).

## Against the earlier accounts
`lecture/lecture.md` is confirmed in every point computed here, including group IV. Two judgements in `first/` are too strong:
the transcribed CvC on p. 40 does not make the claim fail (L39), and the arrow before a_k on p. 39 r04 does not change the condition (L15).
