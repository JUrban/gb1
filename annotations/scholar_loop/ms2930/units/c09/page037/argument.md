# Page 37: two normal forms; abundant sentences; independence

"evident" is read as "abundant" throughout r13–r23 and r17 as "unabhängigen inabundanten Axiomensystems" (doubts on record).

* **S1** (r01–r02) In the second figures of p. 36 all majors are axioms, the minors are trivial or derived. `holds`, exactly for the right
  column; in the left column the minors are axioms or derived (ab → r, bcd → s, cd → t are axioms there). P. 43 calls
  this form the Aristotelian proof.
* **S2** (r03) The other normal form: all minors are axioms; majors axioms or derived. It was present in the original *arrangement* (first figure of p. 36).
  `conflict` as transcribed ("Anwendung"), `holds` with "Anordnung". P. 43: Goclenian proof.
* **S3** (r04–r07) rs → u, st → v; uv → w ⊢ rst → w. `holds`.
* **S4** (r08–r12) ab → r, bcd → s, cd → t; [rst → w] ⊢ abcd → w. `holds`; the major is r07, not written again.
* **S5** (r12) "Vorteil der direkten Fortsetzung": the derivation is one linear chain, each conclusion being the major of the next
  step. `holds`.
  *Reconstruction of the general claim:* let Γ → w be derivable, w ∉ Γ. Let p_1, …, p_n = w be the elements outside Γ in the order in
  which the Aristotelian proof reaches them, p_j by the axiom U_j → p_j with U_j ⊆ Γ ∪ {p_1..p_(j-1)}. Start with U_n → w and
  replace, for j = n−1, …, 1, p_j (if it occurs) by U_j: a syllogism with the axiom U_j → p_j as minor and the rest accessory. At the
  end an antecedent ⊆ Γ remains; add the missing elements by the unmittelbarer Schluss, or start from a trivial major as on p. 43 f.
  With accessory elements this always works; p. 43 says that they are needed for the restricted form.
* **S6** (r13–r16) Definition: a sentence of a system is *abundant* if it comes from another sentence of the system by the
  unmittelbarer Schluss, i.e. by adding an element to the antecedent. `holds` (a sentence U → v with some U' → v, U' ⊂ U, in the
  system; p. 31 for the inference; adding one element or several makes no difference in a closed system).
* **S7** (r17) Claim: existence of an independent inabundant axiom system. Stated without proof or hypothesis: `gap`.
  *Reconstruction for finitely many elements:* in the closed system take the non-trivial inabundant sentences. Every non-trivial
  sentence U → v comes from one of them by enlarging the antecedent (choose U' ⊆ U minimal with U' → v in the system;
  v ∉ U', so it is non-trivial). So they are an axiom system. Strike out, one after another, a sentence that follows from
  the remaining ones; finitely many, so this stops at an independent system, still inabundant with respect to the closed system.
  Finiteness is needed: pp. 38–40 treat infinite systems where the striking fails.
* **S8** (r18–r19) Claim: abundant sentences can be avoided in proving inabundant sentences. No proof in the text: `gap`.
  *Reconstruction:* let S be the closure of the axioms and Γ → w in S non-trivial and inabundant. Then there is a derivation whose
  derived sentences are all inabundant. Let the *stage* of w from Γ be the number of rounds needed to reach w from Γ with the axioms.
  Induction on |Γ|, then on the stage. Let p_1…p_m → w be the axiom used last, each p_i in Γ or reached earlier. For p_i ∉ Γ choose Δ_i ⊆ Γ
  minimal with Δ_i → p_i in S. If Δ_i ≠ Γ the induction on |Γ| applies; if Δ_i = Γ the stage is smaller. So all Δ_i → p_i have
  such derivations. One syllogism with the axiom as major, the p_i ∈ Γ accessory, gives Γ' → w with Γ' ⊆ Γ; by inabundance Γ' = Γ. ∎
  *Limit:* abundant axioms cannot be avoided. Axioms a → b, ab → w: a → w is inabundant, ab → w abundant, but a → w is not
  derivable without it. For a wholly inabundant proof the axioms must be inabundant, as S7 provides. (This is my
  statement of the theorem; Hertz's wording was not available in the folder.)
* **S9** (r20–r24) Remark on arbitrary axioms A, B, C, … : let, for example, A be derivable *from* B; replace A, B by A, A → B. A trivial way
  to produce independence. `conflict` with "A und B ableitbar"; `holds` with "zB A aus B".
  *Check:* (i) equivalent: A, A → B give B; B gives A → B. (ii) With Γ the other axioms: Γ, A → B ⊢ A only if Γ ⊢ A (Peirce, p. 22 f.: classical
  logic); so A is independent if Γ alone does not prove it. (iii) Γ, A ⊢ A → B only if Γ, A ⊢ B. So if B does not follow from Γ, A
  and A not from Γ, the dependence of A on B is gone. (iv) With the roles reversed (B from A), A → B would be derivable and the new
  system still dependent. Hence the direction.
* **S10** (r23–r24) A → B is here abundant, because B already holds in the system: in Hertz's form B is the sentence with empty
  antecedent, A → B adds the element A. `holds`. So the cheap independence is bought with an abundant axiom; that is why S7 asks for
  *independent and inabundant*. The axioms a_0…a_(k−1) → a_k of p. 38 are the same device iterated.
