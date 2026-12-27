# Referee report on R026 and R030

**Verdict: does not stand** (R026, "fails as written"). The part on R030 stands.

## The statement

Page 11, r19 (photograph seen; the ordinal is underlined): either the naive concept of number or proof by induction, the latter needed only for the third equation. The answer proves a nearby thing: all three laws can fail if multiples are given by recursion equations alone. That is already in the table (note to R026, S04). For the naive reading, which the sentence itself names, the refutation is not proved. So: the page's statement in part.

## Sense A (recursion)

The model is correct (recursion equations checked by hand; K02 is right). But its z is neither 1 nor a successor, which breaks number axiom 2) of page 5. The answer admits this and points to L08 without running it. I closed the hole: numbers n and z+k (k any integer), magnitudes the positive polynomials in an infinitely large T, (z+k)α = Tα²+kα. Number axioms 1)-3), all recursions and magnitude axioms 1)-5) hold, and 1), 2), 3) all fail (J01, J02).

"The magnitudes are the intended ones" cannot be kept together with axiom 2). Let S contain 1 and be closed under successor, with non-empty complement C. Every q in C has its predecessor in C. By the cut axiom the set of all qα, q in C, has a greatest lower bound b ≥ 0. Take q in C with qα < b+α; its predecessor gives qα-α < b, a contradiction. So with the cut axiom induction is derivable, and "each needs induction" holds only if that axiom is left out.

## Sense B (repetition)

1. **p(qα) = (pq)α is called pure regrouping: the wrong half.** By pages 6 and 57, and by the answer's own `mul`, p·q is p written q times. p(qα) consists of p groups of q, which is q·p. So q(pα) = (pq)α is direct, and p(qα) = (pq)α needs pq = qp (J04). Mendable; the summary ("one of the two equalities") survives.
2. **"A proof for all p is an induction" does not follow from the count of exchanges.** The count is right (K04, K05; J06: p-1). It shows only that no fixed number serves all p. The same measure hits law 1), which the answer calls direct: with a two-place sum it takes q-1 uses of associativity (J05). Why may associativity be used without counting, and commutativity, from the same axiom 2) of page 9, not?
3. **"Page 59 says this itself" is the decisive error.** Page 59 says that (a+b)c = ac+bc follows from the commutative law of addition and the definition of the product; it names no further induction. Only for ab = ba does it call on the inductive procedure again. For numerals commutativity had to be proved by induction; for magnitudes it is an axiom. Carried over, page 59 gives: 1) direct, 2) from axiom and definition, 3) by induction. That is the remark of r19.
4. **"No stated standard grants the first and withholds the second."** Page 59 is one. Ledger line L09, not mentioned, gives a formal separation; so does my structure J07: 1), 2) and the recursions hold, 3) fails.

The answer concedes that the naive reading is undecided, yet enters "fails as written" and wants the account's sentence withdrawn. Neither is justified, and I cannot mend it. The old entry (holds for repetition, fails for recursion alone) should stay, with one correction: 2) uses commutativity and is not mere regrouping.

## R030

A definition; correct. Existence and uniqueness follow from R029 (with its repair) and magnitude axiom 1). J09 agrees on 25 pairs of measures and 3 units.

## The programs

All five pass. K01, K02, K04, K05 test what they say. K03 tests less than claimed: it multiplies ordinary integers, so it cannot see which half of 3) is direct. The `lines.tsv` the item asks for is missing.

## My program

Nine checks, nine pass. J08: for ordinary p, q ≤ 5 the three laws hold in all 70 commutative associative tables on at most 3 elements. J03 only illustrates the hand argument. Page 59 I had only as read text.
