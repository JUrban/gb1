# Proofs of pages 115 to 118

"Valid" below means: no countermodel in the small domains named in the ledger; syntactic steps are exact.

## Page 115

**P1. Rules for bound formula variables.** Binding and its converse (r02–r03: L01, L02); signs before both sides of an implication or equivalence (r03–r04: L03, L04); ∀X(𝔄∧𝔅) ↔ ∀X𝔄 ∧ ∀X𝔅 (r05: L05); ∃ with ∨ (r07: L07); negation (r07: L08); normal form (r08: L09); commuting of like signs (r08: L10).
Verdict: the rules hold. The formula of r06 *fails* as written (L06): a bare X stands where the second quantifier belongs. It is a slip on the paper; L05 is meant (L19).

**P2. ∀X 𝔄(X) ⊢ ∀X∀x 𝔄(X(x)), and in the other order.**
1. 𝔄(A) (r10: L11). 2. 𝔄(A(a)) by substitution (r10–r11: L12). 3. ∀x 𝔄(A(x)) (r11: L13). 4. ∀X∀x 𝔄(X(x)) (r12: L14). Example from A→A (r13: L15).
Other order: 5. ∀X 𝔄(X(a)) (r14: L16). 6. ∀x∀X 𝔄(X(x)) (r15: L17). Hence the two signs commute (r15–r16: L18).
Verdict: *complete as read*.

## Page 116

**P3. a=b ↔ ∀X(X(a)→X(b)).**
1. a=b → (A(a)→A(b)), axiom (r05: L21); binding A gives r02–r03 (L20).
2. ∀X(X(a)→X(b)) → (A(a)→A(b)) (r10: L26). 3. With a=c for A(c): … → (a=a → a=b) (r12–r13: L27). 4. With a=a: … → a=b (r14: L28; the row does not name the premise a=a). 5. The equivalence (r15: L29).
Verdict: *complete as read*.

**P4. (In square brackets, r05–r09) a=b → ∀X(X(a)↔X(b)).**
1. Contraposition (r06: L22). 2. ¬A(c) for A(c) (r07: L23), double negations removed. 3. Binding (r08: L24). 4. Both directions together (r09: L25). Two arrows on the page lead round this passage: from r03 on to r10, and from r15 back to it.
Verdict: *complete as read*.

**P5. With r15 as definition, a=a and a=b ∧ a=c → b=c are derivable** (r16–r17: L30, L31). The derivation is not on the page. The remark r18–r19 is confirmed: with A free the consequent does not have the force of a premise (L32).
Verdict: the claim holds; *gap*: no derivation is written.

## Page 117

**P6. Successor axioms and induction.** Axioms r05–r06 (L35); form without a name (r07: L36); induction r09 (L37).

**P7. Dedekind's definition, Z(a) ↔ ∀X[X(0) ∧ ∀x∀y(X(x)∧Sq(x,y)→X(y)) → X(a)].**
1. The definition picks out the things reached from 0 (r11–r16: L38); A has to be bound (r15: L39). 2. Z(0) (r17: L40). 3. ∀x∀y(Z(x)∧Sq(x,y)→Z(y)) (r18: L41), with free variables r19 (L42).
Verdict: *complete with the change of L43* (a surplus bracket of the transcription); the derivations of 2 and 3 are only announced.

## Page 118

**P8. ∀X∀x(X(x)∨¬X(x)) and ∃X∀x X(x) are provable.**
1. The first expresses the validity of ∀x(A(x)∨¬A(x)) (r02–r03: L51) and is immediate (r05: L50). 2. The second expresses the satisfiability of ∀x A(x) (r04: L53, L52).
3. ∀y A(y) → ∃X∀x X(x) (r08: L54). 4. A(c)∨¬A(c) for A(c) (r09: L55). 5. The antecedent ∀y(A(y)∨¬A(y)) is derivable (r10: L56). 6. It is left off (r10–r11: L57).
Verdict: *complete with the changes of L51, L53, L55, L62, L63*.

**P9. Deductive equality as an equivalence.** 𝔄(A,B,a) and 𝔅(A,B,C,a,b) go over into the two sides of r18 by binding (L58, L59). Example: A and A∧B (r19: L60), ∀X X ↔ ∀X∀Y(X∧Y) (r20: L61).
Verdict: *complete with the change of L58*.
