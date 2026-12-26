# Referee's report: the letters a and x are not special (66 r15–r25, 62 r13–r20; R154)

**Verdict: stands.** Every step on which the result rests follows.

## The statement
It is the page's. Hypotheses: b only at the argument place (66 r15), y not in 𝔅(b) (r17). Conclusion 𝔄→(y)𝔅(y) (62 r17), likewise for the being-sign (r20). Calculus: the schemata and substitution of page 63, and renaming from page 59, which pages 62 and 66 use by name. The hypothesis on b is not in the transcription of r15. In the photograph the row has 𝔄→𝔅(b), then b, then the same outlines as after a in r21 ("nur an der Argumentstelle"), so the proposal is well founded.

## The steps
* **Lemma 1.** Holds. The new letter e must also differ from s and t: with F = (x)R(x,a), a→b and e = b, putting x back would give (x)R(x,x). "New" has to be read that way.
* **Lemma 2.** All four cases hold. In the case w≠x the hypothesis is applied to G(e), which is shorter and does not contain y; w cannot collide, since only y is brought in. In the case w=x one renaming suffices, as no second x stands inside.
* **Steps 1, 2.** c is new, so it is not b. After step 1, a is absent, so after step 2 it stands exactly where b stood.
* **Step 3.** y is absent from 𝔅*(a), because steps 1 and 2 change no bound letter (Lemma 1). No quantifier encloses 𝔅*(a) in the line.
* **Step 4.** Both conditions are there: a not in 𝔄* (2), x not in 𝔅** (3).
* **Step 5.** All a's in the consequent have become x; the c's are exactly the old a's.
* **Step 6.** z new; then x is absent from the whole scope, so Lemma 2 applies with the letters exchanged, under a quantifier that binds z; then y is absent. The last formula is a formula because y was not in 𝔅(b).
* **Being-sign.** Really the same: only the schema depends on the side of the arrow.

"Nothing can be spared" and "What the program confirms" are supplements; the result does not rest on them. Two reasons there fall short:

* The renaming paragraph says the rules of page 63 stay in force when every (y)F is read as false, and cites K12. K12 tests only the two schemata and free letter for free letter. Detachment, formula for formula variable and the initial formulas are not tested. They do survive (J10), so the claim is true.
* K03 is called complete within stated bounds; it is not, see below.

## The programs
All 12 checks pass when run. Two test less than claimed.

* **K03** says "every B(b)" within its bounds. Its generator allows only the being-sign inside another quantifier, and only "not" and "or" as connectives. It lists 1056 of the 2976 formulas (J09); J01 covers all.
* **K12**: above.

The others test what they say. K01–K02 is a complete table of kinds of letters; it does not show that the renamings are legal, and `answer.md` leaves that to Lemma 2.

## My own checks
`checks/run_all.py`, 10 checks, all pass. They use a separate checker with the formula concept of 63 r21 taken literally.

* J01: steps 1–6 on all 2976 B(b) with seven 𝔄, both schemata: 41664 derivations end in the goal. J02: 4000 random deeper pairs.
* J03, J04: Lemma 1; Lemma 2 in every order for up to four quantifiers.
* J05: the statement itself by meaning, in all 136 structures of one or two things: no counterexample.
* J06: each hypothesis is needed. J07: without step 3 the schema is refused exactly when x is in 𝔅(b). J08: of the six orders of the three renamings in step 6 only the one used is legal.
* J09, J10: K03 and K12.

These are bounded tests; the general theorem rests on the two inductions, checked by hand.

## Consequence
The note of R154 may say "proved for all formulas". The status "proved on the page with a repair" is right: r15 and r24 must be completed, and r24 breaks off (S25).
