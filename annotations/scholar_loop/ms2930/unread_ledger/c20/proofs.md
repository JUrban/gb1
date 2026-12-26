# The proofs of pages 80–83

## 1. Transitivity of the order defined from the sum (page 80 r03 – page 81 r07)

α(a,b,c) stands for a+b=c; a<c is defined as ∃x α(a,x,c) (L01).
Axioms: associativity (r06–r07, L02), commutativity (r08, L03), existence of the sum (r09, L04).

**Theorem.** a<b ∧ b<c → a<c, that is ∃x α(a,x,b) ∧ ∃y α(b,y,c) → ∃z α(a,z,c) (page 80 r10–r12).

1. α(a,r,b) ∧ α(b,s,c) ∧ α(r,s,d) → α(a,d,c): associativity with other letters (r13–r14; L05).
2. α(r,s,d) → (α(a,r,b) ∧ α(b,s,c) → α(a,d,c)): exportation (r15–r16; L06).
3. d bound on both sides by ∃z: ∃z α(r,s,z) → ∃z (α(a,r,b) ∧ α(b,s,c) → α(a,z,c)) (r17; L07).
4. ∃z α(r,s,z) from the third axiom (r18; L08).
5. Detachment: ∃z (α(a,r,b) ∧ α(b,s,c) → α(a,z,c)) (r19–r20; L09).
6. α(a,r,b) ∧ α(b,s,c) → ∃z α(a,z,c) (page 81 r02–r03; L10).
7. The scheme for the existential sign twice, with exportation and importation: the theorem (r04–r06; L11, L12).

Remark r07, commutativity is not used: true. Of the three axioms it is the only one that can be left out (L13).

Verdict: *complete as read*.

## 2. The geometric axioms (page 81 r09–r18)

Primitive predicates Pu(x), Gr(x), Inc(x,y) (r09, L14), and x = y.

* Inc(x,y) → Pu(x) ∧ Gr(y) (r13; L16).
* Pu(x) ∧ Pu(y) → ∃z (Inc(x,z) ∧ Inc(y,z)) (r14; L17, L18).
* x ≠ y ∧ Inc(x,z) ∧ Inc(y,z) ∧ Inc(x,u) ∧ Inc(y,u) → z = u (r15–r17; L19, L20).

No derivation, only a list. Verdict: *complete with the changes of L14, L17 and L18*; as transcribed the second axiom is false in every plane.

## 3. Consistency by leaving out the variables (page 81 r20 – page 82 r04)

**Theorem.** 𝔄 and ¬𝔄 are not both derivable.

1. Leave out quantifiers and arguments: (x)A(x) and (x)(Ey)A(x,y) become A (r21–r22; L22).
2. (x)A(x) → A(a) becomes A → A (page 82 r01; L23).
3. The scheme from 𝔄 → 𝔅(a) to 𝔄 → (x)𝔅(x) changes nothing (r02–r03; L24).
4. So only identical formulas are derivable (r02–r04; L25), and a formula and its negation are not both identical (L21).

Verdict: *gap at step 4*: the page does not write out the dual formula and scheme for the existential sign, nor that substitution and detachment keep formulas identical. These are standard; the general statement was not checked by program.

## 4. Formulas identical for k things only (page 82 r06–r11)

* (x)A(x) ∨ ¬A(a): holds for one thing, fails for two (L26).
* (x)A(x) ∨ (x)(¬A(x) ∨ B(x)) ∨ (x)(¬A(x) ∨ ¬B(x)): holds for one and two, fails for three (L27).

Verdict: *complete as read*.

## 5. Transformation for two things (page 82 r18 – page 83 r20)

The rule: (x)𝔄(x) becomes 𝔄(1) ∧ 𝔄(2), (Ex)𝔄(x) becomes 𝔄(1) ∨ 𝔄(2) (L28, L29); A(1), B(2), B(1,2) are written A₁, B₂, B₁₂ (page 83 r01–r02; L30). Two-fold identical means: identical in the variables A, B, A₁, B₁, B₂ and so on (r03–r06; L31).

Examples:

* ∃x∀y A(x,y) → ∀y∃x A(x,y) becomes r08, then r09, a tautology (L32–L34).
* ¬(x)A(x) ~ (Ex)¬A(x) becomes r12, a tautology (L35, L36).
* (x)(A ∨ B(x)) ~ A ∨ (x)B(x) becomes r14, a tautology (L37, L38).

General consideration, begun here:

1. (x)A(x) → A(a) becomes A₁ ∧ A₂ → A₁ and A₁ ∧ A₂ → A₂ (r16–r18; L39–L41).
2. If 𝔄 → 𝔅(1) and 𝔄 → 𝔅(2) are two-fold identical, so is 𝔄 → 𝔅(1) ∧ 𝔅(2) (r19–r20; L42).

Verdict: examples *complete as read*; the general consideration *complete with the changes of L41* as far as these pages go. It continues on page 84.
