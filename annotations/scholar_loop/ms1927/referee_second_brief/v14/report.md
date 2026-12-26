# Referee's report

**Verdict: stands.** No step fails. The points below concern wording; none is a gap.

## The statement

Page 88 r03-r08 gives a procedure for removing the variables. Page 91 r18-r19 says that it works, in a system with quantifier axioms and rules, for all formulas met from the end formula down to the lowest quantifier rules. The theorem says exactly this, for the same axioms (91 r21), the same two rules (91 r15-r17) and the rule of substitution of page 86. It is somewhat wider: any axioms, eps included, and any end formula. So it is the page's statement.

## The steps

* **Lemma, first half.** Correct. It uses silently that the hole c occurs in no value of the second substitution (needed for a plain variable too). A hole is no variable, so this holds.
* **Lemma, second half.** Correct.
* **Substitution.** Follows from the lemma. The composite is closed because s has a value for *every* variable, as the Statement requires.
* **Quantifier rule** (the dual is really the same). I tested this one apart. That the premise under s* begins with the same As needs "a not free in A". The step does not name this, but it is part of the rule as given in the Statement. That s* passes under (a) needs s closed; this is named one sentence later. Without either condition the step fails (J04); with both it holds in all cases tried (J03). The new premise is derivable: it comes from the old one by one more substitution, s*. This is left unsaid.
* **Induction.** "As before" covers it if a stands in K only at its argument places. With another a in K the result is no longer a use of the schema (J05). This is the ordinary reading of the schema, but the Statement does not say it. Also, "K0 is treated further" goes above an obstacle, while the end piece was defined as not crossing one. Harmless: the proof does more than the theorem claims.
* **Point 4; numerals above the obstacle.** Both follow.

## The remarks after the proof

* The example of the caught letter is right (J07).
* The remedy, lettering by depth, keeps detachments and obstacles letter by letter. But when an eps term is put into a quantifier axiom, the result is an instance only up to bound letters: with K = (Ex)(x = a) and an eps term for a, the inner quantifier gets different letters on the two sides (J08). The proof's convention on bound letters covers this; the remark should say it.
* "The page 91 expansion is not affected" is given without a reason. It is true: K, b and the list are closed, so putting b in and expanding commute, up to bound letters.
* The proposed reading at 88 r08.12 fits the mathematics. I could not confirm it from the ink: the gallery in my folder shows neither of the two words compared.

## The first reader's programs

All 12 pass here (22 seconds). `answer.md` calls them samples and rests nothing on them, so none tests less than claimed. For the record:

* K01 draws its substitutions at random from the grid and passes over about half of the triples.
* K11 uses proofs without eps terms.
* The random proofs contain all the rules in good number, and the checker compares every leaf, detachment and obstacle with its rule.

## My own programs

`checks/run_all.py`, 10 checks, all pass (9 seconds), sharing no code with his:

* J01, J02: both halves of the lemma on a fixed grid, open and catching values included: 41580 and 11025 cases.
* J03-J05: the quantifier and induction steps alone, and what happens when a condition is dropped.
* J06: the statement itself on 974 small proofs, built systematically in three rounds from six axioms and cut off at a fixed number, each with three closed s and carried on above every obstacle with two numerals. No counterexample; the 249 runs with a closed end formula leave it unchanged. No inductions here (J05 has them).
* J07-J10: the remarks.

The verdict rests on reading the proof.
