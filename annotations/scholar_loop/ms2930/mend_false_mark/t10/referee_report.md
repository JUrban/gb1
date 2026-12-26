# Referee's report on R061 (II, III, IV add no formula in → alone)

**Verdict: stands.**

## The statement

Page 24, r05–r08 and r11, says that adding II, III, IV makes no further formula built with implication alone derivable than I does. `answer.md` proves exactly this: any F in → alone, derivable from I–IV by substitution and detachment, is derivable from I. Calculus and rules are those of the page. I compared the axioms with the photographs of page 22. The fourth line of r05 is (B→C)→((A→B)→(A→C)). The last letter of r12 is the two-bowed B of the first bracket, not the looped C. With the C of the transcription in r12 the statement would be false (J11), so the proof rightly depends on the corrected reading.

## The steps

All steps of the proof follow (`steps.tsv`). The places I doubted:

* **Step 0.** The deduction theorem needs A→A for the case where the conclusion is the premise itself. I 1 and the distribution formula give it, so nothing is missing.
* **Step 1.** Carrying the substitutions back to the axioms is only asserted. A substitution made on a formula that was itself obtained by detachment cannot be carried straight back to an axiom; this case is left out, so it is not shown that only instances of axioms and detachments remain.
* **Lemma (d)** is the heart of the proof. The formula d_p exists only for p in P, so the final variable of each member of T(Z) must lie in P. If P omits it, the lemma fails: with P = {A, B}, X = A, Y = B, Z = C, the premises do not give C (J07). The answer secures the condition by the last sentence of step 2 and the choice of P in step 1. Lemma (d) does not repeat it, but it is stated and proved just before.
* **Step 4.** For II, III and IV the answer names only the decisive point. Lemma (a) must be added each time, and (b) for the common premise in II 3. Both are proved above. No axiom is left out.

One sentence outside the proof is under-argued. Under "Sharper than the page", the derivability of the translated V 1 and V 2 is supported only by K04 and K07, which are computed cases. The general argument is short. For V 1: from T(X→Y), T(Y)⇒f₀ and T(X), lemma (b) gives T(Y), detachment gives f₀, and the premises are removed. For (A→¬A)→¬A: T(X), used twice, gives f₀. For A→¬¬A: T(X) detached from T(X)⇒f₀ gives f₀. So the addition is also right. The statement does not need it.

## The first reader's programs

All 11 checks pass (32 s in my run). I read both files. `check` accepts only instances of allowed axioms and detachments, and admits no premises unless they are named. K03 and K05 really build and check derivations; they are not table tests. K06–K08 compare the end formula with the original. The samples are called samples, and the answer says that the general proof rests on the argument alone. I count no check that tests less than is claimed for it. The item asked for "a proof by machine": what exists is a hand proof with a program that carries out the translation, not a formal proof of the general theorem. The answer says so.

## My own program

`checks/run_all.py` uses none of the first reader's code, nor `tools/logic.py`; 11 of 11 pass, 7 s.

* **The statement (J03, J04).** I took all 3238 formulas in A, B up to 5 arrows and all 3873 in A, B, C up to 4 arrows. Each is either derived from I, with every line checked, or refuted in a finite tree table in which I–IV hold (J02). The numbers are 1524 and 1714, and 1245 and 2628. None is left over and there is no counterexample.
* **The lemmas (J05–J07).** (c) with 324 members and (d) with 1215 members were proved by my own prover for → alone. J07 is the failure of (d) without its condition.
* **Step 4 (J08).** 3206 members of translated axiom instances, all proved.
* **From outside (J09).** Of the 5394 formulas in →, &, ∨, ∼ with up to 3 signs in A, B, 1130 pass the tables. All 982 different members of their translations are provable.
