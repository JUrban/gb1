# Referee report: the letters a and x are not special (R154)

**Verdict: stands.** Certainty 92.

## The statement
It is the page's. Hypotheses: b stands in 𝔄→𝔅(b) only at the argument place (66 r15) and y does not occur in 𝔅(b) (66 r17). Conclusions: 𝔄→(y)𝔅(y) (62 r17) and, for the being-sign, (Ey)𝔅(y)→𝔄 (62 r20). Other letters are 62 r18–r19. It is a rule about derivable formulas, which the answer says. The calculus is that of page 63 plus renaming of bound variables. Page 63 does not list renaming, and the answer says so.

## Steps
Lemma 1, Lemma 2 and steps 1–6 follow from what they cite. I found no missing case and no counterexample.

Points that are blemishes, not gaps:
* **Renaming, cited as 59 r04–r05.** These rows are only the heading ("Regel ... der gebundenen Umbenennung Variablen"), with outlines not transcribed. They do not state "also inside a formula, if w is not in G and the result is a formula". That wording is the reader's. It is the standard rule, and Bernays uses renaming at 66 r13–r14, r24 and 62 r10. The citation should say this.
* **Lemma 2** is stated for x→y and used in step 6 for y→x. The proof is symmetric in the two letters.
* **Step 4** cites "2 and 3". When y is x, step 3 is skipped and "x not in 𝔅" comes from the hypothesis.
* **Step 1** as worded would also fire when b is a. "Other letters" removes it there.

## The reader's programs
`proof/checks/run_all.py`: K01–K13 all print PASS (about 3 s).
* K01–K02 check a hand-written table of letter maps, not the derivation. The reduction of all formulas to that table rests on argument, as the answer states.
* K03–K04 run the derivation through a rule checker; the bounds printed are honest (K03 has six fixed 𝔄, only "or" and "not").
* K05 and K13 are samples or small exhaustive sets, described as such.
* K06–K11 are single instances, which suffice for "cannot be spared".
* **K12 tests less than it says.** It prints that "the rules of 63 stay in force", but samples only the two schemata and free-letter substitution. It does not test the axioms of 63 r07 or substitution for formula variables. The claim is nevertheless true: (y)F read as false commutes with both (my J07).

## My own checks
`checks/run_all.py`, written without the reader's code, J01–J07 all PASS (4 s).
* J01: derivation accepted and ends in the goal, 9856 cases; 𝔅 exhaustive up to (quantifiers, connectives) = (0,1), (2,0), all connectives, four letter pairs, eight 𝔄.
* J02: 16248 more cases, including all 𝔅 with one quantifier and one connective, and random deeper ones with other letters.
* J03: soundness on structures of two things (every third structure), 1536 rule instances.
* J04, J05: Lemma 1 and Lemma 2 (every order of renaming, there and back).
* J06: the hypotheses on b and y are needed.
* J07: the independence of renaming.

J01–J05 are bounded tests. That the theorem holds for all formulas rests on the two inductions and steps 1–6, which I checked by hand.

## Ink
I looked at the overview of page 66. The layout agrees with the reader's account. I did not re-read the shorthand words, and the hypothesis depends on the ledger's reading of them.
