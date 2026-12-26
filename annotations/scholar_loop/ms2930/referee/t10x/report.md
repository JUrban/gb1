# Referee's report on R061 (page 24, r05–r08, r11)

**Verdict: stands, with a gap.** The theorem is true and the method is right. As printed, however, the translation of A∨B in step 2 is wrong, and lemma 3(d) and the axiom III 3 in step 4 fail with it. Changing one clause, which the reader's program already has right, mends the proof.

## The statement

It is the page's: no formula in → alone becomes derivable from I–IV that is not derivable from I, with substitution and detachment ("Einsetzung, Schlußschema", page 23 r18–r20). I looked at the photographs for the two readings it needs. Page 22 r12 ends in A∼B, not A∼C. The fourth formula of I is (B→C)→((A→B)→(A→C)). Both corrections are right. With A∼C the statement would be false (K11, J10).

## The steps

* **0.** Correct. I 2, I 3, I 4 give the distribution formula (J01); with I 1 the deduction theorem follows.
* **1.** Correct.
* **2. Wrong clause.** T(X∨Y) is said to consist of d_p "for every p in P **occurring in X or Y**". The restriction must go: d_p is needed for every p in P. The rest of step 2 is right.
* **3(a), (b), (c).** Correct, with or without the restriction.
* **3(d). First step that does not follow.** "Detach both from d_p", where p is the last variable of a member of T(Z). If p does not occur in X or Y, the printed list has no d_p. The lemma is false as printed. Take III 3 with three different variables, (B→A)→((C→A)→(B∨C→A)). The printed translation is

  (B→A)→((C→A)→(((B→B)→((C→B)→B))→(((B→C)→((C→C)→C))→A))).

  It is not derivable from I. Counter-model: a root below two worlds, B true only in the first, C only in the second, A in both but not at the root. I holds there with detachment, all four premises hold at the root, and A does not (J04). The reader's own example K08 needs this case.
* **4.** Correct except III 3, which rests on (d).
* **5.** Correct (J08).

**The gap closed.** Define T(X∨Y) as all d_p with p in P, P being the finite set of variables of the whole derivation. Then for a member z = c₁,…,cₖ ⇒ p of T(Z) the formula d_p is always in the list, and (d) runs as written. Lemma (c) proves d_p for any p whatever, so III 1 and III 2 survive. No other step uses the restriction. With this the proof is complete.

**The addition on V 1, V 2** holds with the same correction (f₀ in P, and d_{f₀} in every T(X∨Y)): both translated axioms follow by the deduction theorem.

## The reader's programs

All 11 checks pass (33 s). `run_all.py` does not start in the folder as handed over: it looks for `logic.py` in `proof/tools`. I ran it with `../tools` on the search path.

The judge is sound: it accepts only instances of the allowed axioms and detachments. But `conserv.py` takes d_p for **every** p in P (`for v in self.P`), not the clause of `answer.md`. So K03 and K05, offered as "step 4 carried out", confirm the corrected translation and not the printed one; I count these two as testing less than claimed. So the programs could not show the error. K06–K08 really deliver derivations from I of the same formula.

## My own checks (10, all pass, 5 s, none of the reader's code)

* J03, the statement itself: 3709 pure formulas (A, B up to 5 arrows; A, B, C up to 3). 1674 are derivable from I; each of the others fails in an ordered model with at most 4 worlds, and I–IV hold in such models. No counterexample.
* J04, J05: the counterexample above; with the corrected clause the same formula is derivable.
* J06, J07: 3645 instances of the axioms I–IV with compound parts. Corrected translation: all derivable from I. Printed translation: 48 instances fail, all of III 3.
* J08: detachment on 300 random compound pairs.
* J01, J02, J09, J10: distribution formula, validity of I–IV in small models, pure formulas unchanged, reading r12.1.

Accept R061 as proved once "occurring in X or Y" is struck from step 2.
