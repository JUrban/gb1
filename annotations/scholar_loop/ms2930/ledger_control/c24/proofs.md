# Proofs of pages 98 to 101

## 1. The syllogism darii is identical (98 r01–r07)
**Statement.** (∀x(Mx→Px) ∧ ∃x(Sx∧Mx)) → ∃x(Sx∧Px) is valid.
1. r02 → r03: resolve the implication, move the negations inward. L02.
2. r03 → r04: prefix form ∀x∃y{¬Sx ∨ ¬Mx ∨ (My∧¬Py) ∨ (Sy∧Py)}. L03.
3. r04 → r05: a one-place ∀∃ formula is valid iff its matrix is identical for one thing (take y = x). L10, L04, L06.
4. r05 → r06: multiply out the last two terms; the factor ¬P∨P is left out. L08, L09.
5. r07: identical. L05–L07; the result directly: L01.

**Verdict:** complete with the changes of L04/L05 (r05.1) and L07/L08 (r06.1); both are in the ink.

## 2. Löwenheim's theorem on an example (98 r08 – 100 r08)
**Statement.** If ∀x∀y∀z∃u∃v 𝔄(x,y,z,u,v) is satisfiable, but in no finite domain, it is satisfiable in the domain of the whole numbers.
1. Choose for every triple a pair u,v with 𝔄 true; call one thing 1 (98 r14–r18). This is a definition and uses choice.
2. Order the triples by greatest number, then by the first differing place (98 r19–r21). L11–L13.
3. If both things for 1 1 1 are thing 1, the formula holds for one thing, against the assumption (99 r05–r07). L14.
4. Name u₁₁₁, v₁₁₁ by 2, 3 (99 r08–r11). L15. The case written out is that of three different things; the others are alike.
5. Triples 1 1 2 to 3 3 3; at least 4 is needed (99 r12–r17). L16, L17.
6. Triples 1 1 4 to k k k; a further number is needed (99 r18–r21). L18, L19, L20.
7. So every whole number is used (99 r22). L21 (one example); in general by steps 5 and 6.
8. Carry the functions over to the numbers; every triple of numbers is treated at some time, so its pair has names, and the formula holds (100 r01–r08). L22 (finite models by machine).

**Verdict:** complete, but for a slip on the paper in step 6: r21 has "identisch" where the step yields, and needs, "erfüllbar" (L19; compare 99 r07 and r17).

## 3. One-place formulas: satisfiable, then satisfiable in the finite (100 r09–r21)
**Statement.** A satisfiable one-place formula with k predicates is satisfiable in a domain of at most 2^k things. Equivalent: a one-place formula identical in every finite domain is valid. L24.
1. k predicates give 2^k distributions of values, hence at most 2^k classes. L25.
2. Each formula keeps its value when the classes are taken as the things. L23 (sample). Proof by induction on the formula; the page does not say it.
3. The bound 2^k cannot be lowered. L26 (not claimed on the page).

**Verdict:** complete as read, step 2 being tacit. The remark on derivability (r13–r15) rests on an earlier page: L40.

## 4. Ackermann's case (Ex)(y) (101 r01–r12)
**Statement.** If ∃x∀y 𝔄(x,y) is valid in a domain of n ≥ 4 things, so is the formula left when only A(x,x), A(y,y), B(x,x), B(y,y), … are kept in the distinguished conjunctive normal form of 𝔄.

The page states this without proof. L27 decides it for one predicate and n = 4. A proof (mine, not on the page): suppose the reduced formula is refuted on n things. Then every x has a partner y(x) such that the diagonal part of some conjunct is false at (x, y(x)).
* If y(x) = x for some x, give all things the kind of x and let y run round a cycle of n things.
* If there is a 2-cycle x, y(x), give the things of a 4-cycle these two kinds alternately; let the remaining things take the partners fitting their kind in that cycle. This needs n ≥ 4 (L28).
* Otherwise leave the partners as they are.

Now the unordered pairs {x, y(x)} are all different, so A(x,y(x)), A(y(x),x), … can be chosen freely to make the whole conjunct false for each x. The given formula is refuted.

**Fewer than 4 things** (r08): L28, L29. Examples:
* r09: ∃x∀y(F(x,y) ∨ ¬F(y,x)) is valid with two things, not with three. L30, L31.
* r10–r12: ∃x∀y[(A(x,x) ∨ ¬A(y,y) ∨ A(x,y) ∨ ¬A(y,x)) ∧ (B(x,x) ∨ ¬B(y,y) ∨ A(x,y) ∨ ¬A(y,x))] is valid with three things, not with four; its reduced formula is not valid. L32–L36.

**Verdict:** examples complete as read; theorem stated only, true.

## 5. Adding identity (101 r13–r17)
* r13: ∃x∃y(x≠y ∧ ∀z(A(x)∧A(y)→A(z))) is valid exactly with two or more things. L37.
* r14: ∃x∃y(A(x)∧A(y)∧x≠y) → ∀zA(z) is valid exactly with at most two things. L38.
* r15 gives the two bounds. L39: true if each formula takes its own bound; row 14 alone does not satisfy both.
* r17: nothing is asserted. L41.

**Verdict:** complete as read, with r15 taken as in L39.

There is no `lecture/` account in the folder, so nothing to compare.
