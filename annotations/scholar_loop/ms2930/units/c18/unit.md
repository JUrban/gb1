# Commentary on pp. 72-75: equality of deduction, and the rules of conversion for the quantifiers

Signs of the commentary: ¬ for his bar, ⊢ for derivable. Row numbers are those of `text.md`.

## 1. What the pages do
Page 71 defined: 𝔄 is *überführbar* into 𝔅 if ⊢ 𝔄 ~ 𝔅, and showed that derivability of each from the other is weaker.
Page 72 names the weaker relation *deduktionsgleich*, says what the two amount to, and then opens the list of
conversions that carries quantifiers across &, →, ∨ and ¬. The list ends on p. 75 with the announcement of the normal
form. Every equivalence is proved as two implications in the calculus of p. 63; truth values are not used.

## 2. The two relations (p. 72 r01-r11)
* Defined by name: *deduktionsgleich*, each derivable from the other (wording from pp. 71, 76; here only the term).
* Claimed: in the propositional calculus there are two classes, the identical formulas and the rest. Not proved here.
  Reconstruction from p. 30: a non-identical formula, added as an axiom, makes every formula derivable by substitution.
* Claimed: any two *derivable* formulas are convertible, by A → (B → A). The word "derivable" was put in above a
  deletion; without it the sentence would be false (A and ¬A, p. 71).
* The difference of the relations comes from free variables (r01): generalisation and substitution act on premisses.

## 3. The conversions
B stands for a formula without x.

| | equivalence | proof on the page | rows |
|---|---|---|---|
| K1 | (x)(A(x) & B) ~ (x)A(x) & B | complete | 72 r14-r28 |
| K2 | (Ex)(A(x) & B) ~ (Ex)A(x) & B | second half; first by the remark "die Übergänge gehen alle auch für (Ex)" | 72 r16, r18, r22-r25 right |
| K3 | (x)(B → A(x)) ~ (B → (x)A(x)) | complete | 73 r02-r07 |
| K4 | (x)(B ∨ A(x)) ~ (B ∨ (x)A(x)) | stated after K3 | 73 r08 |
| K5 | (Ex)(B ∨ A(x)) ~ (B ∨ (Ex)A(x)) | "Aufgabe!" | 73 r10, r11 |
| K6 | (Ex)(B → A(x)) ~ (B → (Ex)A(x)) | "daraus umgekehrt" | 73 r12, r13 |
| K7 | (x)(A(x) & B(x)) ~ (x)A(x) & (x)B(x) | complete, converse in two ways | 74 r06-r24 |
| K8 | (Ex)(A(x) ∨ B(x)) ~ (Ex)A(x) ∨ (Ex)B(x) | both halves, as the dual of K7 | 74 r25-r30 |
| K9 | ¬(Ex)A(x) ~ (x)¬A(x) | complete | 75 r11-r22 |
| K10 | ¬(x)A(x) ~ (Ex)¬A(x) | complete | 75 r10-r17 |

**K1.** (1) A(a) & B → A(a). (2) (x)(A(x) & B) → (x)A(x). (3) A(a) & B → B. (4) (x)(A(x) & B) → B. (5) (x)(A(x) & B) →
(x)A(x) & B, r14-r21. (6) A(a) → (B → A(a) & B). (7) (x)A(x) → A(a). (8) (x)A(x) → (B → A(a) & B). (9) (x)A(x) → (B →
(x)(A(x) & B)). (10) (x)A(x) & B → (x)(A(x) & B), r22-r27. From (8) to (9) the schema is used under two antecedents (p. 67).

**K3.** (1) (x)(B → A(x)) → (B → A(a)); (2) → (B → (x)A(x)); (3) (x)A(x) → A(a); (4) (B → (x)A(x)) → (B → A(a));
(5) → (x)(B → A(x)).

**K4** (reconstruction): ¬B for B in K3; ¬B → C is convertible into B ∨ C, also behind (x).
**K5** (reconstruction, the exercise): → from B → B ∨ (Ex)A(x) and A(a) → B ∨ (Ex)A(x), schema of ∨, schema of (Ex).
← from B → (Ex)(B ∨ A(x)) and (Ex)A(x) → (Ex)(B ∨ A(x)). **K6** from K5 with ¬B for B. With (x) the implication comes
first and gives the disjunction, with (Ex) the order is reversed; I take "umgekehrt" (73 r12) to mean this. The first of
the two antecedents in ← uses an instance A(a) without knowing one: the non-empty domain of p. 68.

**K7.** → as K1 (1), (2) for both members. ← first way: from A(a) → (B(a) → A(a) & B(a)) by chains with (x)A(x) → A(a)
and (x)B(x) → B(a), the schema under two antecedents, importation. ← "simpler": (x)A(x) & (x)B(x) → A(a) & B(a), then the schema.

**K8 and duality.** In the margin: the first half of K7 "is dually convertible (so the derivation below need not be given
explicitly)" and the short proof of the second half "is dualisable" (74 r08, r11, r12, r23, with two new readings).
Exchange (x) with (Ex), & with ∨ and the sides of →. Then r07-r11 give r27-r30, which stand in angular brackets, and the
short proof gives r25, r26. The longer proof does not dualise in this way, since it contains nested implications.
That is a real reason, besides length, for the second proof; the text gives the remark, the reason is mine.

**K9, K10.** (1a) ¬(Ex)A(x) → (x)¬A(x): contraposition of A(a) → (Ex)A(x), schema. (2a) (Ex)¬A(x) → ¬(x)A(x): the same from
(x)A(x) → A(a). (1b) (x)¬A(x) → ¬(Ex)A(x): contraposition of (2a), ¬A for A, double negation removed behind (Ex).
(2b) ¬(x)A(x) → (Ex)¬A(x): contraposition of (1a), ¬A for A, double negation removed behind (x). So the "b" halves come
from the "a" halves of the other law. Only (2b) needs ¬¬C → C in earnest (my remark; the page does not raise it).

**Limits** (74 r34). (x) does not distribute over ∨, nor (Ex) over &, if both members contain x. Stated without a
counterexample. Two things, one A only and the other B only, refute both (reconstruction). One implication holds in
each case; he does not say so.

## 4. Examples
* 73 r15-r22: (x)(Ey)(z)(𝔄(x) & 𝔅(y,z) & ℭ) ~ (x)𝔄(x) & (Ey)(z)𝔅(y,z) & ℭ. He starts at the innermost quantifier, with
  free a, b for the outer variables, and binds them step by step: the rule of p. 70 at work.
* 75 r04-r07: (Ex)(Ey) distributed over ∨. 75 r23, r24: ¬(x)(Ey)𝔄(x,y) ~ (Ex)(y)¬𝔄(x,y).

## 5. Before and after
Needed: p. 63 (axioms, schemata), p. 65 (importation, contraposition), p. 67 (several antecedents), pp. 69-71 (binding on
both sides, replacement), p. 68 (non-empty domain, for one half of K5 and of K6), p. 30. Used: p. 76 (recapitulation), p. 77 (normal form),
p. 78 (the two forms (x)(A(x) → B) and (Ex)(A(x) → B), missing here), p. 97 (splitting into elementary formulas),
p. 118 (with bound formula variables "deduktionsgleich" becomes an equivalence and can be dispensed with).
The matter is that of Hilbert and Ackermann 1928, ch. III; the emphasis on conversion as a relation of its own, set
against equality of deduction, is Bernays's (cf. Hilbert and Bernays I, § 4). Comparison from memory.

## 6. Slips of the writer
Brackets missing after the first arrow in 72 r25, r26 and before "(x)A(x)" in 74 r23; "Aa & Ba" in 74 r22. Label (1a)
stands one row above the formula it names. None affects the argument.

## 7. Readings
* Changed (machine rows, p. 74): r11.3 "untere Ableitung" (85), r23.4 "dualisierbar" (75), r05.1 "Besondere" (60).
* Doubts about the transcription: 72 r12.1 "Besondere (Regeln der Überführbarkeit)" instead of "Also" (72); Seinszeichen
  instead of Einszeichen, 74 r03, r04 (70; same outline, uniform rendering); "folgende", 75 r03; typing slips Auftrete,
  dedutkionsgleich, durche, Zeihen; formulas without token in 75 r04 and r23.
* Open: whether 72 r12.1 and 74 r05.1, clearly one and the same outline, are "besonder-". Another
  "besondere" in a transcribed row would settle it; the folder has only one cutting of "besonders". 72 r28.1 "man" is
  supported by the sentence more than by the ink. 74 r34.13 "werden" or "wird" cannot be told apart.
