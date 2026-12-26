# Commentary on pages 89, 90, 92, 93

"Text" means that the page says it, "reconstruction" that I supply it. Page 91 is held back, so the join between 90 and 92 is not known to me.

## What these pages do

They leave the calculus as a system of rules and introduce the contentual view: formulas become true or false when logical functions on a domain are put for the variables. From this come the notions *allgemeingültig* and *erfüllbar*, the question whether the rules reach all valid formulas, and the decision problem. The last two pages solve it for formulas with only all-signs or only existence signs in front.

## Definitions

* **Correspondence with sets** (89 r00-r13, text). ¬, &, ∨: complement, intersection, union. (x)(Φ(x) → Ψ(x)): φ is a subset of ψ. (x)(Φ(x) ~ Ψ(x)): φ = ψ. At the margin, missing in the transcription: (Ex)(Φ(x) & Ψ(x)), i.e. φ and ψ meet. Functions of two arguments: sets of pairs. (x)(Ey)Φ(x,y): everything occurs as a first element.
* **Valid** (89 r14 with the bracket on r13). The bracket, missing in the transcription, reads: („identisch“ heisst hier: für alle in Betracht kommenden logischen Funktionen. That is the definition: true for all logical functions put for the formula variables. **Satisfiable** (89 r15) is only named: true for at least one choice (reconstruction).
* **Dependence** (90 r15-r23). Narrow sense: 𝔖 is derivable from 𝔄₁,…,𝔄_k by the predicate calculus. Wider sense: the meaning of the basic relations is switched off; Pu, Gr, Inc, = become variables A(x), B(x), C(x,y), D(x,y), and 𝔄₁ & … & 𝔄_k → 𝔖 is required to be valid.

## Claims and proofs

**1. Duality** (89 r18-19; 92 r20). F is valid iff ¬F is not satisfiable. The text states one direction of each half. Proof (reconstruction): under every choice of functions exactly one of F, ¬F is true.

**2. Finite domains** (90 r02-03). Validity in a domain of k things is "k-zählig identisch" (pp. 82-84). Reconstruction: functions on {1,…,k} are the same as truth values for the letters A_i, B_ij.

**3. Derivability from axioms as derivability of one formula** (90 r17-18; 92 r17-18).
1. If the 𝔄_ν have no free variables: 𝔖 is derivable from them iff 𝔄₁ & … & 𝔄_k → 𝔖 is derivable. (Text, without proof.)
2. From right to left: Schlußschema. From left to right: carry 𝔄₁ & … & 𝔄_k as an additional antecedent through the derivation; the schemata for (x) and (Ex) stay applicable because the bound variable a does not occur in it. (Reconstruction.)
3. The condition cannot be dropped: from A(a) follows (x)A(x), but A(a) → (x)A(x) is not derivable (p. 71).
4. Axioms with free variables can be replaced by closed ones 𝔄̃_ν (92 r17). The transcription "nur solche … gesetzt werden" has no verb and hides this step; the ink has "können". The tilde (92 r18) marks the closed axioms.

**4. Dependence, independence, consistency** (92 r20-21). Dependence of 𝔖: validity of 𝔄₁ & … & 𝔄_k → 𝔖. Independence: satisfiability of 𝔄₁ & … & 𝔄_k & ¬𝔖. Consistency: satisfiability of 𝔄₁ & … & 𝔄_k. By claim 1 (reconstruction of the steps).

**5. Only all-signs** (92 r01-05; 93 r02-12). (x)(y)(z)𝔄(x,y,z), 𝔄 without quantifiers, is valid iff 𝔄(1,2,3) is a propositional identity.
1. If 𝔄(1,2,3) is an identity, substitution gives 𝔄(a,b,c), and binding gives the formula. (93 r06 does this for an example and ends with "usw.")
2. If not, false-making truth values define functions on {1,2,3} for which the formula is false. (93 r11-12 does this for (Ex)A(x) → (x)A(x), i.e. (x)(y)(¬A(x) ∨ A(y)): ¬A₁ ∨ A₂ fails for Φ(1) true, Φ(2) false.)

The general criterion is not spelled out in the text; the pair of formulas in 92 r03 and the examples show it.

**6. Only existence signs** (93 r13-23). (Ex)(Ey)𝔄(x,y) is valid iff 𝔄(1,1) is a propositional identity.
1. Necessity (r14-16): take functions with the same value for all systems of arguments. For them 𝔄(x,y) has always the value of 𝔄(1,1); if this could be false, the formula would be false.
2. Sufficiency (r17-18): "Dann aber" (𝔄(1,1) being an identity) (x)𝔄(x,x) is identically true, hence (Ex)𝔄(x,x), and a fortiori (Ex)(Ey)𝔄(x,y). The domain is not empty (p. 68).
3. Example (r19-23): (Ex)(Ey)(¬A(x) ∨ A(y)), transformable into (Ex)¬A(x) ∨ (Ey)A(y), ¬(x)A(x) ∨ (Ex)A(x), (x)A(x) → (Ex)A(x). The instance is ¬A₁ ∨ A₁.

The text proves both directions in key words; I have only filled in the reason in step 1.

In both classes sufficiency is shown by a derivation. So there validity and derivability coincide, which answers the completeness question of p. 90 for these formulas.

## The open question on page 90

"Frage der Vollständigkeit unserer Regeln. Nur empirisch ausprobiert." In this winter Bernays presents completeness of the predicate calculus as open, supported only by the fact that the inferences of elementary geometry can be carried out in it. He keeps the two notions apart (92 r18 derivable, r19 "statt dessen auch Frage, ob die Formel identisch wahr") and returns to the question on p. 103. The equations of 92 r20-21 are therefore exact for the wider sense of dependence, and for derivability only if the rules are complete.

## Use of earlier and later pages

Earlier: negation of quantifiers and moving them to the front (73-75), deduktionsgleich (72), finite domains (82-84), logical functions (88). Later: p. 94 joins cases 5 and 6 to (x)(y)(Eu)(Ev)(Ew)𝔄, tested in a domain of two things; pp. 95-97 reduce in the direction of this form for the one-place calculus; p. 102 returns to axiomatics.

## Relation to published texts

Hilbert-Ackermann 1928, chapter III, for the setting, and Bernays-Schönfinkel 1928 for the decidable cases (from memory, not compared). The lecture proceeds by examples and gives, with each decision, the derivation.

## Slips and omissions of the writer

* 90 r06-10: the equality axioms have no x = y → (x = z → y = z). It does not follow from the ones listed: two things, Pu, Gr, Inc empty, "=" true for (1,1), (2,2), (1,2) only. He has the axiom on pp. 55, 57, 103.
* 90 r06-10: x, y, z without all-signs; r08-10 without the antecedent "x = y". Abbreviations.
* 90 r12-13: the drawing (x, y, z on a line, u, v, w on a line, three marked crossings) is, in my reading, the figure of Pappus; the page does not name it.

## Readings

Changed on a machine-read row: 93 r17.2 "aber" for "wahr". Doubts about the transcription: 92 r17.5 "können" for "nur"; 92 r20.2 "Beziehung" for "Bezeichnung"; 90 r19.10 "Beziehungen" for "Bezeichnungen" (on the ink alone; both make sense); 92 r21.8 "Erfüllbarkeit"; 92 r08.2 "wann" for "wenn" (the outlines cannot be told apart); two additions on p. 89 (r04 formula, r13 bracket).

## Open

* 93 r14.6 "denselben" or "den": the signs are alike; the sense wants "denselben".
* 90 r24, struck out, only partly legible.
* 89 r13: the end of the bracket runs over the page edge; a better photograph of the right margin would settle it.
* What p. 91 says between the completeness question and "Einfachster Fall".
