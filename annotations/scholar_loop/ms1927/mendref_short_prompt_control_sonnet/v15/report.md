# Referee report on item 9 (R151)

**Verdict: stands, with a gap** (certainty 86).

## Statement
Rows r21-r22 say that analytic geometry gives a known reduction proof of the consistency of the geometrical axioms. They list no axioms. `answer.md` proves that Hilbert's groups I-V hold in the coordinate model over the reals (plane and space). It says that the list is its own choice. This is the page's statement under that choice, a relative consistency proof by interpretation. I found nothing weaker. The V 2 part for the plane is meant with the plane axioms only.

## Steps
All steps are in `steps.tsv`. Model, I-IV, III 1-5, V 1 and the model over K are sound.

* **(a), the gap.** "By III 1 and III 3, k copies of rP do not pass r+k/n." This is a claim about an arbitrary extension, and III 1 and III 3 do not give it. If all segments are declared congruent, III 1 (existence), III 2 and III 3 hold, a copy of rP may end anywhere, and III 5 fails (J10). The sentence before ("Copying [0,1]...") likewise needs the copies to be the old integer points.
  *Closing it:* the extension satisfies I-III. (1) Laying off is unique: if B', B'' on one ray have A'B' and A'B'' congruent to AB, take C off the line; III 5 makes angles A'CB' and A'CB'' congruent; III 4 gives CB' = CB'', so B' = B''. (2) Hilbert's segment order then follows: congruent transfer keeps betweenness, and addition is commutative because XY and YX are the same segment. So P_k before Q_k = r+k/n gives P_(k+1) before Q_(k+1). The proof has these premises available.
* **(d), small gap.** "Two suitable old planes through Q" is not argued. Closure: take an old tetrahedron QRST. If the new plane were cut by its three faces at Q in only one line, that line would lie in all three faces, which meet only in Q. If the new plane equals a face, it is old. So two different lines exist (J09).
* **(b), (c)** use that old non-collinear or non-coplanar points stay so in the extension. This holds if "keeps the old relations" is read in both directions, as the answer does later for K. The reading should be stated in V 2. In (c), PAB is a plane because of (a).

## The first reader's programs
All 18 lines pass. Four test less than their line says:
* K01 shows a kernel vector and containment; uniqueness up to a factor is only a comment.
* K10 never derives x = c from the orthonormal pair; it checks two identities.
* K14 asserts 0 < 1 and cannot fail. Its own text says it says nothing on V 2, yet `answer.md` still cites it for "V 2 depends on V 1". The relevant checks are K16-K18.
* K18 "lays off" an angle only on the ray it came from, and where no rational root exists it compares y with y.

K15 and K17 are honestly labelled samples. The "Outcome" line still says K01-K15.

## My own checks (`checks/run_all.py`, J01-J10, all pass)
Exact arithmetic, independent code:
* I, II, Pasch and III 3 on a 4x4 grid; planes on {0,1,2}^3.
* SAS over all triangle pairs of both grids, and uniqueness of angle laying off on grid directions.
* The case analysis of (b) on the grid.
* The missing lemma of (d) for small normals.
* The III 5 failure in the all-congruent interpretation behind the gap in (a); that III 1-III 3 hold there is by inspection.

These are finite samples. I found no counterexample to the statement.
