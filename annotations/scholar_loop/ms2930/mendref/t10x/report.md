# Referee's report on R061

**Verdict: stands.** Two remarks below; neither leaves the page's statement unproved.

## The statement

Page 24, r05–r08 and r11: by adding the formulas II, III, IV no further formulas built with → alone become derivable than from I. `answer.md` proves exactly this, for the calculus of page 22 with substitution and detachment (the rules named on page 23, r18). The two changed readings are recorded ones. The overview of page 22 shows both; with A∼C in r12 the statement would be false, as the reader says.

## The steps

* **0.** Holds. The deduction theorem also needs X→X, which is not mentioned; it comes from I 1 and I 2.
* **1.** Standard.
* **2.** The form c₁,…,cₖ ⇒ p with p in P is kept by every clause, and T(F) = F for pure F. See remark 1 on the bar.
* **3 (a)–(c).** Follow from the definition of T(X→Y) and step 0.
* **3 (d).** The critical step. It takes p from z itself. Step 2 gives p in P, so d_p is really a member of T(X∨Y). T(X)⇒p and T(Y)⇒p follow from the named premises and c₁…cₖ. I looked for a situation in which the cited premises hold and the claim fails, and found none in 612 cases decided by a complete procedure. Without d_p, 475 of these cases fail; with d_q for another variable, 406 fail.
* **4.** Every group is covered. For II–IV the passage to the implication is by (a), named only at the head of the step. T(X→Y&Z) is exactly the two lists together, so II 3 and IV 3 are right.
* **5.** Follows.

## Remarks

1. **The bar.** Bernays's calculus has a bar, and a derivation from I–IV may put a barred formula into an axiom, for instance ¬A into III 3. Step 2 has no clause for ¬X, and steps 0–5 do not say that such derivations are set aside. The clause is in the answer, under "Sharper than the page": T(¬X) = T(X) ⇒ f₀, with f₀ in P, and (d) is rechecked there. Shorter still: replace every outermost barred part by a new variable; instances of I–IV and detachments stay such, and F is unchanged. I therefore count this as a matter of order, not a gap; one sentence in step 2 should say it.
   The program has the same omission: `reduce_to_I` adds f₀ only when V is used. On a correct derivation of A→A from I and III 3 with ¬A put in, it stops with an error. When f₀ is added to P by hand, the same code gives a checked derivation from I (450 lines).
2. **V 1 and V 2** (the reader's own addition, not on the page). The general claim cites K04 and K07, which are samples. The missing line is short: from T(X→Y), T(Y)⇒f₀ and T(X) one gets f₀; for V 2 use T(X) twice.

## The first reader's programs

All 15 checks pass (41 s). The judge `check` accepts only instances of the allowed axioms, detachments and named premises. K03, K05, K06, K08 and K12 judge real derivations, not truth tables. K12 tests (d) with the premises it names. I found no check that tests less than its description; the two limits are those in the remarks.

## My own program

`checks/run_all.py`, no code of the first reader, 12 of 12 pass (4 s).

* **The statement itself:** all 3238 formulas in A, B up to 5 arrows and all 3873 in A, B, C up to 4 arrows. Each is either derivable from I (1524 and 1245) or false in a small ordered model in which I–IV hold (1714 and 2628). None is left over. Two different decision procedures agree on all of them.
* **Step 4:** 2496 translated formulas, and 1520 with barred parts put in, all derivable from I.
* **Step 3:** (b) and (c) on 256 pairs; (d) as above.
* **Step 2:** the form of 4535 members, from 1500 random formulas, bars included.
* **Limits:** T(V 3), Peirce's formula, and IV 3 with A∼C fail, as claimed.

No counterexample was found.
