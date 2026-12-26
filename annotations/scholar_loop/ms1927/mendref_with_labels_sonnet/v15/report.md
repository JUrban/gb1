# Referee report on item 9 (R151)

**Verdict: stands, with a gap** (certainty 88). The gap is at "V 2 statement" and shows again in "V 2 (c)", "V 2 (d)".

## Statement

Rows r21-r22 (photograph looked at) name the consistency of the geometrical axioms by analytic geometry and list no axioms. The proof shows that Hilbert's axioms hold in the coordinate model over the reals. That is the page's statement; the axiom list is the reader's choice, and is declared as such.

## The gap: completeness for pairs

answer.md says: no proper extension of the model keeps the old relations and satisfies I-III and V 1, for n = 2 and 3. For pairs, I can only mean the plane axioms (four non-coplanar points do not exist among pairs). But then the coordinate space of triples, containing the pairs as z = 0, is a proper extension: it keeps betweenness, incidence and congruence and satisfies the plane incidence axioms, II including Pasch (for a line in plane ABC), III and V 1 (J07). So the sentence is false for pairs.

In the proof: (b) covers only new points in an old plane; (c) needs an old tetrahedron and so says nothing about pairs; (d) assumes all points old and uses old planes through Q. Nothing excludes a point outside the plane.

**Closing it.** For pairs, add to I the plane condition "all points lie in one plane" (equivalently, Pasch for every line not through A, B, C), to be kept by the extension. It holds in the model. Then a new point P lies in the plane of an old triangle ABC, which is the only plane, so (b) with (a) makes P old. Lines through two old points are old, and there is no other plane. (c) is not needed. With this, the result holds for pairs; for triples it holds as written (I 7 excludes a fourth dimension, J08).

## Other steps

All other steps are true and follow (steps.tsv). Small points, none fatal:
- III 3: Hilbert's hypothesis is "no common inner point"; that this puts B between A and C is not said (J03).
- V 2 (a): uses uniqueness of laying off and comparison of segments in the extension, standard from I-III. "n copies do not pass r+1" holds for every n, so the contradiction with V 1 is sound.
- V 2 (d), triples: "suitable" planes should be chosen so that the two common lines differ; this can be done.
- K14 (dependence on V 1): the series field, its roots, preservation of old relations and failure of V 1 are right.

## The first reader's programs

All 18 pass. Five test less than claimed or cited:
- K14: compares 0 < 1; n plays no part; it cannot fail, yet the K14 heading cites it (its own description admits the limit).
- K10: checks Lagrange's identity and a factorisation; x = c is not computed.
- K12: computes in the first two coordinates only, though used for space too.
- K15: tests that isometries preserve lengths and angles, not "the whole model".
- K18: never constructs a ray from a given angle elsewhere (y is read off w), tests no uniqueness, and where the root is outside the sample compares y with itself.

answer.md speaks of K01-K15 and verdict.tsv gives 15; there are 18.

## My own checks (checks/run_all.py, J01-J08, all pass)

Exact integer arithmetic on small grids: unique line (J01), Pasch (J02), addition (J03), the two-sides-and-angle lemma for pairs and triples (J04), at most one ray per side (J05), parallels (J06), the extension of pairs by triples (J07, on a small sample; the general argument is the one above), planes meeting in space and not in four dimensions (J08). These are finite samples and do not prove the axioms in general.
