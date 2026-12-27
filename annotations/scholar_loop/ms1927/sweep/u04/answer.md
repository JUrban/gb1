**Item.** Settle R037 (axioms 6, 7) and R046 (three representations of a real).

**Outcome.** R037 consists of two axioms: nothing to prove. R046 is proved by hand once their "certain properties" are stated. K01-K09 test finite instances only.

**Notation.** p, q, r: positive fractions, equal pairs as one (S06). A normal set S (page 12, per the account) has a member, is not all fractions, has no greatest member, and with each member every smaller one. N0 = 0, 1, 2, ...

## R037 (page 14, r01-r02, r18-r22)

Axioms: nothing to derive. As a supplement, both hold when the reals are the normal sets:

- **6).** Some a/b is not in S. All of S lies below a/b, hence below a+1, and a/b is below a+1 but not in S. So S is properly contained in (a+1). (K02) Solvability of M+X=(k) is then axiom 3.
- **7).** Take M = S. If r is in S, then (r) is properly contained in S. If (r) < S, some s in S is not below r, so r ≤ s and r is in S. (K01)

## R046 (page 16 r28-r31, page 17 r01-r02)

By 7) and R039 a real is a normal set S.

**1) Function of m, n with values 0, 1.** S corresponds to χ(m,n) = 1 if m/n is in S, else 0. The properties are: χ takes both values; equal fractions get equal values; χ(q)=1 and p<q give χ(p)=1; χ(q)=1 gives some r>q with χ(r)=1. These are the defining conditions rewritten, so this is one to one. QED.

**2) Two functions f(k), g(k).** Put q_k = f(k)/g(k). Properties: q_k < q_{k+1} for all k, and some whole N exceeds all q_k.

- *Sufficient.* Let S = {p : p < q_k for some k}. It has a member (below q_1), lacks N, is closed downwards, and has no greatest member (between p and q_k lies a fraction). Each q_k is in S since q_k < q_{k+1}. Every member of S is exceeded by a term. So the three conditions of page 16 hold for M = S.
- *Necessary.* Condition 1 is increase; condition 2 with 6) gives the bound.
- *Every S occurs.* Enumerate all pairs e_1, e_2, ... Let q_1 be the first member of S in this list, and q_{k+1} the first member of S greater than q_k, and also greater than e_k if e_k is in S. It exists because S has no greatest member. The q_k increase, lie in S, and each member e_k of S is below q_{k+1}. (K03)
- *Uniqueness.* A sequence determines M (conditions 2, 3), but not conversely: two give the same real when each term of either is exceeded by one of the other. (K05) QED.

Both properties are needed (K04): a constant sequence does not have its term in its set, and an unbounded one yields all pairs. So the increase of r29 is strict, as in page 16 r01.

**3) Digits, base g = 2 or 10.** A real corresponds to a_0 in N0 together with a function a_n with values 0..g-1, not 0 from some place on. Put d_n = a_0 + a_1/g + ... + a_n/g^n.

- *From S to digits.* Let j_n be the greatest j in N0 with j = 0 or j/g^n in S (it exists as S is bounded). Since (g j_n)/g^{n+1} = j_n/g^n and (g j_n + g)/g^{n+1} = (j_n+1)/g^n, j_{n+1} lies between g j_n and g j_n + g - 1. So a_0 = j_0 and a_{n+1} = j_{n+1} - g j_n are digits, and d_n = j_n/g^n. (K06)
- *No period 0.* Otherwise d_n = d_N for all n ≥ N. S has a member q > d_N (no greatest member; if d_N = 0, any member). For large n, d_N + g^-n ≤ q, so it is in S, against the maximality of j_n.
- *The digits give back S.* For q in S take q' in S above q and n with g^-n < q'-q. Since d_n + g^-n is not in S, q' < d_n + g^-n, so q < d_n. Every positive d_n is in S. Hence S = {q : q < d_n for some n}.
- *Every such row occurs, once.* Given (a_0, a), that set is normal (some d_n > 0; bounded by a_0+1). Each d_n > 0 is in it, since a later nonzero digit gives a larger d_m. Every d_m ≤ d_n + g^-n, so d_n + g^-n is not in it. Hence j_n = g^n d_n and the digits are recovered. (K08) QED.

The page's digits agree: with M_{n+1} = g^n (M - d_n), one has g M_n = a_n + M_{n+1} and 0 < M_{n+1} ≤ 1, and only one digit does that. (K07)

**What "one function with values 0..9 or 0, 1" covers.** A digit row alone (a_0 = 0) gives exactly the reals in (0,1]. For all positive reals a_0 goes beside it, as page 16 r20 does. One function with values 0, 1 can also carry a_0: write a_0 ones, a zero, then the digits. This codes all positive reals by the rows that contain a 0 and are not 0 from some place on. (K09) The coding is mine. The short wording is no fault.

**Status.** R046: stated, proof supplied by a reader. R037: unchanged.
