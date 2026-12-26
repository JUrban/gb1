# Page 115: calculus with bound formula variables

Modern notation: ∀X, ∃X for (X), (EX). R1, R2 = rules of p. 114 (see outline.md).

* **S1** (r01) Claim: the rules are exactly those of the calculus with individual variables. *holds*: R1, R2 have the same form
  as the schemata for (x), (Ex); every derivation of pp. 66-79 that uses only these and propositional logic carries over.
* **S2** (r02) Binding of free formula variables by prefixed (X) or (EX). *holds*: 𝔄(A) ⊢ ∀X𝔄(X) by R1 with a derivable
  antecedent, 𝔄(A) ⊢ ∃X𝔄(X) by 𝔄(A) → ∃X𝔄(X).
* **S3** (r03) Conversely (X) may be dropped. *holds* by R2. Rightly said of the all-sign only (p. 79 for x).
* **S4** (r03-04) (X), (EX) may be put before both sides of an implication or equivalence. *holds*:
  𝔄(A)→𝔅(A), ∀X𝔄(X)→𝔄(A) give ∀X𝔄(X)→𝔅(A), then R1; dually for ∃X. A only at the argument places shown.
* **S5** (r05-06) Distribution: ∀X(𝔄(X) & 𝔅(X)) ~ ∀X𝔄(X) & ∀X𝔅(X). *holds as announced; the formula as written is a slip*
  (`conflict`): on the right stands (X)(𝔄(X) & X 𝔅(X)), a bracket opened too early and "X" without brackets before 𝔅.
  Proof as on p. 74.
* **S6** (r07) Dually ∃X(𝔄(X) ∨ 𝔅(X)) ~ ∃X𝔄(X) ∨ ∃X𝔅(X). *holds*.
* **S7** (r07) Negation: ¬∀X𝔄(X) ~ ∃X¬𝔄(X), ¬∃X𝔄(X) ~ ∀X¬𝔄(X). *holds*, proof as on p. 75.
* **S8** (r08) Normal form: hence all quantifiers, of both sorts, can be brought to the front. *holds* (reconstruction from S5-S7
  and the extraction rules of pp. 73-76).
* **S9** (r08) Exchange of neighbouring all-signs and of neighbouring there-is-signs. *holds* for like signs only; (X)(EY) and
  (EY)(X) may not be exchanged. He relies on the hearer (cf. p. 77).
* **S10** (r09) New: formula variables with arguments.
* **S11** (r10-12) From ∀X𝔄(X): 𝔄(A); substitute A(a) for A: 𝔄(A(a)); bind a: ∀x𝔄(A(x)); bind A( ): ∀X∀x𝔄(X(x)). *holds*;
  X is without argument in the first formula, with one argument in the last.
  Reconstruction: the converse holds too (take for A(c) a formula in which c does not occur), so both are deduktionsgleich.
* **S12** (r13) Example 𝔄(A) = A → A: ∀X∀x(X(x) → X(x)). *holds*.
* **S13** (r14-15) From 𝔄(A(a)) (written 𝔄 A(a)) one may bind A first: ∀X𝔄(X(a)), then a: ∀x∀X𝔄(X(x)). *holds*.
* **S14** (r15-16) So all-signs may be exchanged also between individual and formula variables. *holds*. Reconstruction of the
  implication: ∀X∀x𝔄(X(x)) → 𝔄(A(a)); bind A (it does not occur in the antecedent), then a: → ∀x∀X𝔄(X(x)); converse alike.
* **S15** (r17) "Our previous lemma holds again." *gap*: the lemma is not named. The only Hilfssatz so far in my text is Skolem's
  (p. 95, name p. 98): ∀x𝔄(x) is deduktionsgleich with ∀x(𝔄(x) → A(x)) → ∀xA(x). With bound formula variables it becomes a
  provable equivalence: ∀x𝔄(x) ~ ∀X[∀x(𝔄(x) → X(x)) → ∀xX(x)] (reconstruction: → by S4 for x and exchange of antecedents;
  ← by the instance X(c) := 𝔄(c)). p. 113, which I do not have, might name another.
