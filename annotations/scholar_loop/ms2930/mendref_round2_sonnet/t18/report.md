# Referee report: R249 (page 107, r15-r19)

**Verdict: stands, with a gap.** The results are right as far as I can tell. One premise used throughout is not derived or cited in Step 1.

## The statement
I compared the answer with the page's transcription and photograph. The definitions of a<=b, a<b, fractions, r17 and r18 agree with the page. The page states no law, names "vier Eigenschaften" without listing them, and defines no sum or product of fractions ("usw."). The answer says so: the four properties are a reader's list, and F13-F16 use the reader's sum and product. So what is proved is the page's statement **in part**. A side remark: r21 refers to Landau's forthcoming book. From memory, not checked here, Landau's cut conditions are equivalent to this list.

## The gap (Step 1, 1; closable)
* "S a = (a) != 0, and S is one-to-one: (a) has the only element a." The reason gives one-to-one only. (a)!=0 also needs that 0 has no element.
* The answer then derives "everything else" from nine statements. The program also uses an induction rule (`induct` in `arith.py`), and Step 1 never derives it from the definitions. It is not among the nine. Without it the laws do not follow: J07 gives a model of S!=0, injectivity and the two sum equations in which 0+n != n.

**Closing it.** Page 104 defines the numbers as the intersection D of all sets containing 0 and closed under a -> (a), where 0 has no element. It states (a)!=0 and injectivity (r-lines as transcribed in `whole.md`). Given A(0) and A(x) -> A((x)) on D, separation gives M = {x in D : A(x)}. M contains 0 and is closed, so D is part of M. This is induction. a in (a) gives (a)!=0. I had no photograph or token file of page 104, only the running text.

## The other steps (see steps.tsv)
* Step 1, 2-4: follow. The recursion theorem's proof in `proofs.md` uses the same induction.
* F1-F12: derived by the program. The statements match the answer.
* F13-F16 (a)-(d): I redid the hand algebra; it is right.
* F17, C1-C6: follow. C5's hand proof for an arbitrary family is correct; the program alone would not give it.

## What the first reader's programs test
All 42 pass. The checker's rules looked sound on reading. Fifteen checks test less than their line suggests:
* K12-K17, K22, K26, K28-K31 (12 checks) print "derived: ..." but only test that the theorem filed under that name is closed. `want` has no statement for F7-F12, F17, C4 or C6, despite the comment that "the statements are written out again here and compared". A wrong statement would pass. I compared F8-F12 by program (J08) and read F7, F17, C4, C6 by eye; they are right.
* K01: the sum and product test iterates Python's +1 and +i, so it can hardly fail. S!=0, injectivity and a<b are not tested.
* K04: a constant comparison, 1*1 < 2*2.
* K35: assumes the union V is part of D (and K part of V) instead of deriving this from the union's definition.

Also, K36's model is a finite chain, where every union is a member of the family, so it cannot fail in the interesting case.

## My own checks (`checks/run_all.py`, 9 pass)
The pages' sets and recursions; F1-F11 on members 1-5; F13-F16 with both members replaced at once; C2 and C4 on finite truncations (weak evidence for cuts); F17; the model showing induction is needed; statements of F8-F12; a random soundness test of the checker's term normal forms. No counterexample found.
