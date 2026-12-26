# Proofs of pages 17 to 20

Notation: 𝔄, 𝔅 arbitrary formulas; K = A → (B → A); 𝔉, 𝔊 the two formulas he constructs; ℭ = C → (D → C).
Rules: simultaneous substitution for variables, and detachment.

## 1. Soundness of the rules (p17 r01–r06)
Statement: from identical formulas the two rules lead only to identical formulas.
Asserted, not proved on the page. Detachment by truth table, substitution by sample: L02. Verdict: *complete as read* as a remark (the induction is not written out).

## 2. Nicod's schema (p17 r13–r16)
Statement: from A and A | (B | C) infer C; A | (B | C) means A → B & C.
1. Meaning (r14): L03, with the first stroke as main connective.
2. Conclusion C, so that A and B disappear in one step (r14–r16): L04.
Verdict: *complete with the changes of L04* (the C now in the sentence of r15 is the conclusion of the schema).

## 3. Two formulas replaced by one, given K (p17 r17 – p18 r18)
Statement: let U not occur in 𝔄, 𝔅, and let 𝔉 be [𝔄 → (𝔅 → U)] → U. Then 𝔄 and 𝔅 are derivable from 𝔉 and K.
1. Condition on U (p17 r17): L05. K is identical: L06.
2. U := 𝔄 in 𝔉 gives [𝔄 → (𝔅 → 𝔄)] → 𝔄 (p18 r03–r04): L07.
3. 𝔄 → (𝔅 → 𝔄) from K (r05–r06): L08. Detachment gives 𝔄 (r07): L09.
4. K for A and C for B in K (r10–r11): L10. Detachment gives C → (A → (B → A)) (r08–r09, r12): L11.
5. C, B := 𝔄 and A := 𝔅 give 𝔄 → (𝔅 → (𝔄 → 𝔅)) (r13–r15): L12.
6. U := 𝔄 → 𝔅 in 𝔉 (r16–r17): L13. Detachment gives 𝔄 → 𝔅 (r18): L14. Detachment with 𝔄 gives 𝔅 (r18): L15.
7. The whole run on concrete formulas: L16.
Verdict: *complete with the changes of L12 and L13*.

## 4. K made superfluous: one formula alone (p19 r01 – p20 r06)
Statement: let C, D, U, V not occur in 𝔉, and let 𝔊 be {ℭ → (𝔉 → V)} → (U → V). Then 𝔉 and K are derivable from 𝔊 alone, hence by 3 also 𝔄 and 𝔅.
1. The variables (p19 r05): L17; the condition: L18.
2. D := 𝔉, V := C in 𝔊 (r08–r09): L19. Then C := ℭ (r10–r11): L20, L21.
   This gives {(ℭ → (𝔉 → ℭ)) → (𝔉 → ℭ)} → (U → ℭ).
3. V := ℭ, U := 𝔉 in 𝔊 (r12–r14): L22. This is the antecedent of 2.
4. Detachment gives U → ℭ (r15): L23. U := 𝔊 and one more detachment give ℭ (r16): L24. Renaming gives K (r17): L25.
5. U → K from U → ℭ (r18): L26. U := ℭ, A := 𝔉, B := V give ℭ → (𝔉 → (V → 𝔉)) (r19): L27.
6. V := V → 𝔉 in 𝔊 (r20, p20 r00): L28. Detachment gives U → (V → 𝔉) (p20 r01): L29.
7. U, V := ℭ (r02–r03): L30. Two detachments with ℭ give 𝔉 (r03–r04): L31.
8. Conclusion (r05–r06), run on concrete formulas from 𝔊 down to 𝔄 and 𝔅: L32.
Verdict: *complete with the changes of L21, L22 and L26*, and with one tacit convention (L18): the formula 𝔉 of section 3 contains the variable U, so the U of 𝔊 must be another variable (or that in 𝔉 must be renamed first). With the same letter in both, the substitution of step 7 also changes 𝔉 and his derivation does not end in 𝔉. Changing the letter mends it completely.

## 5. Extension to finitely many formulas (p20 r07–r08)
Statement: finitely many formulas can be replaced by a single one.
Not carried out on the page. Iterating 3 and 4 does it; run for three and four formulas: L33.
That finitely many formulas suffice for all identical ones (r08) is only announced: L34.
Verdict: *gap at the whole step* (heading only); the missing construction is the one of L33.

## 6. Formulas on equivalence (p20 r09–r18)
Statement: equivalence can be split into and composed from two implications, and equivalents may be replaced under each connective.
1. r09, r10, r18: L35, L36, L46. 2. r13: L38. 3. Replacement under negation, conjunction, disjunction, implication (r14–r17): L39, L41, L43, L45. 4. Right column: L42, L44. 5. Struck: L40. Laws only named: L37.
Verdict: *complete as read* as a list of identical formulas; no derivations are given.
