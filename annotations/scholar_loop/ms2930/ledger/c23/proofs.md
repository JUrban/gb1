# Proofs of pages 94 to 97, with their ledger lines

F, G, H stand for his Gothic letters, A, B, C for the roman formula variables, ¬ for the bar, ∀ ∃ for (x), (Ex). "R" marks a step I supply. "Deduktionsgleich": each formula is derivable when the other is added. "Überführbar": the equivalence is derivable.

## 1. Prefix ∀…∀∃…∃ (page 94)

Statement (r02, r17–r18). For quantifier-free F, ∀x∀y∃u∃v∃w F(x,y,u,v,w) is valid iff it is identical on two things; it is then derivable.

1. Two things are needed, one is not enough (r03): L02.
2. Necessary: identical for more than k things implies identical for k (r06–r08): L04. For satisfiability the direction is reversed (r09): L05. R: let one thing stand for several; no truth value changes.
3. The variant with functions blind to certain things (r03–r05): L03. The signs in r04.4 stay open; the proof does not depend on them.
4. Sufficient: identity on {1,2} is the tautology of one disjunction of eight members (r10–r12): L06, L07. Two commas are missing on the paper: L08.
5. R: put a, b for 1, 2. Each member implies ∃u∃v∃w F(a,b,u,v,w) (r13): L09.
6. Eight such formulas and the schema of disjunction give r15 (r14–r15): L10.
7. Bind a, b (r16): L11.

Independent test of the whole statement: L01. Verdict: *complete as read*; step 3 has an unread sign outside the main line.

Example (r20–r24). ∀x∀y A(x,y) → ∀x A(x,x): L12. Prenex form with x renamed z: L13. One all-sign, so the expansion on one thing decides: L14. Verdict: *complete as read*.

## 2. Lemma (page 95, r06–r18)

Statement. If A does not occur in F, then ∀x(F(x) → A(x)) → ∀x A(x) is deduktionsgleich with ∀x F(x). Semantic test: L16.

1. Proviso (r06, right half, not transcribed): L17. Without it the lemma is false (F = ¬A).
2. ∀x(F → A) → (∀xF → ∀xA) (r12–r14): L15.
3. Interchange the antecedents; from ∀xF the formula follows (r14–r15): L18.
4. Conversely put F(c) for A(c) (r15–r18): L19.
5. ∀x(F → F) is derivable (r18), so ∀xF: L20, L19.

Verdict: *complete with the change of L17*.

## 3. The lemma for ∃x∀u∀v (page 95, r19–r25)

Statement. ∃x∀u∀v F(x,u,v) is deduktionsgleich with ∀x∀u∀v(F → A) → ∃x∀u∀v A, if A does not occur in F.

1. Same two directions: L22 (the implication with the premise ∃x∀u∀vF; then interchange, L18), and substitution of F for A, whose antecedent is a generalised tautology. Semantic test: L21.
2. Proviso (r25): L23.

Verdict: *complete as read* ("ebenso" stands for the two directions).

## 4. Theorem of Skolem (page 95, r04–r05; page 96)

Statement. Every formula is deduktionsgleich with a prenex formula ∃…∃∀…∀. With the singular of the transcription (one existence sign) the construction does not give the theorem: L24.

1. Let H be ∃x∀u∀v∃y∃z∀w G; the braced part is F(x,u,v) (96 r01–r03): L25.
2. H is deduktionsgleich with r05–r06: L26.
3. Transformation into r08 ∨ r09: L27.
4. Prenex form r10, five existence signs, then three all-signs: L28, L29.
5. Second example, two existence signs in front (r11–r17): L30. A must now have four arguments: L32. The bracket in r17 is a slip: L31.
6. Repetition (r18–r20): L33. Each step removes one block of all-signs that stands before an existence sign, so it ends.
R: a formula is first brought to prenex form (page 76 ff.); each step takes a new formula variable.

Verdict: *complete with the change of L24* (and the slip L31 set right).

## 5. Dual form (96 r21 to 97 r02)

Statement. Every formula is satisfiable iff a certain formula ∀…∀∃…∃ is.

1. R: apply section 4 to the negation and negate the result: L34. Deduktionsgleich formulas are valid together, so their negations are satisfiable together.

Verdict: *complete as read*, the argument being only indicated by "dual". The theorem of Löwenheim (97 r04) is announced here and proved on page 98: L35, not checkable here.

## 6. The one-place calculus (97 r05–r21)

Statement (R: for one-place letters only; the page does not say so, L47). Validity is decidable.

1. Innermost quantifiers: conjunctive form behind ∀, disjunctive behind ∃ (r06–r07): L36.
2. Distribution (r08, r09): L37, L38; the relation is überführbar: L39.
3. Parts ∀x(A ∨ ¬B ∨ …) and ∃x(¬A & …) remain (r10–r11): L40, L41. Barbara and darii have this form already (r12–r13): L42.
4. Whole formula in conjunctive form; every member must be valid, which is necessary and sufficient (r14–r16): L43.
5. Each member, a disjunction, goes into ∀x∀y…∀u∃v F (r17–r20): L45. "Disjunktionsglied" is right only as "member that is a disjunction"; for a member of a disjunctive form the step fails: L44.
6. The criterion of page 94 decides it (r21): L46.

Verdict: *complete as read* for one-place letters; *gap at the start*: the restriction is missing (page 100 has it).

## The lecture account

My calculations contradict nothing in `lecture/lecture.md` on these pages. They confirm its remarks that both readings of 94 r04 serve the argument (L03), that the lemma fails without the proviso (L17), and that the method needs one-place letters (L47).
