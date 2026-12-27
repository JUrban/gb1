# Referee's report: item 12 (R110, R112, R125)

**Verdict: stands.** No step fails to follow from what it cites. Two remarks on wording, neither a gap.

## The statements

* **R110** (p. 54, r06-r08). The page itself calls it an axiom. "Nothing to prove" is right.
* **R112** (p. 54, r11-r13). The page: with the axiom of choice one can prove the well-ordering theorem. Proved: from 1)-4) and 6) every set m has a well-order. That is the theorem. Axiom 6) is used for non-empty members; the page supplies this condition itself in r20-r21, and the answer says so.
  *Remark 1.* The page explains the theorem as "every set can be counted transfinitely". The answer does not discuss this. If counting is having a well-order, as in Zermelo, it is what is proved. If it meant a one-to-one relation to an ordinal *that is itself a set of the system* (built from 0 by x+(x)), it would not follow from axioms 1)-6): the sets of rank below omega+omega satisfy them, contain a well-order of type omega+omega, and do not contain that ordinal. I take the first sense.
* **R125** (p. 57, r19). The page: the further laws need another way of inference. The table: they do not come from the definitions alone. The second is proved. That the laws meant are these three rests on the struck r18 and p. 59, as the ledger says.

## The steps

All are in `steps.tsv`. The places I doubted:

* *R112, step 2, "K is closed (K07)".* K07 is a finite test and proves nothing in general. The definition of K does: m, A' and the intersections lie in every closed F, hence in K.
* *Step 3, C properly within A.* The claim is that C lies within A'. The premises named (A' comparable with C, A minus A' a single thing) suffice (J03), and comparability is really needed (J04). It is available: A' is in K and C is in G.
* *Step 4, R(e) = C(B).* It uses "R(e) within C(B)' or C(B) within R(e)". Step 3 proves this for every non-empty C in G, and G = K; C(B) is non-empty because B is. Correct.
* *R125, the product.* *Remark 2.* The page replaces every **1** of b by a; the model replaces every **sign** of b, while reading 1 as x. For numerals the two agree. In the model they differ: with only each 1 replaced, 1·y = y·1, so the answer's witness against ab = ba would fail. The conclusion does not depend on this. Under the literal wording the recursion equations and the laws of r12, r15, r17 still hold (a law of substitutions), and y·11 = yy while 11·y = y; (x+y)·11 = xyxy against xxyy remains (J10, J11). The answer rests on the recursion form, which its own model satisfies, so its argument is complete.
* *"Hence no derivation".* Correct: whatever follows from the equations holds in every model of them.

## The first reader's programs

All 13 pass. K01-K07 test finite sets only, and the answer says so. K03-K06 run over the chain generated from m, not over the intersection of all closed families; K07 compares the two for 0..3 things. K08 tests less than the paragraph it supports: it checks that 1 is no successor, but not that the successor is one-to-one. That is obvious for words (J12).

## My programs

`checks/run_all.py`, 13 checks, all pass, none using the first reader's code.

* R110: J01.
* R112: representatives filtered from all subsets of the union (J02). The crucial case of step 3 from its premises alone (J03, J04). All closed families over 3 things (J05). Step 4 for every closed chain, minimal or not (J06). The statement for all choice functions on 0..4 things (J07). One infinite set, with a choice function that must pass a limit stage: the numbers, evens before odds (J08, the chain given by formula, tested in a window).
* R125: both readings of the product (J09-J11), the successor (J12), numerals 1..9 (J13).

No counterexample was found. The general case of R112 rests on the argument, not on these tests.
