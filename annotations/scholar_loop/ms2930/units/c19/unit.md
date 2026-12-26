# Pages 76-79: the derived rules of the predicate calculus, collected and applied

R marks my reconstruction; everything else is on the paper. ⊢ : derivable. Free variables a, b, c; bound x, y, z, u; Latin capitals formula variables, German capitals arbitrary formulas.

## What the pages do

They close the technical part on the predicate calculus that began on p. 58. Page 76 sorts the derived rules by the strength of the relation between the formulas; page 77 uses them on one example of a prenex normal form and shows that the form is not unique; pages 77-78 derive some much used formulas; page 79 lists the rules in six points. From p. 80 on they are applied to theories; the decision problem (pp. 92-101) works throughout with the normal form set up here, and p. 115 repeats the list for the calculus of second order.

Basis (p. 63): identical formulas, modus ponens, (x)A(x) → A(a), A(a) → (Ex)A(x), substitution, renaming, and the schemes

    (∀)  𝔄 → 𝔅(a)  /  𝔄 → (x)𝔅(x)        (∃)  𝔅(a) → 𝔄  /  (Ex)𝔅(x) → 𝔄

with a only at the marked places and x not in 𝔅(a). In (∀) there may be several antecedents or none (p. 67).

## 1. Three relations between formulas (p. 76)

1. **One-sided derivability** (r04-r12). 𝔄(a,b,c) ⊢ (x)(Ey)(z)𝔄(x,y,z); 𝔄(a,b) → 𝔅(a,b) ⊢ (Ex)(y)𝔄(x,y) → (Ex)(y)𝔅(x,y); the same with ~. Example: from A(a) ~ ¬¬A(a) follow (x)A(x) ~ (x)¬¬A(x) and the like for (Ex).
2. **Mutual derivability, "deduction-equality"** (r13-r14): 𝔄(a,b,c) and (x)(y)(z)𝔄(x,y,z).
3. **Transformability ("Überführbarkeit")** (r15-r29): 𝔄 ~ 𝔅 is itself derivable. It implies 2; the converse fails: A(a) and (x)A(x) are deduction-equal, but A(a) → (x)A(x) is not derivable (p. 71).

This is the distinction between a rule and a conditional formula: 𝔄 ⊢ 𝔅 does not give ⊢ 𝔄 → 𝔅 when free variables of 𝔄 are bound on the way.

Transformations listed (𝔄 without x):

| rows | formula | proof |
|---|---|---|
| r16-18 | (x)(y)𝔄 ~ (y)(x)𝔄; (Ex)(Ey)𝔄 ~ (Ey)(Ex)𝔄 | p. 62 |
| r19, r23-24 | (x)(𝔄 → 𝔅(x)) ~ 𝔄 → (x)𝔅(x); same with (Ex) | p. 73 |
| r22, r23-24 | (x)(𝔄 ∨ 𝔅(x)) ~ 𝔄 ∨ (x)𝔅(x); same with (Ex) | p. 73 |
| r25 | the same for & | p. 72 |
| r26 | (x)(𝔄(x) & 𝔅(x)) ~ (x)𝔄(x) & (x)𝔅(x) | p. 74 |
| r27 | (Ex)(𝔄(x) ∨ 𝔅(x)) ~ (Ex)𝔄(x) ∨ (Ex)𝔅(x) | p. 74 |
| r28 | ¬(x)𝔄(x) ~ (Ex)¬𝔄(x) | p. 75 |
| r29 | ¬(Ex)𝔄(x) ~ (x)¬𝔄(x) | p. 75 |

The underlined remark r20-r21, "mind the collision of variables", is the side condition "x not in 𝔄". The (Ex) cases for → and ∨ need a non-empty domain (R; p. 68 states the presupposition).

## 2. A prenex normal form, two ways (p. 77, r02-r13)

1. (x)(Ey)𝔅(x,y) → (Ex)(z)ℭ(x,z). [r03]
2. (Ex)(y)¬𝔅(x,y) ∨ (Ex)(z)ℭ(x,z). [r04; → into ¬…∨, bar moved in]

*First way.*
3. (Ex)(y)¬𝔅(x,y) ∨ (Eu)(z)ℭ(u,z). [r06; renaming]
4. (Ex)(y)(Eu)(z)(¬𝔅(x,y) ∨ ℭ(u,z)). [r07; rule 4 below, read backwards]

"Great freedom in the order of the prefixed signs. It is only necessary that (Ex) stands before (y) and (Eu) before (z)" [r08-r09]. R: (Ex)(y) and (Eu)(z) belong to members with separate variables and can be interleaved in any way: 6 of the 24 orders.

*Second way*, from line 2:
5. (Ex)((y)¬𝔅(x,y) ∨ (z)ℭ(x,z)). [r11; (Ex) over a disjunction, rule 5 backwards]
6. (Ex)(y)(z)(¬𝔅(x,y) ∨ ℭ(x,z)). [r12]

"Here one can, if desired, bring the implication in again" [r12-r13]: R: (Ex)(y)(z)(𝔅(x,y) → ℭ(x,z)). A struck arrow in r12 shows that he had begun so.

4 and 6 are transformable into each other but differ in matrix and in the number of signs: a prenex normal form is not a canonical form. The lesson about equal letters is double: on the first way they are an obstacle and must be renamed, on the second they are what is needed.

## 3. Some important formulas

**(a) (Ex)(y)A(x,y) → (y)(Ex)A(x,y)** [p. 77 r15-r19; given backwards, with the reductions stated]
1. A(a,b) → (Ex)A(x,b) [r19]
2. (y)A(a,y) → A(a,b); chain: (y)A(a,y) → (Ex)A(x,b) (R)
3. (y)A(a,y) → (y)(Ex)A(x,y) [r17; (∀) on b; "follows at once" = rule 2]
4. the formula [r15; "it suffices to prove" line 3: (∃) on a]

**(b) (x)(y)A(x,y) → (x)A(x,x)** [p. 78 r02-r05]: (x)(y)A(x,y) → A(a,b); substitution: → A(a,a); (∀): → (x)A(x,x).

**(c) (x)(A(x) → B(x)) → ((x)A(x) → (x)B(x))** [p. 78 r06-r15, complete in the text]
1. (x)(A(x) → B(x)) → (A(a) → B(a)) [r08]
2. A(a) → ((x)(A(x) → B(x)) → B(a)) [r10, exchange]
3. (x)A(x) → A(a) [r11]
4. (x)A(x) → ((x)(A(x) → B(x)) → B(a)) [r13, chain; line r12]
5. (x)A(x) → ((x)(A(x) → B(x)) → (x)B(x)) [r14, (∀) behind two antecedents]
6. the formula [r15, "exchange of the antecedents"]

**(d) (x)(A(x) → B(x)) → ((Ex)A(x) → (Ex)B(x))** [r07; "correspondingly", r15]. R: from line 2 and B(a) → (Ex)B(x): A(a) → ((x)(A(x) → B(x)) → (Ex)B(x)); (∃) on a; exchange. Unlike (c) it needs the scheme (∃), not (∀).

**(e) Formulas for the figures of inference** [r16-r20]; stated, the inferences were made on p. 61:
(x)(A → B) & (x)(B → C) → (x)(A → C), and (x)(A → B) & (Ex)(A & C) → (Ex)(B & C). R: each follows from line 1 of (c), chain or conjunction rule inside, and (∀) or (∃) at the end. Page 98 tests the second type by the decision procedure.

**(f) (x)(A(x) → B) ~ ((Ex)A(x) → B)** and **(Ex)(A(x) → B) ~ ((x)A(x) → B)** [r21-r22]. "Comparison, both times, by setting up the normal form on both sides of the equivalence" [r24; an arrow leads there from both formulas]. R: both sides of the first become (x)(¬A(x) ∨ B), both sides of the second (Ex)(¬A(x) ∨ B). The change of sign comes from the negation hidden in the antecedent.

## 4. The list of rules (p. 79)

The expert had transcribed only the numbers 2-6 with the first and last line. The text now read from the ink:

> Zusammenstellung der Regeln. 1) Bindung der freien Variablen durch vorgesetzte Zeichen. 𝔄(a,b) / (x)(Ey)𝔄(x,y). Der Prozess lässt sich rückgängig machen, wenn nur Allzeichen vorgesetzt sind; also Übergang von (x)(y)𝔄(x,y) zu 𝔄(a,b).
> 2) Vorsetzen von Allzeichen bzw. Seinszeichen auf beide Seiten einer Implikation oder einer Äquivalenz. Folgerung: Ausführbarkeit von Umformungen hinter All- und Seinszeichen.
> Umformungen („Überführbarkeit“) {
> 3) Vertauschung aufeinander folgender Allzeichen bzw. aufeinander folgender Seinszeichen.
> 4) Verteilung vorne [voran] stehender Zeichen auf Glieder mit getrennten Variablen.
> 5) Verteilung von Allzeichen auf Konjunktionsglieder, von Seinszeichen auf Disjunktionsglieder. }
> 6) Bildung der Negation.
> Hiermit Herstellung der Normalform.

* Rule 1 is the one-sided relation, with its two-sided special case; rule 2 the passage behind signs; the brace makes 3-5 equivalences. Rule 6 is one too, but stands outside the brace.
* Corollary to 2: from 𝔄(a) ~ 𝔅(a) one gets (x)𝔄(x) ~ (x)𝔅(x) and (Ex)𝔄(x) ~ (Ex)𝔅(x); with p. 71 this is the replacement theorem for the predicate calculus.
* Rule 4 against rule 5: in 4 each variable occurs in one member only and any sign may go over & and ∨; in 5 the variable occurs in both, and then only (x) with & and (Ex) with ∨.
* Normal form (R): remove →, ~; bars inwards by 6, behind signs by 2; make bound variables distinct; signs outwards by 4, or by 5 to save signs. That every formula has such a form is claimed by the last line, not proved; the proof is an induction on the structure. Renaming is used on p. 77 but is not in the list.

## Source and departures

General knowledge, not checked against the books: formulas (a)-(f), the calculus and the prenex form are in Hilbert and Ackermann (1928), ch. III. The three-fold order one-sided / deduction-equal / transformable, and the stress on what may be done behind the signs, look like Bernays's own arrangement; the same concepts under the same names return in Hilbert and Bernays I, § 4.

## Slips and corrections of the writer

p. 77 r12 arrow corrected to ∨; r15 (x)(Ey) corrected to (y)(Ex); r19 first argument corrected; p. 78 r07 (Ex) written over (x), r09 a false start struck, r22 a struck sign before (Ex). No uncorrected mathematical slip on the four pages.

## Open

* p. 77 r05, three struck outlines after line 2: not read. Another struck remark with the same words would settle it.
* p. 77 r08.7, p. 79 r13: voran or vorne; same sense.
* p. 79 r16: Bildung or Bindung der Negation; the outlines coincide; sense and p. 115 speak for Bildung.
* p. 76 r20: "achten" fits outline and sense, but no cutting exists.
* p. 78 r21: a thick dot before ~, blot or separating sign.
