# Referee's report on R061: II, III, IV add no formula in -> alone

**Verdict: stands.**

## The statement

Page 24, r05-r08 and r11: by adding the formulas II, III, IV no further formulas built with implication alone become derivable than from I. The proof takes all three groups together, substitution and detachment as rules, and concludes derivability from I. That is the page's claim, neither stronger nor weaker. I compared the axioms the programs use with the photograph of page 22: they agree. The fourth line of I is (B->C)->((A->B)->(A->C)), and r12 ends in A~B, not A~C as transcribed. The proof needs this reading, and so does the truth of the statement: with C, putting A for B gives A~C and so A->C.

## The steps

- **Step 0.** Distribution does follow from I 2, I 3, I 4; I obtained it as the most general result of B(B(BW)C)(BB). A->A, which the deduction theorem also needs, comes from I 1 and I 2.
- **Step 1.** Standard. P is finite and not empty, so no list T(X) is empty.
- **Step 2.** Both remarks (pure formulas unchanged; every member ends in a variable of P) follow by the induction named.
- **Step 3.** (a), (b), (c) follow from the deduction theorem and detachment. (d) is the critical one. From d_p one gets only the variable p, not an arbitrary formula. It works because every member of T(Z) ends in a variable, and because d_p is in the list for every p in P. Both are stated in steps 1 and 2. As a control I kept d_p for one variable only: then exactly III 3 fails.
- **Step 4.** The text is terse: for II, III, IV it names only the main idea and leaves out that (a) supplies the outer arrows, as in the first case. This is no gap; all 13 axioms are named.
- **Step 5.** Induction along the derivation by (b); T(F) = F by step 2.

**One step does not follow from what it cites, but the result does not rest on it.** The section "Sharper than the page" says that V 1 and V 2 are translated into formulas derivable from I, and cites K04 and K07. These are finite samples (99 formulas, 91 derivations), and no argument is given. The claim is true and closed in a line: T(not X) is T(X->f0), so V 1, V 2 and A->~~A become pure statements about X, Y, f0, each had by (a) and (b). After that the supplement also holds.

## The first reader's programs

11 of 11 pass (34 s). The judge accepts only axiom instances, detachments and listed premises, and compares every line. K02 is complete within its stated bound (3238 formulas). K03, K05, K06, K08 are samples and answer.md says so. I found no check that tests less than is said of it; only the use made of K04 and K07 in the supplement goes too far. Two remarks: the derivations tested have substitution already carried back to the axioms, so step 1 is not tested (it is standard), and K10 uses A->~~A beside V 2, though its line names only V 2 (harmless: V 1 and V 2 with I 1 give it).

## My own program

`checks/run_all.py`, 12 of 12 pass, 3 s, with none of the first reader's code:

- The statement itself: every formula in -> with A, B up to 5 arrows (3238) and with exactly A, B, C up to 4 arrows (2292) is either derivable from I (terminating sequent search) or refuted in a finite algebra in which I-IV hold and detachment is sound. None is left over.
- T written anew: 2203 members of translated axiom instances are derivable from I; lemmas (b), (c), (d) hold for 300 random triples; six theorems of I-IV with substituted forms translate into derivable formulas.
- Controls: the weakened disjunction fails at III 3; Av(A->B), not derivable from I-IV, has a translation not derivable from I.
- r12.1 read with C, and the supplement for V 1, V 2, V 3.

That the sequent search decides derivability from I is standard; I did not prove it again.
