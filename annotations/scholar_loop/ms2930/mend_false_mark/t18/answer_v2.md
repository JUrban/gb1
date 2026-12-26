# R249: fractions and cuts (page 107, r15 to r19)

**Item.** Do the laws of fractions and of Dedekind cuts follow, for all numbers, from the definitions of page 107?

**Outcome.** Yes for fractions. For cuts, yes for the usual list of four properties; that list is a reader's, since the page says only "mit vier Eigenschaften".

## What the page gives

* Sum and product by recursion (r03-r08); a ≤ b: a is one of the numbers 0 to b (r12, r13); a < b ~ (a ≤ b & a ≠ b) (r13).
* Fractions: ordered pairs of numbers ≠ 0 (r15). (m,n) < (p,q) for q·m < p·n (r16, r17). (m,n) ~ (p,q) for q·m = p·n, "usw." (r18).
* A cut: a set of fractions with four properties (r19). No law is proved.

## Step 1, by hand: from the definitions to nine equations

1. S a = (a) ≠ 0, and S is one-to-one: (a) has the only element a.
2. The recursion theorem of page 106 (r07-r12), with z = (y) and z = y + b, gives a+0 = a, a+Sn = S(a+n), b·0 = 0, b·Sn = b·n+b. Its proof is taken over from units/c26/proofs.md, 2.
3. Z(x), the numbers up to x, is the intersection of the sets that contain x and with y every element of y (106 r15-r17).
   * Z(0) = {0}: {0} is such a set, and each such set contains 0.
   * Z(Sb) = Z(b) ∪ {Sb}. The right side contains Sb and is closed, for the only element of Sb is b, which is in Z(b). Conversely, a closed set containing Sb contains b, so it includes Z(b).
   * Hence a ≤ 0 iff a = 0, and a ≤ Sb iff a ≤ b or a = Sb.
4. The ninth is the definition of a < b.

K01 confirms the equations for Z on the sets themselves (b < 7), and the recursions below 30.

## Step 2, by program: everything else

`checks/kernel.py` is a small proof checker: truth tables, rules for quantifiers and equality, induction. It compares terms by polynomial normal form only after the laws that justify this have been derived in it. `checks/arith.py` derives 27 laws of numbers from the nine equations; `checks/fractions_cuts.py` derives the following. Members of fractions are ≠ 0 where needed.

**Fractions**

* F1-F3: ~ is reflexive, symmetric, transitive. For F3: q·(s·m) = s·(p·n) = n·(r·q) = q·(r·n); cancel q ≠ 0.
* F4-F6: < is transitive, and equivalents may be put for either side.
* F7: exactly one of x < y, x ~ y, y < x.
* F8: if (m,n) < (p,q), then (m+p, n+q) lies between them.
* F9-F11: there is no greatest and no least fraction; (m,n) < (Sm,1).
* F12: (m,1) < (p,1) iff m < p, and likewise for ~ and =.
* F13-F16: the sum (q·m+p·n, n·q) and the product (m·p, n·q) respect ~ and <. Both definitions are mine.
* F17: with 0 admitted ~ is not transitive: (1,1) ~ (0,0) ~ (2,1). So "≠ 0" in r15 is needed, for both members: whichever single pair with a member 0 is admitted beside the fractions, one of F3, F9, F10 fails. (In what follows m, n ≠ 0; the definitions of r16-r18, x·0 = 0·x = 0, and that no number is < 0 are used.)
  * (0,0): F3 fails by the example.
  * (0,n): (p,q) < (0,n) would mean n·p < 0·q = 0. So nothing lies below (0,n), it is a least one, and F10 fails.
  * (m,0): (m,0) < (p,q) would mean q·m < p·0 = 0. So nothing lies above (m,0), it is a greatest one, and F9 fails.

**Cuts.** The list assumed, for a set C of fractions: (1) C is not empty; (2) not every fraction is in C; (3) with a fraction every smaller one is in C; (4) C has no greatest member, that is, above each member lies another.

* C1: C contains with a fraction every equivalent one. By (4) take a greater member and use F5 and (3).
* C2: of two cuts one contains the other. Either every member of C is in D, or some x is in C and not in D. In the second case let y be any member of D. Not x < y, else x would be in D by (3) for D. Not x ~ y, else x would be in D by C1 for D (and F2). So y < x (F7), and y is in C by (3) for C. Hence D is part of C.
* C3: the fractions below a given fraction u form a cut.
  * (1) Some fraction lies below u (F10).
  * (2) u itself is not in the set: u ~ u (F1), so not u < u (F7).
  * (3) If x < y and y < u, then x < u (F4).
  * (4) If y < u, the pair of F8 formed from y and u lies between them. It is a fraction, for a sum of numbers ≠ 0 is ≠ 0 (a + Sn = S(a+n) ≠ 0, Step 1). So it is a member above y.
* C4: x < y or x ~ y iff the cut below x is part of the cut below y. So equivalent fractions give the same cut.
* C5: a non-empty family of cuts, all part of one cut, has its union as least upper bound, and the union is a cut. The program derives this only for families numbered by numbers (K27). For an arbitrary family, by hand: let 𝔎 be a non-empty set of cuts, all part of the cut D, and U its union, a set of fractions.
  * (1) Some K is in 𝔎, as 𝔎 is not empty; K has a member by (1) for K; it is in U.
  * (2) By (2) for D some fraction is not in D. It is in no K of 𝔎, as each is part of D; so it is not in U.
  * (3) If y is in U and x < y, then y is in some K of 𝔎, x is in K by (3) for K, and so x is in U.
  * (4) If y is in U, then y is in some K of 𝔎; by (4) for K a member of K lies above y, and it is in U.
  * So U is a cut. It includes every K of 𝔎; and a cut that includes every K of 𝔎 contains each member of U, since that member is in some K. So U is the least upper bound.
* C6: none of the four follows from the other three. Sets with exactly one missing: (1) the empty set; (2) all fractions; (3) the fractions between 1 and 2; (4) the fractions up to 1.

## The ink

r16-r18 are plain: (m,n) < (p,q), q·m < p·n, q·m = p·n. With p and q exchanged, (1,2) would lie below itself (K04). In r19 the outline read "vier" (a small hook with a long stroke down to the left) does not differ clearly from "vor" in r13 or from the cuttings of either word. "Vor" makes no sense before "Eigenschaften", so the sense decides for "vier". No change.

## What remains open

* Which four properties Bernays meant. Mine are the usual ones and are independent, which fits the number four but does not prove the list.
* What "usw." in r18 covers.
* Step 1 rests on my argument and on the ledger's proof of the recursion theorem. The checker itself was tested by ten wrong steps, all refused (K02), and 51 statements were also computed for small numbers (K03).

**Table.** R249: `stated, proof supplied by a reader` (for cuts: on a reader's list of the four properties).
