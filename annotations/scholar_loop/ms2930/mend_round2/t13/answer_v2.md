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
6. In F put C:=B, R:=B, P:=A, Q:=t, with t a theorem (K, say). By K and S, ¬B→¬A gives the first member, ¬B→(t→¬A). The second, B→(t→B), is a case of K. The third, A→t, is a theorem too: t→(A→t) is a case of K, and t is detached. By K and S the second and third members, being theorems, drop out. What remains is **N**.

As lines of substitution and detachment: K 8, F 18, S 22, N 46 (K03).

## 2. Nicod's formula gives K, S, N

Write π(D) = D/(D/D), P = A/(B/C), Σ = (E/B)/((A/E)/(A/E)). The axiom is P/(π(D)/Σ).

1. Rule (i): X/(Y/Z) gives (W/Y)/((X/W)/(X/W)). It is the axiom, detached.
2. (i) on the axiom: (W/π)/((P/W)/(P/W)). (i) on that gives rule (ii): V/(P/W) gives (W/π)/V.
3. (ii) on the axiom, its π being taken as the P of (ii): (Σ/π(D))/P, for every P of the form A/(B/C).
4. Let P₀ = A/(B/C), and let Σ₁ be any formula. In 3 put A:=P₀, B:=Σ₁, C:=π(D₁). The P of 3 becomes P₀/(Σ₁/π(D₁)), and its Σ becomes Σ′ = (E/Σ₁)/((P₀/E)/(P₀/E)). So 3 gives (Σ′/π(D))/(P₀/(Σ₁/π(D₁))). This is the premise of (ii), with V = Σ′/π(D), P = P₀, W = Σ₁/π(D₁). By (ii): ((Σ₁/π(D₁))/π(D))/(Σ′/π(D)) (K27).
5. (Σ₁/π(D₁))/π(D) is a case of 3, if Σ₁ is Σ with A, B, C := D. Detach by Nicod's rule: **π(D)**, that is D→D.
6. From 5, rule (i) of 1 and Nicod's rule (K28). In the rules below, what is given and what results are theorems.
   * *Swap.* (i) on π(A), a case of 5, with W:=B: (B/A)→(A/B). So a theorem X/Y gives Y/X, by detachment.
   * *X/(Y/Z) gives X→Y.* (i) with W:=¬Y: (¬Y/Y)/((X/¬Y)/(X/¬Y)). ¬Y/Y is π(Y) = Y/¬Y, a case of 5, swapped. Detach it: X/¬Y, which is X→Y.
   * *X/(Y/Z) gives X→Z.* (i) with W:=X on the swap (Z/Y)→(Y/Z): (X/(Y/Z))/(((Z/Y)/X)/((Z/Y)/X)). Detach X/(Y/Z): (Z/Y)/X; swapped, X/(Z/Y). By the rule before, X→Z.
   * *Chain rule: X→Y and Y→Z give X→Z.* (i) on X→Y with W:=¬Z: (¬Z/Y)→(X→Z). Y→Z is Y/¬Z; swapped, ¬Z/Y. Detach it: X→Z.
   * *X→Y gives (Y→Z)→(X→Z).* Chain the swap (Y/¬Z)→(¬Z/Y), whose first member is Y→Z, with (¬Z/Y)→(X→Z), just obtained from X→Y.
7. So the axiom gives (A/(B/C))→((E/B)→(A/E)). With C:=B, E:=¬C and exchange: (A→B)→((B→C)→(A→C)), Łukasiewicz's first.
8. By the swap (B/A)→(A/B) of 6, a theorem X/Y gives the theorem Y/X.
   * ¬A→(A/B) and ¬B→(A/B): π(A/B), a case of 5, is (A/B)/¬(A/B); swapped, ¬(A/B)/(A/B). This has the form X/(Y/Z) with X = ¬(A/B), Y = A, Z = B, so by 6 it gives ¬(A/B)→A and ¬(A/B)→B, that is ¬(A/B)/¬A and ¬(A/B)/¬B. Swapped: ¬A/¬(A/B) and ¬B/¬(A/B), which are the two formulas.
   * A→¬¬A: π(¬¬A), a case of 5, is ¬¬A/¬¬¬A; swapped, ¬¬¬A/(¬A/¬A). By (i) of 1 with W:=A: (A/¬A)/((¬¬¬A/A)/(¬¬¬A/A)). Detach A/¬A, which is π(A): ¬¬¬A/A. Swapped: A/¬¬¬A, which is A→¬¬A.
   * A→(¬A→B), his second: chain (6) A→¬¬A with ¬¬A→(¬A/¬B), a case of ¬A→(A/B); ¬A/¬B is ¬A→B.
   * (¬A→A)→A, his third: it is ¬¬A/¬A, and that is π(¬A) swapped.
9. From his three: K, S, N (section 3).

Lines: identity 34, Łukasiewicz's three 72, 81, 41 (K04); K 150, S 197, N 185 (K05).

## 3. The other two

Łukasiewicz (K06): one derives in turn K, A→((A→B)→B), the exchange of premises, (A→(A→B))→(A→B), then S and N.

Whitehead and Russell (K07): K is a case of r20. (A∨(B∨C))→(B∨(A∨C)) follows from the four formulas, so no associative law need be added. Then S and N.

All these proofs of K, S, N stand line by line in `checks/proofs.txt`.

## 4. K, S, N give every identical formula

This is by hand (Kalmár's argument); its lemmas are derived by program in each system (K08–K12).

(a) *Deduction theorem.* A derivation from premises is here a sequence in which every member is a premise, or a theorem of the system, or comes from two earlier members Y and Y→Z by detachment. So substitution is used only in proving the theorems, never on a premise or on what depends on one; and in Nicod's system only the case Y, Y/(Z/Z) of his rule is used on premises. "Follows from" in (b)–(d) means: is the last member of such a derivation. What follows from no premises is a theorem, since each such detachment is one by the rule of the system.
Claim: if Z follows from H and further premises, then H→Z follows from the further premises alone. By induction on the length of the derivation, from K and S, whose cases are all theorems:

* Z is H: H→H is a theorem, by K and S.
* Z is another premise or a theorem: detach Z from Z→(H→Z), a case of K.
* Z comes from Y and Y→Z: H→Y and H→(Y→Z) follow already; two detachments from (H→(Y→Z))→((H→Y)→(H→Z)), a case of S.

(b) For each connective ∗ and each of its four cases: from X or ¬X, and Y or ¬Y, as the values are, follows X∗Y or ¬(X∗Y), as its value is. Also X→¬¬X.
(c) By induction on the structure of φ: from the letters, barred where false, follows φ if its value is true, ¬φ if false.
(d) If φ is identical, φ follows from every such row. By (a) and (X→φ)→((¬X→φ)→φ) one letter after another is removed. ∎

In Nicod's system ∗ is the stroke itself, in Whitehead and Russell's ∨ and the bar, so the result holds for all formulas in the original signs, not only for translated ones.

The induction is a procedure, and the program carries it out. For each system it built and rechecked a proof of every identical formula in two letters with at most four connectives (five strokes for Nicod) (K13–K17), and of Frege's six, r11 and Łukasiewicz's three (K18). Only the general statements (a), (c), (d) rest on the argument.

Conversely the long formula follows from K, S, N (K19).

## What follows

* The page gives formulas and, as read, does not say that they suffice. R040 and R041 keep their status for what they state. A new line may be added: "each of the four systems is complete": *stated, proof supplied by a reader* if "system" is taken as that claim.
* The typed long formula carries a question mark. That it proves to be a complete single axiom is further support for the reading; no reading is changed. From memory, unchecked: it is Łukasiewicz's single axiom.

**Open:** nothing in the item. r15 (formulas to be added for &, ∨) names no formulas, so nothing is claimed for that extension.
