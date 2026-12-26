# Page 16: do the long formula, and Nicod's, yield a full system?

**The item.** To show: from the long formula (r19, r22) alone, and from Nicod's formula (r17) alone, every identical formula in the signs of the system can be derived. **Outcome: both do.** The same is shown for Łukasiewicz's three formulas (r12–r14, with the bracket the ink has in r13) and for the four formulas of Whitehead and Russell (r18, r20, r21).

Rules: substitution and detachment. For Nicod, detachment is his rule as R043 gives it: from X and X/(Y/Z) infer Z. Abbreviations: in the stroke ¬X = X/X and X→Y = X/(Y/Y); in r18–r21 X→Y = ¬X∨Y.

K = A→(B→A); S = (A→(B→C))→((A→B)→(A→C)); N = (¬B→¬A)→(A→B). These are Frege's first two formulas and the one of r11.

## 1. The long formula gives K, S, N

Write it G = {K→(F→T)}→(U→T), with F = (¬C→(Q→¬P))→((C→(Q→R))→((P→Q)→(P→R))).

1. In G put T:=K. The brace K→(F→K) is itself of the form A→(B→A). Call it K₁.
2. G with K₁ for its K, and T:=K: {K₁→(F→K)}→(U→K).
3. Step 1 with U:=F is K₁→(F→K). Detach: U→K. For U take this theorem itself and detach: **K**.
4. By K: F→(W→F), hence K→(F→(W→F)). By G with T:=W→F: U→(W→F). For U and W take theorems: **F**.
5. In F put C:=P. The first member ¬P→(Q→¬P) is a case of K; detach: **S**.
6. In F put C:=B, R:=B, P:=A, Q:=t, with t a theorem (say K). This gives M₁→(M₂→(M₃→(A→B))) with M₁ = ¬B→(t→¬A), M₂ = B→(t→B), M₃ = A→t. Write H = ¬B→¬A.
   * H→M₁: ¬A→(t→¬A) is a case of K; by K, detached with it, ¬B→(¬A→(t→¬A)); S, detached with that, is H→M₁.
   * M₂ is a case of K. M₃ is not; it comes from the case t→(A→t) of K by detachment with the theorem t.
   * By K (X→(H→X), detached with a theorem X) H may be put before the formula from F, before M₂ and before M₃. Then S, in the form (H→(X→Y))→((H→X)→(H→Y)), detaches under H, one after another, M₁, M₂ and M₃. What remains is H→(A→B), that is **N**.

As lines of substitution and detachment: K 8, F 18, S 22, N 46 (K03; step 6 also K21).

## 2. Nicod's formula gives K, S, N

Write π(D) = D/(D/D), P = A/(B/C), Σ = (E/B)/((A/E)/(A/E)). The axiom is P/(π(D)/Σ).

1. Rule (i): X/(Y/Z) gives (W/Y)/((X/W)/(X/W)). It is the axiom, detached.
2. (i) on the axiom: (W/π)/((P/W)/(P/W)). (i) on that gives rule (ii): V/(P/W) gives (W/π)/V.
3. (ii) on the axiom, its π being taken as the P of (ii): (Σ/π(D))/P, for every P of the form A/(B/C).
4. In 3 take P:=(A/(B/C))/(Σ₁/π(D₁)) and apply (ii), with Σ₁ any formula: ((Σ₁/π(D₁))/π(D))/(Σ/π(D)).
5. Of step 4 use the case Σ₁ := (E/D)/((D/E)/(D/E)). This is the Σ that belongs to P = π(D), that is, to A:=D, B:=D, C:=D. For this Σ₁ (not for an arbitrary one) (Σ₁/π(D₁))/π(D) is a case of 3: put there A, B, C := D and, for the D of its π, D₁. Detach the case of step 4 with it by Nicod's rule (X/(Y/Z) with Y = Σ, Z = π(D)): **π(D)**, that is D→D. (K22)
6. (i) on 5: (B/A)→(A/B). With it the chain rule, and: X/(Y/Z) gives X→Z and X→Y.
7. So the axiom gives (A/(B/C))→((E/B)→(A/E)). With C:=B, E:=¬C and exchange: (A→B)→((B→C)→(A→C)), Łukasiewicz's first.
8. ¬A→(A/B), ¬B→(A/B), A→¬¬A; hence A→(¬A→B), his second. (¬A→A)→A, his third, is 5 for ¬A, exchanged.
9. From his three: K, S, N (section 3).

Lines: identity 34, Łukasiewicz's three 72, 81, 41 (K04); K 150, S 197, N 185 (K05).

## 3. The other two

Łukasiewicz (K06): one derives in turn K, A→((A→B)→B), the exchange of premises, (A→(A→B))→(A→B), then S and N.

Whitehead and Russell (K07): K is a case of r20. (A∨(B∨C))→(B∨(A∨C)) follows from the four formulas, so no associative law need be added. Then S and N.

All these proofs of K, S, N stand line by line in `checks/proofs.txt`.

## 4. K, S, N give every identical formula

This is by hand (Kalmár's argument); its lemmas are derived by program in each system (K08–K12).

(a) *Deduction theorem.* A *theorem* is a formula derived in the system from its axioms by its rules; K, S, N are theorems (sections 1–3), and so is every formula got from a theorem by substitution. In this section "φ *follows* from the hypotheses Γ" means: there is a finite list of formulas ending with φ, each of which is a formula of Γ, or a theorem, or comes from two earlier ones X and X→Y as Y. So nothing is substituted in a hypothesis or in what depends on one, and in Nicod's system, where X→Y is X/(Y/Y), only the case Y = Z of his rule is used in such a list. *Claim: if φ follows from Γ and H, then H→φ follows from Γ.* By induction on the length of the list; φ is its last formula:
   * φ is H. H→H is a theorem: S with A:=H, B:=H→H, C:=H, detached with the cases H→((H→H)→H) and H→(H→H) of K.
   * φ is a theorem or a formula of Γ. Detach the case φ→(H→φ) of K with φ.
   * φ comes from X and X→φ. By the induction H→X and H→(X→φ) follow from Γ. Detach the case (H→(X→φ))→((H→X)→(H→φ)) of S with both.

   If φ follows from no hypotheses, it is a theorem, since the step X, X→Y : Y is detachment in each system (for Nicod a case of his rule). (K23)

(b) For each connective ∗ and each of its four cases: from X or ¬X, and Y or ¬Y, as the values are, follows X∗Y or ¬(X∗Y), as its value is. Also X→¬¬X. For each of the four cases the program derives a theorem A′→(B′→C′), where A′ is A or ¬A, B′ is B or ¬B, and C′ is A∗B or ¬(A∗B); put X, Y for A, B in this theorem and detach twice. So "follows" has here the sense of (a). (K08–K12, K24)

(c) By induction on the structure of φ: from the letters, barred where false, follows φ if its value is true, ¬φ if false.

(d) If φ is identical, φ follows from every such row. By (a) and (X→φ)→((¬X→φ)→φ) one letter after another is removed. ∎

In Nicod's system ∗ is the stroke itself, in Whitehead and Russell's ∨ and the bar, so the result holds for all formulas in the original signs, not only for translated ones.

The induction is a procedure, and the program carries it out. For each system it built and rechecked a proof of every identical formula in two letters with at most four connectives (five strokes for Nicod) (K13–K17), and of Frege's six, r11 and Łukasiewicz's three (K18). Only the general statements (a), (c), (d) rest on the argument.

Conversely the long formula follows from K, S, N (K19).

## What follows

* The page gives formulas and, as read, does not say that they suffice. R040 and R041 keep their status for what they state. A new line may be added: "each of the four systems is complete": *stated, proof supplied by a reader* if "system" is taken as that claim.
* The typed long formula carries a question mark. That it proves to be a complete single axiom is further support for the reading; no reading is changed. From memory, unchecked: it is Łukasiewicz's single axiom.

**Open:** nothing in the item. r15 (formulas to be added for &, ∨) names no formulas, so nothing is claimed for that extension.
