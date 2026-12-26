# Referee's report: sum and product of arbitrary normal sets (page 13)

**Verdict: stands.** Certainty 95.

## The statement

The page (r02–r03, r05–r06) says that M+N is the set of all pairs (pn+qm, mn) and M·N the set of the pairs (pq, mn), with (p,m) in M and (q,n) in N. Page 12 (r24–r27) defines M+N as the measure of β+γ, and M·N as the measure of the η that has measure N in the unit β. The item asks for this for arbitrary normal sets, equal pairs as one. `answer.md` proves exactly that, with the same four conditions and the same definitions. "Equal" is the page's own notion (page 12, r07). The answer says openly, and proves, that the rows taken letter by letter are false. With this one convention the statement is the page's.

## The steps

- **Classes instead of pairs.** Sound. Condition 3 must be read "for each pair of the set there is a greater one in it". Otherwise {p ≤ m} would be normal, against page 12, r18–r20.
- **Lemma A.** Sound. **Lemma B.** Sound: if r ≥ r₀, then tr ≥ r+d; if r < r₀, then tr₀ = r₀+d > r+d.
- **Sum 1, 2.** Sound. **Sum 3.** For r<z: zα+dα < β+γ and β ≤ rα+dα give (z−r)α < γ. For r ≥ z, z is in M by 4 and a small s does it. No case is missing.
- **Product 1.** "Similarly" is fair: only one factor has to be scaled for condition 4 (K04 has it in full). **Product 2, 3.** Sound: sβ ≤ s·trα = z′α < η.
- **Existence of β and η.** Taken from the theorem of page 12 (r18–r20), and said to be so. This is legitimate: the page has it as a theorem before the definitions.
- **Order, properties 1) to 5).** K08–K20, read line by line, all follow.
- **Literal sum.** Sound.
- **Literal product.** Argued by hand only. The case "1 in N only" is left out, but it mirrors the case written. The interval exists by condition 3: everything between u and u′ is in P and, being above a non-member, stays outside the set in question. For large b multiples of K!/b fall into it. With b prime, m=1 or n=1; then p<K divides K! and a≡1 mod K!, so p=1, a contradiction. Sound.

Two inexact sentences, neither used for the item:

1. "K03, K04, K08–K20 do not need it" is true of the existence theorem only. The second half of K11 (β<γ gives a *proper* part) does use 6a), Archimedes.
2. "By program, for arbitrary sets: K01–K21" is too much for K21, see below.

## The programs

All 26 lines pass. I read the checker in full: free letters, case distinction, induction, membership, and the arithmetic rule. I found no rule that lets a false step through. K01–K20 are derivations for arbitrary sets, not samples, as claimed.

Two checks test less than claimed:

- **K21** tests one identity in whole numbers; the passage to the normal set (conditions 3 and 4) is by hand. That argument is right.
- **K22** claims to compute the witnesses of K06, but if z is in M and s=z−r were not in N, the program would halve s until it fits. A failure of step 3 would be hidden there. My J02 tests that case without such a repair.

## My own checks (11, all pass)

J01–J09 use none of his code. They use eleven cuts of degree 1 to 3, rational and irrational, 121 pairs of sets. J01: lemmas A and B. J02, J03: step 3 of sum and product with the exact witnesses, both cases. J04: no pair of the given form lies outside the measure. J05: the missing pair of the literal product built by the recipe, in all four cases, and confirmed by factorising for all 121 pairs. J06: literal sum. J07: properties 3) and 5). J08: distributive law. J09: conditions 3 and 4 are needed. J10, J11 attack his checker: 289 random accepted arithmetic steps are true at all test points, and five false or unproved theorems are refused. No counterexample.
