# R026 (page 11, r19) and R030 (page 12, r24–r27)

**Item.** Is induction needed only for the third equation (R026)? What is to be proved about sum and product of measures (R030)?

**Outcome.** R026: *not reached*. "Needed" is relative to what may be used without induction, and the page does not say what. Four readings, decided below, disagree. R030: two definitions, *nothing to prove*; well-definedness is proved.

## R026

**Page.** r19 has "dritte Gleichung", underlined; I see nothing against it. It is r17: p(qα) = (pq)α = q(pα). Page 10: pα is a sum of p terms α, number taken "concretely". Pages 6 and 57: a·1 = a, a·b′ = a·b+a: b copies of a.

**What always holds.**
- p(qα) is p groups of q, literally (q·p)α. Regrouping gives the *second* equation, q(pα) = (pq)α, not the *first*, p(qα) = (pq)α (K04).
- From 1), 2) and the recursions, one induction on q gives the first equation (K02):
  p((q+1)α) = p(qα+α) = p(qα)+pα = (pq)α+pα = (pq+p)α = (p(q+1))α.
- 4)–8) need no further induction on multiples (K03): parts are unique, since n(α+ξ) = nα+nξ ≠ nα; 7), 8) by mn-folds and trichotomy, with arithmetic.

**Four bases.** The three models satisfy number axioms 1)–3) (page 5) and magnitude axioms 1)–5) (page 9).

1. *Recursion equations only: all three need induction.* Magnitudes: positive polynomials over ℚ in T, T infinitely large. Numbers: n, and z+k (k any integer), (z+k)α = Tα²+kα. Tα² has higher degree than α, so multiples are positive. With x+(z+k) = z+k, (z+k)+n = z+(k+n), n·(z+k) = z+nk, (z+k)·y = z+k the recursions hold. At α = β = 1 and p, q from 1, 2, z all of 1)–3) fail (K05).

2. *Regrouping and the commutative axiom: 2) and 3) need induction.* Same magnitudes. Call a map f(A), a polynomial over ℤ[T] without constant term, *big* if f(α) > kα for all magnitudes α and all k. Numbers: the maps kA (k ≥ 1) and the big ones; sum pointwise, successor f+A, p·q = q∘p.
   - Closed: big plus a number is big. If q is big, q(p(α)) > k·p(α) ≥ kα for k ≥ 1, since p(α) ≥ α. If p is big, so is m·p.
   - Big f has the big predecessor f−A; only A has none.
   - Pointwise, 1), q(pα) = (pq)α, both recursions, a+b = b+a, a(b+c) = ab+ac, a(bc) = (ab)c hold.
   - f = TA² is big. f(1+1) = 4T, f(1)+f(1) = 2T: 2) fails. f(2·1) = 4T, (f·2)1 = 2T: the first equation of 3) fails. (1+1)·f ≠ 1·f+1·f (K06).

3. *1) and 2) themselves granted, with the second equation: exactly 3) needs induction.* Ring over ℤ with yx = xy+1, monomials xⁱyʲ ordered by j, then i. Leading terms multiply as if commutative, so positivity is kept. Numbers: positive elements; each except 1 stays positive after subtracting 1. Magnitudes: positive elements over ℚ; pα the ring product, p·q the ring product qp. 1), 2), q(pα) = (pq)α and the recursions are ring laws; x(yα) ≠ (x·y)α = y(xα) (K07).

4. *Free rearrangement of finite sums: none needs it.* The first terms of the p groups of q, then the second ones, …: q groups of p (K08).

**The base.** Page 59 derives (a+b)c = ac+bc, the counterpart of 2), from commutativity of addition and the definition, naming no induction, then uses induction for ab = ba. That is base 3 and explains the remark; but by base 2 commutativity and regrouping alone do not suffice. Page 11 names only the "naive number concept" (base 3 or 4) or induction (base 1). So the remark, right if 1) and 2) are granted, is as it stands neither proved nor refuted. *Missing:* what counts as seen without induction.

"Needed" must also mean: without the cut axiom, which yields induction (after a's referee): if C ≠ ∅ is the complement of an inductive set, the cut below all qα, q in C, has a boundary b; some qα < b+α, so the predecessor of q, also in C, gives a value < b: contradiction.

**The earlier answers** decide different statements: a bases 1 and 2; b its assumption (G), base 4, under which 3) needs none either.

## R030

r25 and r26 ("verstanden", "verstehen wir") define. By R029 (repaired by 6a)) there are unique β, γ for M, N in the unit α, and a unique η for N in the unit β; hence unique M+N, M·N.

*Independence of α* (page 13, r01), up to equal pairs. Between two magnitudes lies a rational multiple of α (6a).
- *Sum.* (pn+qm)α/(mn) = pα/m+qα/n (K09), so pairs add into the set. Conversely, for rational s < β+γ choose a rational r below β and s, and above s−γ if γ < s; otherwise a small enough part of α. Then s−r < γ (K10).
- *Product.* pα/m < β, qβ/n < η give pqα/(mn) < η. Conversely, for s = aα/b < η choose s < qβ/n < η and (p,m) = (an, bq): pα/m < β, and (pq, mn) equals (a,b) (K11).

## Status

R030: *stated, proof supplied by a reader*. R026 keeps its status; note to add: 2) is not mere regrouping.

## Rest on argument alone

Closure and positivity in the models, density, both converses; K05–K08, K10, K11 compute instances. K01 checks the inductions for 1)–3). K01–K03, K09–K11 use b's programs.
