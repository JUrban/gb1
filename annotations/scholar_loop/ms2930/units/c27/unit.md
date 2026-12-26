# Commentary on pages 110, 111, 112 and 114

## What these pages do

Pages 110 to 112 finish the axiom system announced on p. 108, a set theory formulated entirely in the first-order predicate calculus. The means is a second sort of object: beside sets (A-things) and pairs (B-things) there are classes (Γ-things, here called "Mengen"), with their own membership relation η. Properties, which on p. 103 were expressed by a predicate variable, become objects, and a finite list of construction axioms takes the place of the variable. Page 114 begins the opposite course: predicate variables are kept and may be bound.

## Group III: construction of classes (p. 109 r. 9-10, p. 110)

| No. | Axiom | Rows |
|---|---|---|
| 1 | {a} for every set a | p. 109 |
| 2 | union, intersection, remainder of a subclass | 110 r03-04 |
| 3 | {(x,x)}, x a set or a pair | r05-06 |
| 4 | {(x,y) : x ε y} | r07 |
| 5 | domain and converse of a class of pairs | r08-10 |
| 6 | product m × n | r10-11 |
| 7 | from {((x,y),z)} the classes of (x,z) and of (y,z) | r12-13 |
| 8 | restriction of {((x,y),z)} by (x,z) ∈ m or by (y,z) ∈ m | r14-16 |
| 9 | a class with exactly one pair (x,y), y ε x, for each set x ≠ 0 (choice) | r18-19 |

A struck axiom (r02) reads in full "es gibt die Menge aller A Dinge". It is dispensable: this class is the domain of 4), since every set x is an element of (x). (Reconstruction.)

### Simplifications (p. 112 r06-10); claimed in the text, derivations mine

Let V be the domain of 3), the class of all sets and pairs.

1. Union: m ∪ n = V − ((V − m) ∩ (V − n)). (r06-07; the text names only the means, intersection and remainder)
2. Range: domain of the converse. (r08)
3. Axioms 7) and 8) may be replaced by the one operation α: {((x,y),z)} ↦ {(x,(y,z))}. (r09-10)
   1. α followed by converse is the rotation ρ: ((x,y),z) ↦ ((y,z),x).
   2. domain of ρ(R) = class of (y,z); converse of the domain of ρρ(R) = class of (x,z). This is 7).
   3. ρρ(m × V) = {((x,y),z) : (y,z) ∈ m}; ρ(m˘ × V) = {((x,y),z) : (x,z) ∈ m}. Intersected with R this is 8).

The list that remains is {a}, intersection, complement, diagonal, ε, product, domain, converse, re-bracketing. As far as I remember, this is the list of group III of the 1937 paper, up to the direction of re-bracketing (immaterial, p. 112 S6) and the relative instead of absolute complement. There it serves to prove the class theorem: every condition without quantifiers over classes determines a class. That theorem is not stated on these pages, though it is the point of the axioms.

## Group IV: sets and classes (p. 111)

A set a and a class m "belong together" if (x)(x η m ~ x ε a); this is defined, not primitive.

* IV 1, separation: Γ(m) & (Ex)[A(x) & (y)(y η m → y ε x)] → (Ex)[A(x) & (y)(y η m ~ y ε x)].
* IV 2, replacement: if a class of pairs is single-valued and its domain belongs to a set, so does its range.

Taken literally IV 2 clashes with the division of things: with second members that are pairs it would yield a set having a pair as element, although a ε b implies that a and b are sets (p. 108). Example: {0} × ({0} × {0}). The clause "second members are sets" is missing, and the ink does not have it. Supplement 1) removes the difficulty.

## Supplements (p. 111 r18 to p. 112 r05)

1. Pairs as sets: (x,y) := {{x},{0,{y}}}. Proof that it works (mine): one member has one element, the other two; from the first one reads off x, from the second y.
2. Identity defined by a = b ~ A(a) & A(b) & (x)(x ε a ~ x ε b). Then only a = b & a ε c → b ε c and a = b & a η c → b η c need be demanded. (Text; that the rest follows is an easy check.)

## Foundation and ordinals (p. 112 r12-20)

* "Axiom of von Neumann", as a possible addition: every non-empty set has an element disjoint from it.
* Definition without it: a is an ordinal if its elements are exactly its transitive proper subsets.
* Definition with it: a is an ordinal if a and all its elements are transitive.

No proof is given that either describes the usual ordinals. Both are correct; proofs are in page112/argument.md, S9 and S10. In short: (S9) the set W of true ordinals in a is itself an ordinal and transitive, so either W = a or W ε W; (S10) a minimal incomparable pair of elements would have the same elements.

## Bound formula variables (p. 114)

The axiom (x)A(x) → A(a) has no counterpart, since a formula variable may not stand as argument of a formula variable. Its place is taken by a rule usable in both directions:

    𝔄 → 𝔅(A)   if and only if derivable   𝔄 → (X)𝔅(X)

(downwards only if A occurs nowhere but at the argument place), and correspondingly for (EX). Rows r07-r11. From these:

1. (X)𝔄(X) → (X)𝔄(X), identical formula (r13)
2. (X)𝔄(X) → 𝔄(A), converse rule (r14)
3. (EX)𝔄(X) → (EX)𝔄(X) (r15)
4. 𝔄(A) → (EX)𝔄(X), converse rule for (EX) (r16)

The reflexive implication thus does the work of the axiom. The dual rule itself is only mentioned; I supply it. The formulas are used on pp. 115 to 119 (for instance p. 119: (X)X → A).

## What depends on what

From before: ε and its typing, 0, (a), a + (b) (pp. 108-109), pairs (p. 109), separation and replacement with a variable (pp. 103, 108), quantifier rules (p. 63). Later: p. 108 itself points forward to "Verbesserung auf S. 111", evidently the replacement axiom or the supplements; p. 115 derives the quantifier rules from p. 114; p. 125 lists second number class and well-ordering among topics.

## Readings that matter

* 114 r07: the premise of the rule, "haben wir eine Formel 𝔄 → 𝔅(A)", untranscribed so far, is fully legible.
* 112 r18: "zu Elementen hat", not "zu enthalten hat".
* 112 r01 "dann nur noch"; r19 "des vorher (or vorhin) genannten Axioms von Neumann"; r20 "so wie auch jedes ihrer Elemente"; r15 "Definition der Ordnungszahlen".
* 110 r02: the struck axiom, now readable.

## Open

* vorher or vorhin (112 r19): a cutting of each word would settle it.
* 111 r14 "ebenfalls" and 112 r09 "braucht" fit the sense but have no matching cutting.
* Whether the omission in IV 2 was noticed in the lecture cannot be seen here.
* Statements about Bernays 1937, von Neumann and Hilbert-Ackermann are from memory and should be checked against the prints.
