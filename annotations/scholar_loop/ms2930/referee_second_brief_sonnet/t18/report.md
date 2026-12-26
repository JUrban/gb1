# Referee report on R249 (page 107, r15 to r19)

**Verdict: stands, with a gap.** I found no false claim about fractions or cuts.

## The statement

r15 to r18 read as answer.md gives them: pairs of numbers other than 0; less for q·m < p·n; equivalence for q·m = p·n, "usw.". r19 names a cut as a set of fractions "mit vier Eigenschaften". The page states no law. So the statement is the page's only **in part**: the fraction laws are laws of the page's definitions; sum, product and the four properties are the reader's, as answer.md says. The list (non-empty, not all, closed downward, no greatest) is, from my memory and not checked here, Landau's definition of a cut with its first condition split in two; r21 points to Landau.

## The gap (Step 2)

answer.md says arith.py "derives 27 laws of numbers from the nine equations". It also uses induction, repeatedly. answer.md names induction only as a rule of the checker: it gives no page or proof for it, and "What remains open" omits it. The nine equations alone do not suffice: add two things A, B with S x = x. They can be given sums, products and order so that all nine hold while 0+A = B and A+0 = A (J09).

**Closing it.** The numbers are the intersection D of all sets that contain 0 and with y also (y) (pages 104-105, known to me here only through lecture_v3.md). If A(0) and A(y) implies A((y)), separate M = {x in D : A(x)}. M has that property, so D is part of M. The lecture account doubts the page's wording of this argument; the argument itself is sound, given separation.

## Smaller points

* Step 1.1: (a) != 0 needs that 0 has no element; "(a) has the only element a" does not give it.
* C3 cites F4, F8, F10. "Not every fraction is in C" needs F7: the fraction is not below itself. The program gets this from its normal form.
* C4 cites nothing; it needs F4, F6, F7. C2 also uses C1.
* F13 to F16: that sum and product have members other than 0 is not stated. It is true (J05).

Other steps follow; see steps.tsv.

## The first reader's programs

run_all.py printed 31 lines, all PASS. The checker's rules (eigenvariables, induction, normal forms enabled only after the laws are derived) look sound; scripts could forge a theorem through `T`, and my search of the two proof scripts found no such call.

18 lines test less than they suggest:

* 16 "derived:" lines (F7 to F17, C4, C6a to C6d) compare no statement. They test only that something closed was filed under that name. I read the statements in the source; they match answer.md.
* K01: its "sum and product by recursion" half compares Python addition and multiplication with repetitions of themselves. It does not test the page's recursion.
* K04: the constant 1 < 4.

K03 is a small-range sample, as it says.

## My own checks (9, all PASS)

* J01: on the sets 0, (0), ..., the equations for Z, one-one S and S b not in Z(b) (b < 12).
* J02 to J05: F1 to F11 and F13 to F16 (not F12 or F17), exhaustively for members 1 to 5; order in J02 and J03 comes from membership in Z; F13 to F16 in both arguments, with closure.
* J06 to J08: samples for C2, C5 and two of the C6 examples. Infinite cuts cannot be exhausted; C1 to C5 rest on reading the arguments, which are short and right.
* J09: the model above, tested on 0 to 5, A and B.

No counterexample to the statement.
