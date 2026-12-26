# Proofs of pages 55–58, step by step

Zw(a,b,c): b lies between a and c. L.. are lines of `ledger.tsv`. "=" is computed as an ordinary relation governed only by the equality axioms of the page.

## 1. The simplified axioms are equivalent to the first ones (p. 55)

Statement: with (A) and the equality axioms, (B), (C), (D), (9) together say the same as (B'), (C'), (D'), (9').

* The axioms, r04–r11: true on a line (L01), six orders in (B) (L02), independent (L03). The order of the premisses of (9) does not matter (L15).
* Equality, r12–r15: symmetry, transitivity and the third place of Zw follow (L04); the third place needs (A) (L05).
* First system gives the second, r18–r26: L06–L09. Second gives the first: L10–L13. The bars in (C'), (D') are needed (L16). The second system is independent too (L14).

Verdict: the statement holds as read. The page gives no proof, only the formulas; the equivalence is computed completely (Herbrand).

## 2. Theorem: Zw(a,b,c) & Zw(b,a,d) → Zw(c,a,d) (p. 56 r01 to p. 57 r05)

The theorem follows from either system; (A), (C), (D), (9) and equality suffice, (B) is not used (L17).

1. Reduction (56 r02–r07): (A) twice (L18, L19); so Zw(c,b,a) & Zw(d,a,b) → c≠d is enough for Zw(a,b,c) & Zw(b,a,d) → c≠d (L20).
2. 56 r10: replacement in the first place (L21). r12: (C') renamed (L22). r13: importation (L23).
3. 56 r15, under the stroke: chain of r13 and r12 (L24).
4. 56 r16, r17, r18: contraposition, implication for disjunction, importation (L25, L26, L27); r18 is the formula wanted in step 1.
5. 56 r20–r21: all six inequalities, from (D) twice, step 1 for c≠d, symmetry of = (L28).
6. 56 r22, r24: Zw(a,b,c) → ¬Zw(b,a,c) by (A), (C'), (A) (L31, L32).
7. 56 r19, 57 r01–r02: (9) renamed (L35). It is (9), not (9') (L30). The remark in r19 names the exchange of c and d only; a and b must be exchanged too (L29, FAIL).
8. 57 r03: ¬Zw(b,a,c) goes to the premisses (L36).
9. 57 r04–r05: syllogism from steps 5, 6, 8; all three are needed (L37).

Verdict: *complete as read*; every formula is right. The explanatory remark of step 7 is incomplete on the paper. (D) in step 5 and the links of step 6 are not named.
Without any exchange, (9) would give Zw(d,b,c), the twin of the theorem (L29).

## 3. The special equality axioms from a=a and a=b → (A(a) → A(b)) (p. 57 r12–r21)

Both axioms are valid (L39). For A(r) put r=c, Zw(r,c,d), Zw(c,r,d): the results are r17, r19, r21 sign for sign (L41–L43), with a=a exactly the four axioms of p. 55 (L44).

Verdict: *complete with the change of L40* (a typing slip of the transcription in r16).

## 4. What free variables cannot say (p. 58 r01–r10)

* A formula with free variables, read universally, stays true in every subdomain. ∃xA(x), ∀xA(x)→B, ¬∀xA(x) do not (L46); ∀xA(x) does, and A(a) expresses it. So the sentence of r01–r03 as transcribed is false (L45, FAIL), and it is right with *im* and *negierte*, which the ink has.
* The examples: A(a)→B is ∃xA(x)→B (L47, L62), if a is not in B (L48); A(a)→B(a) speaks of the same a (L49); the barred A(a) is ¬∃xA(x) (L51).

Verdict: *complete with the change of L45 and L46*.

## 5. The all-sign (p. 58 r14–r27)

* Rule A(a) ⇄ (x)A(x) for a formula standing by itself: right, and wrong inside a formula (L52).
* Axiom (x)A(x) → A(a) after the model A & B → A (L55, L56).
* Schema: from A→B(a) to A→(x)B(x) (L57). It needs "a not in A", which this page does not state.
* Two premisses (right column): U→(V→B(a)); U&V→B(a) (L58); U&V→(x)B(x) (L59); U→(V→(x)B(x)) (L60). The bracket missing in r24 is supplied by r27 (L61).
* Derivation of (x)A(x)→(x)B(x) from A(a)→B(a) (r20–r21): valid (L53). Steps, not on the page: (x)A(x)→A(a), axiom; (x)A(x)→B(a), chain; schema, a not being in (x)A(x) (L54).

Verdict: right column *complete as read*. Schema: *gap*, the condition on a is missing here. Derivation of r21: *gap*, only announced; it goes through with the axiom and schema below it.

## The lecture account

Its remark on p. 56 r19 is confirmed (L29), and so is its view of p. 58 r01–r03 (L45, L46). Nothing in it on these pages is contradicted.
