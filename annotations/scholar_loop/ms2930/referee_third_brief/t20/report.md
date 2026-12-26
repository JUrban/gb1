# Referee's report: item 12, page 118, r15-r18 (R270)

**Verdict: stands.** Certainty 95.

## The statement

The page says (r16-r18): instead of "A(A,B,a) is deductively equal to B(A,B,C,a,b)" we now have the equivalence (X)(Y)(x)A(X,Y,x) ~ (X)(Y)(Z)(x)(y)B(X,Y,Z,x,y). The answer proves: mutual derivability holds if and only if the equivalence of the closures is derivable. That is the page's statement. "Instead of" and "entbehren" (r15) need both directions, and both are proved. "Deductively equal" is taken as mutual derivability, and the calculus is that of pages 063 and 114, extended to bound formula variables. The answer cites page 064, which is not in the folder; the rules it lists stand in the survey on page 063.

## The steps

* **Cases 1-3.** Correct.
* **Case 4 (substitution).** It uses that P has no free variable of either kind, and says so. With an open premise it fails (J06).
* **Cases 5 and 6.** Two conditions are needed: the variable is not in U (the proviso of the original step) and not in P (P closed). Both are named. In case 6 the new consequent is P -> U, and the variable is absent from it for these two reasons.
* **Case 7.** In P & U -> (X)V(X), or (EX)V(X) -> (P -> U), the converse rule applies directly.
* **Case 8.** Renaming in the part G is enough. The answer is short here: if P is renamed beforehand to P', one gets P' -> G and must rename back at the end. The renaming rule allows that. In fact the precaution is not needed: no step of cases 1-7 puts P inside the scope of a quantifier.
* **Exhaustiveness.** The cases are the formulas and rules of page 063 (I, II, III), renaming, and the rule of page 114 with its converse. Nothing is left out.
* **(=>)** Dropping all-signs: for (X) by the converse rule with a derivable antecedent, as page 114 itself does; for (x) by substitution in (x)A(x) -> A(a). (The bound x of this axiom may first need renaming; routine.) Then B, then cl B by binding. The lemma is applied to cl A and to cl B, and both are closed, so its hypothesis is met.
* **(<=)** Binding is allowed on a premise, since derivability from A lets the rules act on the free variables of A. Correct.
* **The limit of "entbehren".** The result does not rest on this remark. The claim is true, but Goedel's theorem alone gives only its first half (not derivable on the first stage). That consistency is derivable on the second stage needs the truth definition by full comprehension. This is standard, but not named.
* **Reading r17.1.** In the photograph the last letter is a tall open loop; b is plausible. The proof is indifferent to it.

## The first reader's programs

All 17 checks pass. The checker recomputes every line from the rules, with the provisos. The lifting compares every line with P -> G. The way back is run in both directions for all nine pairs. The random test uses each rule at least 50 times over the whole sample. In K17 the program computes only the inequivalence of the closures; that the pair is not deductively equal is plain, since identical formulas yield only identical formulas. I find no check that tests less than is claimed.

## My own program

`checks/run_all.py`, 7 checks, all pass, no code of the first reader:

* J01: the statement itself, complete for all 256 pairs of truth functions of A and B.
* J02, J03: the lemma on 500 random derivations in a calculus with named bound variables and an explicit renaming rule (1600 renamings), so case 8 is now tested too; 494 of the final implications computed true in domains of 1 and 2 things.
* J04, J05: two new pairs, the first with exactly the variables of r16-r17, the second with inner bound variables; both implications of the closures and both ways back.
* J06: with an open premise cases 4, 5 and 6 each fail, with countermodels.
* J07: cases 5 and 6 as rules on truth values, complete for two things.

No counterexample.
