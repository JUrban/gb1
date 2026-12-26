# Referee: item 12, deductive equality becomes equivalence (page 118, r15–r18)

**Verdict: stands, with a gap** (one line in case 6 of the lemma; closed below). Certainty 88.

## Statement
The page (r15–r18, read in the text and the overview image) says that deductive equality can now be dispensed with: instead of "𝔄(A,B,a) is deductively equal to 𝔅(A,B,C,a,e)" we have (X)(Y)(x)𝔄 ~ (X)(Y)(Z)(x)(y)𝔅. The proof shows the "if and only if" for all such formulas, with derivability in the calculus with bound formula variables on both sides. That is the page's statement. The restriction to this calculus is stated openly and is needed for the way back.

## The gap: Lemma, case 6
The text reads: "The variable is not in 𝔓 → 𝔘, by the condition on the given step." The condition on the given step (from 𝔙(a) → 𝔘 to (Ex)𝔙(x) → 𝔘) says only that a is not in 𝔘. It says nothing about 𝔓. With 𝔓 = A(a), 𝔙(a) = ¬A(a) and 𝔘 = B, the line A(a) → (¬A(a) → B) is identical, but A(a) → ((Ex)¬A(x) → B) is false in two things (J06, J08).

**Closing it:** 𝔓 is closed (hypothesis of the lemma), so a is not in 𝔓; with a not in 𝔘, a is not in 𝔓 → 𝔘. Case 5 says this; case 6 must say it too. The program's `lift` does enforce it.

## Other steps
* Cases 1–5 and 7 follow. Case 7 needs no condition on 𝔓.
* Case 8: it follows. The advice to rename in 𝔓 "beforehand" is unnecessary, since 𝔓 and 𝔊 are separate scopes. If it were used, 𝔓 would have to be renamed back at the end.
* Both directions of the theorem follow. Binding without antecedent is the usual derived rule.
* The calculus is cited as "page 064 and page 114". The lecture account says page 064 is held back. The citation should be to pages 059–063, and renaming should appear in the list of rules. I did not see pages 064 or 114 themselves; page 114's rules I know only from the lecture account.
* The Gödel example about the limit is sound on the known theorems it names, assuming Peano's axioms consistent and the recursion axioms for sum and product included in 𝔄. It is not needed for the item.

## The first reader's programs
`proof/checks/run_all.py`: 17 of 17 pass. K01 is a truth-table test. K02–K10 build the two derivations by hand, lift them by the induction and re-check every step with a rule checker, then go back. K11–K12 compare with the transcription. K14 lifts 400 random derivations, without renaming, as answer.md admits. K15–K16 show cases 5 and 4 failing with an open premise; case 6 is not tried that way. One check tests less than its label: K17 says the pair is not deductively equal but computes only the countermodel to the equivalence (the other half follows from consistency). I read `kernel.py`, but did not audit the substitution code in `so.py` that it imports.

## My own checks (`checks/run_all.py`, 10 of 10 pass)
* J01–J03: the statement on the propositional fragment in two letters, all 256 pairs of truth functions. Derivability is computed as a closure under substitution and the Schlußschema; closure equivalence is evaluated by truth. No exceptions; 210 ordered pairs are deductively equal but not transformable.
* J04–J07: cases 5 and 6 on all models of 1–3 things. They are sound when the premise lacks a and fail when only the cited condition is assumed.
* J08: the countermodel above. J09: case 7 is sound in 1 and 2 things. J10: A(a) and (x)A(x).

These are tests on small cases. The general result rests on the induction, which is the standard deduction theorem for closed premises.
