# Proofs of pages 14-16

M, N, A, X: positive reals; m, n, k: whole numbers from 1; (k), (m/n): the reals of a number, of a pair. *Text* is on the page, *mine* is supplied. "Sampled" checks are no proofs; where a claim is general, the short proof is given here.

## Page 14

**A. Axiom 6 (r01-r02).** For every M there is k with M + X = (k) solvable, i.e. M < (k). L01, L37. In the model: some pair (m,n) is not in M; then M ≤ (m/n) ≤ (m) < (m+1) (mine). *Complete as read.*

**B. Axiom 7 (r18-r22).** For a normal set S of pairs there is M with S = {(m,n) : (m/n) < M}. L02, L03. An axiom; in the model M = S. *Complete as read.*

**C. Corollary (r14-r15).** M is the least number greater than all (m/n) with (m,n) in S.
1. Each such (m/n) < M: B. (text)
2. Let M' < M, so M' + D = M by 3). Choose n with (n)D > (1), by 6) and 5); let m be the least number with (m/n) > M', by 6). Then (m/n) ≤ M' + (1/n) < M. (mine; L04)
3. (m,n) is in S by B, so M' is not greater than all of them.

*Gap at step 2 on the page*: density is not mentioned ("hiernach" only); filled as above. It uses 6): from 7) alone the corollary does not follow (L05: with an infinitesimal eps, sqrt2 and sqrt2 - eps have the same fractions below them).

**D. The real is the normal set itself (r23).** (m/n) < M iff (m,n) belongs to M. L06. If (m,n) is in M, all smaller pairs are, and (m,n) itself is not among the pairs below (m/n): proper inclusion. Conversely a pair of M outside (m/n) is not smaller than (m,n), so (m,n) is in M. *Complete as read* (definition on page 13).

**E. The axiom system (r27-r30, r24).** Seven axioms: L08. That they can stand alone and that they reduce to the theory of magnitudes: not checkable here (L44, L45); partial check L09. The remark that numbers begin with 1: L07; with (0), axioms 2) and 5) fail. *Complete as read* as far as it is a claim.

**F. Struck draft (r05-r13).** For a division of the positive reals the pairs below some number of the first class form a normal set M; M is the greatest of the first or the least of the second class. L10. *Complete as read*, except that "form a normal set" is asserted without proof; struck by the writer.

## Pages 15-16, fundamental sequences

**G. Cuts (15 r13-r14).** Normal sets are the lower classes without greatest member. L11. *Complete as read.*

**H. Definition (15 r16-r19, 16 r01-r04).** q_k = (m_k,n_k) belongs to M if 1. q_k < q_k+1; 2. every q_k is in M; 3. every pair of M is exceeded by some q_k. L14, L42.
- Existence (the page says only that one passes over easily): choose q_k between max(q_k-1, M(1 - 2^-k)) and M. L12.
- It determines M: a pair is in M iff some q_k exceeds it, by 3, and by 2 with property 4 of normal sets. L13.

*Complete as read* as a definition; both proofs are mine.

## Page 16, decimal and binary fractions

**I. First step (r08-r13).**
1. a_0 greatest whole number with (a_0) < M, or 0: exists by 6). L17, L38.
2. Exactly one M_1 with (a_0) + M_1 = M: existence by 3), uniqueness by 2) and 3). L18.
3. a_0 = 0 gives M_1 = M, by the stipulation (0) + A = A. L19, L21.
4. M_1 ≤ (1): otherwise (a_0 + 1) < M. L20, L39.

*Complete as read* (reasons mine).

**J. Recursion (r14-r19).**
1. a_1 greatest with (a_1) < (10)M_1, or 0; a_1 < 10 because (10)M_1 ≤ (10). L22, L40.
2. 10M_1 = (a_1) + M_2, M_2 ≤ (1), as in I. L23.
3. In general 10M_n = (a_n) + M_n+1, M_n+1 ≤ (1), a_n < 10. L25, L27, L28.
4. The sequence is unique: only one a gives 0 < 10M_n - a ≤ 1. L24.

*Complete as read*, the primed M of r19 being the next remainder, as r17 shows. The clause of r19 fixes the sequence by itself only when the prime is on the index (L26); the ink leaves open where it belongs.

**K. The period 0 is avoided (r20-r21).** All M_n > 0. If a_n = 0 for all n ≥ N, then M_N+j = 10^j M_N, which exceeds (1) for some j by 6), against M_n ≤ (1). L29. It represents M: M - (a_0 + a_1/10 + ... + a_n/10^n) = M_n+1/10^n ≤ 1/10^n. L30. a_0 in decimal numerals: L43. *Complete with both proofs supplied; the page gives none.*

**L. Binary fraction (r21-r26).** 2M_n = (a_n) + M_n+1, with a_n = 0 if 2M_n ≤ (1), a_n = 1 if 2M_n > (1). For 0 < M_n ≤ (1): in the first case M_n+1 = 2M_n, in the second 2M_n - 1, both in (0,1]. L31-L35, L41. *Complete as read* (prime as in J).

**M. Formal comparison (r27-r31).** Normal set: function of m, n with values 0, 1 and certain properties, L36. Fundamental sequence: functions f(k), g(k), increasing and not without bound; both conditions suffice for some M: the pairs exceeded by a member form a normal set. L15. *Complete as read.*

## Against the lecture account

Nothing in `lecture/lecture.md` on these pages is contradicted. `lecture/notation.md` lists M_{n'} as settled; the calculation supports the meaning (next remainder), not the place of the stroke. The first reader's S4 of page 14 names density; it should also name axiom 6).
