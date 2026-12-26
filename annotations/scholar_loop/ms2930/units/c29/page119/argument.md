# Page 119: argument

S1 (r02-r05 left; continues p. 118). Claim: (X)X ~ (X)(Y)(X & Y). This expresses in the second stage that A and A & B are deduction-equal. **holds**.
S2 (r03, r05, r06 left). Forward half. (X)X → A (instance of (X)𝔄(X) → 𝔄(A), p. 114); substitute A & B for A: (X)X → A & B; A and B do not occur on the left, so bind them: (X)X → (X)(Y)(X & Y). **holds** (the binding step is one application of the rule for each variable; he writes only the result).
S3 (r07-r10 left). Backward half. (X)(Y)(X & Y) → A & B; A & B → A; chain inference (the rule under r08): (X)(Y)(X & Y) → A; bind A: → (X)X. **holds**.
S4 (r01-r04 right). A(a) and (x)A(x) are deduction-equal. In the second stage the free a is itself bound, so both sides become (X)(x)X(x), and the equivalence is trivial. **holds**.
S5 (r05-r07 right). (x)A(x) and (Ex)A(x) are deduction-equal, i.e. (X)(x)X(x) ~ (X)(Ex)X(x). **holds**: both sides are refutable. "Deduction-equal" concerns derivability *from* the formula, with substitution for A allowed. The direction from left to right is (x)X(x) → (Ex)X(x) with (X) prefixed; he does not write it (reconstruction).
S6 (r08 right). The other direction is to be derived: (X)(Ex)X(x) → (X)(x)X(x).
S7 (r10 right). (X)(Ex)X(x) → (Ex)A(x) (instance). **holds**.
S8 (r11). Substitute A(c) & ¬A(c) for A(c): (X)(Ex)X(x) → (Ex)(A(x) & ¬A(x)). **holds** with the & of the ink; the transcription has v: **conflict** there.
S9 (r12, cancelled; r13). (x)(¬A(x) v A(x)) is provable; add a disjunct: (x)(¬A(x) v A(x)) v (X)(x)X(x). **holds**.
S10 (r14). Rewritten as an implication: (Ex)(A(x) & ¬A(x)) → (X)(x)X(x). **holds** because the negation of the antecedent is transformable into (x)(¬A(x) v A(x)). With the v of the transcription the formula would have a provable antecedent and would make the calculus inconsistent: **conflict** there.
S11 (r15). Chain inference from S8 and S10 gives S6. **holds**.
S12 (r16-r20). Generalisation: 𝔄(A,B) a formula whose only formula variables are A, B, without free individual variables. Then ¬(X)(Y)𝔄(X,Y) ~ (EX)(EY)¬𝔄(X,Y) and ¬(EX)(EY)𝔄(X,Y) ~ (X)(Y)¬𝔄(X,Y). **holds**: the negation rules of p. 75 carried over to formula variables (p. 115); apply twice.
S13 (r21-r22). These are the relations between satisfiability and validity: 𝔄 not valid iff ¬𝔄 satisfiable, 𝔄 not satisfiable iff ¬𝔄 valid (stated informally on p. 89). Remark, with the readings proposed here: "allerdings nicht als allgemeine Formel, sondern mit 𝔄, also von Fall zu Fall ausgedrückt": it is a schema, one provable equivalence for each 𝔄; a single formula would need a bound variable for predicates of predicates, i.e. a third stage. **holds** (transcribed "in der nicht allgemeinen Form, sondern mit 𝔄": same drift, but one outline remains unaccounted for).
