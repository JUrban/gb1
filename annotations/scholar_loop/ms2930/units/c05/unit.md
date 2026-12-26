# Pages 17 to 20: from the choice of axioms to a single axiom

"The text says" marks what is on the paper; "reconstruction" marks what I supply. Rows are cited as page/row.

## 1. What is on the pages
1. **Soundness** (17/r01–r06). With substitution and the Schlußschema (modus ponens), starting from identical formulas (tautologies), only identical formulas arise. Question: from which starting formulas do *all* arise?
2. **Compression** (17/r07–r16). Frege's system, Principia, Nicod's formula. Nicod's rule: from A and A | (B | C) infer C; since A | (B | C) means A → B & C, it "eliminates A and B at once".
3. **Theorem** (17/r17–20/r07). With → as primitive sign and modus ponens as the rule, any two formulas, and so finitely many, can be replaced by a single one from which all are derivable. This is proved in full for two formulas.
4. **Sketch** (20/r08–r18): finitely many starting formulas suffice for all identical formulas.

Together 3 and 4 say that the propositional calculus can be based on a single axiom. The text does not draw this conclusion on these pages; it is mine.

## 2. First reduction: from 𝔄, 𝔅 to 𝔉 and K
K: A → (B → A). 𝔄, 𝔅 any expressions, 𝔘 a variable not in them. 𝔉 := [𝔄 → (𝔅 → 𝔘)] → 𝔘.

**Claim: 𝔉, K ⊢ 𝔄 and 𝔅.**

| | formula | how | rows |
|---|---|---|---|
| 1 | [𝔄 → (𝔅 → 𝔄)] → 𝔄 | 𝔉, 𝔘 := 𝔄 | 18/r03–r04 |
| 2 | 𝔄 → (𝔅 → 𝔄) | K | 18/r05–r06 |
| 3 | **𝔄** | 2, 1 | 18/r07 |
| 4 | K → {C → K} | K, A := K, B := C | 18/r10–r11 |
| 5 | C → (A → (B → A)) | K, 4 | 18/r08–r09, r12 |
| 6 | 𝔄 → (𝔅 → (𝔄 → 𝔅)) | 5, C := 𝔄, B := 𝔄, A := 𝔅 | 18/r13–r15 |
| 7 | {𝔄 → (𝔅 → (𝔄 → 𝔅))} → (𝔄 → 𝔅) | 𝔉, 𝔘 := 𝔄 → 𝔅 | 18/r16–r17 |
| 8 | 𝔄 → 𝔅 | 6, 7 | 18/r18 |
| 9 | **𝔅** | 3, 8 | 18/r18 |

𝔉 is the "pair" of 𝔄 and 𝔅 coded with implication alone: whatever follows from both is at hand.

## 3. Second reduction: from 𝔉, K to 𝔊
C, D, 𝔘, 𝔙 variables not in 𝔉; ℭ short for C → (D → C).
𝔊 := {(C → (D → C)) → (𝔉 → 𝔙)} → (𝔘 → 𝔙).

**Claim: 𝔊 ⊢ K and 𝔉.**

| | formula | how | rows |
|---|---|---|---|
| 1 | {(C → (𝔉 → C)) → (𝔉 → C)} → (𝔘 → C) | 𝔊, D := 𝔉, 𝔙 := C | 19/r08–r09 |
| 2 | {(ℭ → (𝔉 → ℭ)) → (𝔉 → ℭ)} → (𝔘 → ℭ) | 1, C := ℭ | 19/r10–r11 |
| 3 | (ℭ → (𝔉 → ℭ)) → (𝔉 → ℭ) | 𝔊, 𝔙 := ℭ, 𝔘 := 𝔉 | 19/r12–r14 |
| 4 | 𝔘 → ℭ | 3, 2 | 19/r15 |
| 5 | 𝔊 → ℭ | 4, 𝔘 := 𝔊 | 19/r16 |
| 6 | ℭ, hence **K** | 𝔊, 5 (this use of the rule is not named); renaming | 19/r16–r17 |
| 7 | 𝔘 → (A → (B → A)) | 4, renaming | 19/r18 |
| 8 | ℭ → (𝔉 → (𝔙 → 𝔉)) | 7, 𝔘 := ℭ, A := 𝔉, B := 𝔙 | 19/r19 |
| 9 | {ℭ → (𝔉 → (𝔙 → 𝔉))} → (𝔘 → (𝔙 → 𝔉)) | 𝔊, 𝔙 := 𝔙 → 𝔉 | 19/r20–20/r00 |
| 10 | 𝔘 → (𝔙 → 𝔉) | 8, 9 | 20/r01 |
| 11 | ℭ → (ℭ → 𝔉) | 10, 𝔘 := ℭ, 𝔙 := ℭ | 20/r02–r03 |
| 12 | **𝔉** | 6 twice, 11 | 20/r03–r04 |

The point is line 3: the piece ℭ built into 𝔊 becomes the antecedent of the very instance that line 2 needs. The idle 𝔘 lets one insert 𝔊 (line 5) or ℭ (line 11), i.e. something already proved.

So 𝔊 ⊢ 𝔉, K ⊢ 𝔄, 𝔅 (20/r05–r06). I ran both derivations through a small program (work/verify.py): every substitution and every modus ponens fits literally.

*Reconstruction, not in the text:* if 𝔄 and 𝔅 are identical, so are 𝔉 and 𝔊; thus 𝔊 is an admissible starting formula. Extension to n formulas (20/r07, only announced): apply the construction to 𝔊ₙ and 𝔄ₙ₊₁.

## 4. Finitely many formulas suffice (20/r08–r18)
The text gives a list and headings. The idea is in 20/r11: the earlier treatment *replaced* equal expressions by each other (Ersetzbarkeit); now the equalities themselves are to be derivable formulas, *equivalences*. The list: use of an equivalence (r09, r10), its introduction (r18), laws for &, ∨ and negation (r11, r12), (A → B) ~ (Ā ∨ B) (r13), passage from a part to the whole for negation, &, ∨, → (r14–r17), and, behind a line, (A ∨ Ā) ∨ B and A → (B → A & B).

*Reconstruction.* An identical formula is turned step by step into a conjunctive normal form; each step is a derivable equivalence by the part-to-whole formulas. Every conjunct contains a variable and its negation, so it is an instance of (A ∨ Ā) ∨ B up to the laws for ∨; A → (B → A & B) puts the conjuncts together; the equivalences lead back to the given formula. Details, also for formulas containing ~, are in page020/argument.md. **Gap in the text:** the laws of calculation are not listed; needed are the commutative, associative, distributive and idempotent laws, double negation and De Morgan. That he means this argument is my inference from the choice of formulas; I consider it very probable.

## 5. Which result this is, and where it leads
* 𝔊 has the form of the long machine-read formula of page 16 (rows after "ferner von Nicod"). That formula is {K → [𝔉₀ → T]} → (U → T) with 𝔉₀ = (C̄ → (Q → P̄)) → {(C → (Q → R)) → ((P → Q) → (P → R))}: exactly 𝔊 for this 𝔉₀. I recognise in it Łukasiewicz's single axiom of the calculus with implication and negation, in his notation CCCpCqpCCCNrCsNtCCrCsuCCtsCtuvCwv (quoted from memory). So the proof of page 19 applies to it: it yields K and 𝔉₀.
* *Reconstruction:* K and 𝔉₀ yield the system S III of page 21. Put P for C in 𝔉₀: the premise P̄ → (Q → P̄) is an instance of K, and Frege's (P → (Q → R)) → ((P → Q) → (P → R)) remains. Put a proved formula for Q and C for R: the premises C → (Q → C) and P → Q are provable, and (C̄ → P̄) → (P → C) remains. This explains the odd-looking formula of page 16.
* The general theorem is of the kind proved by Tarski (1925) and reported by Łukasiewicz and Tarski (1930). The pages name nobody for it; whether the present form is Bernays's own I cannot tell from the folder.
* *Later use:* page 21 continues with systems in → and negation and says the completeness goes "nach demselben Prinzip, aber etwas mühsamer"; "Prinzip" refers to the argument of section 4. The formulas of 20/r09, r10, r18 return as group IV on page 22 (there in the form (A → B) → ((B → A) → (A ~ B))). A → (B → A & B) returns on page 41.
* *Depends on:* pages 6–9 (laws, normal forms), page 9 (stroke), page 15 (rules), page 16 (systems).

## 6. Letters and slips
* The variable called 𝔘 on page 17 occurs in 𝔉; on page 19 𝔘 is again used for a variable that does not occur in 𝔉. Two different variables with one name. If they were the same, line 3 of section 3 would fail. Harmless, since page 19 states the condition; an edition should note it.
* 18/r06 "durch Einsetzung **und** A → (B → A)", where one expects "in" or "aus"; the ink has "und".
* Struck-out trials on 19/r07–r08 and r13–r14 show the proof being arranged while he wrote.

## 7. Readings that bear on the content
* 17/r14–r15: the first stroke is the principal one, and C is the conclusion of the scheme, not a word of the sentence below it (doubts on the transcription).
* 17/r17: "Darin kommt 𝔘 nicht vor", said of 𝔄, 𝔅 (adds to the doubt on record). 17/r18: "irgend zwei Ausdrücke" for "eg".
* 18/r16: 𝔉 for the unread sign. 19/r12–r13: "andrerseits ergibt sich aus 𝔊 durch die Einsetzung von ℭ für 𝔙 und von 𝔉 für 𝔘 die Formel".

## 8. Open
* 20/r02: is the overwritten first sign "und"? An unscaled view of the paper would settle it. Nothing depends on it.
* 20/r13: the struck-out "A ~ B durch A" breaks off.
* 17/r18 "irgend": no certain example of the word in the gallery; one more transcribed "irgend" would settle this row and page 84.
