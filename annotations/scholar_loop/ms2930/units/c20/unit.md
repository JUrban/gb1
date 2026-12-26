# Pages 80 to 83: theories, consistency, two-valued identical formulas

Rows are cited as page.row. „Text“ means Bernays says it; „reconstruction“ means I supply it.

## 1. Order from addition (80.r02 to 81.r07)

**Data (text).** α(a,b,c) for a + b = c. Definition: a < c :↔ (Ex)α(a,x,c) (80.r04/r05). Axioms under one brace (80.r06 to r09):

- (Ass) α(a,b,c) & α(c,d,r) & α(b,d,s) → α(a,s,r)
- (Kom) α(a,b,c) → α(b,a,c)
- (Ex) (x)(y)(Ez)α(x,y,z)

**Theorem (80.r10 to r12).** a < b & b < c → a < c.

**Derivation.**
1. α(a,r,b) & α(b,s,c) & α(r,s,d) → α(a,d,c): substitution in (Ass) (80.r13/r14).
2. α(r,s,d) → {α(a,r,b) & α(b,s,c) → α(a,d,c)}: exportation (80.r15/r16).
3. (Ez)α(r,s,z) → (Ez)(α(a,r,b) & α(b,s,c) → α(a,z,c)): d bound on both sides (80.r17; the formula itself is reconstruction).
4. (Ez)α(r,s,z): from (Ex) (80.r18).
5. (Ez)(α(a,r,b) & α(b,s,c) → α(a,z,c)): modus ponens (80.r19/r20).
6. α(a,r,b) & α(b,s,c) → (Ez)α(a,z,c): (Ez) moved into the consequent (81.r02/r03).
7. (Ex)α(a,x,b) & (Ey)α(b,y,c) → (Ez)α(a,z,c): schema for (E) applied to r and to s, between exportation and importation (81.r04 to r06; the single steps are written out in page081/argument.md, S2, as reconstruction).

**Remark (text, 81.r07):** (Kom) is not used. Correct; neither is uniqueness of the sum, which is not among the axioms at all (my observation). The point of the example is that every step is a rule from the list of p. 79.

## 2. Geometry (81.r09 to r18)

Basic relations Pu(x), Gr(x), Inc(x,y), x = y; axioms

- (x)(y)(Inc(x,y) → Pu(x) & Gr(y))
- (x)(y)(Pu(x) & Pu(y) → (Ez)(Inc(x,z) & Inc(y,z)))
- (x)(y)(z)(u)(x ≠ y & Inc(x,z) & Inc(y,z) & Inc(x,u) & Inc(y,u) → z = u)

and, named only, Zw(x,y,z) and Kg(x,y;u,v). These are Hilbert's first axioms of connection. The working transcription has the second one as „Pu(x) & Gr(y) → (Ex)(…)“; the ink has Pu(y) and (Ez), and only this makes sense. A first version, cancelled, carried Gr(z) along and wrote Ink instead of Inc. The list with equality returns on p. 90, where the passage from axiomatics to the decision problem is made.

## 3. Consistency of the predicate calculus (81.r20 to 82.r04, in square brackets)

**Claim.** 𝔄 and ¬𝔄 are not both derivable.

**Proof.** Let 𝔄° arise from 𝔄 by deleting quantifiers and arguments; formula variables with different numbers of arguments give different propositional variables (81.r21/r22).
1. (x)A(x) → A(a) becomes A → A (82.r01). (Dual axiom the same: reconstruction.)
2. Premiss and conclusion of the quantifier schema have the same image (82.r02/r03).
3. Identical formulas, substitution and modus ponens are respected (reconstruction).
4. So the image of every derivable formula is identical (82.r02/r04).
5. (¬𝔄)° is ¬(𝔄°), and not both are identical (reconstruction of the last step).

**His reservation (82.r04):** the proof has no great bearing. The reason is not stated. Reconstruction: the map is the evaluation in a domain with one thing; it says nothing about axiom systems that need more things, such as the geometry just given together with an axiom that there are two points.

## 4. k-valued identical formulas (82.r06 to 83.r20)

**Definition (82.r18 to r22, 83.r01 to r06; k = 2).** Replace (x)𝔄(x) by 𝔄(1) & 𝔄(2), (Ex)𝔄(x) by 𝔄(1) ∨ 𝔄(2), each free variable by 1 or 2 at will; write A₁, B₂, B₁₂ for A(1), B(2), B(1,2). The formula is two-valued identical if every such replacement gives an identical formula of the propositional calculus. The case k = 1 is the map of section 3.

**Examples showing that the notions differ (82.r07 to r11).**
- (x)A(x) ∨ ¬A(a) is one-valued but not two-valued identical: A₁ true, A₂ false, a = 1.
- (x)A(x) ∨ (x)(¬A(x) ∨ B(x)) ∨ (x)(¬A(x) ∨ ¬B(x)) is two-valued but not three-valued identical: a counterexample needs a thing without A, one with A and without B, one with A and B, hence three things.
I derived both and checked them by truth tables. They stand under the heading „division into formulas of equal deductive strength“ (82.r06). Reconstruction of the connection: since derivation preserves k-valued identity, neither formula is derivable, and the two are not of equal deductive strength; against the two classes of the propositional calculus (p. 72) there are here infinitely many (p. 84 states the case k against k+1).

**Heuristic reason (82.r12 to r17).** The quantifier rules were obtained by a passage to the limit from those for & and ∨; applying them to finite domains must lead back.

**Theorem (stated on p. 84):** every derivable formula is two-valued, and in the same way k-valued, identical. **Proof, first half (83.r15 to r20):**
1. (x)A(x) → A(a) gives A₁ & A₂ → A₁ and A₁ & A₂ → A₂.
2. Schema: from 𝔄 → 𝔅(1), 𝔄 → 𝔅(2) identical follows 𝔄 → 𝔅(1) & 𝔅(2) identical. Here it matters that the premiss is identical for *every* choice of a.
3. Dual axiom and schema: not mentioned (reconstruction: A₁ → A₁ ∨ A₂; case distinction).
4. Substitution and modus ponens: p. 84.

**Worked cases (83.r07 to r14):** (Ex)(y)A(x,y) → (y)(Ex)A(x,y) becomes (A₁₁ & A₁₂) ∨ (A₂₁ & A₂₂) → (A₁₁ ∨ A₂₁) & (A₁₂ ∨ A₂₂); negated universal sign becomes De Morgan; (x)(A ∨ B(x)) ~ A ∨ (x)B(x) becomes the distributive law.

## 5. Dependence and use

Needed: rules of pp. 63 to 79. Used later: p. 84 (theorem; k+1 implies k), pp. 86-88 (a formula identical in every finite domain and not derivable), p. 90 and 100 (k-valued identity as validity in domains of k things; monadic calculus).

## 6. Slips and corrections of the writer

- 80.r06: e corrected to r. 80.r07: „assoziatives Gesetzes“, the last s too many.
- 81: Ink changed to Inc; cancelled axiom; (z)(u) forgotten and added.
- 83.r16/r17: German letters begun and cancelled in favour of Latin formula variables.

## 7. Open

- 81.r21.1, the first word (Würde?): more cuttings of würde/würden would settle it. The sense does not depend on it.
- 81.r04, cancelled outline after mit: probably Importation und.
- 82.r02 Veränderung and 82.r04 Tragweite fit outline and sense, but the folder has no cutting of either.
