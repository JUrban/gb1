# Referee report, item 9 (R151)

**Verdict: stands, with a gap.** The theorem (Hilbert's groups I–V hold in the coordinate model) is proved. The gap is in a side remark, "V 2 depends on V 1" (K14). The proof does not use it, and I close it below.

## The statement

Page 068 r21–r22 names, as a known example of the method of reduction, the founding of the consistency of the geometrical axioms by analytic geometry. It lists no axioms. `answer.md` says so and takes Hilbert's groups I–V, a fair choice. A model over the reals is exactly the reduction the page means. So the statement is the page's; the axiom list is the reader's.

## The steps

All claims are true. The steps where I looked for a failure:

- **I, two points fix the line (K01).** K01 is computed for pairs only. For triples the definition of a line suffices: if P+tu passes through A and B, u is a multiple of B−A. Not a gap.
- **IV (K12).** Two coordinates only; in space one uses coordinates in the common plane. Not a gap.
- **V 2 (a).** The central step, and it holds. If P lies after r, every old point after r lies after P. If P lies before r, no old point lies between P and r, because r is a least upper bound; so the mirror image is legitimate. The comparison "k copies do not pass r+k/n" follows by induction: otherwise a step rP would properly contain a copy of [r, r+1/n], which properly contains a copy of rP, against the uniqueness in III 1. Taking n copies for each n contradicts V 1.
- **V 2 (b), (c).** Pasch and I 7 are used with their hypotheses met.
- **V 2 (d).** "Suitable" planes are not named. Three old planes with only Q in common will do: they cannot all meet the new plane in one line.
- **V 2 for pairs.** An unwritten restriction. Triples extend pairs, keep betweenness and congruence, and satisfy I–III and V 1. So for pairs, "extension" must mean an extension as plane geometry (I 1–3, everything in one plane). That is the natural reading (I 8 fails for pairs anyway). Then every new point falls under (a) or (b), and the proof is complete.

## The gap: K14

`answer.md` says that V 2 depends on V 1, because a line with infinitely small segments extends the real line. V 2, as stated there, speaks of extensions satisfying I–III. A line alone satisfies neither I 3 nor Pasch nor III 4–5, so the reason given does not give the claim.

*Closing it.* Let K be an ordered field containing the reals, with infinitely small elements, in which every positive element has a square root (for instance the real Puiseux series). The proofs of I–III in `answer.md` use only the laws of an ordered field and such roots, so they hold for coordinates in K. This model properly extends the real one and violates only V 1 (and the cuts). So V 2 without V 1 is false for the real model.

## The first reader's programs

`proof/checks/run_all.py`: 15 of 15 pass. I read them all.

- **K14 tests less than claimed.** After multiplication by zero it asserts only 0 < 1; it cannot fail, and it builds no extension of the model.
- K01 and K12 are planar. K02 leaves uniqueness to linear algebra.
- K03–K11 and K13 compute what they are cited for.
- K15 is a sample and is called one.

## My own checks

`checks/run_all.py`: 14 of 14 pass; exact arithmetic, finite samples, none of the first reader's code.

- III 5 on all triangles of two grids (J01, J02); Pasch (J03); III 4 (J04, J05); lines, planes, parallels in space (J06–J08).
- The comparison in V 2 (a) and its failure without V 1 (J09, J10); the pairs restriction (J11); the "suitable" planes (J12).
- Roots: 1+z² as a series to order 12 (J13); none for 2 in fractions (J14).

No counterexample was found. V 2 itself cannot be tested on finite cases; I checked it by reading.
