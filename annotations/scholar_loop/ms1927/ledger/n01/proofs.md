# Proofs of pages 17-19

Reals are positive up to p. 19 r09. (m/n) is the real of the pair (m,n). "Added" marks what the text does not say.

## 1. Third representation (p. 17 r01-r04)
A dual or decimal fraction is a function with values 0, 1 or 0..9 (r01, L01), without the period 0 (r02, L02); the base is arbitrary (r04, L03). L15 is not checkable.
Verdict: *complete as read* (statements only).

## 2. Theorem of the upper limit (p. 17 r07-r19)
**Statement.** If M is a bounded set of reals, the reals y such that no A in M is > y have a least element G.
- Bounded: some S is greater than all members (r12-r13, L04).
- Predicate form (r15, r14, r16-r18): P holds only of reals not greater than S; then among the reals which, like S, have the property that P holds of no greater real there is a least, G (L07, L13, L14).
- The two forms agree (L05, L06). Samples: L08.
- Added: M is not empty. For the empty set there is no least bound (L09). The predicate form says it ("certain reals"), the set form does not.

Verdict on the statement: *complete with the changes of L04, L13, L14*, under the tacit condition of L09.

## 3. First proof, by axiom 7 (p. 17 r20 - p. 18 r03)
1. N = {(m,n) : some A in M is > (m/n)} is a normal set (p. 17 r20-r21; L10, L11, sign L12). Added: the proof of the four properties, L10.
2. By axiom 7 there is G with (m/n) < G iff (m,n) is in N (p. 18 r00-r02, L20).
3. G has the property of the upper limit (r02-r03). Added, the text says "easily seen":
   - if A in M were > G, take a fraction q with G <= q < A; q is in N, so q < G, contradiction (L21);
   - if H < G, take q with H <= q < G; q is in N, so some A in M is > q >= H (L22).

Verdict: *complete as read* once the easy steps are supplied. They use a fraction between two reals, and axiom 6 for "not all pairs".

## 4. Second proof, reals as normal sets (p. 18 r04-r10)
1. If a real is a normal set, N itself is G (r04-r05, L23).
2. The members of M are normal sets; G is their union (r06-r08, L23). Added: the union is normal, for which M must be bounded (L25).
3. (m,n) is in G iff it is in one of the normal sets of M (r07, r09, r10; L26).

Verdict: *complete as read*, except for one word: r04 names the definition by a compound in -folge. As "sequence" the step fails (L24); the next row takes it up as "that normal set". The ink has no -menge, so it is a slip or loose usage on the paper.

## 5. Third proof, dual fractions (p. 18 r11-r23)
1. A = a0, a1 a2 a3 ..., a0 a whole number, possibly 0, a_n = 0 or 1 (r13-r15; L27, L28, L29).
2. b0 is the greatest a0 that occurs (r17, L30).
3. b_n' = 0 if a_n' = 0 for all members with a0 = b0, ..., a_n = b_n; otherwise 1 (r18, r20, r21; L31, L32).

Added proof that b is the upper limit:
- Every beginning b0..bn occurs in M (induction; L33), and it is the greatest one of its length.
- No member A exceeds b: at the first place where A differs from b, A has the smaller digit.
- If c < b, let k be the first place of difference; a member beginning with b0..bk has 1 against 0 there (or the greater whole number) and does not end in zeros, so it exceeds c.
- b does not end in zeros: a member beginning with b0..bn has a later 1; at the first later place where some member with this beginning has a 1, the rule gives 1 (L34).

Verdict: *complete with the change of L28*; the proof itself is not in the text. The rule as a recursion is postponed (r21-r23, L35).

## 6. General reals as pairs (p. 19 r10-r20, r22-r23)
The pair (A,B) stands for A - B.
1. Sum and product: L40, L41. 2. Equality and order: L42, L43.
3. (A,A) is null, (A+B,A) is B, (A,A+B) is -B: L44, L45, L46. 4. (A,B)+(B,A) = 0: L47.
5. (A,B) = (C+A,C)+(C,C+B) = (A)+(-B) = (A)-(B): L48, L49.

Verdict: *complete as read*. Added: equality is an equivalence relation respected by sum and product (L42).

## 7. Complex numbers (p. 19 r21-r27)
1. Sum and product: L50, L51. 2. Equality by components: L52.
3. (A,B) = (A,0)+(0,1)(B,0) = A + Bi: L53, L54.

Verdict: *complete as read*. The minus in r25 is possible only because the letters are now general reals.

## The lecture account
Nothing in `lecture/lecture.md` on these pages is contradicted. Its "every bounded set" needs "not empty" (L09).
In `first/page018/argument.md` S7, "exceeds or equals" should be "exceeds".
