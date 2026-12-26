# Page 36: elimination of derived majors

The page has columns: left r13, r17, r19 | r22 …, right r14, r16, r18 | r21 …; from r39 on only the right column goes on.

* **S1** (r02) Theme: eliminating derived sentences as majors (Obersätze).
* **S2** (r03, r04b, r06, r09) rs → u, st → v; uv → w ⊢ rst → w. `holds`.
* **S3** (r04a, r05, r08, r10, r12) ab → r, bcd → s, cd → t; rst → w ⊢ abcd → w. `holds`. The major rst → w is derived in S2.
* **S4** (left: r13, r17, r19, r22) "Statt dessen": ab → r, bcd → s; rs → u ⊢ abcd → u. `holds`.
* **S5** (left: r24, r26a, r27, r30a) bcd → s, cd → t; st → v ⊢ bcd → v. `holds`.
* **S6** (left: r31a, r33, r36a, r38a) abcd → u, bcd → v; uv → w ⊢ abcd → w. `holds`. All majors (rs→u, st→v, uv→w) are now axioms;
  derived sentences occur only as minors.
* **S7** (right) The same with the common antecedent abcd of p. 34:
  a) abcd→a, abcd→b; ab→r ⊢ abcd→r (r14, r16, r18, r21)
  b) abcd→b, →c, →d; bcd→s ⊢ abcd→s (r23, r25, r26b, r28, r30b)
  c) abcd→c, →d; cd→t ⊢ abcd→t (r31b, r32, r34, r36b)
  d) abcd→t, →s; st→v ⊢ abcd→v (r36b, r39, r40; one attempt cancelled in r39)
  e) abcd→r, →s; rs→u ⊢ abcd→u (r41, r42, r43)
  f) [abcd→u, r43], abcd→v; uv→w ⊢ abcd→w (r45).
  All six `holds`. Minors are trivial or already derived, majors are axioms.
* **S8** *Reconstruction of the general claim* (the text gives only the example). Let W → w be derived from axioms by syllogisms
  (trivial sentences allowed) and let Γ ⊇ W. Claim: Γ → w has a derivation in which every major is an axiom and every antecedent of a
  minor is Γ. More generally: if Γ → x is so derivable for each x ∈ W, then so is Γ → w. Induction on the given derivation.
  W → w trivial: w ∈ W, nothing to do. Axiom: use it as major. Last step a syllogism with minors U_i → r_i and major r_1…r_m Z → w,
  W = ∪U_i ∪ Z: by induction for the minors Γ → r_i is so derivable, for z ∈ Z by assumption; by induction for the major
  (a shorter derivation) so is Γ → w. Start with Γ → x trivial for x ∈ Γ. `holds`.
  In modern terms: a forward closure computation from Γ; what is eliminated is composition on the major side, a kind of cut
  permutation. If W → w is itself trivial no inference is needed.
