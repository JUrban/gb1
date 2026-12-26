# Proofs of pages 98-101, with their ledger lines

## 1. Darii decided (98 r01-r07)
Statement: (∀x(M→P) & ∃x(S&M)) → ∃x(S&P) is valid.
1. The implication (r02): L01.
2. Negation driven inwards, disjunction of three members (r03): L02.
3. The two ∃ joined, prefix ∀x∃y (r04): L03.
4. By p. 94, ∀x∃y A(x,y) is valid iff A(1,1) is a tautology (rule not named on the page) (r05): L04.
5. Multiplied out, trivial fourth factor omitted (r06): L05. Tautology (r07): L06.

Verdict: *complete as read* (the rule of step 4 comes from p. 94).

## 2. Löwenheim, on the example ∀x∀y∀z∃u∃v A (98 r08-100 r08)
Statement: if the formula is satisfiable but in no finite domain, it is satisfiable in the domain of the numbers.
1. The formula (98 r09, only in the ink): L07. The case assumed occurs (r10-r13): L08.
2. A thing called 1; a fixed pair u,v for every triple (r14-r18): L09, choice, not checkable.
3. The triples ordered by greatest number, then by first difference (r19-r21): L10-L13.
4. Triple 1 1 1; not both things are 1; names 2 and 3 (99 r03-r11): L14-L16.
5. Triples 1 1 2 to 3 3 3; new things get the smallest free number; at least 4 is used, else a model of three things (r12-r17): L17-L19.
6. Triples 1 1 4 to k k k (r17-r18): L20. Again a new number, "since otherwise" the formula would be k-zählig *identisch* (r19-r21): **L21 fails**. Closing in k numbers gives satisfiability for k things and not validity. With *erfüllbar* the step is that of r17 and holds.
7. By induction every number becomes a name (r22): L22.
8. Functions carried over to the numbers; they satisfy the formula (100 r01-r08): L23. General reason: the pair of the three things was numbered when their triple came up, and a matrix without quantifiers keeps its value.

Verdict: *fails as written at step 6 by one word* (slip of the pen, the ink has identisch); *complete* with erfüllbar understood. L22 and L23 are evidence, the general reasons are the sentences given here.

## 3. One-place calculus: satisfiable implies satisfiable in the finite (100 r09-r21)
1. Theorem (r11-r12): L24. Equivalent form (r12-r13): L25. Remark on derivability (r13-r16): L26, refers to p. 97.
2. k letters, 2^k distributions of values, one class for each that occurs (r17-r20): L27.
3. The classes as things: satisfiable with at most 2^k (r20-r21): L28, L24.

The page has catchwords for step 3. Supplied: each letter has the same value for all things of a class; induction on the formula, where for ∀ and ∃ every class is the class of some thing and conversely.

Verdict: *gap at step 3* (the induction is not written); closed by the sentence above.

## 4. Ackermann's case ∃x∀y (101 r01-r12)
Statement: if ∃x∀y A(x,y) is valid for a domain of n ≥ 4 things, so is A*, got by keeping in the distinguished conjunctive form only the members A(x,x), A(y,y), B(x,x), …
1. The remark (r02-r06): L29 (one letter, n = 4, all normal forms), L30 (two letters, n = 4, 5, 6); wording of r03: L43.
2. The word "ausgezeichnete" is needed: L32. The converse is trivial, hence the reduction (r07): L31.
3. Below 4 things it fails (r08): L33. Examples: r09, L34 and L35; r10-r12, L36-L38. The second shows that 4 is exact.

Proof, not on the page. Let A* fail for n things. Call the values of A(x,x), B(x,x), … the type of x. To each occurring type t there is an occurring type g(t) for which some member of the form has its kept part false. g runs into a cycle of m ≤ n different types. Place things on a cycle: m things if m ≥ 3, four of alternating types if m = 2, three if m = 1; each remaining thing gets the type of the first thing and the second as partner. No thing is its own partner and no two are partners of each other, so the deleted parts can be made false independently (L30). Then every x has a y with A(x,y) false.

Verdict: *gap* on the page (no proof of the remark, as the heading "Bemerkung" suggests); closed by the proof above. Examples: *complete* with the formula of r09 from the ink.

## 5. Identity (101 r13-r17)
1. r13 (formula only in the ink): valid exactly for 2 or more things, L39.
2. r14: valid exactly for at most 2 things, L40.
3. r15-r16: both together valid for exactly 2 things, L41. This confirms the conjecture of `lecture/lecture.md` that the sentence fits the conjunction; no & is seen between the formulas.
4. r17: valid in every domain, L42; the page says nothing of it.

Verdict: *complete with the formula of L39*; purpose of r17 open.

`lecture/lecture.md` is contradicted by none of the computations; it too takes identisch in 99 r21 for a slip.
