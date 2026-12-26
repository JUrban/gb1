# Page 59: argument

Rules in force (58): schema 𝔘→𝔅(a) / 𝔘→(x)𝔅(x), a only at the argument place; formula (x)A(x)→A(a); identical formulas, substitution, detachment (Schlußschema).

* **S1** (r02-r03) *Derived rule* 𝔄(a) / (x)𝔄(x), "by putting A∨Ā in front, which can afterwards be dropped again". Status: **holds**. Reconstruction:
  1. 𝔄(a), given;  2. 𝔄(a) → (A∨Ā → 𝔄(a)), from A→(B→A);  3. A∨Ā → 𝔄(a);  4. A∨Ā → (x)𝔄(x), schema, since a does not occur in A∨Ā;  5. A∨Ā is identical;  6. (x)𝔄(x).
  Needed: a only at the argument places of 𝔄, x not in 𝔄(a) (said on 67).
* **S2** (r04-r05) Heading: rule of renaming the bound variables; then an untranscribed remark, "[Achtung?] auf die Vermeidung von Kollisionen". **holds** (the reading of its first word is open). The rule itself is not written out.
* **S3** (r06-r09) Analogy with finite sums: Σ_{n=1..k} φ(n,1) + … + Σ_{n=1..k} φ(n,100) = Σ_{m=1..100} Σ_{n=1..k} φ(n,m). The new summation letter has to be different from n. **holds**.
* **S4** (r10) Σ_n Σ_n φ(n,n) "would be senseless": from it one cannot tell which n belongs to which sum. **holds**.
* **S5** (r11-r15) Ambiguities: Σ_nΣ_n (n+2n)^n can mean Σ_nΣ_m (n+2m)^n or Σ_nΣ_m (n+2m)^m. **holds** (two of several; "einerseits … oder").
* **S6** (r16-r21) Same for the all-sign: (x)(x)(𝔄(x)∨𝔅(x,x)) could stand for (x)(y)(𝔄(x)∨𝔅(x,y)), (x)(y)(𝔄(x)∨𝔅(y,x)), (x)(y)(𝔄(x)∨𝔅(y,y)). **holds**. Reconstruction: two binders, three places, 8 assignments; since (x)(y) may be interchanged (62), 4 classes; his three are those in which both quantifiers bind something; the fourth is (x)(𝔄(x)∨𝔅(x,x)) with an idle quantifier.
* **S7** (r22-r24) 𝔄(x) by itself is only an "expression", not a formula: a dependent constituent. **holds**; matches the formation rule on 63 (x enters only with its quantifier).
* **S8** (r24-r26) (x)𝔄(x) is really only a statement about 𝔄, so one could write Π(𝔄); but that symbol would allow no substitution for predicates not represented by a symbol. **holds**: in 𝔄(a) = (a<b ∨ …) there is no name "𝔄" to put into Π( ).
* **S9** (r27) "Moreover it would in general be ambiguous." **holds** with the new reading ("es" and the inserted "im allgemeinen"): with one subject Π(𝔄) is clear, with several it does not say which place is bound. This is the subject of the next sentence, 60 r01.
