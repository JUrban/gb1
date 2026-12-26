# Referee's report: replacement of parts, contexts of any depth (R150, R168)

**Verdict: stands.**

## The statement

Page 71 r05-r08: if 𝔄 occurs in 𝔖 at one or more places, as a part in the sense of the propositional calculus, and 𝔗 comes from 𝔖 by putting 𝔅 for 𝔄 everywhere, then 𝔖 is transformable into 𝔗. Rows r12-r14 add the step behind (x).

The theorem has this conclusion, for the calculus of p. 63. It adds two conditions and says so:

* 𝔄 ~ 𝔅 derivable. The page does not write it here, and without it the sentence is false.
* K[𝔄], K[𝔅] are formulas. For contexts of the propositional calculus this holds by itself (p. 63 r20), so nothing is lost for r05-r08. Behind a quantifier it is the condition of p. 69 r26.

The theorem also covers more than the page: →, ~, (Ex), contexts that mix quantifiers and connectives, and replacement at only some places. So the statement is the page's, with the omitted condition supplied.

## The steps

* **0, 1.** Correct.
* **2-6.** Correct. The third link of step 3, F₂&G₁ ~ G₂&G₁, needs F₂ ~ G₂; F₁ ~ G₁ alone does not give it (J06). This is the induction hypothesis for K₂. The proof has it but does not name it. It also does not say that K₁[𝔄], K₁[𝔅] and so on are formulas; p. 63 r20 gives this at once. I count neither as a gap.
* **7, first part.** "a is new" would not keep x out of G₁(a), since 𝔅 may have a bound x of its own. The proof does not argue so. It uses the hypothesis that K[𝔅] is a formula: by r21 the part behind (x) comes from a formula without x, so it has no sign (x); 𝔅 stands in that part because H is in K; hence x is not in 𝔅. Each link follows (J05).
* **7, derivation.** The conditions of the schema are met: a is not in the front member, a stands in the back member only where x is to go, and x is not in it.
* **8.** The schema for (Ex) has the quantified member in front, and the proof changes the roles correctly.
* **Conditions 1-3.** Correct.

**One remark on the wording.** Steps 7 and 8 use r07-r10 and r21 for whatever bound letter K has. The survey of p. 63 writes only x and has no renaming rule; the ledger of c16 (L55) notes that renaming cannot be derived from it if x is taken literally. The answer should say that x stands for any bound letter (pp. 62, 66, 67 r07). Taken literally throughout, r21 too allows only x, and the proof holds for those formulas.

## The first reader's programs

All 19 checks pass. `calculus.py` has a real line-by-line checker, separate from the builder, with the conditions of the schemata and the formula concept built in. K04-K08, K10 and K19 therefore test derivations. K17-K19 test what step 7 claims.

Two checks cannot fail. **K02** compares a table entry with itself (J09: it passes for tables of random numbers too). **K03** lists all four functions of one truth value and finds that nothing lies outside the list. The proof loses nothing.

## My own program

`checks/run_all.py`, 9 of 9 pass, without the first reader's code or `tools/logic.py`:

* all 1,471 propositional contexts of depth up to 2, as implications (J01);
* contexts with quantifiers up to depth 3, clashes of letters included, for three pairs 𝔄, 𝔅 with signs of their own: 13,428 cases in which both sides are formulas, no failure in domains of 1 and 2 things (J02); 3,942 failures where one side is no formula (J03);
* 1,500 random contexts with 6 to 36 signs, no failure (J04);
* the first part of step 7 and the conditions of both schemata in 30,318 cases (J05);
* the links of steps 2-6 from exactly their premises (J06), and the lines of steps 7 and 8 (J07);
* condition 3 (J08), K02 (J09).

Truth in domains of 1 and 2 things is evidence only; the verdict rests on reading the proof.
