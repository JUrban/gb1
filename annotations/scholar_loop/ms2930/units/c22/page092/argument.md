# Page 92: the first decidable case; recapitulation of the two approaches

Page 91 is held back; its end is not known to me.

* **S1** (r01, r02). Simplest case of the decision problem. We may always assume that the formula contains no free variables. *Holds* (individual variables are meant). *Reconstruction:* 𝔄(a) and (x)𝔄(x) are interderivable ("deduktionsgleich", pp. 72, 76), and valid together.
* **S2** (r03 to r05). (x)(y)(z)𝔄(x,y,z), where 𝔄 has no all-signs or existence signs; beside it 𝔄(1,2,3). Implied criterion: **the formula is valid iff 𝔄(1,2,3) is a propositional identity**, each A(1,2), B(1), … counting as a propositional variable A₁₂, B₁, …. *Holds*, but only the two formulas are written: criterion and proof are *reconstruction*, supported by the examples on p. 93.
  1. Suppose 𝔄(1,2,3) is an identity. Substitute A(a,b) for A₁₂, B(a) for B₁, and so on. This gives 𝔄(a,b,c), derivable. Bind the variables: (x)(y)(z)𝔄(x,y,z). So the formula is derivable, hence valid.
  2. Suppose it is not. Choose truth values making 𝔄(1,2,3) false. On the domain {1,2,3} let Φ(1,2) have the value of A₁₂, and so on; the remaining values are arbitrary. Different prime formulas are different letters, so there is no conflict. The formula is false in this domain, hence not valid.
  3. With n all-signs the domain with n things therefore suffices, and for this class valid, n-zählig identisch and derivable coincide.
* **S3** (r06). Recapitulation: two ways to the decision problem.
* **S4** (r07, r08). (1) Contentual view of the predicate calculus: when is a formula identically true? Logical functions, or sets.
* **S5** (r09 to r11). This gives a kind of elementary set theory, but also with sets of pairs, triples and so on. Operations: union, intersection, complement (p. 89).
* **S6** (r12, r13). Statements: set empty, not empty, complement empty, not empty; correspondingly ¬(Ex)Φ(x), (Ex)Φ(x), (x)Φ(x), ¬(x)Φ(x). *Holds*, in exactly this order: (x)Φ(x) says that no thing lies outside φ.
* **S7** (r14). Evaluation of the formulas. Key word only.
* **S8** (r15, r16). (2) Starting from axiomatics: axioms 𝔄₁,…,𝔄_k; derivability of 𝔖; Pu, Gr, =, Inc.
* **S9** (r17). In place of the axioms, ones without free variables **can** be put. The transcription has "nur" and so no finite verb: *conflict*, removed by the ink ("können"). *Holds:* put (x)…𝔄(x,…) for 𝔄(a,…); the two are interderivable.
* **S10** (r18). Then: derivability of 𝔄̃₁ & … & 𝔄̃_k → 𝔖. The tilde marks the closed axioms of S9. *Holds* by p. 90 S7, whose condition the closed axioms satisfy.
* **S11** (r19). Instead of this one may also ask whether the formula is identically true. *Gap*, as on p. 90: "valid, hence derivable" is the completeness question, left open there and again on p. 103.
* **S12** (r20 left). Dual relation: validity, satisfiability (p. 89 S10). The transcription has "Bezeichnung"; the ink has the outline of "Beziehung".
* **S13** (r20, r21). Problem of dependence = problem of validity; problem of independence, or of freedom from contradiction, = problem of satisfiability (the words "bzw der Widerspruchsfreiheit" are cut off at the page edge and known from a note). *Holds* for dependence in the wider sense of p. 90:
  * 𝔖 depends on 𝔄₁,…,𝔄_k iff 𝔄₁ & … & 𝔄_k → 𝔖 is valid;
  * 𝔖 is independent iff 𝔄₁ & … & 𝔄_k & ¬𝔖 is satisfiable (negate and use S12);
  * the axioms are free from contradiction iff 𝔄₁ & … & 𝔄_k is satisfiable (take a contradiction for 𝔖).

  For "derivable" and "no contradiction derivable" these equations again need completeness.
