# Page 61: argument ("simplest derivation")

First inference (Barbara):
* **S1** (r03-r04) Premises (x)(𝔄(x)→𝔅(x)), (x)(𝔅(x)→ℭ(x)).
* **S2** (r05-r06) From them 𝔄(a)→𝔅(a), 𝔅(a)→ℭ(a): substitution in (x)A(x)→A(a) and detachment. **holds**.
* **S3** (r07-r08) By chain inference 𝔄(a)→ℭ(a). **holds**.
* **S4** (r09) (x)(𝔄(x)→ℭ(x)), by the derived rule 59 S1. **holds** (a must not occur in 𝔄(x), 𝔅(x), ℭ(x): tacit).

Second inference (Darii):
* **S5** (r10-r11) Premises (x)(𝔄(x)→𝔅(x)), (Ex)(𝔄(x)&ℭ(x)).
* **S6** (r12-r13) From the first: 𝔄(a)→𝔅(a), hence 𝔄(a)&ℭ(a)→𝔅(a)&ℭ(a) (same conjunct on both sides, rule II 2 on 65). **holds**.
* **S7** (r14) 𝔅(a)&ℭ(a)→(Ex)(𝔅(x)&ℭ(x)): the initial formula of 60. **holds**.
* **S8** (r15) Chain: 𝔄(a)&ℭ(a)→(Ex)(𝔅(x)&ℭ(x)). **holds**.
* **S9** (r16) Schema of 60: (Ex)(𝔄(x)&ℭ(x))→(Ex)(𝔅(x)&ℭ(x)); its condition is met, a does not occur in the consequent. **holds** (one bracket missing in the ink).
* **S10** (r17) With the second premise and the Schlußschema: (Ex)(𝔅(x)&ℭ(x)). **holds**.
* **S11** (r19-r21) Not only are these ways of inferring; the formulas
  (x)(A(x)→B(x)) & (x)(B(x)→C(x)) → (x)(A(x)→C(x)),
  (x)(A(x)→B(x)) & (Ex)(A(x)&C(x)) → (Ex)(B(x)&C(x)) are provable. Claimed only: **gap** in the text, true. They return on 78.
* **S12** Reconstruction of the proofs. Write P=(x)(A(x)→B(x)), Q=(x)(B(x)→C(x)).
  (i) P→(A(a)→B(a)); Q→(B(a)→C(a)); P&Q→(A(a)→C(a)); a not in P&Q, schema for (x): P&Q→(x)(A(x)→C(x)).
  (ii) P→(A(a)&C(a)→B(a)&C(a)); with B(a)&C(a)→(Ex)(B(x)&C(x)): P→(A(a)&C(a)→(Ex)(B(x)&C(x))); interchange antecedents; a not in P→(Ex)(…), schema for (Ex): (Ex)(A(x)&C(x))→(P→(Ex)(B(x)&C(x))); interchange and import.
