# Proofs of pages 11 to 13

Magnitudes: α, β, γ, η. Whole numbers from 1: p, q, k, m, n. Reals: M, N, X, E (normal sets). "Supplied" marks what the page does not say.

## A. Multiples and parts (page 11)

**Statement.** 1) pα+qα=(p+q)α. 2) p(α+β)=pα+pβ. 3) p(qα)=(pq)α=q(pα). 4) p(α/n)=(pα)/n. 5) α/n+β/n=(α+β)/n. 6) α/(mn)=(α/m)/n. 7), 8) p·α/m =, < q·α/n iff np =, < mq.

1. 1), 2), 3) by the naive number concept or by induction; r16, r14, r17, r19; L01–L04.
2. 4): n·(p·α/n) = p·(n·α/n) = pα by 3) and the bracket; the n-th part is unique; r18; L05–L07.
3. 5) from 2), 6) from 3), each by uniqueness of the part (supplied); r20, r21; L10, L11.
4. 7), 8): mn-fold of both sides (supplied); r22–r25; L12, L13.
5. One half is enough: trichotomy (supplied); r26; L14. 7) and 8) have to be taken together; the half of 7) alone does not give its converse.

Uniqueness of the part, and that multiples keep the order, need no new induction: if β=α+ξ, then nβ=nα+nξ by 2). So 4)–8) rest on 1)–3) without induction (argued by hand, not by program).

**Verdict: complete as read**, except the remark on induction (r19). Taken strictly it *fails*: with multiples defined by recursion, 1) and 2) can be false where the recursion equations hold (L08). Granting 1) and 2) as regrouping, it is right that 3) still needs induction (L09). The ink has "dritte".

*Against the lecture account* (`lecture/lecture.md`, "no slip": the third is the only law with pq=qp). In the structure of L09 multiplication of numbers is commutative and 3) is still false. Already p(qα)=(pq)α needs induction. The distinction holds only if 1) and 2) are granted.

## B. Order of pairs and the axiom 6**) (page 12 with its insertions)

1. (p,m) =, <, > (q,n) by pn against qm; r07–r08; L15 (from 7), 8)).
2. Each pair gives one magnitude, but not each magnitude has a pair (√2); insertions of pages 11 and 15; L17, L18.
3. 6**) is an axiom; the rationals violate it, and all three cases are needed; L19.
4. Classes without last element make the division unique (L20). Their pairs have properties 1–4 (L21).

The struck beginning of the page (r01–r03) is true as far as tested (L16).

**Verdict: complete as read.**

## C. Magnitudes and normal sets (page 12, r11–r23, r28)

**Statement.** Given α, the map β ↦ {(p,m): p·α/m<β} is one-to-one from the magnitudes onto the normal sets.

1. The set is normal; r15–r16; L23. Conditions 1 and 2 need 6a), condition 3 a commensurable magnitude between two given ones (both supplied).
2. Different magnitudes, different sets; r16–r17; L24.
3. A normal set has a least strict bound β; r18–r20; L25, L26. By 6**) some β generates the cut. It is not in the first class, by 3. A smaller bound γ would leave a commensurable magnitude between γ and β in neither class (supplied).
4. Hence one-to-one; r21–r23; L27. The set of the pair α, β is the ratio β:α; r28; L28.

**Verdict: complete as read, with a gap at steps 1 and 3**: 6a) is used and only 6**) is named. With infinitely small magnitudes 6**) can hold while no least bound exists (L26).

## D. Sum and product (page 12, r24–r27; page 13, r01–r06)

1. M+N is the measure of β+γ; r24–r25; L29.
2. M·N is the measure in the unit α of the η with measure N in the unit β; r26–r27; L30.
3. M+N = {(pn+qm, mn)}, M·N = {(pq, mn)}; r02–r06. **Literally false** (L32, L35): for M=N=3/5 the pair (1,1) is missing from the sum and (1,3) from the product, and every one of the 81 sample pairs fails. True if equal pairs count as one (L33, L36). A normal set contains with a pair all equal ones (L22), so the literal set is never normal in the sample.
4. Independence of the units: step 3 mentions pairs only; r01; L31.
5. M<N as proper inclusion; r03–r04; L34.

**Verdict: gap at step 3.** The words "up to equal pairs" are missing on the paper; the formulas are clear in the ink. The remark on this in the lecture account is confirmed.

## E. Examples (page 13, r07–r11)

One, two, (m/n), √2 as sets of pairs: L37–L39, L41. (m/n)<M iff (m,n)∈M: L40; the direction from right to left needs that M has no greatest pair (supplied).

**Verdict: complete as read.**

## F. Properties of the positive reals (page 13, r12–r28)

1. 1) the laws; r14–r15; L42. Distributivity again only up to equal pairs.
2. 2) M+N≠M; r16; L43.
3. 3) solvability; r17–r19; L44. Not both: M+(X+Y)=M would contradict 2); r20; L45. This order is the inclusion of D5; L46.
4. 4) unit, 5) inverse; r22–r25; L47, L48. Uniqueness: X=X(MY)=(XM)Y=Y (supplied; laws 1) and 4) suffice); L49.
5. E=(1), (n)+E=(n′); r26; L50, L51.
6. (n)·M=(1) gives M=(1/n); (1/n)·(k)=(k/n); (k′/n)=(k/n)+(1/n); (n)·(k/n)=(k); r27–r28; L52–L55.

**Verdict: complete with the convention of D3 and the bracket of L60.** The page states 1), 2), 4) and the solvability in 3) and 5) without proof; they were tested on 9 rational and quadratic values, not proved in general by the program.
