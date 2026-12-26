# Referee's report: replacement of parts (R150, R168)

**Verdict: stands.** No step on which the result rests fails to follow from what it cites.

## The statement

Page 71 r05-r08 says: if 𝔄 occurs at one or more places in 𝔖, as a part in the sense of the propositional calculus, and 𝔗 comes from 𝔖 by putting 𝔅 for 𝔄 everywhere, then 𝔖 is transformable into 𝔗. Rows r09-r11 give the cases &, ∨, ¬, and r13-r14 the step to (x). By r02 "transformable" means that 𝔄 ~ 𝔅 is provable. The photographs agree with this reading.

The theorem proved is this statement for contexts of any depth, in the calculus of p. 63, as the item asks. It adds (Ex), →, ~ and replacement at some places only. Two hypotheses are added and named: 𝔄 ~ 𝔅 provable, and the results are formulas. The first is not written in r05-r09; without it the sentence is false. The second is the condition of p. 63 r21 and p. 69 r26. So the statement is the page's, with its unwritten conditions supplied.

## The steps

* **Cases 0, 2, 4, 5, 6:** each follows from what it cites. Cases 5 and 6 use the earlier ones only as calculations on K₁, K₂, so nothing is circular.
* **Case 1:** insertion of free letters for free letters cannot capture anything, and it is allowed because the premise is a derived formula.
* **Case 3:** the text names only F₁ ~ G₁. The third link, F₂&G₁ ~ G₂&G₁, needs F₂ ~ G₂ (J06). That is the induction hypothesis for the other member, so it is an unnamed citation, not a gap.
* **Case 7:** this is the case where an error would be likely. The schema has two conditions, and both are verified in the text: a is not in (x)F₁(x), since a is new, and x is not in G₁(a), since (x)G₁(x) is a formula. The converse needs x not in F₁(a), which holds because K[𝔄] is a formula. That K₁(a)[𝔄] is again a formula is said without a reason. It is true: putting in the new letter and putting in 𝔄 commute (J03).
* **Case 8:** really is similar. The second schema needs a not in (Ex)G₁(x) and x not in F₁(a), and both hold for the same reasons.
* **Letters:** p. 63 writes its axioms and schemata with a and x only. The proof uses them for any free and any bound letter. Pages 66 r09-r25 allow this, and r21 of p. 63 must be read in the same way for (y)𝔄(y) to be a formula at all. The proof should cite p. 66 here; I count this as a missing reference, not a gap.
* **Supplements** (propositional calculus alone, conditions 1-3): true, and they follow. The result does not rest on them.

## The first reader's programs

All 16 checks pass when run. K04 is complete for contexts in H, C up to depth 2 (1,471). K07 covers 3,286 contexts but not all of depth 3, because the second members are restricted; the answer does not claim completeness. The checker examines every line for its rule and for being a formula, and it does not rely on the builder. K12 spoils lines only by negating them, plus one wrong use of the schema. No check tests less than claimed.

## My own programs

`checks/run_all.py`, 8 checks, all pass. None of the first reader's code is used.

* J01: truth tables for all 5,479 propositional contexts in H, C, D to depth 2; no counterexample.
* J02: 9,858 replacements behind quantifiers, with three provable pairs, in sampled structures of 2 and 3 things; no counterexample.
* J03: the unreasoned words of case 7, on 15,792 instances.
* J04: my own builder and line checker derive K[𝔄] ~ K[𝔅] for 3,286 contexts.
* J05: with a letter that is not new, the lines of case 7 are refused.
* J06: the links of cases 3 and 4.
* J07, J08: conditions 2 and 3 are needed.

These runs test the proof; the general result rests on the induction, which I checked by hand.
