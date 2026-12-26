# Page 19: one formula 𝔊 that yields 𝔉 and A → (B → A)

* **S1** (r01–r04, `holds`). By page 18 the task of finding a formula from which 𝔄 and 𝔅 are derivable is reduced to the one of finding a formula from which 𝔉 and K = A → (B → A) are derivable.
* **S2** (r05, condition). C, D, 𝔘, 𝔙 are variables not occurring in 𝔉. **Notation:** by page 17 𝔉 itself contains a variable called 𝔘; the 𝔘 of this page must be another letter. If one kept the same letter the proof would break: 𝔘 := 𝔉 in S6 would also change the 𝔉 inside 𝔊. His condition excludes this, so the proof `holds`; only the letter is reused.
* **S3** (r06, definition; r07 a struck-out false start with K). 𝔊 := {(C → (D → C)) → (𝔉 → 𝔙)} → (𝔘 → 𝔙). *Reconstruction:* if 𝔉 is identical, so is 𝔊: the premise has the value of 𝔙, and 𝔙 → (𝔘 → 𝔙) is identical.
* **S4** (r08–r09, `holds`). In 𝔊 put 𝔉 for D, C for 𝔙: {(C → (𝔉 → C)) → (𝔉 → C)} → (𝔘 → C).
* **S5** (r10–r11, `holds`). Put ℭ for C, where ℭ abbreviates C → (D → C): {(ℭ → (𝔉 → ℭ)) → (𝔉 → ℭ)} → (𝔘 → ℭ).
* **S6** (r12–r14, `holds`). On the other hand from 𝔊 itself, with ℭ for 𝔙 and 𝔉 for 𝔘: (ℭ → (𝔉 → ℭ)) → (𝔉 → ℭ). This is the trick: the part C → (D → C) of 𝔊 *is* ℭ, so the instance is literally the premise of S5.
* **S7** (r15, `holds`). Schlußschema: 𝔘 → ℭ.
* **S8** (r16–r17, `holds`). 𝔘 := 𝔊 gives 𝔊 → ℭ; (reconstruction: Schlußschema with 𝔊) hence ℭ, i.e. C → (D → C), and by renaming A → (B → A). First half done.
* **S9** (r18, `holds`). Also 𝔘 → (A → (B → A)), from S7 by renaming.
* **S10** (r19, `holds`). By substitution (𝔘 := ℭ, A := 𝔉, B := 𝔙): (C → (D → C)) → (𝔉 → (𝔙 → 𝔉)).
* **S11** (r20, continued on page 20). In 𝔊 let 𝔙 → 𝔉 be put for 𝔙.

What he struck out in r08 shows an earlier plan: C → (D → C) for 𝔙 at once, and 𝔉 for 𝔘; he then separated it into the steps S4, S5 and S6.
