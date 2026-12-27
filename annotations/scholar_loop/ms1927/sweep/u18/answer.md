# Item 18: R184, R186, R187 (page 113; R187 also page 093)

**The item:** prove, refute, or classify as convention the characterisation of identity, the remark on relations of agreement, and the restricted epsilon.

**Outcome.** R184 is proved. R186 is proved (induction argued here, instances checked), under the condition stated below. R187 is a rule of introduction: nothing to prove. I met no reason to doubt the reading of the rows concerned; no reading is at stake.

## R184 (page 113, r03-r06)

To show: (i) a = a and a = b → (Aa → Ab), for every predicate A, hold of identity; (ii) they hold of no other relation.

(i) is immediate: if a and b are the same thing, whatever holds of a holds of b.

(ii) Let E satisfy both.
1. E(a,b). Take Ax as x = a. Then Aa holds, so Ab holds: b = a.
2. If a = b then E(a,b), by E(a,a).

So E is identity, in every domain, finite or infinite.

In the calculus: let = and ~ both satisfy the two axioms.
1. a = b → (a ~ a → a ~ b): second axiom for =, with Ax as a ~ x.
2. a ~ a: first axiom for ~.
3. a = b → a ~ b: from 1, 2.
The converse is the same with the signs exchanged (K01, K02). All relations on 1 to 4 things agree (K03).

Both axioms are needed: the second alone holds of every part of identity, the empty relation included (K04). "Every A" is needed: with only the empty and the universal predicate, the relation joining any two of two things passes (K05).

## R186 (page 113, r15-r18)

Claim: let E be reflexive, symmetric and transitive, and the only basic relation; no operation signs. Then E(a,b) → (F(a) → F(b)) for every formula F built from E (and propositional letters) with the connectives and quantifiers, bound letters chosen apart from a, b.

Proof by induction on F, of the stronger E(a,b) → (F(a) ↔ F(b)).
- x not in F: F(a) and F(b) are the same formula.
- E(x,x): both sides hold by reflexivity.
- E(x,t), t not x: from E(a,b), symmetry gives E(b,a); transitivity takes E(a,t) to E(b,t) and back.
- E(s,x), s not x: likewise, from E(s,a) to E(s,b) and back.
- not, and, or, →, ↔: propositional logic from the hypothesis for the parts.
- (y)G: (y)G(a) → G(a); with the hypothesis, E(a,b) & (y)G(a) → G(b). y is not free in the antecedent, so the rule for all gives E(a,b) & (y)G(a) → (y)G(b). Same with a, b exchanged.
- (Ey)G: G(b) → (Ey)G(b); with the hypothesis, G(a) → (E(a,b) → (Ey)G(b)). The rule for there-is gives (Ey)G(a) → (E(a,b) → (Ey)G(b)). Same with a, b exchanged.

The induction rests on this argument. A program builds the derivation for a given F and checks each line by substitution into the three laws, propositional consequence, and the two axioms and two rules for the quantifiers: all 38710 formulas with up to 2 operators over the letters x, y, c and one propositional letter (K06), and 1500 random ones of depth up to 5 (K07). Without symmetry the checker rejects (K08).

"Only": with a further predicate P the guarantee is lost. Two things, E holding between all, P of the first only: the three laws hold, P(a) → P(b) fails (K09). This does not say that every statement containing P fails to be replaceable.

**Condition.** An operation sign, even with no further relation, also breaks replaceability: E(a,b) without E(a′,b′) (K10; page 114 makes this point for the successor, L27 of n22). So "no other basic relation" must cover operations, for instance by counting an operation as a relation. I do not count this as a fault on the page.

## R187 (page 113, r20-r23; page 093, r02-r06)

"Sol(A) being proved, ε_a Aa is introduced and A(ε_a Aa) holds for it" lays down when a new term may be formed and which starting formula goes with it. It is a rule of the calculus: **nothing to prove**.

The premise is what makes the rule harmless as a description: under Sol(A) exactly one value satisfies A (K11, domains 1 to 6); with A empty none does, with two things in A the value is not determined (K12). Eliminability of the sign, or consistency of the enlarged calculus, is a further claim that this line does not make and that I did not treat.

## Table of results

- R184: stated, tested only → **stated, proof supplied by a reader**.
- R186: stated, tested only → **stated, proof supplied by a reader**.
- R187: no change; the table has no status for a rule.

## Open

Nothing in the three lines, within the limits above.
