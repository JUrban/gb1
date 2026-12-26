# Item 9 (R151): congruence and continuity in the coordinate model

**To show** (068 r21–r22). The axioms of geometry hold when points are coordinate tuples of real numbers and lines are linear equations. The page names this and lists no axioms. I take Hilbert's groups I–V, from memory; the choice is mine.

**Outcome.** Proved by hand, all groups, for the plane (pairs) and for space (triples). Calculations: K01–K15.

## Model

Points: vectors of R^n, n = 2 or 3. Line: {P+tu}, u ≠ 0 (for n = 2: ax+by = c, K01). Plane: {P+su+tv}, u, v independent. *Between*: B = A+t(C−A), 0<t<1, A ≠ C. AB ≡ CD: |AB| = |CD|. An angle has two sides on different lines, with directions u, v; angles are congruent when u·v/(|u||v|) agree. This number c satisfies −1<c<1 (Lagrange, K10).

## I Incidence, II Order, IV Parallels

- **I.** Two points fix the line (K01), three non-collinear points the plane (K02). A plane contains the line through any two of its points (linearity). Two different planes with a common point have independent normals and share a line (K03). Enough points: K04.
- **II 1–3.** K05, K06.
- **II 4 (Pasch).** Let line a lie in plane ABC, missing A, B, C. Take f affine on the plane, zero exactly on a. If a meets segment AB, f(A), f(B) have opposite signs; f(C) then differs in sign from exactly one of them, and on that side f vanishes at an inner point (K07).
- **IV.** Lines of one plane with independent directions meet (K12). So a line through P missing a has the direction of a; there is just one.

## III Congruence

1. *Laying off a segment.* On the ray from A' with unit direction e, A'+re is at distance r = |AB|; r>0 makes it unique (K08). The length exists because positive reals have square roots.
2. *Transitivity*: equality of numbers.
3. *Addition.* If B is between A and C, |AB|+|BC| = |AC| (K09).
4. *Laying off an angle.* Given c, a ray with unit direction e, a plane and a side of the ray's line: let f be the unit vector of the plane orthogonal to e, pointing to that side. A unit vector xe+yf on that side has y>0; its angle has number c only if x = c, y = √(1−c²) (K10). So there is exactly one ray. Inner points of the angle are pe+q(xe+yf), p, q>0, so they lie on that side.
5. *Two sides and the included angle.* |BC|² = |AB|²+|AC|²−2(B−A)·(C−A), and (A−B)·(C−B) = |AB|²−(B−A)·(C−A) (K11). Equal data at A give equal |BC| and angle at B.

## V Continuity

**V 1 (Archimedes).** n copies of CD from A towards B end at distance n|CD|, which exceeds |AB| for large n. This is Archimedes for the reals, from the cut axiom.

**Cuts.** t ↦ P+tu carries the order of the reals to the line, so a point makes each cut.

**V 2 (completeness).** No proper extension of the model keeps the old relations and satisfies I–III and V 1.

*(a) No new point on an old line.* Give the old points of the line their real parameters, with u a unit vector. Let P be new on it. Copying [0,1], V 1 gives old points on both sides of P. Let r be the least upper bound of the old points before P. Then P ≠ r; say P is after r (the other case is the mirror image). No old point lies between r and P, so r+1/n is after P for each n, and rP is smaller than [r, r+1/n]. By III 1 and III 3, k copies of rP from r do not pass r+k/n; n copies do not pass r+1. This contradicts V 1.

*(b) No new point P in an old plane.* Take an old triangle ABC and an old D inside side AB. Line PD lies in the plane. If PD is AB, or passes through C, it is an old line. Otherwise, by Pasch, it meets AC or BC at a point E ≠ D, old by (a); so PD is old (I 2). P would be new on an old line, against (a).

*(c) No new point P in space.* Let ABCD be an old tetrahedron. Planes PAB and ACD share A, hence a further point E (I 7), old by (b). E is not on AB, which meets ACD only in A. So PAB contains the old non-collinear A, B, E and is an old plane, against (b).

*(d) No new lines or planes.* A line has two points, both old. A plane has a point Q; it shares lines with two suitable old planes through Q, giving three old non-collinear points. ∎

## What the program adds

- Over the rationals III 1 fails: the diagonal of the unit square cannot be laid off on an axis (K13).
- V 2 depends on V 1 (K14): if the condition V 1 is left out of V 2, the sentence becomes false, for pairs and for triples. A proper extension that keeps the old relations and satisfies I–III, but not V 1, is the model with coordinates in the following field K instead of R.
  - *The field.* K consists of the series a₀w^k + a₁w^(k+1) + …, with real aᵢ, an integer k, and w = z^(1/m) for some whole m ≥ 1. Two of them can be written with the same m, so they are added and multiplied as power series in one w. A series other than 0 is aw^k(1+h) with a ≠ 0 and only positive powers in h; its inverse is a⁻¹w^(−k)(1−h+h²−…). Call it positive if a > 0; sums and products of positive series are positive. So K is an ordered field, and it contains R, with its order, as the constants. A positive series has the positive root √a·w^(k/2)·(1+h)^(1/2), with the binomial series for the last factor; w^(k/2) is a power of z^(1/(2m)). (Samples: K17.)
  - *I–III hold over K.* The steps I, II and III above use of the reals only the laws of an ordered field and square roots of positive numbers: K01–K05, K09, K11 are identities and linear algebra, K06, K07 use the signs, K08, K10 the signs and such roots. (Samples for III 1, III 4: K18.)
  - *The old relations are kept.* If B = A+t(C−A) with A ≠ C, all three old, then t is a quotient of real coordinates, so t is real; hence old points are collinear, or one between two others, in the new model exactly when they were in the old one, and in the same way for planes. Lengths and angle numbers of old points come from real numbers by the operations of the field and by positive roots, which are unique in K; so they are the old ones, and congruence is unchanged.
  - *The extension is proper, and V 1 fails.* z is positive, and 1−nz has the first coefficient 1, so nz < 1 for every n. Hence z is not real, and a point with the coordinate z is new; and n copies of a segment of length z, laid off from A towards B with |AB| = 1, never reach B.

**Resting on argument alone:** V 1, V 2, the linking steps in I–IV. K15 is only a sample.

## What remains open

Which axiom list the lecturer meant. The reduction is relative: it presupposes the consistency of the reals with square roots and the cut axiom, as page 068 does. No reading is at stake (r21–r22 looked at).
