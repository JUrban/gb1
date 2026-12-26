# Page 20: end of the one-formula proof; why finitely many formulas suffice

* **S1** (page 19 r20, r00, `holds`). 𝔙 → 𝔉 for 𝔙 in 𝔊: {(C → (D → C)) → (𝔉 → (𝔙 → 𝔉))} → (𝔘 → (𝔙 → 𝔉)).
* **S2** (r01, `holds`). Schlußschema with page 19 r19: 𝔘 → (𝔙 → 𝔉).
* **S3** (r02–r04, `holds`). Put ℭ for 𝔘 and for 𝔙: ℭ → (ℭ → 𝔉); ℭ is derived, so two applications of the Schlußschema give **𝔉**.
* **S4** (r05–r06, `holds`). So 𝔊 yields 𝔉 and K, and hence (page 18) 𝔄 and 𝔅.
* **S5** (r07, claim; no proof in the text). Extension to finitely many formulas. *Reconstruction:* if 𝔊ₙ yields 𝔄₁, …, 𝔄ₙ, apply the construction to the two formulas 𝔊ₙ, 𝔄ₙ₊₁. If all 𝔄ᵢ are identical, so is every 𝔊ₙ.
* **S6** (r08, claim). Consideration that finitely many formulas are enough to derive all identical formulas. The following rows give only the list of formulas.
* **S7** (r09–r10). (A ~ B) → (A → B), (A ~ B) → (B → A): an equivalence can be used in both directions by the Schlußschema.
* **S8** (r11–r12). In place of the *replaceability* of truth-functionally equal expressions, *equivalences* as formulas: the laws of calculation for &, ∨ and those for negation.
* **S9** (r13). (A → B) ~ (Ā ∨ B). Beside it, struck out: "Ersetzung von A ~ B durch A …, A → B durch Ā ∨ B", the same as a replacement rule.
* **S10** (r14–r17). (A ~ B) → (Ā ~ B̄); (A ~ B) → ((A & C) ~ (B & C)); → ((C & A) ~ (C & B)); likewise for ∨ and for →. They carry an equivalence from a part to the whole.
* **S11** (r18). ((A → B) & (B → A)) → (A ~ B).
* **S12** (r15–r16, right column behind a vertical line). (A ∨ Ā) ∨ B and A → (B → A & B): the finish, for one conjunct and for joining the conjuncts.

**The argument that the list serves (reconstruction; `gap` in the text).** Let 𝔗 be identical, without ~. By r13 and the laws, 𝔗 goes over into a conjunctive normal form 𝔑 through expressions 𝔗 = 𝔗₀, 𝔗₁, …, 𝔗ₘ = 𝔑, each step replacing one part by an equal one. By S10 every 𝔗ᵢ ~ 𝔗ᵢ₊₁ is derivable. As 𝔗 is identical, each conjunct of 𝔑 contains some variable and its negation; by the laws for ∨ the conjunct can be brought to the form (A ∨ Ā) ∨ B, an instance of S12 (if there is no other member, double A ∨ Ā by the law A ∨ A ~ A). A → (B → A & B) joins the conjuncts: 𝔑 is derivable. Going back along the chain with (A ~ B) → (B → A) gives 𝔗. No transitivity or symmetry of ~ is needed. *With ~ inside 𝔗:* all ~-free identical formulas are now at hand, among them those by which (X ~ Y) ~ ((X → Y) & (Y → X)) follows from r09, r10, r18; the congruence for ~ follows in the same way; so ~ can be removed first. All starting formulas are finite in number: done, given that the unspecified "Rechengesetze" contain the commutative, associative, distributive and idempotent laws, double negation and De Morgan.
