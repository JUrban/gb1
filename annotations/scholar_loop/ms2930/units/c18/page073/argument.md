# Page 73: the same for implication and disjunction; an example

* **S1** (r02, r03) *holds.* (x)(B → A(x)) → (B → A(a)), instance of (x)C(x) → C(a). With B imported, (∀), export:
  (x)(B → A(x)) → (B → (x)A(x)).
* **S2** (r04-r06) *holds.* (x)A(x) → A(a); prefix B on both sides: (B → (x)A(x)) → (B → A(a)); (∀):
  (B → (x)A(x)) → (x)(B → A(x)). r06 writes only the right side.
* **S3** (r07) *holds.* (x)(B → A(x)) ~ (B → (x)A(x)).
* **S4** (r08) *holds.* (x)(B ∨ A(x)) ~ (B ∨ (x)A(x)). The step is not explained. Reconstruction: put ¬B for B in r07
  and use that ¬B → C is convertible into B ∨ C, also behind (x) (p. 70). This needs the classical negation axioms;
  the half (B ∨ (x)A(x)) → (x)(B ∨ A(x)) does not.
* **S5** (r10, r11) *holds; proof left as an exercise by the writer* ("Aufgabe!"). For (Ex) one first proves
  (Ex)(B ∨ A(x)) ~ (B ∨ (Ex)A(x)). Reconstruction:
  → : B → B ∨ (Ex)A(x); A(a) → (Ex)A(x) → B ∨ (Ex)A(x); schema of the disjunction: B ∨ A(a) → B ∨ (Ex)A(x); (∃).
  ← : B → B ∨ A(a) → (Ex)(B ∨ A(x)), here a non-empty domain is used; A(a) → B ∨ A(a) → (Ex)(B ∨ A(x)), by (∃)
  (Ex)A(x) → (Ex)(B ∨ A(x)); schema of the disjunction.
* **S6** (r12, r13) *holds.* "From this conversely": with ¬B for B, (Ex)(B → A(x)) ~ (B → (Ex)A(x)). "Conversely",
  because for (x) the implication came first and gave the disjunction. The harder half stood already on p. 68.
* **S7** (r14) *holds.* The formulas are used by substitution (any formulas for A and B); other bound variables may
  replace x (renaming).
* **S8** (r15) example (x)(Ey)(z)(𝔄(x) & 𝔅(y,z) & ℭ). Dots under (z) mark the innermost quantifier.
* **S9** (r16-r22) *holds.* From inside to outside, free variables standing in for the bound ones still to come:
  1. (z)(𝔄(a) & 𝔅(b,z) & ℭ) ~ 𝔄(a) & (z)𝔅(b,z) & ℭ (r16, r17), r28 of p. 72 with 𝔄(a) & ℭ for B.
  2. (Ey) before both sides (p. 70): (Ey)(z)(𝔄(a) & 𝔅(y,z) & ℭ) ~ (Ey)(𝔄(a) & (z)𝔅(y,z) & ℭ) (r18, r19).
  3. ~ 𝔄(a) & (Ey)(z)𝔅(y,z) & ℭ by the (Ex)-rule (r20). 4. (x) before both sides (r21).
  5. ~ (x)𝔄(x) & (Ey)(z)𝔅(y,z) & ℭ (r22). Every quantifier now stands before the one factor that contains its variable.
