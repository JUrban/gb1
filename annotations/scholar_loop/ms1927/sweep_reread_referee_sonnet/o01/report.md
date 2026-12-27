# Referee report: R026 and R030

**Verdict: stands, with a gap** (certainty 60). R030 stands. The R026 outcome does not follow as worded.

## The statement

R030 is the page's: two definitions. The independence of the unit, which page 13 asserts, is also proved.

R026 is the page's only in part. The page says induction is needed only for the third equation. The reader supplies a hypothesis (G) of its own, declares the remark right under it, and argues the two halves of the remark under different grants.

## The gap

**Claim A3** (first step that does not follow). "p groups of q terms are pq terms" cites (G) only. Page 6 defines a·1=a, a·n'=a·n+a, so a·b is b copies of a; page 57 agrees. The p groups of q terms are then q·p terms. To call them pq needs commutativity, or a'b=ab+b, which page 7 proves by induction (J02, J03). With the page's product, q(pα)=(pq)α is the free half and p(qα)=(pq)α is the half that needs pq=qp. The reader's K01 uses the page's recursion; A3, B and K07 use the opposite order.

**Claims B, C and the Outcome.** Under (G) as used (finite sums freely regrouped and reordered), p(qα)=q(pα) needs no product and no further induction. Write p groups of q copies of α. Take the first term of every group, then the second, and so on. This gives q groups of p copies (J01). It is the many-term form of equation 2) with all summands equal. So under (G) induction is needed for none of the three equations, and "needed for the third" is not right there. The Weyl model of C satisfies the listed ring laws, but its numbers x, y are not finite counts, so (G) says nothing about them. C shows independence from those laws, not from (G).

**Repair.** Drop (G) as the grant. Assume equations 1) and 2) themselves as laws, and nothing more. Then the reader's K05 model and the Weyl model show that both halves of 3) need induction. A3 must then be withdrawn (the reader's own K05 paragraph says so). This is the reading already in the ledger (L09). 1) and 2) are then assumed, not proved. With (G), the remark holds only in the weak sense "not needed for 1) and 2)". The results table should say which is meant.

## Other steps

A1, A2, D, E, density, both converses and R030 follow. Small omissions, all closable:
- B treats only pq=qp+k; the other case is symmetric.
- The strict-reading model does not state the addition of numbers; the program uses componentwise addition, which works.
- In the sum converse, when γ≥s there is no lower bound, and the density statement as worded has one. A small enough part of α serves.

The reading of r19 ("dritte") agrees with what I saw in the two crops.

## The reader's programs

All 10 pass on my run. K01 and K08 are real rewrite checks. K03–K06, K09 and K10 are samples, and the answer calls them instances. K02 checks identities only; uniqueness and order are argued by hand. K07 tests less than claimed: its test of 1) compares string concatenations that cannot differ, its p(qα)=(pq)α defines pq as the resulting length, and its product order is the reverse of page 57, which it cites.

## My own program (9 of 9 pass)

J01 rearrangement giving p(qα)=q(pα); J02 the page's product order; J03 an ordinal example that the recursion alone does not give (a+1)b=ab+b; J04 the Weyl relation realised by differentiation; J05 a model where multiples satisfy recursion and 2) fails; J06–J09 sum and product of the measures √2 and √3, both inclusions, on bounded pairs. These are finite samples, not proofs.
