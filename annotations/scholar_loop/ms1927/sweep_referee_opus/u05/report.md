# Referee report on u05 (R054, R057, R059)

**Verdict: stands, with a gap.** The gap is one unnamed condition in R057, step V2; it is closed below. R054 and R059 stand without change.

## The statements

They are the page's.

- **R054** (22 r00-r06): same alternative, for an arbitrary predicate. Excluded middle for `ex x.P` is assumed openly. The page too calls the alternative self-evident, given a definite totality.
- **R059** (25 r13-r15): definitions of page 13 and axioms 1)-7) of pages 13-14, equal pairs counting as one (S06, S07; page 12). All seven axioms are treated.
- **R057** (25 r03-r05): the page names neither axioms nor method. Hilbert's axioms in R^3 are the reader's choice, said to be such; page 68 (running text) names analytic geometry as the method. "Arithmetic" is read as the theory of the reals, also said openly.

## The doubtful steps

**R057, V2: the reason given does not give the claim.** The step lets a larger line keep "order, congruence, III1-3 and V1" and says that TP, lying inside old intervals of length n/2^k, is *shorter* than each of them, and that N copies of it stay below the unit. Both need that laying off a segment on a ray is **unique**. III1-3 do not give this (in Hilbert it comes from III5, which is not kept on a line).

Countermodel to the step (J09, J10). Points (x,n,r), x and r real, n an integer, ordered lexicographically; old points are (x,0,0). Give (x,n,r) the value x+r, and call two segments congruent if value(right end) - value(left end) agrees. The order is linear and old congruence is unchanged. III1 holds, because each column takes every value, arbitrarily far up and down. III2 and III3 hold, because differences are equal and add. V1 holds in the form "some n-fold laying-off passes B". Yet the extension is proper: T=(0,0,0), P=(0,0,1) has TP inside every old interval at T and congruent to the unit segment. (If V1 is read "every laying-off passes B", this is no model; the step's word "shorter" is still without a reason.)

*Is the premise available?* Yes. As I recall Hilbert's text (not in the folder), line completeness asks that uniqueness of laying-off be kept as well; it belongs in the list of what is kept. With it the step closes:

1. *Laying off keeps order.* Let p<q, and lay s from both to the right, giving p', q'. If q>=p', then q'>q>=p'. If p<q<p', lay a copy of pq beyond p', ending at r. Then qr is congruent to s by III3, so r=q' by uniqueness, and q'>p'.
2. So a segment inside another is shorter. From a<=T<P<b, TP laid off from a ends at or before P, hence before b.
3. By 1 and 2, the N-th copy of TP from an old point O lies at or before the N-th copy of the old length n/2^k. By uniqueness that is the old point O+Nn/2^k, which is before O+1 if Nn<2^k. This contradicts V1.

**Steps that looked doubtful and hold.**

- *"So it is closed under equal pairs"* (R059): not from downward closure alone (J08), but with "no greatest", named in the same sentence.
- *Order*: that M+X=N makes M smaller than N is not said; step 2) gives it at once.

## The programs

`proof/checks/run_all.py`: 16 of 16 pass. K05-K11 are samples and are called so.

One tests less than the answer uses it for: **K14**. The products 1, 1, 0 are typed in, so it compares an expression with itself; it is cited for "and no other", which it does not touch (the argument in the text is right). The `lines.tsv` the item asks for is not among the files given me.

## My own checks

`checks/run_all.py`, 14 of 14 pass.

- J01, J02: R054 in structures of 1 to 6 things and in two-state models.
- J03-J07: sum, product, and the sets X of 3) and 5), searched by membership for 8 cuts, rational and irrational.
- J08: equal pairs. J09-J11: V2.
- J12-J14: Pasch, III4, III5 on points in space (samples).

No counterexample to any of the three results.
