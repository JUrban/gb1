# Item 7: R067, R070, R071 (unit n04, pages 30 and 33)

**Item.** Prove, refute, or set aside as definition or convention the three results that stand as tested or unchecked.

**Outcome.** R067 is proved, with two premises made explicit. R070 and R071 are definitions: there is nothing to prove. No reading is at stake; I relied on the text as read and did not go back to the images.

## R067 (page 30, rows r18-r24, on the cancelled sheet)

**To show.** (a) For the lines of a plane, A(x,y) = "x is parallel to y" has the two properties of r12. (b) The same holds for equinumerosity (Frege's characteristic of number). The rows read do not repeat which two properties are meant (matter X11), so I prove reflexivity, symmetry and transitivity; the pair R(x,x) and "R(x,z), R(y,z) give R(x,y)" follows (K14).

**Method.** Each step is derived from ground instances of the premises, with named witnesses. The program confirms by full truth table that the instances entail the conclusion (K01-K03, K08-K14).

### (a) Parallel lines

Premises: (i) x is parallel to y iff x = y or x and y have no common point; (ii) through a point not on g there is at most one line having no common point with g (parallel axiom); equals may be put for equals.

1. Reflexive: x = x, so x is parallel to x (K01).
2. Symmetric: equality is symmetric; "no common point" is symmetric in the two lines (K02).
3. Transitive: let l be parallel to m and m to n. If l = m or m = n, substitute. Otherwise l and m, and m and n, have no common point. Suppose l and n have a common point P. P is not on m, since it is on l. Both l and n pass through P and miss m, so l = n by (ii). Hence l = n, or l and n have no common point (K03).

**What the premises carry.** Without the parallel-axiom instance the derivation does not close (K04); two lines through one point that both miss a third defeat transitivity (K07). If a line does not count as parallel to itself, transitivity fails: a parallel to b and b to a, but not a to a (K06). This convention is not written in the rows read; it is the smallest addition under which the example is true. Finite affine planes agree, as instances only (K05).

That the predicates "parallel to c" are then the kinds of one characteristic is the general statement R066, which the table already has as proved.

### (b) Equinumerosity

F and G are equinumerous if some relation R pairs them one to one: every F has an R-partner in G, every G has one in F, and partners are unique both ways. The argument holds for infinite totalities too.

1. Reflexive: R(x,y) := x = y on F (K08).
2. Symmetric: the converse of R; its four clauses are those of R read backwards (K09).
3. Transitive: T(x,z) := there is y in G with R(x,y) and S(y,z).
   - a in F has b in G, and b has c in H, so T(a,c) (K10); likewise from H backwards (K11).
   - If T(a,c) through b and T(a,e) through d, then b = d by uniqueness for R, hence S(b,e), and c = e by uniqueness for S (K12).
   - If T(a,c) through b and T(e,c) through d, then b = d by uniqueness for S, hence R(e,b), and a = e by uniqueness for R (K13).

The only assumption beyond the definition is that the converse and the composite relation exist; both are given by formulas.

## R070 (page 33, rows r19-r21)

Dedekind's definition of "infinite". The page introduces it as a definition. Nothing to prove.

Aside, not a claim of the page: no finite set falls under it (hand proof; K15 is samples n <= 6 only). Induction on n. The empty set has no proper part. Let f map {1..n+1} one-one into itself and omit c. Exchanging c with n+1 in the values gives a one-one g into {1..n}. Restricted to {1..n}, g omits g(n+1), so it maps {1..n} one-one onto a proper part, contrary to the hypothesis.

## R071 (page 33, rows r22-r24)

Definition of a chain with respect to phi. The bracketed remark that phi need not be one-one fixes the scope of the definition. Nothing to prove.

## Status

R067: from "stated, tested only" to "stated, proof supplied by a reader". R070 and R071: the status list has no entry for a definition, so I propose no change.

## Open

Nothing in the three results. The parallel axiom is a premise, not proved.
