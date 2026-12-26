# Page 86

Page 85 is not in the folder. What is needed from it can be recovered: its last two lines show through the paper of p. 86, and in the mirrored photograph one reads, behind r20 and r22,

    (x) ¬A(x,x)  [&]  (x)(y)(z)(A(x,y) & A(y,z) → A(x,z))
          → (Ex)(y) ¬A(x,y)                                   call it 𝔉.

(the bars and the first connective are faint). This is what p. 86 transforms and what p. 87 instantiates.

* **S1** (r02-r13; claim, r06, r08) The k-fold transform of 𝔉 is identically true:
  ¬A_11 & ¬A_22 & ... & ¬A_kk & (¬A_12 ∨ ¬A_23 ∨ A_13) & (¬A_13 ∨ ¬A_32 ∨ A_12) & ... & (¬A_12 ∨ ¬A_21 ∨ A_11) & ... → (¬A_11 & ... & ¬A_1k) ∨ (¬A_21 & ... & ¬A_2k) ∨ ... ∨ (¬A_k1 & ... & ¬A_kk).
  *Holds* as transform: (x) gives the first k members; (x)(y)(z) gives for all i, j, l the clause ¬A_ij ∨ ¬A_jl ∨ A_il, the implication being written as a disjunction; (Ex)(y) gives the disjunction of conjunctions. The three clauses written are (1,2,3), (1,3,2), (1,2,1). Clause r09 has no brackets round it (left out in writing). The proof follows.
* **S2** (r14) Otherwise there is a distribution of values in which the consequent is false and the antecedent true. *Holds.*
* **S3** (r15-r16) Then A_{1 n_1} is true for some n_1, since the first member of the consequent is false; n_1 ≠ 1, since A_11 is false. *Holds.* He first wrote the same for all members (A_{2 n_2}, ..., A_{k n_k}); this is correct, and struck out.
* **S4** (r17-r19, struck out) First attempt without renumbering: A_{n_1 n_2} true, A_{n_2 1} false, A_{n_2 n_1} false, so n_2 ≠ n_1, 1; A_{n_2 n_3} true, n_3 ≠ n_2, n_1, 1. *Holds* (the three unread outlines are "wahr", "falsch", "falsch"): A_{n_2 1} with A_{1 n_1}, A_{n_1 n_2} would give A_{n_2 n_2}. He gives it up for the double indices, not for an error.
* **S5** (r20) Without loss of generality n_1 = 2: the transform is symmetric in the numbers 1, ..., k. *Holds.*
* **S6** (r21-r22) A_12 true, A_21 false, by the clause (1,2,1) of r09 and A_11 false. *Holds.*
* **S7** (r23) A_{2 n_2} true; n_2 ≠ 1, 2; without loss of generality n_2 = 3. *Holds* (renumbering of 3, ..., k, which leaves S5 untouched).
* **S8** (r24) A_23 true. A_{3 n_3} true, n_3 ≠ 3, 2, 1, and so on. As transcribed a small *gap*: why not 2 or 1? The line at the lower edge of the sheet, which has no frame and was not read, says it: A_32, A_31 false. Reconstruction: A_32 with A_23 gives A_22; A_31 with A_12 gives A_32. In front of it "schließlich A_{k n_k} wahr" is struck out. *Holds.*
