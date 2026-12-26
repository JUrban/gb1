# Page 23: genuine implication formulas (eigentliche Implikationsformeln)

**S1 (r01–r03).** Purpose of group I: to characterise implication as the operation of inferring, together with the Schlußschema. Remark.

**S2 (r04).** Heading: characterisation of the "genuine implication formulas". The first word is unread.

**S3 (r05–r09).** Premises are of the form A (a variable alone), A→B, A→(B→C), A→(B→(C→D)), and so on; brackets are only to nest to the right. "Bedeutung!": spoken comment, e.g. that such a premise says "from A, B, C follows D". Definition. `holds`.

**S4 (r10–r11).** Normal proof: every initial formula is a premise; otherwise only repetition and Schlußschema (no substitution). Definition. `holds`.

**S5 (r12–r14).** Let the *end formula* be 𝔈, the premises 𝔓₁,…,𝔓_k. Then 𝔓₁→(𝔓₂→…→(𝔓_k→𝔈)) is to be called a genuine implication formula. `conflict` as transcribed ("die andere Formel"); `holds` with *Endformel* (doubt r12.2).

**S6 (r15).** The formulas I are all of this kind. `holds`. *Reconstruction* (premises ⊢ end formula):
- I1: A, B ⊢ A (repetition).
- I2: A→(A→B), A ⊢ A→B, B.
- I3: A→(B→C), B, A ⊢ B→C, C.
- I4: B→C, A→B, A ⊢ B, C.

**S7 (r16–r18, r20 right).** Conversely, *from I* all such formulas are derivable by our rules (substitution, Schlußschema). `conflict` as transcribed ("und I"), `holds` with *aus I* (doubt r16.2). The text gives the start of the induction only:
- (𝔓₁→(𝔓₂→…→(𝔓_k→𝔓_h))) for every premise, from 𝔓_h→(𝔓_k→𝔓_h) = I1.
*Reconstruction* of the whole, by induction on the length of the normal proof; write Γ→X for 𝔓₁→(…→(𝔓_k→X)):
1. X a premise 𝔓_h: from ⊢ 𝔓_h→𝔓_h (derivable from I) and I1 prefix the later and the earlier premises.
2. X by repetition: nothing to do.
3. X by Schlußschema from Y and Y→X: Γ→Y and Γ→(Y→X) are derivable. From I one has the distribution formula (D→(Y→X))→((D→Y)→(D→X)): I3 gives Y→(D→X); I4 gives (D→Y)→(D→(D→X)); I2 contracts. Apply it k times under the prefixes with I4. Result Γ→X.
This is the deduction theorem for I. The step 3 is not in the text: `gap`.

**S8 (r20 left).** But other formulas are derivable too. `holds`.

**S9 (r22).** 1) Instead of the special premises, arbitrary formulas built with → alone. Example (mine): ((A→A)→B)→(C→((A→A)→B)). The induction of S7 never used the form of the premises. `holds`.

**S10 (last line, not in the text).** 2) *Omission of premises which in the sense of 1) are implication formulas.* `gap` in the text, closed by the ink (r22.17+). Example (mine): ((A→A)→B)→B, where the premise A→A is dropped. `holds`: if 𝔓 and 𝔓→𝔈 are derivable, so is 𝔈.
*Remark (mine):* 1) and 2) exhaust the formulas derivable from I: carry the substitutions back to the axioms; then the derivation is a normal proof from instances of I, all of them implication formulas in the sense of 1), and 2) removes them.
