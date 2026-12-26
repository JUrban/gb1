# Referee report: item 12 (page 118, r15-r18; R270)

**Verdict: stands.** Certainty 93.

## The statement

Page 118, r15-r18: the notion of deductive equality can now be dispensed with; instead of saying that A(A,B,a) is deductively equal to B(A,B,C,a,b) one has the equivalence of the two closures. The proof shows: A and B are each derivable from the other exactly when cl A ~ cl B is derivable, both in the calculus with bound formula variables. This is the page's statement, read in the calculus the page has reached ("jetzt"). "Deductive equality" was introduced on page 072 for the earlier calculus. For that older notion only the forward direction follows, and the proof says so openly.

## Steps

All steps of the lemma (cases 1-8) and both directions of the theorem follow from what they cite.

* Case 4 needs P free of free variables of both kinds: it is.
* Cases 5 and 6: the proviso holds for U (given by the step) and for P (closed). This agrees with page 114, where the introduced A may occur only at the argument place.
* Case 7 has no proviso to meet. It would still be met if one were read into the converse rule.
* Case 8: if P is renamed to P', case 2 gives P' -> P by renaming, and the end formula is renamed back. This is one line, not a gap.
* (=>): the lemma's hypothesis is met, since cl A is closed.
* (<=): binding under the premise A is allowed, because derivability from A with free variables is meant.

Two blemishes, neither touching the proof:

* The calculus is cited from "page 064", which is held back and not in the pages. The rules listed are those of page 063 (I-III) and page 114. Renaming is missing from the list, though case 8 handles it.
* The side remark "A limit" rests on Goedel's theorem and on a second-stage consistency proof that is only cited. Its A also has to contain the recursion equations for sum and product, which it does not say. It is no part of the item.

## The first reader's programs

`proof/checks/run_all.py`: 17 of 17 pass. The checker (`kernel.py`) accepts steps by the listed rules, with every identical formula admitted by truth table. `lift` carries out cases 1-7 and re-checks every line. K02-K10 build both directions for nine pairs. K11 and K12 compare with the page's tokens (K12 for one invented pair of that shape, as said). K14 lifts 400 random derivations from five closed premises. K15 and K16 really fail at the named provisos. K17 tests only that the closures are inequivalent; that the pair is not deductively equal is the standard consistency fact, not tested. I count no check as weaker than `answer.md` claims. Renaming and the induction rest on the argument, as stated.

## My own checks

`checks/run_all.py`, independent code, 8 of 8 pass. Formulas are replaced by truth functions and derivability by saturation under the rules.

* J01-J02: the statement for all 256 pairs of propositional formulas in two variables, with bound propositional variables.
* J03: the lemma for both closed premises. J04: it fails for 14 of 16 open premises.
* J05: the statement for all 65536 pairs in a one-place A and an individual a over two things (finite-domain model: valid formulas taken as given).
* J06-J07: the lemma there, and the control A(a) / (x)A(x).
* J08: cases 5 and 6 exhaustively over three things.

These are finite models, not the full calculus. No counterexample appeared.

## Open

Nothing in the item. The reading of r17.1 (b or e) I leave undecided; the mathematics does not depend on it.
