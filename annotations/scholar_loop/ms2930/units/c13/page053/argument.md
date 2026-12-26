# Page 53: substitution, the elementary theories, derived rules

**S1 (r01-r03) Example.** From (A→B)→(B̄→Ā), axiom V 1 of p. 22, by A:=A(a), B:=B(a): (A(a)→B(a))→(\overline{B(a)}→\overline{A(a)}). *conflict* as transcribed (the (a) sits in the wrong formula); the ink is right in both.

**S2 (r04, r05) Restriction.** In a theory every individual variable refers to a certain kind of objects; substitution must respect this. *holds*.

**S3 (r06) Claim.** Substitution also yields identification of variables. *holds*.

**S4 (r08-r11) Example.** <(a,b) & <(b,c) → <(a,c); put a for c: <(a,b) & <(b,a) → <(a,a). *holds*. Marginal note "sukzessive Einsetzungen!" (r07, r09): substitutions one after the other. Reconstruction of why it matters: interchanging a and b by successive substitution needs a third variable (a:=d, b:=a, d:=b); doing a:=b first would identify them.

**S5 (r12) Plan.** In elementary theories the formula variables are at first eliminated altogether. *holds*; reason on p. 54, r15-r20.

**S6 (r13-r15) Notion of derivation for such a theory.** Initial formulas: the axioms of the theory, and formulas that arise from identical formulas by substitution. Rule: the inference schema (A, A→B ⊢ B). *holds*. Since no formula variable occurs any more, the logical laws enter as instances (in modern terms as schemata). Substitution for individual variables stays necessary (p. 56 uses it).

**S7 (r16-r21) Derived rules, 1) implication.** To each formula I 1)-4) of p. 22 belongs a rule (reconstruction, each by the schema):
- I 1) A→(B→A): from B infer A→B: *adding an antecedent*
- I 2) (A→(A→B))→(A→B): *dropping a doubled antecedent*
- I 3) (A→(B→C))→(B→(A→C)): *interchanging antecedents*
- I 4) (B→C)→((A→B)→(A→C)): from A→B, B→C infer A→C, the *Kettenschluss* (applied twice)
*holds*: the three brace entries and the Kettenschluss are just these four.

**S8 (r23)** 2) Conjunction, disjunction: the laws of calculation, as rules of replacement ("Ersetzungsregeln"). *holds*: they are equivalences.

**S9 (r24)** 3) Importation and exportation: A→(B→C) and A&B→C mutually derivable. *holds*.

**S10 (r25, r26)** 4) Schemata A→B, A→C ⊢ A→B&C and B→A, C→A ⊢ B∨C→A (p. 40), also for more than two members. *holds*, by repetition.
