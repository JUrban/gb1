# R026 and R030

**Item.** Decide the remark of page 11, r19 (R026), and the definition of sum and product of measures of page 12, r24-r27 (R030).

## R026: refuted

**Claim (r19).** The laws are seen by the naive concept of number or proved by complete induction, and induction is needed only for the third equation, p(qα) = (pq)α = q(pα) (r17). So 1) pα+qα = (p+q)α and 2) p(α+β) = pα+pβ would need none. I kept the reading of r19 (the ordinal is underlined; the ledger reader compared it with the gallery).

**Sense A: multiples defined by recursion** (1α = α, (p+1)α = pα+α), no induction. Model: the numerals, plus a second chain z, z', ... where z is neither 1 nor a successor. Set x+z = z and x·z = z, and continue both by recursion. Magnitudes are the positive reals, with zα = α² and z⁽ᵏ⁾α = α²+kα. All recursion equations hold, and the magnitudes are the intended ones. Yet at α = β = 1:

- 1) fails: 1α+zα = 2, (1+z)α = 1.
- 2) fails: z(α+β) = 4, zα+zβ = 2.
- 3) fails: z(2α) = 4, (z·2)α = 1.

So each of the three needs induction (K01, K02). The model uses a number that is neither 1 nor a successor. With "every number but 1 is a successor", the ledger line h01:L08 gives a non-Archimedean model for 1) and 2); I did not rerun it.

**Sense B: multiples as repetition, as with the figures of page 57.** Here 1) and p(qα) = (pq)α are pure regrouping. 2) is not: it changes the order of the summands.

- For figures of two signs (associative, not commutative) 2) fails already at p = 2: abab against aabb (K03). So it needs commutativity.
- Turning (αβ)^p into α^p β^p takes a number of exchanges of adjacent blocks that grows with p. A letter change is a place where neighbouring signs differ. There are 2p-1 at the start and 1 at the end. One exchange xUVy to xVUy touches three junctions and removes at most 3 (the program finds at most 2 up to length 10, K04). So at least (2p-2)/3 exchanges are needed (K05 confirms for p ≤ 6). No one finite chain of regroupings serves every p; a proof for all p is an induction.
- Page 59 says this itself. There a·b is b copies of a, so p(α+β) = pα+pβ is that page's (a+b)c = ac+bc, which it derives from the commutative law of addition, proved on pages 58-59 by (intuitive) induction. For magnitudes commutativity is axiom 2), but it still has to be applied a number of times that depends on p.

**Smallest true statements.** With recursive multiples, all of 1)-3) need induction. With figures, 1) and one of the two equalities of 3) are direct; 2) and the other equality (pq = qp) need induction.

**What is not decided.** If "the naive concept of number" lets one see the rearrangement in 2) at once, the same concept lets one transpose a p by q rectangle, which gives pq = qp. I know of no stated standard that grants the first and withholds the second. But "seen at once" is not a formal notion, and no program decides it.

**The proofs themselves** (R025) by induction, for the step p to p+1: 2) (p+1)(α+β) = p(α+β)+α+β = pα+pβ+α+β = (pα+α)+(pβ+β). The last step uses commutativity.

## R030: nothing to prove (a definition)

It is introduced on the page as a definition by content. That it is well posed, for a given unit α and normal sets M, N:

1. By R029 there is exactly one β with measure M and one γ with measure N in the unit α. β+γ is a magnitude (axiom 1), so M+N, its measure in the unit α, exists.
2. β, with measure M, serves as a unit. By R029 there is exactly one η with measure N in the unit β. M·N is the measure of η in the unit α.

That the result does not depend on α is the claim of page 13, r01. It belongs to R031/R032 and I did not treat it.

## Status changes

- R026: stated, tested only → **fails as written**.
- R030: stated, tested only → **stated, proof supplied by a reader** (the argument above, resting on R029 with its repair).

## Faults found in the folder

The note to R026, S04, X04 and lecture_v3.md say that under the figures of page 57 only pq = qp needs induction, or that 1) and 2) are mere regrouping. That is wrong for 2) (K03-K05, page 59). The sentence in the account that the remark is no slip should be withdrawn.
