# Commentary on pages 68-71

In brief: a warning about existential import; the derivation of a formula that pulls (Ex) out of the hind member of an implication; the derived rules for putting the same prefix before both sides of an implication or an equivalence; the definition of **Überführbarkeit** (provability of 𝔄 ~ 𝔅), its replacement properties, and why it is stronger than mutual derivability.

"Text" marks what the page says, "Rec." what we supply. For the rules in force see outline.md.

## 1. The domain is not empty (p. 68 r01-r12)

Text: (x)A(x) → (Ex)A(x) tacitly presupposes that the domain has at least one thing. This is not Aristotle's presupposition. For Aristotle "all A are B" entails "some A are B", hence "there are A". Written as a schema this would be (x)(A(x) → B(x)) → (Ex)B(x), and that formula does not hold here; so Aristotle's universal judgement is not to be rendered by (x)(A(x) → B(x)).

Rec.: the first formula is the chain of (x)A(x) → A(a) and A(a) → (Ex)A(x). The second fails if A and B are both empty. Its hind member is weaker than "some A are B", which would be (Ex)(A(x) & B(x)); he had first written (Ex)A(x) and struck it out (r05). The point is unaffected.

## 2. (A → (Ex)B(x)) → (Ex)(A → B(x)) (p. 68 r13-r23)

1. B(a) → (A → B(a)), identical (r15)
2. (A → B(a)) → (Ex)(A → B(x)), starting formula for (Ex) (r16)
3. B(a) → (Ex)(A → B(x)), chain 1, 2 (r18)
4. (Ex)B(x) → (Ex)(A → B(x)), schema for (Ex) on 3 (r19)
5. ¬A → (A → B(a)), identical (r20)
6. ¬A → (Ex)(A → B(x)), chain 5, 2 (r21)
7. ¬A ∨ (Ex)B(x) → (Ex)(A → B(x)), schema of disjunction on 6, 4 (r22)
8. "Umformung": ¬A ∨ (Ex)B(x) to A → (Ex)B(x); the claim (r23)

The reasons are Rec., the lines are Text. Step 8 is one word at the lower edge, read before as "[in?] [Formeln?]". Step 6 needs a non-empty domain. Together with the easy converse this is the equivalence (Ex)(B → A(x)) ~ (B → (Ex)A(x)) of p. 73, used for the normal form.

## 3. Prefixing and exchanging all-signs (p. 69 r03-r21)

Text: from identical formulas with free variables one gets formulas with all-signs, for example A(a,b) ∨ ¬A(a,b), (y)(A(a,y) ∨ ¬A(a,y)), (x)(y)(A(x,y) ∨ ¬A(x,y)).

Exchange, for three variables:
1. (x)(y)(z)A(x,y,z) → (y)(z)A(a,y,z) (r10)
2. (y)(z)A(a,y,z) → (z)A(a,b,z) (r11)
3. (z)A(a,b,z) → A(a,b,c) (r12)
4. (x)(y)(z)A(x,y,z) → A(a,b,c), chain (r14)
5. → (x)A(x,b,c); → (z)(x)A(x,b,z); → (y)(z)(x)A(x,y,z), schema for (x) three times (r15-r17)

The reverse implication follows in the same way (Rec.). P. 62 had the case of two variables, with a renaming at the end; here the choice of bound variables avoids it. "Likewise for the existence signs" is Text without proof; by the duality remark one exchanges the sides of each implication and (x) with (Ex).

## 4. Binding on both sides (p. 69 r20-r26, p. 70 r01-r16)

Premise: 𝔄(a) → 𝔅(a). It stands in the ink at the left of p. 69 r20 and is missing in the transcription.

| all-sign | existence sign |
|---|---|
| (x)𝔄(x) → 𝔄(a) (r22) | 𝔅(a) → (Ex)𝔅(x) (r23) |
| (x)𝔄(x) → 𝔅(a) (r24) | 𝔄(a) → (Ex)𝔅(x) (r24) |
| (x)𝔄(x) → (x)𝔅(x) (r25) | (Ex)𝔄(x) → (Ex)𝔅(x) (r25) |

Condition (r26): a only at the argument places of the premise, x not in it.

P. 70 repeats this for three variables, from the inside out: 𝔄(a,b,c) → 𝔅(a,b,c), then (z), then (Ey), then (x), giving (x)(Ey)(z)𝔄 → (x)(Ey)(z)𝔅. He began with (x) and struck it out (r04): bound first, it would have been the innermost sign. The same holds for ~ (Text; Rec.: apply it to both implications). Consequence: if 𝔄(a,b,c) ~ 𝔅(a,b,c) is an instance of an identical formula, then (x)(Ey)(z)𝔄(x,y,z) ~ (x)(Ey)(z)𝔅(x,y,z); "wir können identische Umformungen auch hinter den All- und Seinszeichen ausführen".

## 5. Überführbarkeit (p. 70 r17 - p. 71 r14)

Text: in the propositional calculus replaceability is agreement of truth functions, which coincides in extension with provability of the equivalence. The second notion can be generalized.

**Definition.** 𝔄 is überführbar in 𝔅 if 𝔄 ~ 𝔅 is provable. It is reflexive, symmetric and transitive.

**Replacement.** If 𝔄 is a part of 𝔖 in the sense of the propositional calculus and 𝔗 arises by putting 𝔅 for 𝔄 everywhere, then 𝔖 is überführbar in 𝔗. That 𝔄 is überführbar in 𝔅 is presupposed and not said. Reasons given: the cases &, ∨ and negation; then the step from 𝔄(a), 𝔅(a) to (x)𝔄(x), (x)𝔅(x), which is section 4 for ~.

Rec.: these cases are the steps of an induction on the structure of 𝔖. The word induction is not used. Behind a quantifier one first replaces the bound variable by a free one not otherwise occurring, so that the condition on a is met.

## 6. Transformable is more than interderivable (p. 71 r15-r26)

Text: if 𝔄 is überführbar in 𝔅, each can be derived from the other. The converse fails.

* From A(a) to (x)A(x) and back; but (x)A(x) ~ A(a) is not derivable, since A(a) → (x)A(x) would be derivable.
* Already in the propositional calculus: from A comes ¬A by substitution, and A from ¬A; but A ~ ¬A is not derivable.

Rec. for the first: A(a) → (x)A(x) would give (Ex)A(x) → (x)A(x), false in a domain of two things; that this excludes a derivation is shown on pp. 82-84. For the second: ¬A, with ¬A put for A, gives ¬¬A, hence A. The cause is named at the top of p. 72: free variables. A derivation *from* A may substitute for the variables of A, an implication A → ... may not. In modern terms the deduction theorem fails for formulas with free variables under these rules. P. 72 then calls such formulas deduktionsgleich.

## 7. Where this belongs

Depends on: rules of pp. 63, 65-67, disjunction schema p. 40, completeness p. 24. Used later: p. 72 (Deduktionsgleichheit), pp. 73-77 (shifting signs, normal form), p. 76 (the three kinds of rules: one-sided derivability, mutual derivability, transformability), p. 79, p. 95 (Skolem normal form as an equality in deduction), pp. 118-119 (the notion replaced by an equivalence with bound formula variables).
The terms and the example are those later in print in Hilbert and Bernays; this is from memory, the book was not at hand.

## 8. Slips of the writer

* p. 71 r26: "und ¬A aus A" for "und A aus ¬A"; the bar stands on the wrong letter.
* p. 71 r05-r08: the premise 𝔄 überführbar in 𝔅 is left out.
* p. 68 r08: (Ex)B(x), where the sentence leads one to expect (Ex)(A(x) & B(x)) (loose, not false).

## 9. Doubts about the transcription

* p. 68 r01.3: formula variable A, not 𝔄.
* p. 69 r20: the formula 𝔄(a) → 𝔅(a) is missing.
* p. 71 r03: "Eigenschaften der „Überführbarkeit“" for "Eigenschaft der „überführbar“".

## 10. Open

* p. 69, a last row below r26, cut by the photograph: a remark naming a and x, with an exclamation mark. A photograph showing the lower edge would settle it.
* "mögen" (p. 70 r02, twice): fits, but no sample of the word is in the folder.
* p. 71 r26, first word: und or aus; the two outlines are nearly alike.
* p. 71 r09, the struck beginning: not read.
