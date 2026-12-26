# Page 85 (Bernays's p. 88): schema gives axiom; induction from 1; least number and choice in place of induction

* **S1** (r00–r03) With 𝔉b = (a)(Aa → Aa') → (A0 → Ab): 𝔉0 by the propositional calculus alone (P → (Q → Q)); 𝔉b → 𝔉b' by the formula (a)(Aa → Aa') → (Ab → Ab'). **holds**. Schema gives 𝔉a, i.e. the axiom of page 82 r13 after joining the premises.
* **S2** (r04) 1 for 0', 2 for 0''. **holds**.
* **S3** (r05–r06) Induction starting from 1: from 𝔎1 and 𝔎a → 𝔎a' one gets a ≠ 0 → 𝔎a. (𝔎 is here any formula, not the 𝔎_A of page 84.) **holds** by S4–S6.
* **S4** (r07–r08) Put 𝔄a for 𝔎(a'). Then 𝔄a → 𝔄a' (from 𝔎a → 𝔎a' with a' for a) and 𝔄0 (this is 𝔎1); the schema gives 𝔎(a'). **holds**. The equality sign is a stipulation about formulas.
* **S5** (r09) a ≠ 0 → a = (δa)' by complete induction. **holds**: case 0 by 0 = 0; step by δ(a') = a, without using the induction hypothesis.
* **S6** (r10–r11) From it a ≠ 0 → (𝔎(δa)' → 𝔎a), premises exchanged 𝔎(δa)' → (a ≠ 0 → 𝔎a). With δa for a in 𝔎(a') the claim follows. **holds**.
* **S7** (r12–r13) Remark: the existence of the least number, Ab → (Ea)𝔄a, was proved with the help of induction. **holds** now that the small raised sign is read as the auxiliary verb; as read before ("and") the sentence had no verb: conflict.
* **S8** (r13–r15) Conversely, as remarked earlier (p. 8: axioms for <, no. 4), one can take the least-number principle as axiom in place of induction; but then one *must* introduce a ≠ 0 → a = (δa)' as an axiom. **holds**, and mathematically right: the principle also holds e.g. in ω + ω, where induction fails; what excludes this is that every a ≠ 0 is a successor.
* **S9** (r16–r19) A weaker assumption suffices. Logical contraposition of the induction axiom: ¬Ab → ¬A0 ∨ (Ea)(Aa & ¬Aa'); with ¬A for A: Ab → A0 ∨ (Ea)(¬Aa & Aa'). **holds** (de Morgan, ¬(a)(Aa → Aa') ⇄ (Ea)(Aa & ¬Aa'); double negations dropped).
* **S10** (r20–r22) This formula is provable if there is a function ε_a Aa with Ab → Aε_a Aa and ε_a Aa = b' → ¬Ab, provided we also have a ≠ 0 → a = (δa)'. **holds**. Reconstruction: assume Ab, e := ε_a Aa, so Ae. If e = 0, then A0. If e ≠ 0, then e = (δe)', the second property gives ¬A(δe), while A((δe)'); hence (Ea)(¬Aa & Aa').
* **S11** (margin of r21–r22) The writer calls the second property a sharpening of the logical choice axiom. **holds**. It says only that the predecessor of the chosen thing lacks A: weaker than being the least.
