# Item 12: deductive equality becomes equivalence (page 118, r15–r18; R270)

**Item.** Show: 𝔄 and 𝔅 are deductively equal (each derivable from the other) if and only if the equivalence of their closures is derivable, e.g. (X)(Y)(x)𝔄(X,Y,x) ~ (X)(Y)(Z)(x)(y)𝔅(X,Y,Z,x,y).

**Outcome.** Proved, both directions, by induction on the derivation. The page states it without proof. The induction is by hand; every calculation in it is checked, and it also runs as a program that turns derivations into derivations.

## The calculus

Page 064 and page 114, with free and bound formula variables:

* basic formulas: identical formulas; (x)A(x) → A(a); A(a) → (Ex)A(x); where used, a = a and a = b → (A(a) → A(b));
* the Schlußschema;
* substitution for free individual and formula variables;
* from 𝔘 → 𝔙(a) to 𝔘 → (x)𝔙(x), and from 𝔙(a) → 𝔘 to (Ex)𝔙(x) → 𝔘, where a is not in 𝔘; likewise (X), (EX) with A;
* page 114, conversely: from 𝔘 → (X)𝔙(X) to 𝔘 → 𝔙(A), and from (EX)𝔙(X) → 𝔘 to 𝔙(A) → 𝔘.

*Closed* means: without free variables of either kind. Proper names (0, Sq) may occur; no rule acts on them. cl𝔄 is 𝔄 with an all-sign for each free variable. The page names only 𝔘 → (X)𝔙(X) clearly; the (EX) rules are its "corresponding rule".

## Lemma

*If 𝔓 is closed and 𝔊 is derivable from 𝔓, then 𝔓 → 𝔊 is derivable without 𝔓.*

Let 𝔊₁, …, 𝔊ₙ be the derivation. By induction on i, 𝔓 → 𝔊ᵢ is derivable. Cases:

1. 𝔊ᵢ is a basic formula: 𝔊ᵢ → (𝔓 → 𝔊ᵢ), detach.
2. 𝔊ᵢ is 𝔓: 𝔓 → 𝔓 is identical.
3. Schlußschema, from 𝔘 and 𝔘 → 𝔊ᵢ: use (𝔓 → 𝔘) → ((𝔓 → (𝔘 → 𝔊ᵢ)) → (𝔓 → 𝔊ᵢ)).
4. Substitution in 𝔊ⱼ: make the same substitution in 𝔓 → 𝔊ⱼ. **𝔓 has no free variable, so it stays as it is**, and the result is 𝔓 → 𝔊ᵢ.
5. All-schema for a or A, from 𝔘 → 𝔙: from 𝔓 → (𝔘 → 𝔙) get 𝔓 & 𝔘 → 𝔙 (importation). The variable is not in 𝔘, **and not in 𝔓, because 𝔓 is closed**; so the schema applies. Then exportation.
6. Eins-schema for a or A, from 𝔙 → 𝔘: from 𝔓 → (𝔙 → 𝔘) get 𝔙 → (𝔓 → 𝔘) (exchange of the antecedents). The variable is not in 𝔘, by the condition on the given step, **and not in 𝔓, because 𝔓 is closed** (hypothesis of the lemma); so it is not in 𝔓 → 𝔘, and the schema applies. Then exchange back.
7. The converse rules of page 114: the same importation or exchange, then the rule. They have no condition on 𝔓.
8. Renaming of bound variables: rename in the part 𝔊 only. Should a bound variable of 𝔓 clash with one of the derivation, rename it in 𝔓 beforehand. ∎

## Theorem

(⇒) Let 𝔅 be derivable from 𝔄. From cl𝔄 one gets 𝔄 by dropping the all-signs: for x by (x)A(x) → A(a), for X by the converse rule with a derivable antecedent, which is then detached. Hence one gets 𝔅, and by binding cl𝔅. As cl𝔄 is closed, the lemma gives cl𝔄 → cl𝔅. In the same way cl𝔅 → cl𝔄; together the equivalence.

(⇐) Let cl𝔄 ~ cl𝔅 be derivable. From 𝔄 bind to cl𝔄, detach cl𝔅, drop to 𝔅; likewise back. ∎

## What the program confirms

* K01: the propositional formulas of cases 1–7.
* K02–K10: nine pairs, among them those of page 071 (A, ¬A), page 119 and page 118, r19. From the two derivations the program builds a derivation of the equivalence by the lemma; a checker accepts each step by the rules alone. It then goes back from the equivalence to both derivations.
* K11, K12: the results are r20 and, for a pair of the shape 𝔄(A,B,a), 𝔅(A,B,C,a,b), r18.2, as read.
* K13: in seven of the nine pairs the open formulas are not equivalent, so closing them is essential.
* K14: 400 random derivations from closed premises, using every rule, are lifted and re-checked.
* K15, K16: with an open premise cases 5 and 4 fail exactly at the bold places, and the conclusion is false (A(a) → (x)A(x); A → ¬A).
* K17: a pair that is not deductively equal has inequivalent closures.
* K18, K19: with an open premise case 6 too fails exactly at its bold place, and the conclusion is false (A(a) → ((Ex)¬A(x) → C); A → ((EX)¬X → C)).
* K20: case 6 on 900 triples 𝔓, 𝔙, 𝔘 with the variable not in 𝔘. In the 540 where it is not in 𝔓 either, the step goes through and never leads from a true formula to a false one (one and two things); in the 360 where it is in 𝔓, the schema is refused.

On my argument alone rest: that the cases are exhaustive, the induction itself, and case 8 (the program's formulas have nameless bound variables, so renaming does not arise there).

## A limit of the claim "entbehren" (r15)

"Derivable" must mean the same on both sides: derivable in the calculus *with* bound formula variables. If 𝔄 and 𝔅 are deductively equal on the first stage, the equivalence follows. The way back gives only derivability on the second stage. This can be more: let 𝔄 be the conjunction of Peano's axioms with the induction formula of page 117, r09 (sum and product as predicate symbols), and 𝔅 be 𝔄 & "arithmetic is consistent". By Gödel's theorem 𝔅 is not derivable from 𝔄 on the first stage (if arithmetic is consistent); on the second it is. This rests on known theorems, not on a calculation here. It touches the question of page 120, r04–r08.

## Reading

r17.1: the last letter is transcribed e; the ink shows a tall open loop like the b of Sq(a,b), page 117, r19. The proof is indifferent to it. I note it as a doubt.

## Open

Nothing in the item.
