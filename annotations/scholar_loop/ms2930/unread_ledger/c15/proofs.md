# Proofs on pages 59–62

U, V stand for formulas without the variable a. Validity checks run over domains of 1 to 3 elements; steps that are tautologies, substitutions, renamings or detachments are checked exactly.

## 1. From A(a) to ∀x A(x) (page 59, r02–r03)
Let T be A ∨ ¬A.
1. A(a) gives T → A(a) (tautology). L02
2. The schema for ∀ gives T → ∀x A(x). L02
3. T is dropped by detachment: ∀x A(x). L01, L02

Verdict: *complete as read* (the page only names the way; the steps are written out here).

## 2. Bound variables must be kept apart (page 59, r06–r21)
1. The 100 sums over n are the double sum over m and n (r06–r09). L03
2. With one index used twice the double sum has two different meanings (r12–r15). L04
3. With one variable used twice the formula with two all-signs could mean three inequivalent formulas (r17–r21). L05

Verdict: *complete as read*.

## 3. The schema for ∃ and its condition (page 60, r06–r19)
Axiom A(a) → ∃x A(x) (L08); rule: from B(a) → U infer ∃x B(x) → U (r07, r08; L09); a may stand only in the place shown (r09; L10).

What happens without the condition:
1. a = b → b = a. r10, L11
2. The rule, wrongly applied, since a also stands in the succedent: ∃x(x = b) → b = a. r12, L12
3. Substitution: ∃x(x = 0) → 0 = 1. r13–r15, L13. **The page says 1 for b and 0 for a; the result needs 0 for b and 1 for a.**
4. a = 0 → ∃x(x = 0), instance of the axiom (the letter: L18). r17, L14
5. 0 = 0 → ∃x(x = 0). r18, L15
6. 0 = 0, hence ∃x(x = 0). r19, L16
7. Hence 0 = 1. r18 left, L17

Verdict: *complete with the changes of L09 and L16*; at step 3 the paper has a slip (L13), harmless to the argument.

## 4. ∀x(A→B), ∀x(B→C) ⊢ ∀x(A→C) (page 61, r03–r09)
1. A(a) → B(a), B(a) → C(a). r05–r06, L19
2. A(a) → C(a). r07–r08, L20
3. ∀x(A(x) → C(x)). r09, L21

Verdict: *complete as read*.

## 5. ∀x(A→B), ∃x(A&C) ⊢ ∃x(B&C) (page 61, r10–r17)
1. A(a) → B(a). r13, L22
2. A(a) & C(a) → B(a) & C(a). r13, L23
3. B(a) & C(a) → ∃x(B(x) & C(x)), axiom. r14, L24
4. A(a) & C(a) → ∃x(B(x) & C(x)). r15, L25
5. ∃x(A(x) & C(x)) → ∃x(B(x) & C(x)), rule for ∃. r16, L27 (an opening bracket is missing on the paper, L26)
6. ∃x(B(x) & C(x)). r17, L28

Verdict: *complete as read*, but for the bracket.

## 6. The two inferences as provable formulas (page 61, r19–r21)
Both are valid in domains up to 3 (L29, L30). The page gives no derivation of them.

Verdict: *gap*: the passage from the inferences to the formulas is not shown on the page.

## 7. ∀x∀y A(x,y) → ∀y∀x A(x,y) (page 62, r02–r12)
H is the antecedent.
1. H → ∀y A(a,y). r02, L31
2. ∀y A(a,y) → A(a,b). r03, L32
3. H → A(a,b). r05, L33
4. H → ∀x A(x,b). r06, L34
5. H → ∀x A(x,a). r07, L35
6. H → ∀y A(y,a). r08, L36
7. H → ∀x∀y A(y,x). r09, L37
8. In the succedent x to z, y to x, z to y: H → ∀y∀x A(x,y). r10–r12, L38, L39

Verdict: *complete as read*.

## 8. The letter a in the rule is not distinguished (page 62, r13–r20)
1. From U → B(c), a put for c: U → B(a). r15, L40
2. Schema: U → ∀x B(x). L40
3. Inside ∀x B(x), x renamed y: U → ∀y B(y). r15–r17, L40, L41
4. The same for ∃. r20, L42

Verdict: *complete with the change of L41*; c must not occur in U nor elsewhere in B (not said in these rows).
