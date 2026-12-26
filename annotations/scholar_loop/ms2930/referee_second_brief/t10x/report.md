# Referee's report on R061 (II, III, IV add no formula in → alone)

**Verdict: stands, with a gap.** The result is right. The argument given for lemma 3 (d) is not valid; I close it below from what the proof already has.

## The statement

It is the page's (page 24, r05–r08, r11): a formula in → alone derivable from I–IV by substitution and detachment is derivable from I. The axioms are those of page 22, with r05.1 and r12.1 corrected. I looked at the photographs: the last letter of r12 is the two-bowed B, and the fourth line of I is (B→C)→((A→B)→(A→C)).

## The faulty step: 3 (d)

From X→Z, Y→Z and X∨Y a member z of T(Z) is to be got. The text says: we have d_p for every p in P, "and so, with z put for the variable p, also (T(X)⇒z) → ((T(Y)⇒z) → z)". This does not follow.

* d_p is here a **premise**: III 3 is proved by (a), which assumes T(B∨C) and removes it later. Substitution is not allowed in a premise. Step 0 grants the deduction theorem for detachment only. Example: from the premise d_D = (A→D)→((B→D)→D) the same formula with E for D does not follow (A, B, E false, D true; J06).
* Even as a substitution it would give another formula, because p may occur in T(X) or T(Y): with X = A, p = A, putting z for A turns (A→A)→… into (z→z)→…, not into (A→z)→… (J07).
* "d_p for every p in P" does not suffice for an arbitrary z: if z were a variable outside P the conclusion fails (J08). So the form of z must be used, and (d) does not mention it.

**The repair.** By step 2, z is c₁,…,cₖ ⇒ p with p in P. Take c₁,…,cₖ as further premises. From T(X) and T(X)⇒z we get z, and with c₁,…,cₖ we get p; removing T(X) gives T(X)⇒p. In the same way T(Y)⇒p. Now detach both from the premise d_p, unchanged, for this one p: this gives p. Removing c₁,…,cₖ gives z. Only detachment and step 0 are used. The fact needed stands in step 2, uncited.

## The other steps

I find no fault in 0, 1, 2, 3 (a)–(c), 4 and 5.

* Step 0: X→X, needed for the deduction theorem, comes from I 1 and distribution.
* Step 4: I 1–4, II, IV and III 1, III 2 follow as stated. III 3 follows from (d) as a statement, so it holds once (d) is mended.
* The addition on V 1 and V 2 is right as well: the one member of T(¬X) ends in f₀, which is in P, so the repaired (d) covers it.

## The first reader's programs

All 11 checks pass (33 s). The judge `check()` accepts only instances of axioms and detachments, and the checks test what their lines say.

But `answer.md` states that `conserv.py` "carries out" the proof. For (d) it does not: `cases()` splits z into c₁…cₖ and p and uses d_p for that p, which is the repair above and not the argument in the text. So K03, K05, K06 and K08 confirm the lemma (d), but not the reason written for it.

## My own checks (`checks/run_all.py`: 10 of 10 pass, 38 s)

They use nothing of `proof/`.

* J01, J02: a separate decision procedure for → alone, against 34 finite tables in which I–IV always hold. Of 5530 pure formulas (A, B up to 5 arrows; A, B, C up to 4) 2076 follow from I; each of the others is refuted in a table.
* J03: 2865 formulas obtained forwards from I–IV by detachment with most general substitutions; the 103 pure ones all follow from I.
* J04, J05: the translation written anew; 1104 members of translated axiom instances follow from I; the form of the members, and T(F) = F.
* J06–J08: the failures of (d) shown above. J09: the repaired (d), 528 cases.
* J10: C in r12.1 fails.

J02 relies on the decision procedure being equivalent to derivability from I, which is standard; it is not proved here.
