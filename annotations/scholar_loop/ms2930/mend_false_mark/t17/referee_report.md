# Referee report: the letters a and x are not special (R154; 66 r15-r25, 62 r13-r20)

**Verdict: stands.** No step is wrong and none is missing. Two program checks cover less than described; the proof does not rest on them.

## The statement
It is the page's. I looked at the photographs of 66 r15-r25 and 62 r13-r20. 66 r15 has 𝔄→𝔅(b), then b alone among outlines (I take the reading "only at the argument place" from the ledger; the parallel outlines in r21 agree). r16-r17 have the clause on a and "y does not occur in 𝔅(b)"; 62 r17 has 𝔄→(y)𝔅(y). answer.md also proves the extensions of 62 r18-r20.

The rules are those of page 63 plus renaming. Of renaming, page 59 gives the heading and the double-binding examples; the exact wording in answer.md (new letter not in the scope, result a formula, allowed inside a formula) is a reconstruction. It is standard and used so in 62 r08-r10.

## The steps
* **Lemma 1.** Follows.
* **Lemma 2.** All four cases follow. In the case Qx G(x), "x not otherwise in G" does come from the formula concept. In the case Qw, w differs from both x and y, so putting w back disturbs no step.
* **Step 1.** Follows.
* **Step 2.** "As b stood only at the argument place, so does a" would not follow from the hypothesis on b alone: P(a)→P(a)∨P(b) is a case where it fails (J08). It needs also that a occurs nowhere beforehand. That is the closing sentence of step 1, the line directly before, so the premise is stated and available. Not a gap.
* **Step 3.** Follows: free-letter substitutions bring in no y, so Lemma 2 applies to 𝔅*(a), and its end formula has no x.
* **Step 4.** Both conditions hold: a by step 2 (renaming touches no free letter), x by step 3.
* **Step 5.** Follows: after the schema no a is left, so every a in the result comes from c.
* **Step 6.** Follows. After x to z, x is absent from (z)𝔅′(z), so Lemma 2 applies with x and y interchanged; then y is absent and z to y is legal. The result is 𝔅 again because y was not in 𝔅.
* **Being-sign.** Really similar: only step 4 uses the side or the quantifier.
* **Other letters.** Both selections of steps are right. For b = a the hypothesis gives that a stands only at its place, so steps 1, 2 and 5 fall away.
* **"Nothing can be spared".** Each example does what is said.

On step 4 one point is left open: step 3 removes x from 𝔅**(a) only and says itself that 𝔄*, left untouched, may contain x. Prefixing (x) then binds x a second time in the line 𝔄*→(x)𝔅**(x), so x would first have to be renamed in 𝔄* as well.

## The first reader's programs
All 12 checks pass. Two test less than claimed:
* **K03** says "every B(b)" within its bounds, and answer.md calls it "complete within stated bounds". The generator uses only "not" and "or", and as inner quantifier only (Ex); this is not said. It covers 1056 formulas 𝔅 where 2976 lie within the bounds (J09). My J01 covers all 2976.
* **K12** says that the rules of page 63 stay in force under the reading "(y)F false". It tests the two schemata and one substitution of a free letter on samples, not substitution for formula variables, the initial formulas or detachment. The claim is true: the reading commutes with the connectives, with (x) and with substitution.

## My own program
`checks/run_all.py` works on flat token strings and uses none of the first reader's code. Nine checks, all pass:
* J01: the whole derivation, with the claims of steps 1-6 asserted on the way, for all 𝔅 in the bounds, four 𝔄, both schemata: 23808 derivations.
* J02: 16 choices of the two letters, 4000 random pairs, renamings in random order.
* J03, J04: Lemma 2 on 12134 formulas and Lemma 1 on 11052, exhaustive within small bounds.
* J05: 700 random pairs in all 136 structures of one and two things: wherever the premise is true, so is the conclusion.
* J06, J07: the hypotheses on b and on y are needed.
* J08, J09: the points on step 2 and K03 above.

## Advice
The note of R154 may read "proved for all formulas". The description of K03 should be corrected.
