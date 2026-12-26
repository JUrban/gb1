# Page 18: 𝔉 and A → (B → A) yield 𝔄 and 𝔅

Write K for A → (B → A). 𝔉 = [𝔄 → (𝔅 → 𝔘)] → 𝔘, with 𝔘 not in 𝔄, 𝔅.

* **S1** (page 17 r19, r01–r02, claim). From 𝔉 and K both 𝔄 and 𝔅 can be derived.
* **S2** (r03–r04, `holds`). 𝔘 := 𝔄 in 𝔉: [𝔄 → (𝔅 → 𝔄)] → 𝔄. (𝔄 and 𝔅 remain unchanged because 𝔘 is not in them.)
* **S3** (r05–r06, `holds`). Substitution in K (A := 𝔄, B := 𝔅): 𝔄 → (𝔅 → 𝔄). The text says "durch Einsetzung und K"; one expects "in" or "aus", but the sign is his "und".
* **S4** (r07, `holds`). Schlußschema: **𝔄**.
* **S5** (r08–r12, `holds`). Further, K yields C → (A → (B → A)): put K for A and C for B in K, giving K → {C → K}; one application of the Schlußschema with K.
* **S6** (r13–r15, `holds`). In C → (A → (B → A)) put 𝔄 for C and B, and 𝔅 for A: 𝔄 → (𝔅 → (𝔄 → 𝔅)).
* **S7** (r16–r17, `holds`). 𝔘 := 𝔄 → 𝔅 in 𝔉: {𝔄 → (𝔅 → (𝔄 → 𝔅))} → (𝔄 → 𝔅).
* **S8** (r18, `holds`). Schlußschema: 𝔄 → 𝔅; and since 𝔄 is already derived, also **𝔅**.

Checked mechanically (work/verify.py): every substitution and every modus ponens fits.
