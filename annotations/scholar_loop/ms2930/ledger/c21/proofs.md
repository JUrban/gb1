# Proofs of pages 84, 86, 87, 88

T_k(F): the k-fold transform of F over 1, ..., k. ∨ binds closer than & in his unbracketed rows (L13).

## Theorem 1 (84 r01–r06). Every derivable formula is k-fold identical for every k.
1. Substitution goes over into substitution (r01–r02): L01.
2. The Schlußschema goes over into the Schlußschema (r03): L02.
3. Axioms and quantifier schemas for k = 2 (p. 83), so the theorem for k = 2 (r04–r05): L03.
4. The same for every k (r05–r06): L05. As transcribed the sentence speaks of every formula and is false: L04.

Verdict: *complete with the change of L04*. The dual schema for (Ex) is supplied by me; the page relies on p. 83.

## Theorem 2 (84 r07–r12). (k+1)-fold identical implies k-fold identical; the converse fails.
1. The converse fails, so there are underivable k-fold identical formulas (r07–r08): L06, with theorem 1. No example at this place.
2. Statement (r09): L07.
3. Put index 1 for index k+1 (r10–r12), then drop doubled members (said only at r19): L08. An identical formula stays identical under substitution.

Verdict: *complete as read* in its mathematics, with the dropping of doubled members taken from r19.

## Example (84 r13–r20). (∃x)(A(x) & B(x)) & (∃x)(A(x) & ¬B(x)) → (x)A(x)
1. The formula (r13–r14): L09, L10. Identical for k = 1, 2, not for 3, 4, 5; so it is also an example for step 1 above, which the page does not say.
2. Two-fold transform [(A₁&B₁) ∨ (A₂&B₂)] & [(A₁&¬B₁) ∨ (A₂&¬B₂)] → A₁&A₂ (r15–r16): L11, L12, L14. The square brackets are not a slip of the pen: his & divides more strongly than his ∨ (L13).
3. A₁ for A₂, B₁ for B₂, doubled members dropped: exactly the one-fold transform (r17–r20): L15, L16.

Verdict: *complete with the changes of L09 and L11*.

## Theorem 3a (86 r02 – 87 r15). The following formula 𝔉 is k-fold identical for every k.
𝔉: (x)¬A(x,x) & (x)(y)(z)(A(x,y) & A(y,z) → A(x,z)) → (∃x)(y)¬A(x,y). It stands on p. 85, which is held back; its transform on p. 86 agrees with this wording: L17.
1. The transform (86 r03–r13): L17, clauses L18, L19, L20. Claim: L21 (computed for k ≤ 7).
2. Suppose premise true, consequent false (r14): L22.
3. A₁ₙ true for some n ≠ 1 (r15–r16): L23. Struck variants, both correct: L24, L25.
4. Renumber, n = 2 (r20): L26. A₂₁ false (r21–r22): L27.
5. A₂ₙ true, n ≠ 1, 2, renumber to 3 (r23): L28, L26.
6. A₂₃ true; A₃₂, A₃₁ false (line under the last frame); A₃ₙ true, n ≠ 1, 2, 3 (r24): L30, L29.
7. Induction: A_r1, ..., A_rr false, r < k (87 r02–r03): L31.
8. A_rs true, s = r+1 (r04–r05): L32, L26.
9. A_{r+1,r} false (r06): L33, reason not written.
10. A_{r+1,r−1} false (r07–r11): L34; needs A_{r−1,r} true, known from the earlier steps, not repeated.
11. A_{r+1,r−2} false, and so on (r12–r13): L36.
12. All A_{r+1,1}, ..., A_{r+1,r+1} false (r14): L37.
13. For r = k: contradiction (r15): L38.

Verdict: *complete as read*. Shorter (mine, L35): steps 10 and 11 follow at once for every j < r from the clause ¬A_{r,r+1} ∨ ¬A_{r+1,j} ∨ A_{r,j}, since A_{r,r+1} is true and A_{r,j} false; then no chain has to be carried in the hypothesis. The first reader's remark that the induction needs more than r03 is right for his route only.

## Theorem 3b (87 r16–r29). 𝔉 is not derivable.
1. If derivable, 𝔉 could be applied to < among the numbers (r16–r21): L49, not checkable (soundness in an infinite domain).
2. Irreflexivity and transitivity are satisfied by < (r22–r24): L39, L40, L41. The transcribed "erfüllbar" does not carry the step: L42; "erfüllt" does: L43.
3. So there would be a number with no greater one (r25–r29): L43, L44; false.

Verdict: *complete with the changes of L40 and L42*, given step 1.

## Corollary (88 r01–r06)
1. Some formulas hold generally only in the finite (r01): L45, on the presupposition of r02 (L50).
2. The underivability can be shown without the number series (r03–r05): L46.

Verdict: 1 *complete as read*; 2 *gap*: announced, no proof on the page. A way (mine): replace (x)(∃y)R(x,y) by R(x, f x); any finite set of instances over a, fa, ffa, ... is satisfied by letting R(fⁱa, fʲa) be true exactly for i < j; by Herbrand's theorem the three formulas are then not contradictory.

## Values and logical functions (88 r07–r17)
Definitions; the one claim is that (x)Φ(x) and (∃x)Φ(x) have a definite value: L47 (finite domains). L48 concerns a letter only.

## The lecture account
`lecture/lecture.md`, section H, is confirmed by L05, L07, L21, L42–L44. Nothing in it is contradicted.
