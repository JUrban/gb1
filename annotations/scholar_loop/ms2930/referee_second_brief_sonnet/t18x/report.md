# Referee report: R249, page 107, fractions and cuts

**Verdict: stands, with a gap (C1; a smaller one at C3).** Both are closed below.

## The statement

The page (r15-r19) defines fractions as pairs of numbers ≠ 0, their order and equivalence ("usw."), and names a cut as a set of fractions "with four properties" (my reading of the overview agrees with the transcription). It states no law. The definitions used in `answer.md` are those of the page. The choice of laws, the sum and product of fractions, and the four properties are the reader's, and the answer says so. So what is proved is the page's statement **in part**.

On the list: r21 refers to Landau's forthcoming book. From memory, not checked here, Landau's definition of a cut is: contains some but not all rationals; every member is below every non-member; no greatest. That supports the reader's list.

## Steps

See `steps.tsv`. Step 1 (from the definitions to the nine starting formulas) follows. The derivations also need induction and (a) ≠ 0. Page 104 gives both (machine-read rows in `whole.md`). The program cites page 104 for the successor facts, but `answer.md` never says where induction comes from. I read `kernel.py` and found no unsound rule.

**C1 does not follow from what it cites.** "By F5 both lie below the same fractions; so use (3)." The set {x < 1} together with (1,1) has properties (1)-(3). It contains (1,1) but not (2,2) (my J05). Property (4) is needed. Closure: let (p,q) be in C and (m,n) ~ (p,q). By (4) some (r,s) in C lies above (p,q). By F5 (m,n) < (r,s). By (3) (m,n) is in C. The program's derivation does use (4), so only the text is defective.

**C3 cites too little.** F4, F8 and F10 all hold for the relation "every x below every y", where the fractions below x are all fractions (J06). Property (2) needs that x is not below x (F7). With that, x itself lies outside, and C3 is complete.

Minor points:

* C2 also uses C1 and property (3) of D without naming them.
* F13-F16 are derived with the first argument varied. The second follows from the symmetry of the two definitions. That sums and products are again fractions (components ≠ 0) is not stated; it is immediate, and J03 tests it.
* F17 shows only that (0,0) must be excluded. With numerator 0 allowed, ~ stays transitive.

## The first reader's programs

All 31 checks pass (1316 derivation steps). 18 test less than claimed:

* **K01:** the "recursions below 30" compare Python's + and * with themselves. The Z equations are really tested on sets.
* **K04:** the assertion is the constant 1*1 < 2*2 and cannot fail.
* **K12-K22, K26, K28-K31** (F7-F17, C4, C6a-d): the comment says the statements are written out again and compared. Only F1-F6, C1, C2, C3 and C5 are. For the other 16 the check is only that a closed theorem with that label exists. A theorem that was never made would print no line at all.

I printed those 16 formulas and read them: each says what `answer.md` says.

## My own checks (`checks/run_all.py`, 9 pass, none of the reader's code)

* J01: numbers as the sets 0, (0), ...; Z, sum and product by recursion.
* J02-J04: the fraction laws exhaustively on small components, including closure and both arguments; F17.
* J05, J06: the two counterexamples to the cited reasons.
* J07: C4 on a box.
* J08: C1-type closure and C2 on 29 sample cuts (a sample only).
* J09: the four sets of C6.

No counterexample to any claim was found.
