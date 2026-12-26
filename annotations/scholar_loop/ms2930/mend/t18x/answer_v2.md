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

`checks/kernel.py` is a small proof checker: truth tables, rules for quantifiers and equality, induction. It compares terms by polynomial normal form only after the laws that justify this have been derived in it. `checks/arith.py` derives 27 laws of numbers from the nine equations; `checks/fractions_cuts.py` derives the following (C5 only in part, as said there). Members of fractions are ≠ 0 where needed.

**Fractions**

* F1-F3: ~ is reflexive, symmetric, transitive. For F3: q·(s·m) = s·(p·n) = n·(r·q) = q·(r·n); cancel q ≠ 0.
* F4-F6: < is transitive, and equivalents may be put for either side.
* F7: exactly one of x < y, x ~ y, y < x.
* F8: if (m,n) < (p,q), then (m+p, n+q) lies between them.
* F9-F11: there is no greatest and no least fraction; (m,n) < (Sm,1).
* F12: (m,1) < (p,1) iff m < p, and likewise for ~ and =.
* F13-F16: the sum (q·m+p·n, n·q) and the product (m·p, n·q) respect ~ and <. Both definitions are mine.
* F17: with 0 admitted ~ is not transitive: (1,1) ~ (0,0) ~ (2,1). So "≠ 0" in r15 is needed.

**Cuts.** The list assumed, for a set C of fractions: (1) C is not empty; (2) not every fraction is in C; (3) with a fraction every smaller one is in C; (4) C has no greatest member, that is, above each member lies another.

* C1: C contains with a fraction every equivalent one. Let x be in C and y ~ x. By (4) there is a z in C with x < z. By F5, y ~ x and x < z give y < z. By (3) y is in C. (K23, K32. Property (4) cannot be spared: K33.)
* C2: of two cuts one contains the other. If x is in C and not in D, then no y in D has x < y or x ~ y, so y < x (F7) and y is in C.
* C3: the fractions below a given fraction u form a cut.
  * (1) By F10 some fraction is below u.
  * (2) The fraction u is not below itself: by F7, taken for u and u, only one of u < u, u ~ u, u < u holds, so u < u, which stands there twice, does not. So u is not in the set.
  * (3) If y < u and x < y, then x < u by F4.
  * (4) If x < u, then by F8 a fraction z has x < z and z < u; it is in the set and above x.

  (K25, K34. F7 cannot be spared: K35.)
* C4: x < y or x ~ y iff the cut below x is part of the cut below y. So equivalent fractions give the same cut.
* C5: a non-empty family of cuts, all part of one cut, has its union as least upper bound, and the union is a cut. Let 𝔉 be any non-empty set of cuts, D a cut of which each K in 𝔉 is part, and U the union: a fraction is in U iff it is in some K in 𝔉. The properties (1)-(4) are used for the cuts K in 𝔉, and (2) for D.
  * (1) 𝔉 has a member K; by (1) for K some fraction is in K, so it is in U.
  * (2) By (2) for D some fraction is not in D. It is in no K in 𝔉, since K is part of D; so it is not in U.
  * (3) If y is in U, then y is in some K in 𝔉. By (3) for K every x < y is in K, so in U.
  * (4) If x is in U, then x is in some K in 𝔉. By (4) for K some z in K has x < z, and z is in U.
  * Upper bound: each K in 𝔉 is part of U, by the definition of U. Least: if each K in 𝔉 is part of E, then each member of U, being in some K, is in E; so U is part of E.

  The program derives the whole of C5 only for families K_i numbered by numbers i (K27). For any 𝔉 the argument is the one just given; what it takes from a single K and from D is derived for arbitrary sets of fractions, without an index (K36), and the whole is tried on small examples with arbitrary families (K37).
* C6: none of the four follows from the other three. Sets with exactly one missing: (1) the empty set; (2) all fractions; (3) the fractions between 1 and 2; (4) the fractions up to 1.

## The ink

r16-r18 are plain: (m,n) < (p,q), q·m < p·n, q·m = p·n. With p and q exchanged, (1,2) would lie below itself (K04). In r19 the outline read "vier" (a small hook with a long stroke down to the left) does not differ clearly from "vor" in r13 or from the cuttings of either word. "Vor" makes no sense before "Eigenschaften", so the sense decides for "vier". No change.

## What remains open

* Which four properties Bernays meant. Mine are the usual ones and are independent, which fits the number four but does not prove the list.
* What "usw." in r18 covers.
* Step 1 rests on my argument and on the ledger's proof of the recursion theorem. The checker itself was tested by ten wrong steps, all refused (K02), and 51 statements were also computed for small numbers (K03).

**Table.** R249: `stated, proof supplied by a reader` (for cuts: on a reader's list of the four properties).
