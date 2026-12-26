# Page 87

* **S1** (r02-r03; induction hypothesis) Let it be known already that A_r1, ..., A_rr are false, r < k. To this belongs, from the earlier steps, that A_12, A_23, ..., A_{r-1,r} are true (written only for r = 2, 3 on p. 86). *Holds.*
* **S2** (r04-r05) Some A_rs is true, since the r-th member of the consequent is false; by S1 s > r; without loss of generality s = r+1. *Holds* (renumbering of r+1, ..., k).
* **S3** (r05-r06) A_{r+1,r} is false. Reason not written; reconstruction: else A_{r,r+1} would give A_rr, against S1.
* **S4** (r07-r11) A_{r+1,r-1} is false: since ¬A_{r+1,r-1} ∨ ¬A_{r-1,r} ∨ A_{r+1,r} is to be true (a member of the antecedent) and A_{r-1,r} is true, A_{r+1,r} would be true, against S3. *Holds.*
* **S5** (r12-r13) Likewise A_{r+1,r-2} is false, else by A_{r-2,r-1} A_{r+1,r-1} would be true; and so on down to 1. *Holds.*
* **S6** (r14) So A_{r+1,1}, ..., A_{r+1,r+1} are false; the last by irreflexivity (not said). This is S1 for r+1. *Holds.*
* **S7** (r15) Finally A_k1, ..., A_kk are false, against the assumption that the last member of the consequent is false. *Holds.* So S1 of p. 86 is proved for every k.
* **S8** (r16-r21) On the other hand: were 𝔉 derivable, it could also be applied to the relation < among the numbers. *Holds*, by the correctness of the calculus for an interpretation in any domain, which is here used as evident; "könnte", not "konnte".
* **S9** (r22-r24) (x)¬<(x,x) is satisfied, likewise (x)(y)(z)(<(x,y) & <(y,z) → <(x,z)). The transcription has "erfüllbar", a *conflict*: a formula with a fixed relation in a fixed domain is true or false, not satisfiable. The ink has "erfüllt". The closing bracket the transcription lacks is on the paper. *Holds.*
* **S10** (r25-r29) So (Ex)(y)¬<(x,y) would follow: "There is a number to which there is no greater one". False; hence 𝔉 is not derivable. The page stops at the absurd sentence; the conclusion is drawn on p. 88 r01. *Holds.*
