# Proofs of pages 119–122

Notation: ∀X, ∃Y bound formula (predicate) variables; "D(…)" the formula written on the page.

## 1. A and A & B are deduction-equal (119.r03–r10, left column)
Statement: ∀X X ↔ ∀X∀Y (X ∧ Y).
1. ∀X X → A (r03; L02). 2. A replaced by A ∧ B: ∀X X → A ∧ B (r05; L03). 3. Generalise: ∀X X → ∀X∀Y (X ∧ Y) (r06; L04).
4. ∀X∀Y (X ∧ Y) → A ∧ B (r07; L05). 5. A ∧ B → A (r08; L06, L07). 6. Chain: ∀X∀Y (X ∧ Y) → A (r09; L08, L09).
7. Generalise: → ∀X X (r10; L10). Together L11.

Verdict: *complete with the changes of L06 (first letter of r08) and L08 (no bar in r09)*.

## 2. A(a) and ∀x A(x) (119.r01–r04, right column)
Statement: ∀X∀x X(x) ↔ ∀X∀x X(x) (L01). Verdict: *complete as read*, the two sides coincide.

## 3. ∀x A(x) and ∃x A(x) (119.r05–r15)
Statement: ∀X∀x X(x) ↔ ∀X∃x X(x) (L12). He derives the direction from right to left (L13); the other is left as evident.
1. ∀X∃x X(x) → ∃x A(x) (r10; L14). 2. A(x) replaced by A(x) ∧ ¬A(x) (r11; L16).
3. ∀x(¬A(x) ∨ A(x)) ∨ ∀X∀x X(x) (r13; L17). 4. The same rewritten: ∃x(A(x) ∧ ¬A(x)) → ∀X∀x X(x) (r14; L19, L20).
5. Chain (r15; L21).

Verdict: *complete with the changes of L18 and L21*. With "or" in r11 and r14 the proof *fails*: r14 is then refutable on one element.

## 4. Negated prefixes (119.r16–r21)
¬∀X∀Y 𝔄 ↔ ∃X∃Y ¬𝔄 and ¬∃X∃Y 𝔄 ↔ ∀X∀Y ¬𝔄 (L22–L24), hence unsatisfiable iff the negation is valid (L25). Stated without proof. Verdict: *complete as read* (usual rule for negated quantifiers).

## 5. Example of the generalised decision problem (120.r01–r03)
∀X∃Y∀x((¬X(x) ∨ ¬Y(x)) ∧ (X(x) ∨ Y(x))): take Y the complement of X (L28). Verdict: *complete with the change of L26*; no proof on the page.
The question in r04–r08 is not checkable (L29).

## 6. Infinity (120.r09–r15)
(a) ∃Y[irreflexive ∧ transitive ∧ ∀x∃y Y(x,y)] (r10–r12). No finite model: x₀, x₁, … with Y(xᵢ, xᵢ₊₁) must repeat in a finite domain, transitivity then gives Y(x,x). The numbers satisfy it with "<" (L30, L31). Verdict: *complete as read* (stated without proof).

(b) ∃Y{∃x∀y ¬Y(y,x) ∧ ∀x∀y∀u∀v[Y(x,u) ∧ Y(y,u) ∧ Y(v,x) → Y(v,y)] ∧ ∀x∃y Y(x,y)} (r14–r15; L33–L35). No finite model: call x, y alike if the same things stand in Y to them. The middle condition (used both ways) says that things with a common image are alike. Choose an image f(x) for each x. If f(x) and f(y) are alike, then x, which stands in Y to f(x), also stands in Y to f(y); so x and y share an image and are alike. Hence, picking one representative in each class, f induces a one-one map of the classes into the classes; the class of the element without original is not reached. So there are infinitely many classes.
Verdict: *complete with the changes of L32*. As transcribed (transitivity) it *fails*: two elements a, b with Y(a,b), Y(b,b) are a model.
That (a) and (b) hold in every infinite domain is not checkable here (L38).

## 7. Countable infinity (120.r16–r17, 121.r20–r22)
Y one-one, ∀x∃y Y(x,y), an element without original, and induction from it. The map is injective and not onto, so the domain is infinite; induction says that all elements are reached from the first in finitely many steps, so it is countable (L36, L37, L47, L48). Verdict: *complete as read* (definition; no proof on the page).

## 8. Struck attempts (121.r05–r06, r18–r19; 122.r11–r15)
Each relation in a transitive one: trivial (L40); with irreflexivity: *fails* (L41), also for irreflexive X, by a cycle of two (L42). 121.r18–r19 is valid in every domain (L46). 122.r11–r15: single cycles, but also the integers (L56).

## 9. Existence of the sum (121.r13–r16)
∀x∃Y[F(Y) ∧ ∀z(Y(0,z) → z = x) ∧ ∀y∀z∀u∀v(Y(y,u) ∧ Y(z,v) ∧ Sq(y,z) → Sq(u,v))]: Y(y,z) is z = x + y (L43–L45). Verdict: *complete as read* (statement only).

## 10. Order without gaps (122.r02–r10)
Y a total order in which for every cut U | V the upper part V is what follows some x and the lower part U is what precedes some y (L50; the condition V(x) ∧ Y(x,y) → V(y) follows from the others, L55). Thus U has a last and V a first element.
- With ∀x∃y Y(x,y) (r07): infinite and countable (L51, L52). Each x has an immediate successor (cut after x), each non-first x an immediate predecessor. Let U be all z that are ≤ x or separated from x by finitely many elements; if the rest V were not empty, U would have a last element, whose successor again lies in U. Likewise downwards. So every z is reached from x in finitely many steps.
- With a last and a first element (r09): finite (L53). The same argument from the first element: finitely many steps reach the last.

Verdict: *complete as read*; the page states both results without proof. Countable here covers two order types, that of the numbers and that of the integers.
