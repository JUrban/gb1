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
* F13-F16: the sum (q·m+p·n, n·q) and the product (m·p, n·q) respect ~ and <. Both definitions are mine. Let x = (m,n), y = (p,q), z = (r,s), w be fractions.
  * (a) x+y and x·y are fractions: a product of numbers ≠ 0 is ≠ 0, and a sum whose first term is ≠ 0 is ≠ 0 (two laws of numbers, derived in `checks/fractions_cuts.py`) (K37).
  * (b) First member: if x ~ z, then x+y ~ z+y (F13) and x·y ~ z·y (F15); if x < z, then x+y < z+y (F14) and x·y < z·y (F16). The hypothesis is s·m = r·n, or s·m < r·n. For the sum, multiply both sides by q·q ≠ 0 and add p·q·n·s to both; for the product, multiply both sides by p·q ≠ 0. By r17 and r18 this is the claim (K38).
  * (c) Second member: y+x = (n·p+m·q, q·n) is the same pair as x+y, and y·x = (p·m, q·n) the same pair as x·y, since sum and product of numbers are commutative (laws derived in `checks/arith.py`). So by (b), applied to y, w and x, y ~ w gives x+y ~ x+w and x·y ~ x·w, and y < w gives x+y < x+w and x·y < x·w (K39).
  * (d) Both members: x+y and z+w are compared through z+y, which is a fraction by (a): x+y with z+y by (b), z+y with z+w by (c). So if x ~ z and y ~ w, then x+y ~ z+w (F3); if x < z and y < w, or one of the two is < and the other ~, then x+y < z+w (F4, F5, F6). Likewise for the product (K40).
* F17: with 0 admitted ~ is not transitive: (1,1) ~ (0,0) ~ (2,1). So the pair (0,0) must be shut out. Nor can another pair with a member 0 be admitted beside those of r15 without loss of a law. No (p,q) lies below (0,n), for that means n·p < 0·q = 0 (r17), and no number is < 0: F10 fails. No (p,q) lies above (m,0), for that means q·m < p·0 = 0: F9 fails. In this sense "≠ 0" in r15 is needed for both members (K32).

**Cuts.** The list assumed, for a set C of fractions: (1) C is not empty; (2) not every fraction is in C; (3) with a fraction every smaller one is in C; (4) C has no greatest member, that is, above each member lies another.

* C1: C contains with a fraction every equivalent one. By (4) take a greater member and use F5 and (3).
* C2: of two cuts one contains the other. If C is not part of D, some x is in C and not in D. Let y be in D. Then x < y is impossible, for x would be in D by (3) for D; and x ~ y is impossible, for x would be in D by C1 for D. So y < x (F7), and y is in C by (3) for C. Hence D is part of C (K33).
* C3: the fractions below a given fraction form a cut. Let x = (u,v) be the given fraction. (1) Some fraction lies below x (F10). (2) x itself is not below x, for x ~ x (F1), and x < x and x ~ x exclude each other (F7). (3) What lies below a fraction below x lies below x (F4). (4) If (m,n) < x, then (m+u, n+v) lies between them (F8); it is a fraction, for a sum whose first term is ≠ 0 is ≠ 0 (a law of numbers, derived in `checks/fractions_cuts.py`) (K34).
* C4: x < y or x ~ y iff the cut below x is part of the cut below y. So equivalent fractions give the same cut.
* C5: a non-empty family of cuts, all part of one cut, has its union as least upper bound, and the union is a cut. The program derives this only for families numbered by numbers (K27). For any family, by hand: let 𝔎 be a non-empty set of cuts, each part of the cut D, and let U be the set of the fractions that are in some K of 𝔎.
  * (1) 𝔎 has a member K, and K has a member by (1) for K; it is in U.
  * (2) By (2) for D some fraction is not in D. It is in no K of 𝔎, since each is part of D; so it is not in U.
  * (3) Let y be in U and x < y. Then y is in some K of 𝔎, x is in K by (3) for K, and so x is in U.
  * (4) Let y be in U. Then y is in some K of 𝔎; by (4) for K a member of K lies above y, and it is in U.
  * So U is a cut. Each K of 𝔎 is part of U by the definition of U. If each K of 𝔎 is part of a set E, then U is part of E, for each member of U is in some K. So U is the least upper bound (K35, K36).
* C6: none of the four follows from the other three. Sets with exactly one missing: (1) the empty set; (2) all fractions; (3) the fractions between 1 and 2; (4) the fractions up to 1.

## The ink

r16-r18 are plain: (m,n) < (p,q), q·m < p·n, q·m = p·n. With p and q exchanged, (1,2) would lie below itself (K04). In r19 the outline read "vier" (a small hook with a long stroke down to the left) does not differ clearly from "vor" in r13 or from the cuttings of either word. "Vor" makes no sense before "Eigenschaften", so the sense decides for "vier". No change.

## What remains open

* Which four properties Bernays meant. Mine are the usual ones and are independent, which fits the number four but does not prove the list.
* What "usw." in r18 covers.
* Step 1 rests on my argument and on the ledger's proof of the recursion theorem. The checker itself was tested by ten wrong steps, all refused (K02), and 51 statements were also computed for small numbers (K03).

**Table.** R249: `stated, proof supplied by a reader` (for cuts: on a reader's list of the four properties).
