# Page 31, r13–r16 (R080): the sharp cycle theorem

**Item.** Prove the corrected form of the page's claim about different axiom systems and cycles for every finite number of elements.

**Outcome.** Proved by hand for all finite systems; confirmed by complete listing up to 5 elements. The page's own sentence still fails as written.

## Statement

Sentences are pairs a→b; the only rule is a→b, b→c / a→c (r05–r07). R is a closed system (r08–r10), finite. An *axiom system* of R is a subset S from which all of R is derivable; it is *independent* if no sentence of S is derivable from the others.

**Theorem.** R has more than one independent axiom system if and only if

* (i) R contains a cycle of three or more different elements, or
* (ii) R contains a→b and b→a, a ≠ b, and a sentence joining a or b to a further element.

"Independent" is not on the page but is needed (K13).

## Proof

**0. Preliminaries.** a→b is derivable from S exactly if a path in S leads from a to b (induction; K01).

Let [a] be the class of a: a itself and all b with a→b and b→a in R. A cycle lies in one class, and a class of m ≥ 2 elements contains a cycle through all m. So (i) says that some class has at least 3 elements. If (i) fails, the further element in (ii) lies outside the class {a,b}.

(P) A path that leaves a class never returns; otherwise the outside element would belong to it.

As R is finite, every axiom system can be thinned to an independent one.

**1. If (i) or (ii) holds, there are two.**

*Case (i).* Let C = {c₁,…,c_m} be a class, m ≥ 3, H the cycle c₁→c₂→…→c_m→c₁, H′ its reversal. Replace all sentences of R inside C by H. This generates R; thin it to T. By (P), paths between elements of C use only H. Each c_i→c_{i+1} (with c_{m+1} = c₁) belongs to R, and T generates R; so by 0 a path in T leads from c_i to c_{i+1}, and all its sentences are in H. Only one sentence of H starts at c_i, namely c_i→c_{i+1}; so the path begins with it, and it is in T. Conversely, thinning adds nothing, so T has no sentence inside C that is not in H. So the sentences of T inside C are exactly H. H′ gives T′ likewise. As m ≥ 3, H ≠ H′, so T ≠ T′.

*Case (ii), without (i).* Let {a,b} be a class, c outside, and a→c or b→c in R; then both are. Drop from R every b→d with d outside. Each is recovered from b→a, a→d; thin the rest to T. T has no sentence from b to the outside, but has one from a to the outside, since a path from a to c must leave the class. Exchanging a and b gives T′ ≠ T. If the link runs from c into the class, reverse all arrows.

**2. If neither holds, there is exactly one.** Every class has one or two elements, and a two-element class has no link to the outside. Let M consist of these members of R:

* (α) a→b and b→a, for each two-element class {a,b};
* (β) a→a, where a is alone in its class;
* (γ) x→y, x ≠ y, both alone in their classes, with nothing between: no z other than x, y has x→z and z→y in R.

*Every axiom system S contains M.*

* (α) A path from a to b stays in {a,b}, so it contains a→b.
* (β) A path from a to a stays in [a] = {a}, so it consists of a→a.
* (γ) Take a path in S from x to y without steps z→z. Its first step is x→z, z ≠ x. If z ≠ y, z would lie between. So x→y is in S.

*M generates R.* In a two-element class, a→a and b→b follow from (α). For x→y with x ≠ y alone in their classes, use induction on the number of elements between. If it is 0, use (γ). Otherwise let z be between; having links, z is alone in its class. If w is between x and z, then w→z→y gives w→y, and w ≠ y, since otherwise y and z would share a class. So w is between x and y. But z itself is not, so fewer elements lie between x and z; likewise between z and y. By induction M yields x→z and z→y, hence x→y.

*Conclusion.* Every axiom system contains M, so no proper subset of M generates R, and M is independent. An independent S contains M, and any further member would be derivable from M. So S = M. ∎

If a→a is not counted as a sentence, delete (β).

## Checks

* Theorem, all independent axiom systems listed: 3994 closed systems on 4 elements, a→a counted (K04); 6942 on 5, a→a not counted (K07).
* T, T′ and M constructed: same systems (K05, K06, K08); 3000 random ones on up to 9 elements (K09, sample).
* T inside C is exactly H (part 1, case (i)): every axiom system on 4 elements whose sentences inside C all belong to H contains all of H (K15); random thinnings with classes of 4 to 7 elements (K16, sample). That no member comes by one use of the rule from two others would not be enough (K14).

The general steps rest on the argument above.

## The page's sentence

r13–r15 are clear; no reading is at stake. No bound on n saves the sentence:

* n = 2 allowed: "hinreichend" fails for a→b, b→a alone (K10); "notwendig" is true (part 2, K12).
* n ≥ 3 demanded: "hinreichend" is true (part 1); "notwendig" fails for the closure of a→b, b→a, a→c (K11).

R080 keeps `fails as written`. Its note should say: sharp form proved by a reader.

**Open:** only whether Bernays meant independent systems.
