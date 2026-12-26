# Page 74: (x) and &, (Ex) and ∨

* **S1** (r03, r04) *holds.* The rules read from left to right distribute All- and Seinszeichen over the members, for
  disjunction too; read backwards they bring the quantifiers to the front.
* **S2** (r05, r06) a special rule for conjunction and disjunction (both members contain x):
  (x)(A(x) & B(x)) ~ ((x)A(x) & (x)B(x)).
* **S3** (r07-r11) *holds.* A(a) & B(a) → A(a); hence (x)(A(x) & B(x)) → (x)A(x); likewise → (x)B(x); schema of the
  conjunction: (x)(A(x) & B(x)) → (x)A(x) & (x)B(x).
* **S4** (r08, r11, r12) *holds.* "This can be converted dually (so the derivation below need not be given
  explicitly)." Exchange (x) with (Ex), & with ∨, and the two sides of →: r07-r11 become r27-r30, line by line.
* **S5** (r13-r24) *holds.* Converse, first way: 1. A(a) → (B(a) → A(a) & B(a)) (r13). 2. (x)A(x) → A(a) (r15).
  3. (x)A(x) → (B(a) → A(a) & B(a)) (r16). 4. antecedents exchanged (r17). 5. (x)B(x) → B(a) (r19).
  6. (x)B(x) → ((x)A(x) → A(a) & B(a)) (r22). 7. (∀) with two antecedents: (x)B(x) → ((x)A(x) → (x)(A(x) & B(x)))
  (r23, brackets missing). 8. importation, factors exchanged: (x)A(x) & (x)B(x) → (x)(A(x) & B(x)) (r24).
* **S6** (r13-r23, right column) *holds.* "Simpler": (x)A(x) → A(a), (x)B(x) → B(a), so (x)A(x) & (x)B(x) → A(a) & B(a),
  by (∀) → (x)(A(x) & B(x)). (Middle step, reconstruction: weaken both antecedents to the conjunction, then schema of
  the conjunction.) "This one is dualisable" (new reading). The first way is not directly so, for it uses nested
  implications, which have no dual. This explains why the remark stands at the short proof only.
* **S7** (r25, r26) *holds.* The dual of S6: A(a) → (Ex)A(x), B(a) → (Ex)B(x), so A(a) ∨ B(a) → (Ex)A(x) ∨ (Ex)B(x); (∃):
  (Ex)(A(x) ∨ B(x)) → (Ex)A(x) ∨ (Ex)B(x).
* **S8** (r27-r30, in angular brackets) *holds.* The dual of S3: A(a) → A(a) ∨ B(a); (Ex)A(x) → (Ex)(A(x) ∨ B(x));
  the same for B; schema of the disjunction. The angular brackets fit "need not be given" in S4 (my inference).
  With S7: (Ex)(A(x) ∨ B(x)) ~ (Ex)A(x) ∨ (Ex)B(x). The equivalence itself is not written.
* **S9** (r31-r33) *holds.* Meaning: extension of the associative and commutative law. Over a domain 1, …, n (x)A(x)
  is A₁ & … & Aₙ, and the rule regroups (A₁ & B₁) & … & (Aₙ & Bₙ). "(Simple contentual examples!)" is a note to himself.
* **S10** (r34) *holds, no proof given.* The formulas fail when (x) goes with ∨ and (Ex) with &. Reconstruction: domain
  {1, 2}, A true of 1 only, B of 2 only: (x)(A(x) ∨ B(x)) is true, (x)A(x) ∨ (x)B(x) false; (Ex)A(x) & (Ex)B(x) true,
  (Ex)(A(x) & B(x)) false. One direction does hold in each case: (x)A(x) ∨ (x)B(x) → (x)(A(x) ∨ B(x)) and
  (Ex)(A(x) & B(x)) → (Ex)A(x) & (Ex)B(x). The page does not say so. The means of proving underivability come on pp. 82-84.
