# Referee's report, item 11 (n08, pages 50-53)

**Verdict: stands, with a gap.** The outcome words in `lines.tsv` are right. One side remark is false; nothing rests on it.

## Is it the page's statement?

In part.
- **R099, R102, R107:** a definition and axioms. "Nothing to prove" is right.
- **R101:** the page says V no longer belongs to the relations formed, and its reason is the quantifier (ER). The answer proves this for the expression (step 1). It also proves non-equivalence for *suitable* P (steps 3, 4) and says openly that this fails for some P.
- **R103:** the page says only that the axiom is not to be expected for fixed basic relations. The answer proves more (it is false), but for a finite base with + and ·. That is the setting of the note on page 55, and the restriction is stated.
- **R106:** the page's claim is not proved, and the answer says so. The model covers uniqueness and 1a-4 only.

## The gap

**R103, second horn: "Finite domains force a full range (K09)" is false for the axiom as stated.** The axiom speaks of *expressions* A with x alone free, not of arbitrary sets of things. Take two things and = as the only basic relation. The admitted predicates are the empty one and the full one; the admitted relations are the four built from =. All are unchanged by permutations of the things, so every expression A, with quantifiers over admitted predicates and relations too, has an unchanged extension, which is again admitted. The axiom holds and the range is not full (J01).

*Mend:* the remark is true if every thing is definable from the basic relations, as with Seq on 1..n (J02), or if A may be any set. K09 assumes the latter, and is then a tautology. Ledger line L23 has the same flaw.

## Steps examined closely

- **R099, side lemma:** correct. Condition 4 is really needed (J07).
- **R101.3:** correct.
- **R101.4:** correct. A is true somewhere (at the code of a refutable closed formula). "This recursion" needs sequences to be arithmetised, which R103 uses anyway. It can be avoided: with q = 4^(k-1) there is exactly one m >= 0 such that (m = 0 or V holds of (2m-1)/2q) and V fails of (2m+1)/2q; then A(k) iff V holds of (8m+1)/8q (J05).
- **R103, first horn:** no circle. Cl(R,e) constrains R only up to e, so an admitted R exists for each e, though none serves all e. Truth up to e is then unique (J04). At x = e the contradiction follows. Small repair: a(x) covers infinitely many variables, so code assignments as a default value with finitely many exceptions.
- **Base Seq and = only** (page 47, before + and · are added): not covered by the answer. The axiom fails there too. "x is odd" is expressed by one (EP): P(x), and every member of P is 1 or the second successor of a member (J03). Every finite set is admitted, so this is right. By a standard theorem, cited here, the one-place predicates definable from Seq and = are finite or cofinite, so oddness is not admitted.
- **R106:** the model is correct. The formula a+2^x needs the page's condition that x is not in a (J09); the answer does not repeat it.
- **Closing table:** "proved on the page with a repair" is too generous for R101. The page has step 1 only; steps 3 and 4 are the reader's.

## The first reader's programs

All 16 checks pass. Three test less than they seem to, because they cannot fail:
- **K04** compares the union of a one-member list with that member.
- **K05** checks that a mean lies between its two numbers.
- **K09** checks that a set contains all subsets iff it is full.

## My own checks

`checks/run_all.py`: 9 of 9 pass, in about 28 seconds. J01 uses 3000 random higher expressions on two and three things; the permutation argument above is the general proof. J06 tests R101.3 with irrational bounds, J08 the finite-set model. No counterexample to R101 (as repaired) or R103's first horn.
