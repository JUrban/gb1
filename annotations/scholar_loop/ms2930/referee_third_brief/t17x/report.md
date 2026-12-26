# Referee's report: the letters a and x are not special (66 with 62, R154)

**Verdict: stands.** No step on which the result rests is wrong or missing.

## The statement
It is the page's. 66 r15 (its photograph agrees with the ledger's reading) and r17 give the two hypotheses, 62 r17 the conclusion, 62 r20 the being-sign, 62 r18–r19 the other letters. The calculus is that of page 63 with the renaming of page 59. The proof is syntactic, for every formula, which is what the item asks in place of 300 samples.

Page 59, as read, has only the heading of the renaming rule and warnings about collisions; the wording is the reader's, but it is the standard rule, and pages 62 and 66 use it inside formulas.

## The steps
* **Lemma 1.** Correct. The auxiliary letter e must be different from s and t as well as new to G; "new" must be read so.
* **Lemma 2.** Correct in all cases. In the case Qw G(w), w differs from x by the case and from y because y is not in F; the steps bring in only y, so putting w back disturbs none of them.
* **Step 2** is the one place I hesitated over. Its spoken reason, "a stood nowhere before", does not alone give "a only at the argument place" and "𝔄* does not contain a": were b also in 𝔄, a would now stand in 𝔄* (J08). What is used besides is that b stood only at the argument place. That is the hypothesis of the theorem, stated in the item and in force for Φ₀, so I count this as brevity and not as a gap.
* **Step 3.** Steps 1 and 2 change only free letters, so y is still absent and Lemma 2 applies.
* **Step 4.** Both conditions are there.
* **Step 5.** The a's of step 2 have been bound in step 4, so a for c restores exactly the old ones.
* **Step 6.** After step 3 the only x is the outer one, so x to z is one renaming. Every y comes from an old x, so y to x restores 𝔅. Then y is absent and z to y is legal.
* **Being-sign and other letters.** The similarity is real: only step 4 looks at the side and the quantifier.

## The programs
`proof/checks/run_all.py` prints 12 PASS lines. Two checks test less than is said; the result rests on neither.
* **K03** is called complete within its bounds. It is not: the generator puts only being-signs inside another quantifier, and of the connectives it knows only "not" and "or". My J01 runs the full range and finds no failure.
* **K12** says the rules of page 63 stay in force when every (y)F is read as false. It tries only the two schemata and one substitution of a free letter. The claim is nevertheless true: detachment and the initial formulas in x are untouched, and the reading passes through all connectives and substitutions.

K01–K02 do what is claimed: a table of letters settles the end formula and the conditions of step 4. K04 and K05 are samples and are called so.

## My own attempt to break it
`checks/run_all.py` uses its own rule engine and nothing from `proof/`; 10 of 10 pass.
* **J01, J03:** steps 1–6 for all 2976 𝔅(b) up to two quantifiers, or one quantifier and one connective, with six 𝔄 and both schemata (35712 derivations), and for 8000 random deeper cases. All end in the goal.
* **J02:** the statement by meaning, 1400 sampled premises in all 136 structures with one or two things: no counterexample.
* **J04, J05:** Lemma 2 on 10984 formulas in every order of the renamings; Lemma 1 on 2976 formulas.
* **J06, J07:** without the hypothesis on b the theorem fails.
* **J08–J10:** what step 2 uses; the third letter in step 6; what K03 leaves out.

These are finite tests; the general result rests on the two inductions, which I checked by hand.

## Consequence
The proposed note for R154, "proved for all formulas", is justified; the status can stay.
