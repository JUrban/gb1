# R026 (page 11, r19) and R030 (page 12, r24–r27)

**Item.** Prove or refute R026, "induction is needed only for the third equation", and R030, sum and product of measures, or say that there is nothing to prove.

**Outcome.** R026 is right for multiples as page 10 defines them, if finite sums may be freely regrouped and reordered: proved by hand. It is false if multiples are given by recursion alone (S04 stands). R030 is a definition; that it is a good one is proved below.

Numbers p, q, m, n from 1; magnitudes with axioms 1)–5) of page 9 and parts by 6*) of page 10.

## R026

Page 10 calls p·α the sum α+…+α with p terms, "number" being taken concretely.

**Claim A.** Grant (G): a finite sum of magnitudes depends only on how often each term occurs. Then 1), 2) and p(qα)=(pq)α hold without further induction.
1. 1): p terms and q terms are p+q terms.
2. 2): both sides have p terms α and p terms β.
3. p(qα): p groups of q terms are pq terms.

(G) extends axiom 2) to any number of terms. It is the "naive number concept"; derived from axiom 2), it needs induction itself. For 2) reordering is really used: as figures the two sides differ from p=2 on, and p(p−1)/2 exchanges join them (K07). Page 59 likewise takes (a+b)c=ac+bc from the commutative law.

**Claim B.** (pq)α=q(pα) is, given Claim A, the same as pq=qp. For q(pα)=(qp)α; if pq=qp+k, then (pq)α=(qp)α+kα by 1), different from (qp)α by axiom 3).

**Claim C.** This last part cannot come from the rest without induction. Numbers: positive elements of the ring over the integers with yx=xy+1, ordered by the leading monomial (degree in y first, then in x). Magnitudes: positive elements with rational coefficients, multiples by multiplication from the left. Leading monomials multiply as in the commutative case, so products of positive elements are positive. An element ≠1 stays positive when 1 is taken away, so 1 is the only number without predecessor. The recursion equations, 1), 2) and p(qα)=(pq)α are ring laws. But yx≠xy, so 3) fails (K06, samples; the general statement is this argument).

If only 1) and 2) are granted, p(qα)=(pq)α needs induction too, even with pq=qp (K05). So "only the third" is right with 1), 2) granted, and there both halves of 3) need it.

**Claim D.** With induction all follow. Each base and step is derived by program (K01):
- 1) on q: pα+(qα+α)=(pα+qα)+α.
- 2) on p, with axiom 2).
- p(qα)=(pq)α on q: p(qα+α)=p(qα)+pα=(pq+p)α.
- p(qα)=q(pα) on p: p(qα)+qα=q(pα)+qα=q(pα+α).

**Claim E.** 4)–8) need no induction on multiples beyond 3) (K02). The n-th part is unique: if β=α+ξ, then nβ=nα+nξ≠nα. For 7), 8) the mn-folds are (np)α and (mq)α. Order and commutativity of numbers are taken from arithmetic.

**The strict reading fails.** Numbers: (0,k) with k≥1, and (i,k) with i≥1 and any integer k; the next number is (i,k+1). Magnitudes: positive polynomials in t. Put (i,k)·a=F_i(a)+k·a, F_0=0. F_i(a) has higher degree than a, so all multiples are positive and the recursion equations hold. With F_i(a)=tⁱa, 1) fails (K03). With F_i(a)=i·t·a or i·t²·a by the parity of the degree of a, 2) fails (K04).

**Ink.** In r19 the word before "Gleichung" begins with an overwritten sign, with a tall double loop above; one underline runs under both words. I saw nothing against "dritte". No reading is at stake.

## R030

r25 ("wird … verstanden") and r26 ("verstehen wir unter") introduce M+N and M·N: definitions. What they need:

1. *They define something.* By R029 (with 6a) and 6**)) M, N belong to exactly one β, γ for the unit α; N belongs to exactly one η for the unit β. The sets of β+γ and η for α are normal and unique.
2. *They do not depend on the unit* (page 13, r01). Write (p,m)α for p·α/m; equal pairs give equal magnitudes by 7).

*Density.* If ζ<θ=ζ+ξ, take n with nξ>α by 6a), so α/n<ξ. The first multiple of α/n above ζ is below θ.

*Sum.* (pn+qm)·α/(mn)=p·α/m+q·α/n (K08). So pairs from M and N give a pair of M+N. Conversely let s=(a,b)α<β+γ. Choose r=(p,m)α below β and s, and above s−γ if γ<s; this is possible, since s−γ<β and s−γ<s. Then t=s−r=(am−pb, bm)α<γ, and the pairs of r and t add up to (a,b), up to equal pairs (K09).

*Product.* (pq)·α/(mn)=q·((p·α/m)/n) (K08). If p·α/m<β and q·β/n<η, this is <q·β/n<η. Conversely let s=(a,b)α<η. Choose (q,n) with s<q·β/n<η and put (p,m)=(an,bq). Then q·((p·α/m)/n)=s<q·β/n, hence p·α/m<β, and (pq,mn) equals (a,b) (K10).

Both sets are thus described by pairs of M and N alone, without α.

## Open

(G) is an assumption that the page does not state. Claims A–C and E, density and the two converses rest on my argument; K03–K07, K09, K10 compute instances. R029 is used, not proved again.
