# R226: the three axioms of the least-number epsilon (n19, page 098, r03-r05)

**Item.** R226 stands as *stated, tested only*; settle whether there is something to prove.

## What is stated

For every predicate A of numbers and every b:

* (I) Ab -> A(eps_a Aa)   (r03)
* (II) Ab -> eps_a Aa <= b   (r04, the form written beside the struck one)
* (III) eps_a Aa != 0 -> A(eps_a Aa)   (r05)

I looked at the page overview and at rows r03, r04, r05 (first part): they agree with this. The words r00 are read as a heading that calls these axioms for the selection function. They are **axioms**: there is nothing to derive.

## What was only tested, now proved

The table's note says that the axioms fix the value. The test covered sets of numbers below 7. The general statement is: for every A exactly one number satisfies (I)-(III), namely the least number with A if there is one, and 0 otherwise.

Assumed: <= is an order on the numbers that is antisymmetric and in which every non-empty set has a least member; excluded middle.

**Existence** (hand argument). Let e be the least b with Ab if there is such a b, and 0 otherwise.
(I): if Ab, the set is not empty, so e is its least member and A(e).
(II): if Ab, then e <= b because e is the least.
(III): if e != 0, then e is not the default value, so the set is not empty and A(e).
Interpreting eps by this operator covers every A, also one that itself contains eps, since any such formula has some set of numbers as its extension. This gives consistency relative to the numbers with the least-number principle. It is not a consistency proof inside the lecture's calculus.

**Uniqueness** (derivation checked by program, K01). Let e and f both satisfy (I)-(III).
1. If A(e): (I) for f with b = e gives A(f). If A(f): (I) for e with b = f gives A(e).
2. In that case (II) gives e <= f (b = f) and f <= e (b = e), so e = f by antisymmetry.
3. Otherwise neither A(e) nor A(f) holds, by step 1. Then (III) gives e = 0 and f = 0.

No induction and no least-number principle is used for uniqueness.

**Each axiom is needed for uniqueness** (countermodels, K03-K05): without (I), A = {1} admits 0 and 1; without (II), A = {1,2} admits 1 and 2; without (III), the empty A admits every number.

## Outcome

* lines.tsv: R226, *nothing to prove* (axioms).
* Status: the table has no status for an axiom. I propose *stated, proof supplied by a reader* in place of *stated, tested only*, meaning the remark that the axioms fix the value, the only thing that had been tested. The axioms themselves are not proved.
* No reading is at stake.

## What remains open

Nothing for R226. Equality of choice (R227) and the induction argument later on the page are other lines and were not examined.
