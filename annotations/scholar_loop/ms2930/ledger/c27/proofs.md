# Proofs of pages 110, 111, 112, 114

"Page" marks what the text asserts, "mine" what I supply. Finite computations are evidence; where a general proof is short, it is given.

## 1. Class axioms III 2)–9) (p. 110)

Axioms, not theorems. V is the class of all sets and pairs.

1. r02 (struck): the class of all sets. Mine: for each set x, x ε {x}, so it is the domain of the class of 4). [L01]
2. r03–r11: Boolean operations, diagonal, ε, domain and converse, product. [L02]
3. r12–r13: the two projections of a triple class that 5) does not give directly. [L03]
4. r14–r16: the two restrictions of a triple class. [L02, used in L20]
5. r18–r19: choice; 0 must be excluded. [L04]

Verdict: nothing is proved on the page; no axiom is contradicted by a computation.

## 2. Separation (p. 111 r03–r10)

Γ(m) & ∃x(A(x) & ∀y(y η m → y ε x)) → ∃x(A(x) & ∀y(y η m ↔ y ε x)).

1. The words r03–r05 and the formula r09–r10 agree. [L07]
2. It is true for the hereditarily finite sets, is not a theorem of logic, and needs its premise. [L06]
3. The inserted A(x) & in r10 matters only for an empty class. [L08]

Verdict: complete as read.

## 3. Replacement (p. 111 r11–r16)

If R is a single-valued class of pairs and dom R has the same elements as a set, so has the range of R.

1. Literally, with pairs as things of their own kind, it fails: for R = {(0,(0,0))}, b would have the pair (0,0) as element, against a ε b → A(a) & A(b) (p. 108). [L10]
2. With second members restricted to sets it holds; the ink has no such clause. [L10]
3. With supplement 1) it holds as worded. [L11]
4. The condition "each only in one pair" is needed. [L11]

Verdict: fails as worded within the three-sorted system; holds after supplement 1). `lecture/lecture.md` states the axiom without the restriction, but lists the omission in its table of slips; the calculation agrees with that table.

## 4. Pairs as sets (p. 111 r18–r20)

(x,y) := {{x},{0,{y}}}. Page: definition only. Mine: it determines x and y. As {y} ≠ 0, {0,{y}} has two elements and {x} has one. Equal pairs therefore have the same one-element member, giving x, and the same two-element member, giving {y} and y. [L12]

Verdict: complete as read, with this proof added.

## 5. Identity defined (p. 111 r21–r22, p. 112 r01–r05)

a = b :↔ A(a) & A(b) & ∀x(x ε a ↔ x ε b). Only (i) a = b & a ε c → b ε c and (ii) a = b & a η c → b η c remain to be demanded.

1. Reflexivity on sets, symmetry, transitivity and replacement on the right of ε follow by logic. [L13]
2. (i) and (ii) do not follow, and (ii) does not follow from (i). [L14, L15]
3. Struck r02 is equivalent to (i). [L17]
4. The other equivalence of p. 108, a = b ↔ ∀x(a ε x ↔ b ε x) for sets, follows. Mine: → by (i) and symmetry; ← take x = {a}: a ε {a}, so b ε {a}, so b = a. [L16]
5. Replacement on the right of η is not needed: x η c implies Γ(c), while = holds only between sets. (Mine; uses that the kinds of things are separate.)

Verdict: complete as read, the pairs having been eliminated first. For a pair taken as its own kind of thing, a = a would fail. [L13]

## 6. Simplifications (p. 112 r06–r10)

1. Union (r06–r07): m ∪ n = V − ((V − m) ∩ (V − n)), by de Morgan. V is the domain of the class of 3). From m and n alone, intersection and remainder do not reach the union. [L18]
2. Range (r08): the domain of the converse. [L19]
3. 7) and 8) (r09–r10): let ρ be re-bracketing followed by converse, ((x,y),z) ↦ ((y,z),x). [L20]
   * (y,z) of 7): dom ρ(R).
   * (x,z) of 7): converse of dom ρρ(R).
   * second part of 8): R ∩ ρρ(m × V), since ((y,z),x) ↦ ((z,x),y) ↦ ((x,y),z).
   * first part of 8): R ∩ ρ(m˘ × V), since ((z,x),y) ↦ ((x,y),z).

   Each identity is a statement about a single triple, so it does not depend on the size of the domain.

Verdict: the page asserts these without proof; each is right, and complete with the steps above.

## 7. Foundation and ordinals (p. 112 r12–r20)

1. Every non-empty set has an element disjoint from it: true for all sets of rank up to 4. [L21]
2. Definition 1: b ε a ↔ b is a transitive proper subset of a. It gives exactly 0, 1, 2, 3, 4 among those sets. "echte" is needed. [L22]
3. Definition 1 needs no foundation: no exception in any extensional membership relation on up to 4 things. [L23] General proof: such an a is transitive, its elements being subsets. The set W of its elements that are true ordinals is an ordinal; were W ≠ a, W would be a transitive proper subset, so W ε a and W ε W, which is impossible. Conversely, a transitive proper subset b of an ordinal a is the least element of a − b.
4. Definition 2, given foundation: a and all its elements are transitive. It gives the same five sets. [L24] Without foundation it admits false ones. [L23] The general proof (a minimal incomparable pair x, y has the same elements) is in `first/page112/argument.md` S10; I follow it and find no gap.

Verdict: the page gives definitions without proof; both are right, and the condition in r19 is necessary. The clause defining "vollzählig" was computed as "the elements of c are elements of the set". [L25]

## 8. Bound formula variables (p. 114)

1. r04: (x)A(x) → A(a), complete with the change of L26. [L26, L27] Why it cannot be carried over (r05–r06): not a computation. [L28]
2. Rule (r07–r09): from 𝔄 → 𝔅(A), with A nowhere else, to 𝔄 → (X)𝔅(X). Without a premise the rule is unsound; with the premise in the ink it is sound, and the condition on A is needed. [L29, L30]
3. Converse (r10): sound without any condition. [L31]
4. Dual rule (r11), written out by me: from 𝔅(A) → 𝔄 to (EX)𝔅(X) → 𝔄, and back. [L32]
5. r13 is an instance of A → A. [L33] The converse rule gives r14. [L34]
6. r15 is an instance of A → A; the dual converse rule gives r16. [L35]
7. r14 and r16 are true for every 𝔄(X) tested. [L36]

Verdict: complete with the changes of L26 and L29.
