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

*(a) No new point on an old line.* The new model need not have lengths, so only its axioms I–III, V 1 and the kept old relations are used. A segment is a pair of points without order (AB is BA), congruence is an equivalence relation (III 1, III 2), and the points of a line are ordered by II. Three consequences of I–III are needed first.

- (i) *Laying off a segment is unique.* Let B', B'' lie on one ray from A' with A'B' ≡ A'B''. Take C' off the line (I 3). The triangles A'B'C' and A'B''C' have A'B' ≡ A'B'', A'C' ≡ A'C' and the same angle at A'. By III 5 the angles A'C'B' and A'C'B'' are congruent. B' and B'' lie on the same side of A'C', in one plane with it, so by the uniqueness in III 4 the rays C'B' and C'B'' are the same. This ray meets the line A'B' in one point only (I 1, I 2), so B' = B''.
- (ii) *Order is carried over.* Let P lie between r and s, let P', s' lie on one ray from r', and let r'P' ≡ rP, r's' ≡ rs. Then P' lies between r' and s'. For lay off P'S ≡ Ps from P', away from r' (III 1). Then P' lies between r' and S, and r'S ≡ rs by III 3. By III 2 and (i), S = s'.
- (iii) *Bound for copies.* On an old line let r and the points t_k = r+k/n (k = 0, …, n) be old, and let P lie between r and t_1. Let e_k be the end of k copies of rP laid off from r towards t_1. Then e_k is not after t_k, for k = 1, …, n. For k = 1, e_1 = P by (i). Suppose it holds for k<n, but e_(k+1) comes after t_(k+1). Lay off t_kQ ≡ rP from t_k towards t_(k+1) (III 1). The old congruence t_kt_(k+1) ≡ rt_1 is kept, so by (ii) Q lies between t_k and t_(k+1), hence before e_(k+1). Also t_kQ ≡ e_ke_(k+1), by III 2.
  - If e_k = t_k, then Q = e_(k+1) by (i), a contradiction.
  - If e_k is before t_k, then t_k lies between e_(k+1) and e_k. Apply (ii) to this, laying off from t_k on the ray towards Q: there t_ke_(k+1) ≡ e_(k+1)t_k (the same segment) and t_kQ ≡ e_(k+1)e_k. So e_(k+1) lies between t_k and Q, a contradiction.

Now give the old points of the line their real parameters, with u a unit vector. Let P be new on it. Copy [0,1] from 0 towards P: by (i) the ends of the copies are the old points 1, 2, … (or −1, −2, …), and by V 1 one of them is beyond P. So there are old points on both sides of P. Let r be the least upper bound of the old points before P. Then P ≠ r, since P is new; say P is after r (the other case is the mirror image: there no old point lies between P and r, for it would be a smaller upper bound). No old point lies between r and P, so r+1/n is after P for each n. By (iii) with k = n, the end of n copies of rP from r is not after r+1. This holds for every n, so no number of copies of rP passes r+1. This contradicts V 1.

*(b) No new point P in an old plane.* Take an old triangle ABC and an old D inside side AB. Line PD lies in the plane. If PD is AB, or passes through C, it is an old line. Otherwise, by Pasch, it meets AC or BC at a point E ≠ D, old by (a); so PD is old (I 2). P would be new on an old line, against (a).

*(c) No new point P in space.* Let ABCD be an old tetrahedron. If P is on the line AB, it is a new point on an old line, against (a). Otherwise P, A, B fix a plane PAB (I 4, I 5). It is not the plane ACD, for ACD does not contain B. The two planes share A, hence a further point E (I 7), old by (b), since it lies in the old plane ACD. E is not on AB, which meets ACD only in A (I 6: with a second common point AB would lie in ACD). So PAB contains the old non-collinear A, B, E and is an old plane (I 5), against (b).

*(d) No new lines or planes.* By (a)–(c) all points are old ((a), (b) for pairs). A line has two points, both old, so it is the old line through them (I 2). For pairs the only plane is the whole model. For triples let π be a plane and Q a point of it (I 4). Not all corners of an old tetrahedron lie in π, so there is an old point R outside π. In the old model there are two different planes α, β through the line QR; they stay different, since the old relations are kept. Neither is π, because R is on both. By I 7, α and π share a point E ≠ Q, and β and π a point F ≠ Q. Q, E, F are not collinear: otherwise the line QE would lie in α, in β and in π (I 6); as R is not in π, R is not on this line; so α and β would both be the one plane through this line and R (I 5), but α ≠ β. So π contains the three old non-collinear points Q, E, F and is the old plane through them (I 5). ∎

## What the program adds

- Over the rationals III 1 fails: the diagonal of the unit square cannot be laid off on an axis (K13).
- V 2 depends on V 1 (K14): if the condition V 1 is left out of V 2, the sentence becomes false, for pairs and for triples. A proper extension that keeps the old relations and satisfies I–III, but not V 1, is the model with coordinates in the following field K instead of R.
  - *The field.* K consists of the series a₀w^k + a₁w^(k+1) + …, with real aᵢ, an integer k, and w = z^(1/m) for some whole m ≥ 1. Two of them can be written with the same m, so they are added and multiplied as power series in one w. A series other than 0 is aw^k(1+h) with a ≠ 0 and only positive powers in h; its inverse is a⁻¹w^(−k)(1−h+h²−…). Call it positive if a > 0; sums and products of positive series are positive. So K is an ordered field, and it contains R, with its order, as the constants. A positive series has the positive root √a·w^(k/2)·(1+h)^(1/2), with the binomial series for the last factor; w^(k/2) is a power of z^(1/(2m)). (Samples: K17.)
  - *I–III hold over K.* The steps I, II and III above use of the reals only the laws of an ordered field and square roots of positive numbers: K01–K05, K09, K11 are identities and linear algebra, K06, K07 use the signs, K08, K10 the signs and such roots. (Samples for III 1, III 4: K18.)
  - *The old relations are kept.* If B = A+t(C−A) with A ≠ C, all three old, then t is a quotient of real coordinates, so t is real; hence old points are collinear, or one between two others, in the new model exactly when they were in the old one, and in the same way for planes. Lengths and angle numbers of old points come from real numbers by the operations of the field and by positive roots, which are unique in K; so they are the old ones, and congruence is unchanged.
  - *The extension is proper, and V 1 fails.* z is positive, and 1−nz has the first coefficient 1, so nz < 1 for every n. Hence z is not real, and a point with the coordinate z is new; and n copies of a segment of length z, laid off from A towards B with |AB| = 1, never reach B.

**Resting on argument alone:** V 1, V 2, the linking steps in I–IV. K15 is only a sample.

**Tests of single steps of V 2.** For (a): K19 for (i), K20 and K21 for the induction step in (iii), K22 for the bound where only V 1 fails. For (c): K23. For (d): K24, K25.

## What remains open

Which axiom list the lecturer meant. The reduction is relative: it presupposes the consistency of the reals with square roots and the cut axiom, as page 068 does. No reading is at stake (r21–r22 looked at).
