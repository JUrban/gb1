# Referee's report on R249 (page 107, fractions and cuts)

**Verdict: stands, with a gap at C5; I close it below.**

## The statement

Page 107 gives definitions (r15-r18) and the words "Menge von Brüchen mit vier Eigenschaften" (r19); it states no law. The definitions in `answer.md` are those of the page, also in the photograph. The four properties of a cut, the sum and the product are the reader's own, and he says so. So the statement is the page's *in part*: yes for order and equivalence of fractions, a supplement for the rest.

## The gap: C5

C5 is stated for "a non-empty family of cuts" and cites the program. In `fractions_cuts.py` the family is K_i with i in I, and i is bound by the checker's only quantifier, the one over numbers. What is derived is C5 for families **numbered by numbers**. J13 shows it: the reader's own theorem "0 or successor" applies to every index in I. The family of all cuts that are part of the cut below 2 is not countable, so the derived result does not cover it. Arbitrary families are the point of the theorem, and `answer.md` does not mention the restriction.

**Closed.** Let 𝔎 be a non-empty set of cuts, all part of the cut D, and U its union.

* (1) Some K in 𝔎 has a member; it is in U.
* (2) A fraction not in D is in no K, so not in U.
* (3) If x < y and y is in U, then y is in some K, so x is in K, hence in U.
* (4) If y is in U, then y is in some K; K has a member above y, which is in U.
* U includes every K. If E includes every K, it includes U.

## F3

F3 is shown by multiplying the two equations by s and n and cancelling q ≠ 0. This also needs s ≠ 0 and n ≠ 0, else the products no longer carry the equations; the step cites only q ≠ 0.

## Smaller points (none touches a result)

* **F17**, "So '≠ 0' in r15 is needed": the example shows only that (0,0) must go. With 0 allowed as first member alone, ~ stays transitive, for F3 cancels only q. What fails then is F10: (0,1) would be a least fraction (J07).
* **C2** cites F7 only. It also needs (3) for both cuts and C1 for D. At hand, and used.
* **C3** cites F4, F8, F10. Property (2) also needs that the given fraction is not below itself (F1, F7). At hand, and used.
* **F13-F16** change only the first member of a sum or product. For both at once one needs that the operations commute, that results are ≠ 0, and F3-F6. At hand; J06 tests it.
* Step 2 also uses induction (page 104), named only as a rule.

## The steps that hold

Step 1 is right, including both directions of Z(Sb) and the recursion theorem in `proofs.md` 2, which I followed. F1-F16, C1, C4 and C6 are right. I read the kernel rule by rule and found no unsound rule. The laws behind the normal forms are derived before these are switched on.

## His programs

All 31 checks pass. **K27 (C5) tests less than `answer.md` claims.** Others are weak without claiming more:

* K04 compares two constants and cannot fail.
* The recursions in K01 run on machine integers, not on sets.
* K03 uses numbers up to 3, and up to 2 for the long statements.
* Only ten derived statements are written out again and compared; for the others the check rests on the label. I wrote out F7-F16 and C4, and they agree (J12).

## My programs

`checks/run_all.py`: 13 checks, all pass. J01-J09 use none of his code:

* Z and the recursion on the sets themselves.
* Order and equivalence of fractions against the rationals; F3-F17 for small members.
* C1, C2, C3, C5, C6 on all 16384 sets of a model of 14 cells, including sets not closed under ~.
* In that model, replacing (3) by "every member lies below every fraction outside" gives the same cuts.

J10-J13 audit his files; J11 tests his normal form on 20000 random atoms. No counterexample.

**Table:** his status for R249 may stand, with the proof of C5 above added.
