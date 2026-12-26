# Proofs of pages 80-83

"Finite check" below means: no countermodel up to the size given in the ledger; it is evidence, not a proof.

## 1. Transitivity of the smaller-relation (page 80 r03 - page 81 r07)

Write P(a,b,c) for a+b=c, and a<c for (Ex)P(a,x,c) (L01).
**Assumed:** associativity (r06-r07, L02), commutativity (r08, L03), existence of the sum (r09, L04).
**Theorem** (r10, L05): a<b & b<c -> a<c; written out (r11-r12, L06): (Ex)P(a,x,b) & (Ey)P(b,y,c) -> (Ez)P(a,z,c).

1. P(a,r,b) & P(b,s,c) & P(r,s,d) -> P(a,d,c): associativity with b,c,d,r,s := r,b,s,c,d (080 r13-r14, L07).
2. P(r,s,d) -> {P(a,r,b) & P(b,s,c) -> P(a,d,c)}: exportation (r15-r16, L08).
3. (Ez)P(r,s,z) -> (Ez)(P(a,r,b) & P(b,s,c) -> P(a,z,c)): d bound on both sides (r17, L09).
4. (Ez)P(r,s,z): from the existence of the sum (r18, L10).
5. (Ez)(P(a,r,b) & P(b,s,c) -> P(a,z,c)): detachment from 3 and 4 (r19-r20, L11).
6. P(a,r,b) & P(b,s,c) -> (Ez)P(a,z,c): transformation (081 r02-r03, L12).
7. The theorem: exportation, scheme for the existential sign for r and for s, importation (r04-r06, L13).

The remark that commutativity is not used (r07) is right: no step cites it, and the theorem holds in the
non-commutative models tried (L15). Direct check of the whole: L14.
**Verdict: complete as read.** Steps 3, 4, 6, 7 are instances of rules of pages 78-79; here they have a finite check.

## 2. Axioms of incidence (page 81 r09-r18): no proof

Incidence joins a point to a line (r13, L16); two points have a common line (r14, L17); different points have
at most one (r15-r17, L18). **L17 fails as transcribed; it holds with the doubt entered there**, and among the
four readings tried only that one holds in the three finite geometries.

## 3. Consistency by dropping the variables (page 81 r20 - page 82 r04)

1. Quantifiers and arguments are dropped (081 r21, L20): the value on a domain of one thing.
2. The axiom for the universal sign becomes A -> A (082 r01, L21).
3. In the scheme premise and conclusion become the same formula (r02-r03, L22).
4. So only identical formulas arise (L23), and a formula and its negation are never both derivable (L19).

**Verdict: complete as read as a sketch.** Step 4 is an induction on derivations, not computed; the page does not
write out substitution, detachment, or the axiom and scheme for the existential sign.

## 4. Two examples (page 82 r06-r11)

(x)A(x) v not-A(a) is 1-valid, not 2-valid: A true of one thing, a the other (L24, L25).
(x)A(x) v (x)(not-A v B) v (x)(not-A v not-B) is 2-valid, not 3-valid: one thing outside A, one in A and B, one in A
and not B (L26, L27). The page states both without proof. **Verdict: complete as read.**

## 5. Replacement on a domain of two (page 82 r12 - page 83 r14)

Rules: (x) becomes a conjunction, (Ex) a disjunction (L29, L30); L28 is heuristic.
First example: (Ex)(y)A(x,y) -> (y)(Ex)A(x,y) (083 r07, L31); outer quantifiers (r08, L32); inner ones (r09, L33);
the result is identical (r10, L34). **Complete once the formula of r07, which is on the paper, is supplied.**
Second: r11 (L35) becomes r12. **Complete with the change of L36**; as read r12 is not identical.
Third: r13 (L37) becomes r14 (L38). **Complete as read.**

## 6. Every derivable formula is 2-valid: beginning (page 83 r15-r20)

1. (x)A(x) -> A(a) (r16, L39) becomes A1 & A2 -> A1 or A1 & A2 -> A2 (r17, r18): **complete with the doubts of
   L40, L41**; as transcribed both fail.
2. Scheme: from A -> B(1) and A -> B(2) identical, A -> B(1) & B(2) identical (r19-r20, L42). Complete.

**Verdict:** the argument goes on on page 84; the existential axiom and scheme are not treated on these pages.
