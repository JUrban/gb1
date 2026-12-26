# Page 112 (ms p. 76): detaching premises; axioms of propositional logic; separating the positive part

* **S1** (r00–r02) Truth values and normal forms solve the decision problem for elementary propositional logic. `holds`. An arrow brings in the marginal note (r03–r04) on the "replaceability" of logical signs.
* **S2** (r04) Point 2 of ms p. 74 (how to get from a principle to the actual inference) is met by one schema: from 𝔖 and 𝔖→𝔗 infer 𝔗. `holds`.
* **S3** (r05–r07) A principle has the form A&B&…&K → S and is replaceable by A→(B→(C→…→(K→S))…). `holds`.
* **S4** (r08–r09) Proof for two premises: A&B→S is ¬(A&B)∨S, replaceable by (¬A∨¬B)∨S, by ¬A∨(¬B∨S), i.e. A→(B→S). The general case by repetition. `holds`.
* **S5** (r10) Applying the schema successively with A, B, …, K removes the premises one after the other and leaves S. `holds`.
* **S6** (r11–r14) By the schema all universally correct connections can be derived from finitely many formulas, which so have the character of axioms. Done in several ways; Russell has 5, one dispensable. `holds`; the omitted one is associativity A∨(B∨C)→B∨(A∨C) (Bernays, Axiomatische Untersuchung, 1926); completeness is stated, not proved.
* **S7** (r15–r19 left) The rest: A∨A→A; A→B∨A; A∨B→B∨A; (B→C)→((A∨B)→(A∨C)); but in addition a rule permitting A→B to be replaced by ¬A∨B and conversely. `holds` (outer bracket of the last formula missing).
* **S8** (r16, r18, r19 right) There negation is inseparably interwoven with the positive connectives. It is of interest to separate the formulas of positive inference. For inference & and ∨ can be dispensed with. `holds` after the correction r19.11; before it: `conflict`.
* **S9** (r20–r26) Arrow axioms: A→(B→A); (A→(A→B))→(A→B); (A→(B→C))→(B→(A→C)); (B→C)→((A→B)→(A→C)). Negation: (I) A→(¬A→B), (¬A→A)→A, or alternatively ("bzw.") (II) (A→B)→((A→¬B)→¬A), ¬¬A→A. Margin: no rule of replaceability is required. `holds`.
  * II from I (my reconstruction): from ¬¬A one has ¬A→A by I1 (¬A→(¬¬A→A)), hence A by I2. For reductio assume A→B, A→¬B. If ¬¬A then A, hence B and ¬B, hence ¬A by I1; so ¬¬A→¬A, and ¬A by I2.
  * I from II: from A, ¬A one has ¬B→A, ¬B→¬A, hence ¬¬B and B. From ¬A→A and ¬A→¬A follows ¬¬A, hence A.
