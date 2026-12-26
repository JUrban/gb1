# Proofs of pages 102–105, step by step, with ledger lines

"Repair" means a reading the calculation requires and the ink does not show; "[R]" a step that is not on the page.

## 1. Identity can be eliminated for satisfiability (102 r00–r10)

**Statement.** 𝔄(A,B,=) is satisfiable iff 𝔄(A,B,I) is satisfiable together with: I reflexive; ∀xyz(Ixy & Ixz → Iyz); A and both places of B invariant under I.

1. (⇒) Let I be identity; the conditions hold (r02–r07): L01–L04; the third, abbreviated by dots, in the form of 103 r12: L14.
2. (⇐) a, b in one class iff I(a,b) (r08–r10). I is an equivalence relation: L05. I(x,y) & I(y,z) → I(x,z) behind the dots would not do, for symmetry would be missing.
3. [R] A and B are well defined on the classes (r05–r07): L06.
4. [R] By induction on the formula, truth values are the same for things and for their classes; I becomes identity. L06 is a sample test, not this proof. The induction: atomic formulas by step 3 and the definition of the classes; connectives trivially; quantifiers because every class has a member and every thing a class.

**Verdict:** complete as read, with step 1's dots filled in from 103 r12 and steps 3–4 supplied.

**The question of r11–r13.** One formula with P in place of the conditions is not enough for satisfiability: L07 (example: exactly one thing, one A, one not A). For derivations it is enough, all conditions being substitution instances: L08. **Verdict:** *gap*, the page gives no answer.

## 2. Categorical systems (102 r14 – 103 r06)

**Statement.** Of 𝔉, ¬𝔉 one is unsatisfiable together with 𝔄 (definition) iff 𝔄→𝔉 or 𝔄→¬𝔉 is valid.

1. Definition, r17–r21. As the row stands only 𝔄&𝔉 is named; the equivalence then fails: L09. With the second half, which is in the ink: L10. That the basic predicates are left variable is what gives the definition content: L11.
2. Duality of unsatisfiability and validity (103 r04): L12.

**Verdict:** complete with the change of L10. Consistency = satisfiability (L53) and the completeness question (L54) are not checkable.

## 3. Axioms of sets and the intersection (103 r07 – 104 r07)

Equality: L13–L16; the same conditions as in section 1 with ε for B. The predicate a≠a: L17. Adjunction: L18. Separation: L21; its struck forerunner: L19; the struck pair: L20.

**Theorem** (103 r24). ∃xA(x) → ∃x∀y[y ε x ↔ ∀u(A(u) → y ε u)]. The case A(u) := u ε a is 103 r22: L22, L24; its premise is needed: L23.

1. Separation with ∀u(A(u) → y ε u) for A(y) (104 r02–r05): L26.
2. A(a) → [b ε a & Q(b) ↔ Q(b)], Q(b) = ∀u(A(u) → b ε u) (r06–r07). Q(b) gives A(a) → b ε a; the rest is a tautology: L27.
3. [R] From 1 and 2: A(a) → ∃x∀y[y ε x ↔ Q(y)]: L28.
4. [R] The schema for ∃ in the premise; a occurs only in A(a): L28. The whole: L25.

**Verdict:** complete as read; steps 3 and 4 are routine and not written.

## 4. Infinity (104 r08–r12)

1. All sets so far are finite (r08): L29, evidence only.
2. The axiom, r10–r11. The first conjunct says "y in no z, and y in x": refuted by z := x, L30. Repair: z ε y under the bar, the only atom of the nine that says "y is empty": L31.
3. The second conjunct (with y also (y)) is right: L32. [R] The axiom so repaired has only infinite models: y ↦ (y) maps x one-to-one into x and misses the null set. Up to 3 elements: L31.
4. First order: L33.

**Verdict:** fails as written (slip of the pen); complete with the repair of L31, which is not in the ink.

## 5. Numbers and induction (104 r13–r23)

1. 𝔇 = intersection of all sets with 𝔈 (contains 0, with y also (y)); it exists by section 3 with 𝔈 for A, the premise being the repaired axiom of infinity: L34.
2. (a) ≠ 0; (a) = (b) → a = b (r17): L35, L36. Second: a ε (a), so a ε (b), so a = b.
3. **Induction** (r18–r20): A(0) & ∀x∀y(A(x) & ℨ(x) & y=(x) → A(y)) → (ℨ(a) → A(a)). As written a bracket is not closed: L37. Closed after A(y) it holds: L38. With no bracket at all it fails: L39.
4. Proof (r21–r23): let M be the set of the elements of 𝔇 with A ([R] by separation). M has 𝔈: 0 ε M by A(0); if x ε M then (x) ε 𝔇 and A((x)) by the premise. So 𝔇 is contained in M: L40.

**Verdict:** complete if r18 is given its closing bracket (L38) and r23 says that M *has* the property. The transcribed word of r23.3 leaves a *gap at step 4*; the proposal of the first reader closes it. The calculation supports the statement, not the word.

## 6. First consequences (105 r01–r05)

1. Every number differs from the next: 0 ≠ (0); ((a)) = (a) → (a) = a. L41, then induction. Complete.
2. Every number has a predecessor: false for 0, L42; true for all others, L43, by induction on "a = 0 or a = (x) for a number x". **Verdict:** fails as written; 0 has to be excepted, which the ink does not do.

## 7. Pairs and functions (105 r06–r24)

1. Exactly one pair for any two things (r09–r10): L44.
2. The pair determines its members (r12). As written (b = c), take d, e := a, b: every pair (a,b) is b, hence all things are equal: L45. Repair b = e: L46. The struck r13 is contained in it: L47.
3. The set of pairs from a (r14) is what r15 says: L48.
4. "b is a function defined in a set" (r16–r21). As written y ε b is outside the quantifiers: L49. With the bracket the definition fits exactly the maps of a set into itself: L50. The arrow, not the struck equivalence, is right: L51. Equal first members give equal second members: L52, by repaired r12.

**Verdict:** the definitions are correct with the repairs of L46 and L50; both slips are on the paper. Functions of two variables (r22–r24) are a definition, no claim.

## Against the lecture account

Nothing in `lecture/lecture.md` on these pages is contradicted. Its list of slips (104 r10, 105 r05, 105 r12) is confirmed by calculation. The missing brackets of 104 r18 and 105 r18 could be added to it.
