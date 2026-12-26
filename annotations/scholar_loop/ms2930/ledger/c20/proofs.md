# Proofs on pages 80 to 83, with their ledger lines

## 1. Transitivity of < from the laws of addition (p. 80 r02 to p. 81 r07)

**Statement.** Write α(a,b,c) for a+b=c and a<c for ∃x α(a,x,c). From
(Ass) α(a,b,c) ∧ α(c,d,r) ∧ α(b,d,s) → α(a,s,r) and (Ex) ∀x∀y∃z α(x,y,z)
follows a<b ∧ b<c → a<c. The axioms are L01, L02 (commutativity, not used), L03.

| step | formula | rows | lines |
|---|---|---|---|
| 1 | the theorem unfolded: ∃x α(a,x,b) ∧ ∃y α(b,y,c) → ∃z α(a,z,c) | 80 r10–r12 | L04 |
| 2 | α(a,r,b) ∧ α(b,s,c) ∧ α(r,s,d) → α(a,d,c), substitution in (Ass) | 80 r13–r14 | L06 |
| 3 | α(r,s,d) → (α(a,r,b) ∧ α(b,s,c) → α(a,d,c)) | 80 r15–r16 | L07 |
| 4 | ∃z α(r,s,z) → ∃z (α(a,r,b) ∧ α(b,s,c) → α(a,z,c)), d bound on both sides; formula not written out | 80 r17 | L08 |
| 5 | ∃z α(r,s,z), from (Ex) | 80 r18 | L09 |
| 6 | ∃z (α(a,r,b) ∧ α(b,s,c) → α(a,z,c)), detachment | 80 r19–r20 | L10 |
| 7 | α(a,r,b) ∧ α(b,s,c) → ∃z α(a,z,c) | 81 r02–r03 | L11 |
| 8 | the theorem: exportation, schema for r, exchange, schema for s, importation | 81 r04–r06 | L12 |
| 9 | commutativity is not used | 81 r07 | L13 |

**Verdict: complete as read.** Every step was checked as a syntactic step of his calculus (axioms, schemata,
detachment, propositional calculus), so this is a proof and not only a test in small domains. Bernays names the
means of steps 4 and 8; the formulas in between are supplied. L05: neither (Ass) nor (Ex) can be left out.

**Against the lecture account.** `lecture/lecture.md`, section G (Theories), says that irreflexivity is derived here
too. It is not on these pages, and it does not follow: in a domain with the one thing 0 and 0+0=0 all three axioms
hold and 0<0 (L05).

## 2. Geometrical axioms (p. 81 r09 to r18)

No proof, three axioms. Incidence: holds as read (L14). Joining line (r14): as transcribed it is not closed and is
false in the triangle and in the Fano plane (L15); with two points and (Ez), as the ink has it, it is true, and it
is the only such variant (L16). Uniqueness (r16–r17): the closing bracket is missing in the transcription and
stands in the ink (L17, L18). The conjunct Gr(z) of the cancelled first version is superfluous beside r13 (L19).
**Verdict: complete with the changes of L15 and L17.**

## 3. Consistency of the predicate calculus (p. 81 r20 to p. 82 r04)

**Statement.** No formula is derivable together with its negation.

1. Delete quantifiers and arguments; letters with different numbers of places become different propositional
   variables (81 r21–r22): L21.
2. ∀x A(x) → A(a) becomes A → A (82 r01): L22.
3. Premiss and conclusion of the schema get the same image (82 r02–r03): L23.
4. So only identical formulas are obtained (82 r02–r04): L24. The page does not mention the dual axiom and schema,
   detachment and substitution; they are checked in L23 and L24.
5. The image of ¬F is the negation of the image of F, and not both are identical: L20 (81 r20).

**Verdict: complete as read.** Supplied by hand: the induction on the length of the derivation, with steps 2 to 4
as its cases. The remark on the small bearing of the proof (82 r04) is not a checkable claim (L44); a reason is that
the map also passes ∃x A(x) → ∀x A(x), which fails for two things (L24).

## 4. k-valued identity: two examples (p. 82 r06 to r11)

- ∀x A(x) ∨ ¬A(a) is one-valued identical (L25), not two-valued (L26): A₁ true, A₂ false, a=1.
- ∀x A(x) ∨ ∀x(¬A(x) ∨ B(x)) ∨ ∀x(¬A(x) ∨ ¬B(x)) is two-valued identical (L27), not three-valued (L28): one thing
  with A and B, one with A without B, one without A.

**Verdict: complete as read** (the page asserts, the program computes). The link with equal deductive strength (r06)
is not stated (L45).

## 5. Application to two things (p. 82 r12 to p. 83 r14)

The rule of 82 r20–r22 agrees with truth in the domain of k things in the cases tried (L29).

1. Example (83 r07–r10): ∃x∀y A(x,y) → ∀y∃x A(x,y). The formula is missing in the transcription (L30); r08 determines
   it among 64 prefix forms, and the ink has it (L31). Outer, then inner signs: r08, r09 (L31, L32); r09 is
   identical (L33), its converse is not.
2. ¬∀x A(x) ~ ∃x ¬A(x) (L34) becomes De Morgan's law (L35).
3. ∀x(A ∨ B(x)) ~ A ∨ ∀x B(x) (L36) becomes the distributive law (L37).

**Verdict: complete with the change of L30.**

## 6. Derivable formulas are two-valued identical, first half (p. 83 r15 to r20)

1. The axiom ∀x A(x) → A(a) becomes A₁ ∧ A₂ → A₁ and A₁ ∧ A₂ → A₂, both identical: L38, L39.
2. Schema: if F → G(1) and F → G(2) are identical, so is F → G(1) ∧ G(2): L40. Both premisses are needed; this is why
   the definition asks for every replacement (83 r04–r05, L41).

**Verdict: complete as read for the steps on the page; the theorem has a gap here.** The dual axiom and schema are not
mentioned; substitution, detachment and the conclusion stand on p. 84.
