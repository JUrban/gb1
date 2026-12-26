# Proofs and worked examples on pages 43-47

The pages contain no theorem with a long proof. What can be followed step by step is this.

## 1. Sets express an invariance (page 43)
Statement: if E and F have the same extension, then (∃x)E(x) ↔ (∃x)F(x); in such statements E may be replaced.
1. Criterion: replaceability by any equivalent predicate (r01-r02). L02 (examples of contexts, up to 4 elements).
2. "There is a thing with E" satisfies it (r02-r03). L01 (decided).
3. So the set marks an invariance (r04-r06). A remark.
Verdict: *complete as read* for the example; the general criterion is a definition, not proved there.

## 2. Comparison with the differentials (page 43)
Statement: df/dt = f_x dx/dt + f_y dy/dt for every parameter t; hence the parameter-free form.
1. Chain rule (r10). L03.
2. The form is the same for every parameter, so dt may be left out (r10-r11). L04.
Verdict: *complete as read*.

## 3. The part-segments (page 44)
1. [0,1/2], [1/2,3/4], [3/4,7/8], ... (r18): ends 1 - 1/2^n. L05.
2. An infinity of statements would be assumed in the same way (r13-r16). Not checkable, L37.
3. The alternative: infinitely many basic predicates, or logical formation (r04-r11). L35: formation reaches infinitely many inequivalent predicates only if a relation and a quantifier are used; from finitely many properties with &, ∨, negation it does not.
Verdict: *complete as read* as an analogy; point 3 is a distinction the page does not make.

## 4. Chains of inference (page 45)
Statement: every chain can be prolonged.
1. A, A→B / B (r05). L06.
2. B, B→C / C (r06), where B is the conclusion of step 1. L07.
3. To every chain a longer one (r06). L08.
Verdict: *complete as read*. That nothing is won against the numerals (r07-r09) is a judgement, L38.

## 5. The signs (page 45 r15 - page 46 r19)
&: L09. ∨: L10. →: L11. Places of a relation: L12. Constants for variables: L13. Fixed domain: L14. (∃x)A(x,y) with y free: L20. Need of a sign for "there is": L19 (true if (x) stands only in front of a whole formula; with negation in front of (x) the sign could be defined).
Verdict: *complete as read*.

## 6. Transitivity of < with free and with bound variables (page 46)
1. x<y & y<z → x<z for numbers (r10). L15, L16.
2. (x)(y)(z)(...) (r14) says the same explicitly. L17; the bracket left out is harmless, L18.
Verdict: *complete as read*.

## 7. The number axioms with Seq (page 46)
1. (x)(∃y)S(x,y) (r21). L21.
2. (∃x)(y)¬S(y,x) (r21). L22; the exchange of x and y is required.
3. The rest is an exercise: the two formulas have a model with 2 elements, L23; with the uniqueness parts, which need = (r20), there is none with 1-4 elements, L24.
Verdict: *complete as read* for the two formulas; *gap* for the system: uniqueness parts and injectivity are not written there. Induction follows in the insertion, L26.

## 8. Predicates by formulas (page 47 with the insertions from pages 51, 52)
Example (∃x)(A(x,y) & ¬B(x,y)), a predicate of y (r03). L25.
Induction: L26. Same extension: L27. One-ness: L28.
Two-ness (exercise), my solution: (∃x)(∃y)(¬ x=y & P(x) & P(y) & (z)(P(z) → x=z ∨ y=z)). L29.
Verdict: *complete as read*.

## 9. The struck passage on ε (page 47 r13-r22)
1. ε_x A(x) denotes a thing if (∃x)A(x) and (x)(y)(A(x) & A(y) → x=y) (r14-r16). L30; together these are the one-ness of 8.
2. The index is needed if A has another variable (r19). L32.
3. ε_x Seq(y,x) is y+1 (r20). L31.
4. Definition by recursion (r21) breaks off. L34, L41: *gap*.
5. (∃z)(x+z=y) is x<y for numbers from 1 (r22). L33.
Verdict: steps 1-3 *complete as read*; r21.1 *with the change of L34* (struck).

Against `lecture/lecture.md`: my calculations contradict nothing that it says about these pages.
