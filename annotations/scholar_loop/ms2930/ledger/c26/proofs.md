# Proofs of pages 106 to 109

S = successor, S(y) = (y) = {y}. Marked [R]: reconstruction, not on the page.

## 1. Two definitions of the value (106 r04–r06)
Statement: y = b(x) iff the pair (x,y) is in b; or also: every pair in b with first member x has second member y.
1. First to second: b is a function. L01.
2. Second to first: x is in the domain of b. L01 (outside the domain the second form holds of every y).
Verdict: *complete as read*, with the unstated proviso "x in the domain".

## 2. Recursion theorem (106 r07–r24)
Statement: let 𝔄(x,y,z) hold, for fixed numbers x, y, of exactly one number z; let a, n be numbers. Then there is f on Z(n) = {0,…,n} with f(0) = a and 𝔄(y, f(y), f(S y)) whenever S y ∈ Z(n).
1. Z(x) is the intersection of all sets that contain x and with y all elements of y (r15–r17). L05, L06.
2. The page gives no proof but refers to Dedekind (r21).
3. [R] Z(0) = {0}; Z(S n) = Z(n) ∪ {S n}; S n ∉ Z(n). L08. In general: Z(n) ∪ {S n} contains S n and is closed under elements, and any such set includes it. S0 ∉ {0}. If S S n ∈ Z(S n), then S S n = S n, against page 105 (every number differs from the next), or S S n ∈ Z(n) and so S n ∈ Z(n), against the induction hypothesis.
4. [R] Existence by induction on n: f_0 = {(0,a)}; f_(S n) = f_n ∪ {(S n, c)}, c the one number with 𝔄(n, f_n(n), c). By 3 this is a function and the only new condition is the one for y = n. L02, L03, L09.
5. [R] Uniqueness by induction, from the uniqueness of z. L02.
6. Passage to all numbers (r22–r24): the set F of the pairs (n, f_n(n)), separated from the set of all pairs of numbers, is a function. L07. [R] By 5 every f_n is part of F, so F satisfies the recursion for all n.
Verdict: *gap at step 2* as written (proof by reference); closed by steps 3 to 5. The page states existence only; step 6 uses uniqueness silently. The reading f((y)) stands, L04.

## 3. Sum and product (107 r01–r09)
1. 𝔄: z = S y (r03): F(n) = a + n, the one second member beside n. L11, L12.
2. 𝔄: z = y + b, start value 0 (r07, r08): F(n) = b·n. L13, L14.
[R] In general: a+0 = a, a+S n = S(a+n); b·0 = 0, b·S n = b·n + b, by theorem 2.
Verdict: *complete with the change of L11* (formula missing in the transcription).

## 4. Order (107 r10–r14)
a ≤ b iff a ∈ Z(b); a < b iff a ≤ b and a ≠ b. L15, L16.
[R] Transitive, because a ∈ Z(b) gives Z(a) ⊆ Z(b); total by induction with 2.3; antisymmetric: a ≠ b, a ∈ Z(b), b ∈ Z(a) give b = S c, a ∈ Z(c), so S c ∈ Z(a) ⊆ Z(c), against 2.3.
Verdict: *complete as read* for the definitions; the properties are only named (r14): gap, filled above.

## 5. Fractions and cuts (107 r15–r19)
Pairs of numbers ≠ 0; (m,n) < (p,q) iff q·m < p·n; equivalent iff q·m = p·n. L17, L18, L19.
Verdict: *complete as read* as definitions, laws only checked for small numbers. The four properties of a cut are not listed (L20): *gap*.

## 6. Replacement (108 r03, r04)
Statement meant: if for each x ∈ a there is exactly one z with A(x,z), there is u with v ∈ u iff A(w,v) for some w ∈ a. L23.
As written the quantifier (z) covers A(x,z) only, and z in z = y is free. Then, with two things in the domain, the premise is true of every A: if (z)A(x,z) is true take y = z, if false take y ≠ z. The instance "v ∉ v" for A(w,v), with a not empty, gives a set of all v with v ∉ v: contradiction (Russell). L22, L24.
Verdict: *fails* as written, by a slip of one pair of brackets; the ink has no such bracket. This agrees with the lecture account, which calls it a real slip; the calculation shows that it is not a harmless one.

## 7. Group I (108 r19 to 109 r06)
1. Equality: symmetry from a=b & a=a → b=a; transitivity from b=a & b=c → a=c. L25.
2. a = b ~ (x)(a ε x ~ b ε x), a = b ~ (x)(x ε a ~ x ε b), for A-things. L26, L28. The first is superfluous from right to left: take (a) for x. L27.
3. 1) a thing without elements, one only by 2. L29. 2) a + (b). L30. 3), 4) subsets, union. L34.
4. Corollary (109 r03): (a) = 0 + (a): x ε 0+(a) iff x ε 0 or x = a, iff x = a. L35. It uses 1) besides 2).
5. 5) infinity. L36, L37; existence itself L38.
Verdict: *complete as read*. 1), 2) and extensionality alone already exclude every finite domain: n things would need 2^n sets (L31).

## 8. Group II (109 r08–r23)
r17 sorts, r12 the pair determines its members, r18 existence, r19 uniqueness, r20, r21, r23 equals for equals. L39 to L44, L46.
From r17, r12, r18, r19: Φ is the graph of a one-one function from pairs of A- or B-things to B-things. So k things need k·k pairs, and with an A-thing that is no B-thing there is no finite domain. L45.
r18 needs no further brackets if ∨ binds closer than &, as in his formula on page 14; read otherwise it contradicts r17. L41. The first reader's "slip?" is therefore withdrawn.
Verdict: *complete as read*; the axioms r12, r17–r19 hold in the domain of formal pairs (x,y).

## 9. Group III, beginning (109 r24–r30)
r27 sorts of η, L47, L49; r29–r30 unit set, L48. Verdict: *complete as read*, continued on page 110.
