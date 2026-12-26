# R249, page 107 (r15-r19): referee report

**Verdict: stands, with a gap** (certainty 90). The gap is at F13-F16 and I close it below.

## The statement

The page gives definitions: fractions as pairs of numbers ≠ 0, q·m < p·n, q·m = p·n "usw.", and a cut as a set of fractions "mit vier Eigenschaften". It states no law and lists no property. So what is proved is the page's **in part**. The definitions of fractions and of the two relations are the page's. The choice of laws is the reader's, as are the sum and product (F13-F16) and the four properties of a cut. `answer.md` says so for the last two, and its "What remains open" is accurate. The table line should keep "on a reader's list".

## Steps

All claims are true as far as I can tell (the reading of "vier" I leave undecided).

* **F13-F16** say that sum and product "respect ~ and <". What is derived (K18-K21, `cong` in `fractions_cuts.py`) varies only the first argument: x~z gives x+y~z+y, and likewise for < and the product. That alone does not give "respects": my J04 exhibits an operation compatible on the left and not on the right. **Closing it:** x+y and y+x are literally the same pair by commutativity of numbers (derived in `arith.py`), and likewise x·y and y·x; so the second argument follows from the first. That sum and product are again fractions is not among F13-F16 either; it follows from the derived laws a≠0 → a+b≠0 and a,b≠0 → a·b≠0.
* **1.1:** "(a) has the only element a" gives injectivity; (a) ≠ 0 also needs that 0 has no element. Page 104 states (a) ≠ 0 outright, and the checker cites it. Not a gap.
* **1.2:** the recursion theorem is taken from the ledger's `proofs.md` 2. I read it; its steps for Z(n), existence, uniqueness and passage to all numbers are sound.
* **C1-C4, C6:** follow from what they cite. **C5:** the hand argument for an arbitrary family is complete.
* **Kernel:** I read the rules, the normal forms and the cancellation stage and found nothing unsound.

## The first reader's programs

`proof/checks/run_all.py` prints 36 PASS, 1407 steps. 18 checks test less than their line or the text suggests:

* **K12-K22, K26, K28-K31 (16):** the comparison dictionary `want` covers only F1-F6 and C1, C2, C3, C5. For F7-F17, C4 and C6a-d the check passes for any closed theorem carrying that label. I compared these 16 statements myself (J10): all say what their labels say, so this is a weakness of the check, not of the result.
* **K01:** the "recursions below 30" compare Python addition with repeated +1; nothing about the sets is tested there.
* **K36:** in its model the six cuts form a chain, so every union is the largest member; "upper bound" and "least among all 8192 sets" cannot fail. It is no evidence for C5, which rests on the hand argument (and K27, K35).

## My own checks (`checks/run_all.py`, 10 PASS)

Finite tests, without the first reader's code except in J10:

* J01-J03: F1-F16 on small members, including both arguments of sum and product and closure.
* J04: the inference gap at F13-F16.
* J05: F17.
* J06: the lemma the proof leans on: Z(n) on hereditary sets, and sum and product built by recursion on them.
* J07-J09: C2 on finite closed sets; C3-C5 and C6 on samples.
* J10: the 16 uncompared statements.

No counterexample to any stated law.
