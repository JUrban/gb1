# Referee's report: item 9 (R151), page 068 r21–r22

**Verdict: stands.**

## The statement

The page says only that the consistency of the geometrical axioms is established by the method of analytic geometry (r21–r22; I looked at the rows, the reading is right). It lists no axioms. The proof shows that Hilbert's groups I–V hold in R² and R³. This is the page's assertion, for an axiom list the reader supplies and declares as his own. The choice is fair: the running text refers to Hilbert's *Grundlagen der Geometrie* near its beginning (`whole.md`, line 68). So: yes, with the list as interpretation.

## The steps

- **I.** Follows. K01 is for the plane only, though the text cites it for both cases. In space: if {P+tu} contains A ≠ B, then B−A is a multiple of u, so the line is {A+t(B−A)}. For I 7: dependent normals and a common point give the same plane.
- **II.** Follows; in Pasch (1−t)f(A)+tf(B) = 0 gives the opposite signs.
- **IV.** Follows.
- **III 1–5.** Follow. In III 4 the number of the angle is e·(xe+yf) = x, so existence and uniqueness are both given, and the interior lies on the right side. In III 5 the product at B is divided by |AB||BC|.
- **V 1, cuts.** Follow from the reals.
- **V 2 (a).** The most doubtful step; it holds. Used silently:
  - *Copies of [0,1] made in the extension are the old integer points.* Laying off is unique, a theorem of I–III.
  - *"Mirror image" for P before r.* An old q between P and r would, r being the least upper bound, have an old s with q < s before P; so there is none, and r is the greatest lower bound of the old points after P. The case really is symmetric.
  - *k copies of the smaller segment do not pass k copies of the larger.* This is monotony of segment addition, from III 1 and III 3.

  As n is arbitrary, V 1 is contradicted.
- **V 2 (b).** Follows. PD misses A and B (otherwise it is AB) and C, so Pasch, valid in the extension, applies. E ≠ D because AC and BC meet AB only in A, B.
- **V 2 (c).** Follows. P, A, B are not collinear by (a), and PAB ≠ ACD because B is not in ACD, so I 7 applies.
- **V 2 (d).** Terse, but right. For a new plane through Q, take an old plane through Q; the common line l is old. Take a second old plane through Q not containing l; its common line m ≠ l is old. Then l and m give three old non-collinear points.

**Side remark "V 2 depends on V 1".** The text offers a lexicographic *line*. That shows the dependence for step (a), not for the whole geometry. It can be closed: take a real closed ordered field K containing R and an infinitely small element. The calculations for I–IV use only field operations, order and roots of positive elements, so Kⁿ is a proper extension of Rⁿ satisfying I–IV. The theorem does not use it.

## The first reader's programs

All 15 pass. K01–K12 are identities or complete case lists and test what their lines say. K13 is correct; K15 is a sample and is called one. **K14 tests less than claimed**: it compares the constants 0 and 1 and cannot fail; it tests neither congruence nor extension.

## My own programs

Ten checks (`checks/run_all.py`), exact arithmetic, all pass; finite ranges, so evidence, not proof.

- J01–J02 lines, planes; J03 Pasch, all triangles of a 4×4 grid, solving for the intersection instead of using the sign rule.
- J04 III 5, all ordered triangles of a 5×5 and a 3×3×3 grid; J05 the same test rejects the taxicab length.
- J06 III 4 on 92 rational unit vectors; J07 III 3.
- J08, J09 the lemmas of V 2 (c), on one tetrahedron, and (b), rational old points and new points in Q(√2).
- J10 K14 repaired: series in an infinitely small element, to order 8.

No counterexample was found.
