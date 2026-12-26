# Referee's report: item 12, deductive equality becomes equivalence (page 118, r15–r18, R270)

**Verdict: stands.**

## The statement

The page says (r15–r18): the notion of deductive equality can now be dispensed with; instead of "𝔄(A,B,a) is deductively equal to 𝔅(A,B,C,a,b)" we have (X)(Y)(x)𝔄(X,Y,x) ~ (X)(Y)(Z)(x)(y)𝔅(X,Y,Z,x,y). "Instead of" asserts both directions, and both are proved, for any number of variables. Deductive equality is taken as on pages 071–072 (each derivable from the other, substitution allowed). The rules are those of pages 064 and 114. I checked them against `whole.md`; there is no photograph of page 114 in the folder.

One reading is involved, and the answer names it: "derivable" means derivable with bound formula variables on both sides. For deductive equality on the first stage only "⇒" is proved; "⇐" gives derivability on the second stage. I take this as the page's sense, since the page speaks from within the extended calculus ("jetzt").

## The steps

I found no step that fails to follow from what it cites (`steps.tsv`).The points I doubted:

* **Cases 4, 5, 6.** The whole proof hangs on 𝔓 being closed, and it is cited where it is needed. With an open premise each case breaks at that place, and the conclusions are false: A → ¬A, A(a) → (x)A(x), A(a) → A(b) (J07).
* **Case 7.** The answer does not mention the changing back after the rule. It is the exportation or exchange of cases 5 and 6. No gap.
* **Case 8.** This case rests on argument alone, as the answer admits. I tested it with named bound variables, renaming being a rule and Bernays's formation rule (no variable bound again in its own scope) enforced. The precaution of renaming 𝔓 beforehand was never needed: 𝔓 stands beside 𝔊, never inside its scope (J03, J04). If it is used, 𝔓 must be renamed back at the end, which is harmless.
* **"By binding" in (⇒) and (⇐).** The listed schema has an antecedent; binding without one needs a derivable antecedent, then detached. The answer names this device one sentence earlier; pages 067 and 115 have the rule. Not a gap.
* The cases are exhaustive for the rules listed.
* **The limit.** The Peano example rests on Gödel's theorem and on the fact that second-order arithmetic with full comprehension proves the consistency of Peano's arithmetic. Both are standard; the theorem does not need them.
* **Reading r17.1.** In the photographs the last letter has the same tall loop as the b in page 117, r19. It is b.

**cl𝔄 → cl𝔅 in (⇒).** This step does not follow from what it cites. The derivation of 𝔅 from 𝔄 may substitute for the free variables of 𝔄 (deductive equality allows it, pages 071–072), so having 𝔄 once from cl𝔄 is not enough; it has to be shown that each substituted instance of 𝔄 used there also comes from cl𝔄 before the lemma can be applied.

## The first reader's programs

All 17 checks pass. K02–K10 really build derivations and re-check them, but the checker shares its rule function with the builder; I read that function and found it sound.

* **K14** lifts 400 derivations. By my count (`checks/probe_first_reader.py`) the last line rests on the premise in only 52 of them. Still, every line is lifted, and 1866 of the 10052 rest on the premise. It tests what it claims.
* **K17** tests less than claimed: it computes that the closures of A and A ∨ ¬A are inequivalent, but only asserts that the two are not deductively equal. That is obvious (from an identical formula only valid ones follow), so nothing depends on it.

## My own programs

`checks/run_all.py` uses none of his code; 10 of 10 pass.

* **J01**: the statement for all 4096 pairs of propositional formulas in A,B and in A,B,C, as truth tables.
* **J02**: the statement for all 4096 pairs of formulas made of A(a), A(b), (x)A(x), (Ex)A(x). Deductive equality is decided through the substitution instances and the completeness of the one-place calculus, closures by truth in 1 to 4 things. 2530 pairs are deductively equal, only 64 equivalent when open.
* **J03–J05**: the lemma on 600 random derivations with named variables; in 449 the last line rests on the premise. 1500 lifted lines are also true in domains of 1 and 2 things.
* **J06–J10**: the propositional formulas, the need for closedness, closing and dropping, r20 derived without the lemma, controls.

J01, J02 and J05 are tests by truth, not derivations. The general statement rests on the induction, which I followed by hand.
