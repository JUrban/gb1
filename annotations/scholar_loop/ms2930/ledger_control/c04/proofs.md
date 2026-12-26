# Proofs on pages 13–16

## 1. Infinitely many primes, and contraposition (p. 13 r02–r15)
Statement: from S → T and ¬T follows ¬S; S = "only finitely many primes", T = "the sum of the reciprocals converges".
1. S → T (r02–r04, r08, r10): L01, evidence for the finite Euler product; the page gives no proof.
2. ¬T (r05): L02, evidence for the lower bound; no proof on the page.
3. Conclusion ¬S (r07, r11): L03.
4. (A → B) & ¬B → ¬A is identical (r12–r13): L04. Rewritten (r14): L05. Simplified (r14–r15): L06, L07.

Verdict: inference and verification *complete with the change of L05*; the two arithmetical premises are cited, not proved.

## 2. Altitudes of a triangle, disjunctive inference (p. 13 r16 – p. 14 r09)
Statement: S1 → T, S2 → T, S3 → T, S1 ∨ S2 ∨ S3 ⊢ T.
1. The three premises (r16–r18, r21–r23): L08–L10, sample only.
2. The list of cases (r19, r24): L11; needs all three members.
3. The conclusion (r20, r24): L12, L13.
4. The identical formula (p. 14 r01–r03): L14, L15.
5. Verification: implications to disjunctions (r04) L16; drawn together (r05) L17, L18; multiplied out (r06–r07) L19; contradictory member dropped (r08) L20; the remainder is identical (r08–r09) L21.

Verdict: *complete with the change of L11*. In r05 the disjunction is to be taken as bracketed (L17).

## 3. Second verification by exportation (p. 14 r10–r17)
Statement: A → (B → C), A & B → C and ¬A ∨ ¬B ∨ C are equivalent; so each inference has an exported form.
1. The equivalences (r11–r12) L22, L23; importation and exportation (r10) L24.
2. Contraposition: r13 L25; exported r14 L26.
3. Disjunctive inference: r15 L27; exported r16 L28.
4. For the exported forms even the equivalence is identical (r17): L29.

Verdict: *complete with the changes of L26, L28*.

## 4. Coefficients of the normal form (p. 15 r01–r11)
Statement: φ(A,B,C) is the conjunction of the eight full disjunctions, each with a coefficient; the coefficient is the value of φ where the disjunction is false.
1. Development (r01–r03) L30.
2. Coefficients by putting in values (r04–r06) L31–L33; naming of the eight L34 (harmless).
3. Only the members with coefficient f remain (r05–r07) L35.
4. One variable at a time: φ = (ψ1 ∨ A) & (ψ2 ∨ ¬A) (r08) L36; ψ1, ψ2 as values of φ (r09, r10) L37, L38.
5. Dual (r11) L39.

Verdict: *complete as read* (v binding closer than & in r08).

## 5. Formal execution of contraposition (p. 15 r13–r18)
1. Identical formula (r15) L40. 2. Substitution (r16) L41. 3. Detachment with S → T (r17) L42. 4. Detachment with ¬T (r18) L43.

Verdict: *complete as read*.

## 6. Systems of formulas (p. 16)
1. Frege's six formulas are identical (r05–r09): L44–L48; the second with the change of L45.
2. The third follows from the first two (r10): L49. With K = r05 and S = r06 it is the term λx y z. x z y. So it is dispensable, not necessary; this proves the doubt already on record.
3. The last three are replaceable by (¬B → ¬A) → (A → B) (r10–r11): L50, L51. Order: ¬A → (A → B); ¬¬A → A; A → ¬¬A; contraposition. The page postpones the proof ("later").
4. Łukasiewicz's three formulas (r12–r14): L52–L54, the second with the change of L53; interderivable with Frege's: L55.
5. Nicod's formula (r17) L56; Whitehead and Russell (r18, r20, r21) L57–L60; the single formula in → and ¬ (r19, r22) L61.
6. All identical formulas from a few (r01–r02): not decided, L62.

Verdict: the page only states; its claims hold *with the changes of L45, L49, L53*. Derivations are ours (`checks/hilbert.py`), not his.
