# Referee's report: deductive equality becomes equivalence (page 118, r15–r18)

**Verdict: stands.** Certainty 95. One reason in case 6 is incomplete; the hypothesis of the Lemma supplies it at once.

## The statement

The rows (r16–r18, looked at in the ink) say: instead of "𝔄(A,B,a) is deductively equal to 𝔅(A,B,C,a,b)" we now have the equivalence of the two formulas closed by all-signs. "Can be dispensed with" (r15) asks for both directions; both are proved, for arbitrary 𝔄 and 𝔅. "Deductively equal" is mutual derivability with substitution into the premise allowed (page 071: A and ¬A). The rules are those of pages 063 and 114. So it is the statement of the page.

One qualification, made in `answer.md` itself: the page does not say on which stage "derivable" is meant. With bound formula variables allowed on both sides, "if and only if" is proved. If deductive equality is meant on the first stage, only left to right is proved, and the Gödel example shows that the other direction fails. I find the example right, by known theorems. It needs sum and product as proper names, not as formula variables, for which one could substitute.

## The steps

* **Lemma, cases 1–3.** Follow.
* **Case 4.** Follows: 𝔓 has no free variable of either kind.
* **Case 5.** Follows; the proviso needs 𝔓 closed, and this is said.
* **Case 6.** The step is right, the reason incomplete. "By the condition on the given step" the variable is not in 𝔘; that it is not in 𝔓 follows because 𝔓 is closed. This is the hypothesis of the Lemma, so I do not count it as a gap. Add the clause. With an open 𝔓 case 6 breaks as cases 4 and 5 do (J05).
* **Case 7.** Follows; these rules have no proviso.
* **Case 8.** Follows. Renaming is missing from the list of rules given there; page 066 uses it. Renaming in 𝔓 is not needed if a clash means coming into the scope of a like-named sign, since a substitution acts only inside 𝔊 (J07). Under a stricter convention it is needed, and one renames back at the end.
* **Exhaustiveness.** The cases cover every rule of pages 063 and 114. Further axioms, such as identity, fall under case 1.
* **Theorem, left to right.** Follows; the closed premise yields the open one by dropping the all-signs.
* **Theorem, right to left.** Follows: bind, detach, drop.

**Reading r17.1.** The last letter looks to me like the b in Sq(a,b), page 117, r19. The proof does not depend on it.

## The first reader's programs

17 of 17 pass. The kernel accepts a line only by a rule, with the provisos; premises are tracked; the lift follows the cases of the proof. K02–K10 are real derivations in both directions, for nine pairs, not for the Fraktur letters. K14 is a random sample and is called one; its comparison with truth covers 79 of the 400, as printed. Case 8 is not tested, as `answer.md` admits.

One check tests slightly less than its line says: K17 computes only that the closures of A and A ∨ ¬A are not equivalent; that the pair is not deductively equal is asserted. It is true: from A ∨ ¬A only valid formulas follow.

## My own program

`checks/run_all.py`, with its own formulas (named bound variables), rules and truth evaluation: 10 of 10 pass.

* J02: the induction step on 8952 derived lines from 6 closed premises, every rule used, renaming included. The search is capped, so not complete for any depth.
* J03, J04: the consequences agree with truth in 9 structures of 1 or 2 things. J04 tests left to right on 3786 formulas from 10 open premises; for 657 the open implication fails, so closing is essential.
* J05, J06: open premises break cases 4, 5 and 6.
* J08: all 256 pairs of truth functions of A and B are mutually derivable exactly when the closures are equivalent: both directions, complete for two propositional variables.
* J09, J10: the page's example and a sample of the shape r16–r18, by truth in small domains only.

No counterexample.
