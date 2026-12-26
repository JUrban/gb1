# Proofs of pages 058-061 (S. 55, 56, 58, 59)

Letters are numerals >= 1. a+b: b appended to a. a·b: every 1 of b replaced by a (page 057). N = 2^(2^(k+1)).
"L.." are ledger lines. Program ranges are finite; where I give a general reason it is marked *general*.

## 1. a + b = b + a (058 r08 – 059 r08)
1. a = b: both sides are a+a. [058 r08–r09; L01, L36]
2. Otherwise one is the longer, say a = b+c. [059 r00; L02] To show: (b+c)+b = b+(b+c). [r01; L03, L37]
3. Enough: c+b = b+c, or b+c = c+b. [r03, r01; L04, L05, L38] *General:* (b+c)+b = b+(c+b) by associativity (page 057).
4. Same form, smaller figures: b+c is a proper part of a+b. [r04–r06; L06]
5. (b+c, b) → (b, c) must end, and only equal summands stop it. [r06–r08; L07] *General:* the total length falls by b >= 1.

Verdict: **complete as read** (associativity is used without being named). The pair may have to be turned round at a
step ("etwa"); step 3 in its symmetric form covers this.

## 2. Induction for a presented numeral (059 r09–r15)
If E(1), and E(n) gives E(n+1), then E(a): establish E for 1, 11, ..., a in turn. [r10–r14; L08]
The admissibility of the hypothetical premise [r15; L54] is a thesis, not a calculation.
Verdict: **complete as read**.

## 3. Laws of the product (059 r16–r17)
1. (a+b)·c = a·c + b·c from commutativity of + and the definition. [r16; L09, L39] *General:* (a+b)·c is a+b written
   c times; bring the a's to the front. Commutativity is really needed (L09).
2. a·b = b·a "by the above procedure". [r17; L10] *Supplied:* for a = b+c, (b+c)b = bb+cb by 1, b(b+c) = bb+bc by
   page 057; cancel bb; there remains cb = bc, a smaller pair.

Verdict: 1 **complete as read**; 2 **gap**: only announced; the supplied step closes it.

## 4. Division with remainder (059 r18–r22)
For a > b there are q, r with a = bq, or a = bq + r and r < b; they are unique.
1. In b·1, ..., b·a there is a first member >= a (b·a is one), and it is not b·1 = b < a. [r18–r20; L11, L40]
2. So a = bq = qb, or bq < a < b(q+1). [r20–r21; L12, L41] (qb uses section 3.)
3. a = bq + r with the bounds of r22. [L13, L14, L42] **Fails as written**: a=3, b=2 gives q=1, r=1, and neither
   3 < 3 nor 1 < 1 holds. The bound that follows from step 2 is b(q+1) = bq+b, hence r < b. The ink plainly has q in
   both places: a slip of the pen. (L15: the search for the repair.)
4. Uniqueness: a key word in the margin. [r21; L16] *Supplied:* if bq+r = bq'+r' with q < q' and r < b, then
   bq+r < b(q+1) <= bq'. With the written bound both existence and uniqueness are false.

Verdict: **fails at step 3 as written**; complete once b is put for q (not in the ink); step 4 is a **gap** on the page.

## 5. Least divisor and prime (059 r24–r25, box r21–r22)
1. The least divisor of a is the first divisor of a among 11, 111, ..., a; a other than 1 is prime if it is a itself.
   [L17, L18, L43]
2. The least divisor is prime. [L19] *Supplied:* a divisor of it other than 1 also divides a, so it is not smaller.

Verdict: **gap**: statement 2 stands without proof; one line closes it.

## 6. A prime > n for every n (059 r27, r25–r26)
1. M = (1·2···n)+1 is divisible by none of 2, ..., n. [r25; L20, L21, L44] *General:* the remainder is 1.
2. Its least divisor is prime (section 5) and > n. [r26; L22]

Verdict: **complete as read**, given section 5. The unread word after r27.19 belongs to a remark, not to the proof.

## 7. Euler's proof made finite (060 r00–r25)
p_1, ..., p_k different primes; P = product of 1 + 1/p_i + ... + 1/p_i^(n_i) (page 109).
1. Each factor < 2, so P < 2^k. [r01; L23, L24, L45, L46] *General:* the factor is at most 2 - 1/2^n.
2. In n <= N no prime has an exponent > 2^(k+1). [r02–r04; L25, L47, L48] *General:* p^m >= 2^m > N.
3. With n_i = 2^(k+1), each 1/n with n <= N composed of the p_i occurs exactly once in P. [r05–r09; L26, L49]
4. If all n <= N were so composed: 2^k > P > sum of 1/n up to N. [r10–r14; L27, L28, L50, L51]
   The second sign is strict because 3 is then among the p_i, and P contains 1/3^(2^(k+1)), whose denominator is > N.
   The page does not say this; >= would be enough.
5. The sum = 1 + 1/2 + (1/3+1/4) + ... in groups, > (1/2)·2^(k+1) = 2^k. [r14–r20; L29, L30, L35, L52, L53]
   *General:* 2^(k+1) groups, each of 2^m terms >= 1/2^(m+1), and the 1 in front.
6. Contradiction. [r21; L31]
7. So some number up to N is divisible by a prime beyond the first k. [r22–r25; L32, L34]

Verdict: **complete as read**. The struck first version (r18–r19) has too few groups. [L33]

## 8. Page 061
No derivation. The demand in r14 is not checkable. [L55]

## The lecture account
`lecture/lecture.md` calls r22 on page 059 a real slip "without consequence". The slip is confirmed. No later step on
these pages uses the bound, but the uniqueness noted beside it does need r < b (L16). Nothing else is contradicted.
