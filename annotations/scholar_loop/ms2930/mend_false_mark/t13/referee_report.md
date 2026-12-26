# Referee's report: page 16, the long formula and Nicod's formula

**Verdict: stands, with a gap (4(a)); I can close it.** The result is right.

## The statement

The page sets the problem "derivation of all identical formulas from a few" (r01-r02) and then lists systems; it does not itself say that they suffice. The item asks just that, and `answer.md` proves just that and says so. The formulas agree with the photograph and the typed rows: r12-r14 (bracket of r13 as in the ink), r17 by stroke length, r18, r20, r21, and r19 with r22. The rules are substitution and detachment, for Nicod the rule of R043. So it is the statement at issue, in the right calculus.

## The steps

**Section 1.** Followed literally by my own program (J01); K, F, S, N come out. One slip in step 6: "A->t is a case of K" is not so for every theorem t. The case of K is t->(A->t), and t is then detached. Harmless.

**Section 2.** Steps 1-5 followed literally (J03): rule (ii), step 4 and the detachment in 5 are right. Steps 6 and 7 are right; "exchange" in 7 is the swap of 6. Step 8 states not-A->(A/B), not-B->(A/B), A->not-not-A with no reason. They do follow from 5 and 6: swap pi(A/B) to (not-(A/B))/(A/B), take X->Y or X->Z, swap again. The program has the lines.

One point in step 5 as written: "(Sigma_1/pi(D_1))/pi(D) is a case of 3" holds only if D_1 = D, since putting pi(D) for P in 3 sets A, B, C := D and so fixes the letter in the other pi as well; for independent D_1 the case is not among those of 3.

**Section 3** gives only the order of the lemmas and rests on the line proofs, which I rechecked.

**Section 4(a), the gap.** "Deduction theorem, by induction on the length of the derivation, from K and S." The answer has fixed the rules as substitution and detachment, for Nicod "from X and X/(Y/Z) infer Z". For derivations by these rules (a) is not proved, for two reasons.

1. *Substitution.* From the premise A substitution gives B, but A->B is not identical. As it stands (a) is false. Letters of the premises must be held fixed; that condition is not named.
2. *Nicod's rule.* The induction needs: from H->X and H->(X/(Y/Z)) to H->Z. S gives this only if Y = Z. J09 is a five-valued table in which K, S and even N are valid and Nicod's rule preserves the designated values, yet H->X and H->(X/(Y/Z)) are designated and H->Z is not. So K and S do not suffice; one needs (X/(Y/Z))->(X->Z) as a theorem. Step 2.6 has this only as a rule for theorems.

*Closing it.* Call a derivation from premises a sequence whose members are premises, theorems of the system (substitution being used only in proving these), or come from X and X->Y by detachment; in the stroke X->Y is X/(Y/Y), a case of Nicod's rule. For these the usual induction goes through with K and S alone: a premise H by H->H, any other member Z that is a theorem or premise by Z->(H->Z), detachment by S. Nothing more is needed later: the lemmas in (b), X->not-not-X and (X->f)->((not-X->f)->f) are all theorems of the form X->Y, so (c) and (d) use only such detachments. The programs do exactly this (`lam` in `derive.py` works with premises, finished theorems and S), but the text, which says that (a), (c), (d) rest on the argument alone, does not say it.

**4(b), (c), (d)** are right given this. No case is missing.

## The programs

All 20 checks of the first reader pass. The kernel admits only axiom, substitution and detachment, and `replay` decides each line anew. K13-K17 are samples (two letters, four or five connectives) and are called so. I found no check that tests less than claimed.

## My own checks (10, all pass)

J01-J03 follow sections 1 and 2 literally. J04 rechecks all 505 lines of `proofs.txt` with my own parser and rules, the axioms typed in afresh. J05 and J06 try to refute the statement: among all three-valued tables closed under the rule, 34 make Nicod's formula valid and 264 the long one, and none refutes any of the ten (nine) identical formulas tried. J07 rechecks, for Nicod, the four table lemmas and the proof by cases down to the axiom (the first reader's proof objects, my checker). J08-J10 concern 4(a). J05 and J06 are evidence, not proof.
