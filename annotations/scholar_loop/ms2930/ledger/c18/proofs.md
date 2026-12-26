# Proofs of pp. 72-75

Every step below was checked as an application of a rule (`checks/calc.py`): propositional consequence, the two axioms (x)C(x) → C(t) and C(t) → (Ex)C(x), the two schemata with the condition on a (several antecedents allowed, p. 67), a quantifier before both sides (pp. 69, 70), substitution. So a "complete" verdict is a checked derivation. In addition each formula with one-place letters only is decided by finite domains (2^k elements for k letters). Those with two-place letters rest on the derivation alone; the check up to 2 elements is extra.

## Page 72
**Two classes in the propositional calculus** (r05–r07, L03), **identical formulas replaceable** (r08–r09, L04), **derivable formulas convertible** (r10–r11, L05, L06). *Complete as read*; the page states them without proof. The inserted word of r10 is indispensable. The remark of r01 is confirmed for its example (L01); its general sense is not checkable (L02).

**∀x(A(x) ∧ B) ↔ ∀x A(x) ∧ B** (r28, L23)
1. A(a) ∧ B → A(a) (r14, L07); ∀x on both sides (r15, L08).
2. A(a) ∧ B → B (r17, L09); ∀x(A(x) ∧ B) → B (r19, L10); conjunction (r21, L11).
3. A(a) → (B → A(a) ∧ B) (r22, L13); ∀x A(x) → A(a) (r23, L16); chain (r25, L18).
4. Schema of ∀ with two antecedents (r26, L20); importation (r27, L22); union (r28, L23).

*Complete as read*, provided the chains of arrows in r25 and r26 are grouped to the right. The rows carry no bracket there; read literally from the left both are refutable in a domain of one thing (L19, L21). A slip or abbreviation on the paper: r22 has the bracket.

**∃x(A(x) ∧ B) ↔ ∃x A(x) ∧ B** (r16, r18 and right column). First half: the transitions r14–r21 with ∃ (L12). Second half: r22.2 (L14), r23.2 (L17). *Complete as read*; the first half is indicated only, the equivalence itself is not written. The scope of ∃ at the squeezed end of r22 is fixed by the next step, not by validity (L15).

## Page 73
**∀x(B → A(x)) ↔ (B → ∀x A(x))** (r07, L29): r02 (L24), r03 (L25); r04 (L26), r05 (L27), r06 (L28). *Complete as read.*

**∀x(B ∨ A(x)) ↔ (B ∨ ∀x A(x))** (r08, L30): from r07 with ¬B for B. *Complete*; the page does not name the step.

**∃x(B ∨ A(x)) ↔ (B ∨ ∃x A(x))** (r11, L31). *Gap: the whole proof*, left as an exercise by the writer. Supplied and checked:
→ B ∨ A(a) → B ∨ ∃x A(x), then the schema of ∃.
← B ∨ A(a) → ∃x(B ∨ A(x)); hence A(a) → … and by the schema ∃x A(x) → …; hence also B → …; disjunction.

**∃x(B → A(x)) ↔ (B → ∃x A(x))** (r12–r13, L32): from r11 with ¬B for B. *Complete, given r11.* Both rules for ∃ fail in the empty domain, those for ∀ hold there (L33); this confirms the lecture account. Renaming (r14): L34.

**Example** ∀x∃y∀z(𝔄(x) ∧ 𝔅(y,z) ∧ ℭ) ↔ ∀x 𝔄(x) ∧ ∃y∀z 𝔅(y,z) ∧ ℭ
1. ∀z inwards (r16–r17, L35). 2. ∃y before both sides (r18–r19, L36). 3. ∃y inwards (r20, L37). 4. ∀x before both sides (r21, L38). 5. ∀x inwards (r22, L39). *Complete as read.* Step 3 uses the ∃-rule of p. 72, whose equivalence was only indicated there.

## Page 74
The same chain with ∨ for ∧ (r03–r04) goes through (L40).

**∀x(A(x) ∧ B(x)) ↔ ∀x A(x) ∧ ∀x B(x)** (r06, L58)
* → r07 (L41), r09 (L42), r10 (L43), r11 (L44).
* ← first way: r13 (L45), r15 (L47), r16 (L48), r17 (L50), r19 (L52), r22 (L54), r23 (L55), r24 (L57).
* ← simpler: r14 (L46), r16.2 (L49), r17.2–r18 (L51), r20 (L53).

*Complete as read*, with the bracket understood in r23 as in r22; literally from the left the row is refutable (L56).

**∃x(A(x) ∨ B(x)) ↔ ∃x A(x) ∨ ∃x B(x)**: r25 (L59), r26 (L60); r27 (L61), r28 (L62), r29 (L63), r30 (L64). *Complete as read*; the equivalence is not written. r27–r30 are sign for sign the dual of r07–r11 (L65). r25–r26 are the dual of the simpler proof; the longer proof has no dual, since it nests implications (L66).

**Meaning** (r31–r33): regrouping of finite conjunctions and disjunctions (L67, n = 2, 3, 4).

**Limit** (r34): ∀ with ∨ and ∃ with ∧ both fail in a domain of two things (L68). *The statement is right*; no proof on the page. With the two connectives exchanged it would be false (L69).

## Page 75
**∃x∃y(𝔄 ∨ 𝔅) ↔ ∃x∃y 𝔄 ∨ ∃x∃y 𝔅**: starting formula r04 (L70), r05 (L71), r06 (L72), r07 (L73). *Complete as read*; r06 repeats the starting formula which the transcription lacks.

**Negation**
1. (1a) ¬∃x A(x) → ∀x ¬A(x): r11 (L74), r12 (L75), r13 (L76).
2. (2a) ∃x ¬A(x) → ¬∀x A(x): r14 (L80), r15 (L81), r16 (L82).
3. (1b) ∀x ¬A(x) → ¬∃x A(x): r17 (L83), r18 (L84), remark r20–r22 (L85, L86, L87), r19 (L88).
4. (2b) ¬∀x A(x) → ∃x ¬A(x): r10 (L77), r11.2 (L78), r12.4 (L79).
5. ¬∃x A(x) ↔ ∀x ¬A(x) (r15.2, L89); ¬∀x A(x) ↔ ∃x ¬A(x) (r17.3, L90).

*Complete as read.* The label (1a) must mean the result r13, not r12; (2b) must mean r12.4.

**¬∀x∃y 𝔄(x,y) ↔ ∃x¬∃y 𝔄(x,y) ↔ ∃x∀y ¬𝔄(x,y)**: r23 (L91), r24 (L92). *Complete with the change of L91*: r24 has no left side without the formula at the end of r23, which is in the ink.

Nothing in `lecture/lecture.md` on these pages is contradicted.
