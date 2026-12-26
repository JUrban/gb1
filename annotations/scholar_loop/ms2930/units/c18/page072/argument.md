# Page 72: deduktionsgleich, überführbar; the rule for (x) before a conjunction

Notation: F ~ G equivalence; "F convertible into G" (überführbar) means ⊢ F ~ G (p. 71). A, B, A(a) are formula
variables, B contains no bound x. Schema (∀): from 𝔄 → 𝔅(a), a only at the place shown, infer 𝔄 → (x)𝔅(x).
Schema (∃): from 𝔅(a) → 𝔄, same condition, infer (Ex)𝔅(x) → 𝔄. Substitution for formula variables is a rule.

* **S1** (r01) *holds.* The matter just shown on p. 71 (A(a) and (x)A(x) are derivable from each other, yet
  A(a) → (x)A(x) is not derivable) depends essentially on free variables. Reconstruction: with a free individual or
  formula variable, "G derivable from F" may use generalisation or substitution on F, so the deduction theorem fails.
  If F has no free variables, F ⊢ G does give ⊢ F → G.
* **S2** (r02-r04) *holds.* Definition by name: two formulas are "deduktionsgleich" if each is derivable from the
  other. This is a kind of agreement (r04) and divides formulas into classes. The definition itself is not written
  out; it is taken from pp. 71 and 76 ("gegenseitige Ableitbarkeit").
* **S3** (r05-r07) *holds, proof not given.* In the propositional calculus there are just two classes: the identical
  formulas and the rest. Reconstruction: identical formulas are all derivable, hence derivable from each other. If F
  is not identical, p. 30 shows that adding F makes every formula derivable; so any two non-identical formulas are
  derivable from each other. An identical formula never yields a non-identical one.
* **S4** (r08, r09) *holds.* Identical formulas are moreover replaceable by each other.
* **S5** (r10, r11) *holds.* In general any two derivable formulas are convertible: from ⊢ F and ⊢ G follow
  ⊢ F → G and ⊢ G → F by A → (B → A), hence ⊢ F ~ G. The inserted word "ableitbare" carries the statement.
* **S6** (r12) heading. Read "Besondere Regeln der Überführbarkeit" (doubt about "Also").
* **S7** (r14-r21) *holds.* First half of (x)(A(x) & B) ~ (x)A(x) & B:
  1. A(a) & B → A(a), axiom (r14). 2. (x)(A(x) & B) → (x)A(x), putting (x) on both sides, p. 69 (r15).
  3. A(a) & B → B (r17). 4. (x)(A(x) & B) → B: chain (x)(A(x) & B) → A(a) & B → B (r19).
  5. (x)(A(x) & B) → (x)A(x) & B, schema of the conjunction from 2 and 4 (r21).
* **S8** (r22-r28) *holds.* Converse:
  1. A(a) → (B → A(a) & B) (r22). 2. (x)A(x) → A(a) (r23). 3. (x)A(x) → (B → A(a) & B), chain (r25).
  4. (x)A(x) → (B → (x)(A(x) & B)) (r26). Between 3 and 4: import B, apply (∀), export; the page skips this, but
  p. 67 r01 allows several antecedents. 5. (x)A(x) & B → (x)(A(x) & B), importation (r27).
  6. The equivalence, from S7.5 and S8.5 (r28). In r25 and r26 the outer bracket after the first arrow is missing.
* **S9** (r16, r18; right halves of r22, r23, r25) *holds.* "The transitions all go through for (Ex) too." First half
  (reconstruction): from r14 (Ex)(A(x) & B) → (Ex)A(x) by p. 69; from r17 by (∃) (Ex)(A(x) & B) → B; hence
  (Ex)(A(x) & B) → (Ex)A(x) & B. Second half (written at the right): A(a) → (B → (Ex)(A(x) & B)), from r22 and
  A(b) → (Ex)A(x); then (∃) and importation give (Ex)A(x) & B → (Ex)(A(x) & B).
