# Referee's report, item 24 (R233, R234)

**Verdict: stands.**

## The statement

R233: the page labels both formulas as axioms (r01, r02), so "nothing to prove" is right.

R234: I read rows r05-r25 of page 100 in the overview, and r16 and r08 enlarged. The formulas in `answer.md` are those of the page: r15-r17 for a segment, r19, r20, r23, r24 for the well-ordering, r21 and r22 struck out. The page gives definitions; what can be proved is that they express what the words say, and that is what the answer proves. It allows any total relation with 2 and 3 converse, without transitivity, so its claim is slightly stronger than the page needs. It says openly that no derivation in the calculus is given and that (h) ranges over all functions with values 0, 1; the page claims no derivation here.

## The steps

All steps follow from what they cite (`steps.tsv`). The places I doubted:

- **(2), converse direction.** The case "b in h and a precedes b" needs f(b,a) = 3, that is the converse property, to apply r16. The answer names that property under (3) as used.
- **(3b), empty cases.** The empty segment is good, so W is defined even if nothing else is good; the argument then runs unchanged.
- **(3b), W is good.** m is first in S∩H and t in S lies outside H. If t preceded m, then t would be in H; t differs from m; so m precedes t. Correct, and transitivity is not used.
- **(3b), W with a added is transitive.** Only asserted. It holds: if x precedes y and y precedes a, then y is in W (it precedes a, the first outside), so x is in W and precedes a; a at the start or in the middle would have to precede a member of W, which is excluded. No gap.
- **(4).** Correct: with h = M the left side is false for every b, while the right side is true for b = a if a is in M, and never true if a is outside.

A remark, not a fault: the converse property, which the page does not write down, is not needed as a premise for finite sets of up to 4 numbers. If the values 2 and 3 are put freely off the diagonal, the formula itself forces them to be converse (J03).

## The programs of the first reader

K01-K08 all pass when run. Three test less than is said; the proof by hand depends on none of them.

- **K06**: the part "extends by the first element outside" never runs. The loop takes W as the union of *all* good segments, and then no first element outside W exists: 0 cases (J06). The step itself is true; J05 tests it for every good proper segment.
- **K02**: cited for "two different members get one of them", but its two conditions also hold if two different members have value 0 both ways (J12).
- **K01**: the half on the second axiom compares the chosen function with itself, since equivalent predicates are the same bit mask. It cannot fail.

A small slip: 1589 counts pairs of a range of numbers and a relation; the different relations on subsets of 0..4 are 1450.

K03, K04, K05, K07, K08 test what they say; K08 stands in a finite range for "all numbers".

## My own program

`checks/run_all.py`, written without the first reader's code; 12 checks, 12 pass.

- J01: the formula against well-ordering, all 1588 tables on 1 to 5 numbers. No counterexample.
- J02: step (2). J04, J05, J07: the chain, the extension (1829 cases) and the union step (60805 cases).
- J03: the free tables described above (4468 tables, the formula holds on 86).
- J09: step (4). J10: the value 3 in r16 matters; with 2 the equivalence fails on 394 tables.
- J11: infinite orders put together from ascending and descending sequences, worked by cuts. An illustration only; infinite sets rest on the hand proof.
- J06, J12: the two findings on K06 and K02.
