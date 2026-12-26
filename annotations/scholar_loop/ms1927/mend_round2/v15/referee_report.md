# Referee report: item 9 (R151)

**Verdict: stands, with a gap** (step V 2 (a)). Certainty 85.

## Statement

The page (068 r21-r22) says that the consistency of the geometric axioms is founded by the method of analytic geometry, as a reduction to the reals that the page presupposes. It lists no axioms. `answer.md` proves that Hilbert's groups I-V hold in the coordinate model over the reals, for pairs and triples. That is the page's statement, with an axiom list supplied by the reader and flagged as such. I compared it with the reading and page overview, not the row crops; the list I judged from memory.

## Steps (all in `steps.tsv`)

I-IV, V 1, V 2 (b) follow, bar immediate unstated links. No claim I examined is false.

**V 2 (a), the gap.** "By III 1 and III 3, k copies of rP from r do not pass r+k/n." III 1 gives existence only, and III 3 adds segments already known to be congruent. If all segments are declared congruent, III 1-III 3 hold on a line, but a "copy" of rP may end beyond r+1 (J07). The copies of [0,1] being old points needs the same uniqueness. It can be closed:

1. *Uniqueness.* Let B', B'' on one ray from A' satisfy A'B' ≡ AB ≡ A'B''. Take C' off the line. III 2 and III 5 for A'B'C', A'B''C' give angle A'C'B' ≡ angle A'C'B''. By uniqueness in III 4 the rays C'B', C'B'' agree, so B' = B''.
2. *Transfer.* Let P lie between r, s and r's' ≡ rs. Lay r'P' ≡ rP towards s', then P'S ≡ Ps beyond P'. By III 3 r'S ≡ rs, by 1 S = s'. So P' lies between r' and s'.
3. *Part and whole.* Let Q lie between A and B, and QX ≡ AB on ray QB. By 2 (ends reversed) there is Y between Q and X with XY ≡ AQ and QY ≡ QB. By 1 Y = B. So B lies between Q and X.
4. *Induction.* Put t_k = r+k/n, e_k the end of k copies, and X after t_k with t_kX ≡ rP. By 2, X is before t_(k+1). Let e_k be not after t_k. If e_(k+1) passes t_k, then t_k is between e_k and e_(k+1), and by 3 and 2 e_(k+1) is not after X. So e_(k+1) is not after t_(k+1).

**V 2 (c).** The case P on line AB is left out (no plane PAB); (a) settles it.

**V 2 (d).** "Two suitable planes" is not shown: two planes through Q may cut the new plane in one line. Take an old R outside it (the old tetrahedron gives one) and two old planes through QR; if their cuts coincided, that line would be QR, putting R in the plane (sampled in J06).

**V 2, pairs.** I-III must be the plane axioms (Pasch for every line); with the spatial form, the space of triples properly extends the plane.

The remark that V 2 needs V 1 follows.

## The first reader's programs

`proof/checks/run_all.py`: K01-K18 pass. Five test less than the text they support:

- K01 checks that one triple of minors solves the equations, not that it is unique up to a factor.
- K02 checks normal and containment, not uniqueness of the plane.
- K10 checks Lagrange and an algebraic identity; it does not derive x = c.
- K12 treats two coordinates only.
- K14, cited for "V 2 depends on V 1", compares 0 < 1; its docstring admits it says nothing on V 2.

K15, K17, K18 are samples and are described so; in K18 one root comparison is vacuous when its fallback is taken. The count of 15 is stale.

## My own checks (`checks/run_all.py`, 7 of 7 pass)

J01 III 5 on all ordered triangles of a 4x4 and a 3x3x3 lattice; J02 III 3; J03 Pasch and parallels in the 4x4 plane; J04 III 4 on lattice directions; J05 lengths on rational rays; J06 the planes argument for (d); J07 the countermodel for (a). Finite samples only; continuity (V) was checked by reading. No counterexample found.
