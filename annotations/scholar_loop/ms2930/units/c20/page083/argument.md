# Page 83: two-valued identical formulas; every derivable formula is one (beginning)

S1 (r01, r02). *Notation:* for prime formulas A(1), B(2), B(1,2) one writes A₁, B₂, B₁₂. They now count as propositional variables.

S2 (r03 to r06). *Definition.* A formula of the predicate calculus is two-valued identical if by *every such* replacement (every choice of 1 or 2 for the free variables, p. 82 S9) it goes over into an identical formula, i.e. one identical in the variables A, B, A₁, B₁, B₂, ... **holds** with the ink (jede solche inserted; B₁ where the transcription has A₂).

S3 (r07). *First example:* (Ex)(y)A(x,y) → (y)(Ex)A(x,y) (derived on p. 77). As the text stands the formula is missing: **gap**, closed by the ink.

S4 (r08). Outer signs replaced: ((y)A(1,y) ∨ (y)A(2,y)) → ((Ex)A(x,1) & (Ex)A(x,2)). **holds**

S5 (r09). Inner signs replaced: (A₁₁ & A₁₂) ∨ (A₂₁ & A₂₂) → (A₁₁ ∨ A₂₁) & (A₁₂ ∨ A₂₂). **holds**

S6 (r10). This is an identical formula. **holds**: A₁₁ & A₁₂ gives the left members of both disjunctions, A₂₁ & A₂₂ the right ones.

S7 (r11, r12). ¬(x)A(x) ~ (Ex)¬A(x) becomes ¬(A₁ & A₂) ~ ¬A₁ ∨ ¬A₂ (De Morgan). **holds**

S8 (r13, r14). (x)(A ∨ B(x)) ~ A ∨ (x)B(x) becomes (A ∨ B₁) & (A ∨ B₂) ~ A ∨ (B₁ & B₂) (distributive law). **holds**

S9 (r15 to r18). *General consideration, axioms:* (x)A(x) → A(a) becomes A₁ & A₂ → A₁ and A₁ & A₂ → A₂, for the two choices of a; both identical. **holds.** The dual axiom gives A₁ → A₁ ∨ A₂, A₂ → A₁ ∨ A₂ (reconstruction).

S10 (r19, r20). *Schema:* if 𝔄 → 𝔅(1) and 𝔄 → 𝔅(2) are both identical, so is 𝔄 → 𝔅(1) & 𝔅(2). **holds** (𝔄 does not contain a, so it is the same in both). Dual schema: from 𝔅(1) → 𝔄 and 𝔅(2) → 𝔄 follows 𝔅(1) ∨ 𝔅(2) → 𝔄 (reconstruction). The conclusion of the induction stands on p. 84.
