# Referee report: completeness of the long formula and of Nicod's (page 16)

**Verdict: stands, with a gap** (certainty 97).

## The statement

It is the page's matter. r17 and r19 + r22 agree with the formulas used (compared with the page reading and the overview photograph). The rules are substitution and detachment, and for Nicod "from A and A/(B/C) infer C" (lecture_v3, R043; page 17 itself is not in my folder). "Full system" is rightly taken as: every identical formula in the system's own signs is derivable. The page asserts no such thing on page 16, and the answer says so.

## The steps (table in steps.tsv)

**2.4 is wrong as written.** Sigma is defined as (E/B)/((A/E)/(A/E)). Step 4 takes P := (A/(B/C))/(Sigma1/pi(D1)) in step 3, so the Sigma that comes with this P is Sigma' = (E/Sigma1)/((P0/E)/(P0/E)), P0 = A/(B/C). The displayed ((Sigma1/pi(D1))/pi(D))/(Sigma/pi(D)) has the old Sigma. With Sigma1 a letter it is not identical, hence not derivable.

*Closure:* write Sigma' for Sigma in that formula. It then follows from 3 and rule (ii) exactly. Step 5 uses the formula only as X/(Y/pi(D)) and discards Y, so pi(D) follows unchanged. The first reader's program and proofs.txt have the right formula; only the text is wrong.

**Smaller points, not affecting the result.**
- 2.6: "With it" (the swap) the chain rule, X->Z and X->Y. These also need rule (i) and pi(D). Both are available, but the derivations are not written. I carried them out.
- 4(b): for the stroke with both letters true one needs (A/B)->(A->not B). The text never names it; only the program derives it (K04 `st`). It follows from not not B->B by (i) and the swap.
- 2.9 and section 3 give no derivation in the text; the lines are in proofs.txt, which I replayed.

All other steps follow. In 4(a) the restriction of derivations from premises is stated and respected.

## The first reader's programs

`run_all.py` prints 26 passes. K03-K07 replay proofs with a separate checker. K08-K18 build and replay the lemmas and the proofs for small identical formulas. One check does less than its line suggests: in K02 the brackets of r17 are typed into the program; "by stroke length" is not tested (letters, strokes and tautology are). K25 only shows that the program's own checker refuses the two forbidden moves, as its line says.

## My checks (checks/run_all.py, 11 pass, about 22 s)

- Section 1 and section 2, steps 1-8, carried out as written in my own kernel, including the failure of the literal 2.4 and the mended form.
- Every line of proofs.txt (four systems) re-checked from the page's axioms by my own parser.
- My own deduction theorem and Kalmar induction: from the long formula alone, 466 identical formulas (2 letters, at most 4 signs) and 216 (3 letters, at most 3); for Nicod, 192 stroke formulas (2 letters, at most 5) and 6 (3 letters, at most 3). Nicod's K, S, N are taken from proofs.txt after the re-check.
- Attempt to refute by finite tables that keep the rules and verify the axiom: Nicod, all 2- and 3-valued tables (35 models); long formula, all 2-valued and 4204 of the 19683 3-valued implication tables (time bound), 133 models. No model falsifies any of the small identical formulas tried (7 and 11). This is a weak test, not a proof.
