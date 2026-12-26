# Referee's report: item 12, page 118, r15–r18 (R270)

**Verdict: stands, with a gap** in case 6 of the Lemma. It closes in one line.

## The statement

The page says that instead of "𝔄(A,B,a) is deductively equal to 𝔅(A,B,C,a,e)" we now have the equivalence (X)(Y)(x)𝔄(X,Y,x) ~ (X)(Y)(Z)(x)(y)𝔅(X,Y,Z,x,y). `answer.md` proves: 𝔄 and 𝔅 are derivable from each other if and only if the equivalence of their closures is derivable. That is the statement of the page, in the calculus of pages 064 and 114. "Derivable" is taken with bound formula variables on both sides; the answer says so.

## The steps

**Case 6 (there-is schema) does not follow from the reason it gives.** From 𝔙 → 𝔘 it passes to 𝔙 → (𝔓 → 𝔘) and says: "The variable is not in 𝔓 → 𝔘, by the condition on the given step." The condition on the given step is only that the variable is not in 𝔘. It says nothing about 𝔓.

A situation where the cited condition holds and the claim fails: 𝔓 = ¬F(a), 𝔙 = F(a), 𝔘 = A.

* The given step from F(a) → A to (Ex)F(x) → A is allowed; but a is in 𝔓 → A, so the schema may not be applied to F(a) → (𝔓 → A).
* 𝔓 → ((Ex)F(x) → A) is in fact false in a domain of two things, although 𝔓 → (F(a) → A) is identical (J05).

*Closing it.* 𝔓 is closed by the hypothesis of the Lemma, so the variable is not in 𝔓. By the condition on the given step it is not in 𝔘. Hence it is not in 𝔓 → 𝔘, the schema applies, and exchanging back gives 𝔓 → ((Ex)𝔙(x) → 𝔘). The same holds for (EX). Case 5 names both reasons; case 6 must too. The theorem uses the Lemma for arbitrary derivations, so the result rests on this case.

The other steps follow from what they cite:

* Cases 1–5: nothing to object.
* Case 7: the converse rules have no condition on variables, so nothing is asked of 𝔓.
* Case 8: short but right; a renamed 𝔓 can be renamed back at the end.
* The cases cover every rule listed in the calculus.
* (⇒): dropping the signs, the given derivation and binding lead from cl𝔄 to cl𝔅. "In the same way" is a true exchange of 𝔄 and 𝔅.
* (⇐): correct, without the Lemma.

The section on the "limit" is an aside; nothing rests on it. Gödel's theorem gives its first half only. That the second stage proves the consistency is a further known theorem, not named.

Reading r17.1: the last letter does look like the b of page 117, r19. Undecided; the proof does not depend on it.

## The first reader's programs

All 17 checks pass. I read `kernel.py` and `run_all.py`; I found no check that tests less than `answer.md` says.

* K02–K10 build derivations and re-check each line by the rules (with the same rule function).
* The program is sounder than the text in case 6: `lift` refuses a premise that is not closed, and the there-is rule tests the whole consequent 𝔓 → 𝔘. K15 and K16 show the need for "closed" in cases 5 and 4 only, not in case 6.

## My own program

`checks/run_all.py`, 8 of 8 pass, own code, named bound variables.

* J01, J02: the statement itself for formula variables without argument: all 256 pairs of truth functions of A, B, and all 4096 pairs of one of A, B with one of A, B, C. No counterexample.
* J03, J04: the Lemma, cases 3–7: every step found in a bounded three-round search from five closed premises lifts, and each result is true in one and two things.
* J05–J07: case 6 as above; mended, it holds in all 150 there-is steps of a two-round search. With open premises cases 4, 5 and 6 fail, cases 3 and 7 never.
* J08: direction (⇒) for 1919 derived formulas from seven open premises, tested by truth in one and two things.

Small cases, not a proof. Cases 1, 2 and 8 I checked by hand.
