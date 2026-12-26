# Pages 14–16: commentary

**What the text does.** Page 13 has defined the positive reals as normal sets of number pairs and begun to list their properties. These pages complete the list (6, 7), remark that 1)–7) can stand alone as an axiom system, and then derive the other current representations of a real number from the normal set: Dedekind cut, fundamental sequence, decimal and binary fraction. They end by comparing the logical type of each. Below, *text* marks what the page says, *mine* what I supply.

## 1. The last two axioms (page 14)

- **6) Archimedean axiom** (r01–r02, text): for every M there is k with M + X = (k) solvable, that is, M < (k).
- **7) Completeness** (r18–r22, text): for a normal set 𝔐 of pairs there is a real M such that 𝔐 = {(m,n) : (m/n) < M}.
- **Corollary** (r14–r15, text; proof mine): M is the least number greater than all (m/n) with (m,n) in 𝔐.
  1. Each such (m/n) < M, by 7).
  2. Let M' < M. By density of the fractions there is (m/n) with M' < (m/n) < M.
  3. By 7), (m,n) is in 𝔐; so M' is not above all of them.
- **Model** (r23, text): under the definition of pages 12–13, M is the normal set itself, as (m/n) < M iff (m,n) ∈ M.

*A struck draft* (r03–r13) gave 7) as a cut axiom: every division of the positive reals into smaller and greater has a greatest member below or a least member above. Its proof took the pairs whose fraction lies below some number of the first class; they form a normal set M, the dividing number. Bernays exchanged this for the statement about normal sets, which speaks of sets of *number pairs*, not of sets of reals. That difference matters for § 2, though he does not remark on it here.

## 2. The axiom system by itself (page 14, r27–r30, r24)

Text: the axioms 1)–7) can be separated from the definition and laid down as an independent system. Conversely, the preceding construction reduces them to a deeper layer of axioms, those of the theory of magnitudes (page 9). It is essential that the whole numbers start with 1. Mine: were (0) a real, 2) and 5) would be false. Advantage named at the foot of the page: independence of the way the reals are introduced.

## 3. Cuts and fundamental sequences (page 15, r13–r19; page 16, r01–r04)

- The introduction by normal sets corresponds to Dedekind's cuts (text). The normal set is the lower class without last element.
- **Definition** (text; Weierstrass and Cantor are named). (m₁,n₁), (m₂,n₂), … is a fundamental sequence belonging to M if
  1. (m_k,n_k) < (m_{k'},n_{k'});
  2. every (m_k,n_k) belongs to M as a set;
  3. every (m,n) in M is exceeded by some (m_k,n_k).
- Consequence (mine): M is recovered as {(m,n) : (m,n) < (m_k,n_k) for some k}. This is a special case of Cantor's notion: monotone sequences only, defined relative to a given M, not by a convergence condition of its own.

## 4. Decimal and binary fraction (page 16, r06–r26)

0 is added to the whole numbers.
1. a₀ = the greatest positive whole number with (a₀) < M, or 0 if there is none (r08–r10). It exists by 6) (mine).
2. There is exactly one M₁ with (a₀) + M₁ = M (r10–r12); existence by 3), uniqueness by 2) and 3) (mine).
3. If a₀ = 0 then M₁ = M; stipulation (0) + A = A (r12–r13).
4. M₁ ≦ (1) (r13): otherwise (a₀+1) < M (mine).
5. a₁ = the greatest number with (a₁) < (10)M₁, or 0; a₁ < 10 (r14–r15), because (10)M₁ ≦ (10).
6. 10M₁ = (a₁) + M₂, M₂ ≦ (1), and so on (r17).
7. Recursively one obtains a unique sequence of whole numbers with 10M_n = (a_n) + M_{n'}, M_{n'} ≦ (1), a_n < 10 (r18–r19).
8. This is the decimal expansion in which the period 0 is avoided (r20–r21). Proof mine: all M_n are positive; if a_n = 0 from N on, M_{N+j} = 10^j M_N exceeds (1) for some j, contradiction.
9. Base 2 (r21–r26): a_n is 0 or 1 according as 2M_n ≦ (1) or > (1); 2M_n = (a_n) + M_{n'}; start (a₀) + M₁ = M.

The strict sign in (a_n) < 10M_n makes the remainder positive and at most (1). This is what chooses …999… instead of …000….

Not in the text: that the sequence represents M, i.e. M − (a₀ + a₁/10 + … + a_n/10ⁿ) = M_{n'}/10ⁿ, at most 1/10ⁿ and so arbitrarily small.

## 5. Formal comparison (page 16, r27–r31; page 17)

| representation | logical form | conditions |
|---|---|---|
| 1)) normal set | one function of two variables m, n with values 0, 1 | certain properties |
| 2)) fundamental sequence | two functions f(k), g(k) with values m, n | increasing, not without bound |
| 3)) decimal, binary fraction (page 17) | one function with values 0–9 or 0, 1 | period 0 excluded |

## What it depends on and what uses it

Depends on: successor and recursion (5–6), the magnitude axioms (9–12), normal sets (12), definition of (m/n) and order (13).
Used by: least upper bound from axiom 7) and from the normal sets (17–18), its construction with binary digits (18), doubts about the totality of normal sets or binary fractions (25–28).

## Corrections with consequences

- 14 r20.2 and 16 r20.11: the demonstratives (denjenigen, diejenige) which introduce the defining relative clauses. 14 r30.11: denen, the axioms *of the theory of magnitudes*.
- 16 r18.6: *rekursiv*, not a noun: the digits are defined by recursion.
- 16 r13.4+: an unread word, *festsetzung*: (0) + A = A is a stipulation.
- 16 r19.2, r19.4, r24.1: the prime belongs to the index: M_{n'}, the next remainder.
- Order of rows: 14 r14 must come before r15.

## Open

- 16, the prime in M_{n'}: it stands right of n but high (about 70 %). Bernays' M_{n'} in a passage with a taller index, or b_{n'} on page 18 in the ink, would settle it. As mathematics it makes no difference: M_n' could only denote M_{n+1}.
- 14 r29.3, axiomsystem or axiomensystem: not decidable from this outline.
- 14 r27.6 statuierung (72 %): a second example of the word is missing.
- 15 r17.6 sagen (85 %): its outline equals that of "sehr"; only the syntax separates them.

I found no slip of the writer on these pages; every formula is correct as mathematics once the prime is read on the index.
