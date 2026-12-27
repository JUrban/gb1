# Item (c) 9: carry out the proofs of R084 and R088

Outcome: R084 is proved by a derivation that a program checks step by step. R088 is proved: its two examples by a complete program decision, its general sentence by an induction by hand, for statements in which M occurs only after "belongs to". 17 of 17 checks pass (`checks/run_all.py`). No reading is at stake.

## R084 (page 40, r04-r07): the set of all ordinals

**To show:** there is no set O whose elements are exactly the ordinals. The page only mentions this and names no definition of ordinal; the one used here (von Neumann's) is a reader's choice. a is an ordinal if it is transitive, any two elements y, z satisfy y∈z, y=z or z∈y, and every non-empty subset S has a first element m (no d is in both m and S). Used besides: extensionality, pairs, triples, intersection, difference. No axiom of foundation.

- **L1.** If x∈a, a an ordinal, then not x∈x: otherwise {x} has no first element.
- **L2.** An element x of an ordinal a is an ordinal. x⊆a, so comparability and first elements pass to x. Transitivity, v∈u∈x: u and v are in a, so v∈x, v=x or x∈v. v=x gives the cycle x∈u∈x, and {x,u} has no first element. x∈v gives x∈v∈u∈x, and {x,u,v} has none. So v∈x.
- **L3.** If a⊆b and a≠b are ordinals, then a∈b. Let g be first in b\a. g⊆a: an element of g is in b and, by minimality, not in b\a. a⊆g: for z∈a compare z with g in b; z=g and g∈z both put g in a. So g=a.
- **L4.** Two ordinals a, b are comparable. k=a∩b is an ordinal. If k differs from a and from b, L3 gives k∈a and k∈b, so k∈k, against L1. So a⊆b or b⊆a, and L3 applies.
- **Theorem.** Suppose O exists. It is transitive (L2) and comparable (L4). Let S⊆O be non-empty, w∈S. If w∩S is empty, w is first in S. Otherwise the first element m of w∩S (in w) is first in S, since d∈m∩S would lie in w∩S. So O is an ordinal, hence O∈O, against L1. ∎

`checks/burali.py` accepts a step only if it follows, by propositional logic with equality, from earlier facts and the cited instances of axioms, definitions and lemmas; generalisation needs fresh constants. Without the assumption on O the theorem is rejected (K06).

This is the unrestricted notion "set of all ordinals" leading to a contradiction, as the page says. Status: **stated, proof supplied by a reader**.

## R088 (page 42, r08-r18): statements about sets as statements about predicates

Let H be: for all x, x∈M iff E(x).

**The two examples.** H gives a∈M iff E(a), and H gives: (all x: x∈M → E1(x)) iff (all x: E(x) → E1(x)). Both are monadic; all models are decided (K11, K12). Without H both fail (K13).

**The general sentence.** Claim: let φ be any formula in which M occurs only in atoms t∈M, and φ* the result of replacing each by E(t), bound variables of E renamed so that no variable of t is captured. Then H implies φ ↔ φ*.

Proof by induction on φ. Atom t∈M: the instance of H at t. Other atoms: unchanged. Negation and binary connectives: equivalent parts give equivalent wholes (K14). Quantifiers: H has no free variable, so H ⊨ A↔A* for all values of x gives H ⊨ ∀xA ↔ ∀xA*, and likewise for ∃. ∎

This also covers quantifiers over sets and predicates, provided M itself stays after ∈. K15 tests small first-order cases; it is not the proof.

The provisos are needed: without renaming, ∃y(y∈M) with E(t) = ∃y(t≠y) turns true into false (K16).

**What is not covered.** The page says "every statement about a set". For statements in which M is itself an element or an argument of something else (M∈N), the rows give no rule, and "can be interpreted as" is not defined, so this is neither proved nor refuted here. The rule cannot simply be extended by treating M as one more object: with E(x) = not x∈x, putting a=M gives M∈M iff not M∈M, and no such object exists (K17).

Status: **stated, proof supplied by a reader**, with the restriction above.

## Open

Only the reading of "every statement" beyond membership. It is a matter of what the sentence means, not of a calculation.
