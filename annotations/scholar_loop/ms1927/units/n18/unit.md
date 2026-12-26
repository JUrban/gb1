# Commentary on pages 91–94 (his 95–98)

"Text" = said in the manuscript as confirmed in the ink; "reconstructed" = mine.

## I. Removal of the quantifiers (pages 91–92)
**Setting (text).** A proof of a numerical formula in number theory is to be turned into a figure of right numerical formulas. Pages 87–90 did this for free variables, δ, recursion and induction. Now quantifiers are added.

**Derivation.**
1. Resolve the proof into a tree from the end formula (91 r11–r12).
2. Remove free variables going up. The way is blocked at 𝔄→𝔅a ⊢ 𝔄→(a)𝔅a and 𝔅a→𝔄 ⊢ (Ea)𝔅a→𝔄 (r13–r17).
3. Take the lowest such places; the part below ("end piece") is free of free variables (r18–r19).
4. Before the third step, i.e. the reduction to numerals, list the functionals 𝔟₁,…,𝔟ₖ of the axiom instances (a)𝔎a→𝔎𝔟, 𝔎𝔟→(Ea)𝔎a in the end piece (r20–r24).
5. Replace (a)𝔎a by 𝔎𝔟₁&…&𝔎𝔟ₖ and (Ea)𝔎a by 𝔎𝔟₁∨…∨𝔎𝔟ₖ. The axiom instances become propositional identities (r25–r27).
6. Reduce 𝔟₁,…,𝔟ₖ to numerals 𝔷₁,…,𝔷ₖ (r27, 92 r04–r05).
7. The blocked inference must now yield 𝔄→𝔅𝔷₁&…&𝔅𝔷ₖ. Replace its premise by the k formulas 𝔄→𝔅𝔷_i and join them by (A→B)→((A→C)→(A→B&C)) (92 r01–r12). Dually with ∨ (r14–r15).
8. Go back from these formulas to the next obstacle, and so on. The maximal unreduced thread length falls by at least 1 (r13, r16–r17).
9. With induction the obstacle is either kind. Order in each round: remove free variables, replace quantifiers, reduce functionals, remove the obstacles (r19–r25).

**Where the proof is incomplete (reconstructed; the text does not mention it).**
In 5 the conjunction runs over the functionals of the *end piece* only. The formulas 𝔄→𝔅𝔷_i carried upwards contain these finite combinations where the upper part of the proof has (x) or (Ex). If an axiom instance (x)𝔎x→𝔎𝔠 higher up has a 𝔠 that is not among 𝔟₁,…,𝔟ₖ, its translation 𝔎𝔟₁&…&𝔎𝔟ₖ→𝔎𝔠 is no longer an identity. Enlarging the list changes the lower part, whose lists in turn give new copies above. The thread-length argument does not control this. Some such gap must exist: applied with induction for arbitrary formulas, a complete proof of this kind would be a finite consistency proof of full arithmetic, against Gödel's second theorem (1931). The method is sound where the upper part brings no new functional into a quantifier already expanded.
k=0 (no axiom instance) is not mentioned; one takes any numeral.

## II. The ε under the condition Sol (page 93)
**Rule (text, r02–r06).** If 𝔖𝔬𝔩 𝔄 is proved, i.e. (Ea)𝔄a and 𝔄b&𝔄c→b=c, then ε_a𝔄a is a term and 𝔄ε_a𝔄a an initial formula. This is a description operator ("that which"), not the choice operator of page 81.
**Order (r07–r08).** The proof of 𝔖𝔬𝔩 𝔄 may use only ε already justified. This makes "the last introduced ε" meaningful in the elimination.
**Nesting (r09–r16).** For ε_a𝔄(a, ε_b𝔅(a,b)) one needs 𝔖𝔬𝔩_b𝔅(a,b), then 𝔖𝔬𝔩_a𝔄(a, ε_b𝔅(a,b)), not 𝔖𝔬𝔩_a𝔄(a,c) in general.
**Example (r17–r19).** Least divisor ≠1 of a, and least common divisor ≠1 of a and c. The latter fails for coprime numbers, so ε with free c is not allowed. If c is itself the least divisor ≠1 of a, a common divisor exists and the term is allowed (reconstructed reason). Notation is loose: a is bound by ε_a and at the same time the given number; and 1 has no divisor ≠1.

## III. Elimination, case of an ε(𝔄) without free variables (93 r21 – 94, ending on 95)
Let [𝔅] := (Ea)(𝔄a & 𝔅a). Every formula 𝔅ε of the proof is replaced by [𝔅].
1. Initial formula 𝔄ε: [𝔄] follows from (Ea)𝔄a (94 r06).
2. Axiom instance 𝔅ε: 𝔅a is an instance as well (r07); 𝔅a→(𝔄a→𝔄a&𝔅a) (r09); 𝔄a→𝔄a&𝔅a (r11); (Ea)𝔄a→[𝔅] (r12–r13); 𝔖𝔬𝔩 𝔄→[𝔅] (r14).
3. Transfer lemma, from uniqueness: 𝔄b&𝔄c→(Ab→Ac) (r18–r19); 𝔄b&Ab→(𝔄c→Ac) (r21); (Eb)(𝔄b&Ab)→(𝔄c→Ac) (r22); …→(𝔄c&Bc→Ac&Bc) (r23); …→(𝔄c&Bc→𝔄c&Ac&Bc) (r24).
4. Modus ponens: given [𝔖] and [𝔖→𝔗], put A:=𝔖, B:=𝔖→𝔗 in 3 (r26); then 𝔄c&(𝔖c→𝔗c)→𝔄c&𝔗c, and [𝔗] (page 95).
5. Page 95: ε in only one of 𝔖, 𝔗; induction; quantifier rules. Page 96: ε with parameters.
6. A numerical end formula contains no ε, so (Ea)(𝔄a&𝔗) gives 𝔗 (page 95, for 𝔗 without ε). Repeating this for the ε in reverse order of introduction removes all.
This part is correct. Uniqueness is used exactly in 3: without it the witnesses of [𝔖] and [𝔖→𝔗] could differ. Hence the restriction to Sol, and the different method for the choice function on page 99.

## Depends on / used by
Uses: rules pages 76–78, Sol pages 79–80, three steps pages 87–88, induction pages 89–90. Used: pages 95–96 (rest of the elimination), page 97 (κ introduced as an ε under Sol).

## Identification
Part III is in substance the ι-elimination of Hilbert–Bernays, Grundlagen I, 1934 (from memory). Part I belongs to the attempts of the 1920s to extend the numerical reduction to quantifiers. Both are my identification; no change rests on it.

## Slips of the writer
92 r13: index n for k, and missing "haben"; 92 r23: "zeichen" for "seinszeichen"; 93 r09: a doubled "für" (or a separating stroke); 93 r18: variable a used twice.

## Open
91 r01.2 (cancelled passage), 91 r18.13, 92 r19.1 (marginal note), 92 r20.8, 93 r19.5, 93 r21.14 (aus-schaffen or ausschalten; not entfernen). None affects the mathematics. More cuttings of the verbs with -schaffen, of überlegen/übersehen and of hier from this manuscript would settle most.
