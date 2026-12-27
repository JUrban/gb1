**Item.** Prove, refute, or class as needing no proof the results R073, R077, R081 (pages 34, 36, 38).

**Done.** `checks/nd.py` checks natural deduction with equality line by line; `checks/run_all.py` holds the derivations and the finite tests. I looked at the page overviews; no reading is at stake.

**Outcome.** All three hold. R073 and the checkable formula of R077 are derived by program; R081 rests on a hand proof.

## R073: the objects of thought form an infinite system (p. 34 r17-r21; p. 38 r02-r04)
O = object of thought, T = thought, phi(x) = the thought of x. Premises, informal and not provable:
(1) O(x) -> T(phi x); (2) thoughts are objects of thought; (3) phi is one-one on O; (4) some object is no thought.
Conclusion, Dedekind's definition: phi maps O into O, one-one, and misses an object.
K01 derives it: (1), (2) give the mapping; the object c of (4) is no value, since phi v = c would make c a thought.
Each premise is needed (K03); no system of 1-4 things satisfies all four (K02).
Page 38: a, phi a, phi phi a, ... are all different. Base K04 (a is no value), step K05 (phi keeps different things different); the induction over the number of applications is mine.
The proof uses phi(a) = thought of a, so it needs the known slip of the pen at r19 (S13) to be set right. It is conditional: page 40 (R085, not rechecked here) attacks the totality under a further premise.

## R077: the numbers 0, 1 and the next (p. 36 r06-r17)
The three clauses are definitions. The formula in the table, the two wordings of "exactly one", is derived in both directions for all domains (K06, 47 lines). That the recursion 0, next gives "k-numbered iff k things" is tested on 6 things (K07), with "next" taken up to equinumerosity.

## R081: the number of the finite numbers (p. 38 r15-r19)
**Assumptions.** Every concept P has a number #P which is a thing, #P = #Q iff P and Q are equinumerous; comprehension for concepts. 0 = #(empty). F(m,n): there are Q and x in Q with n = #Q, m = #(Q without x). Phi(m,n): n has every property that m has and that F hands on. Finite: Phi(0,n). N = the finite numbers, N(n) = {m : Phi(m,n)}.

**L1.** F is one-valued and one-one, and nothing precedes 0: removing or adding one element preserves equinumerosity (compose with a swap); Q containing x is not empty.

**L2.** If F(a,b): N(b) = N(a) with b added. One inclusion is closure. For the other let E(z): z = m, or F(c,z) for some c with Phi(m,c). E holds of m and is handed on, so Phi(m,b) gives E(b): m = b, or by L1 c = a.

**L3.** If a is finite and F(a,b), then not Phi(b,a). Induction on a. a = 0: "not 0" is handed on, so Phi(b,0) forces b = 0, but F(0,0) is impossible. Step: F(c,a), claim true for c; suppose F(a,b), Phi(b,a). By L2, b = a or Phi(b,c). If b = a, then F(a,a) and F(c,a) give c = a, so F(c,c), Phi(c,c), against the claim for c. If Phi(b,c), then closure with F(a,b) gives Phi(a,c), against the claim for c at F(c,a).

**L4.** For finite n: F(n, #N(n)). Induction. N(0) = {0} by L1, and F(0, #{0}). If F(a,b) and F(a,#N(a)), then b = #N(a) (L1); N(b) is N(a) with the new element b (L2, L3), so F(#N(a), #N(b)), that is F(b, #N(b)).

**L5.** A concept with a finite number is not equinumerous with a proper part. Induction. Empty: clear. F(a,k), #P = k, h one-one from P onto R, R a proper part of P: take x in P outside R. Then h(x) differs from x, and h maps P without x onto R without h(x), a proper part of P without x. That concept has number a (L1), against the induction hypothesis.

**Theorem.** #N is no finite number. By L4 and L1 each finite n has exactly one successor, again finite; successor is one-one (L1) and never 0. So N is equinumerous with a proper part of N. By L5, #N is not finite.

**Second clause.** A number exceeding all numbers would exceed itself; if none exceeds itself (true of "greater" by its definition), there is none (K13).

K08-K11 test L1-L5 on small structures; they support the hand proof and do not replace it. The assumption on numbers has no finite model (K12), and I did not prove it consistent here. With unrestricted extensions Frege's system is contradictory; the proof uses only the equivalence for numbers.

## Open
The premises of R073 and the number assumption of R081 stay assumptions. Whether the procedure yields a number exceeding all is only a question on page 38 (pages 39-40).

**Status changes.** R073: proved on the page with a repair. R077 and R081: stated, proof supplied by a reader.
